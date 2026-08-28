"""
Photon-to-Spike SNN Frontend for RAW Image Classification (Phase 0 Pilot)

Architecture:
  RAW (4ch Bayer) → PhotonToSpikeEncoder → CenterSurround → SEW-ResNet×2 → RateReadout → Linear(128→8)

Key components:
  1. PhotonToSpikeEncoder: RAW photon counts → Poisson rate → Bernoulli spike train (T steps)
  2. LIFNeuron: Learnable τ, θ with ATan surrogate gradient
  3. SEWResNetBlock: Spike-Element-Wise ResNet block
  4. CenterSurround: DoG-initialized conv for edge detection prior
  5. RateReadout: Temporal mean → linear projection to 128-dim
"""

import math
import torch
import torch.nn as nn
import torch.nn.functional as F
from typing import List, Dict, Optional


class ATanSurrogate(torch.autograd.Function):
    """ATan surrogate gradient function for spike firing.

    Forward: Heaviside step function Θ(x)
    Backward: g'(x) = 1 / (π * (1 + (α * x)²))   (derivative of arctan)

    This is the standard surrogate gradient used in SpikingJelly and SNN literature.
    α controls the sharpness of the surrogate — higher α → sharper approximation.
    """

    @staticmethod
    def forward(ctx, x: torch.Tensor, alpha: float = 2.0) -> torch.Tensor:
        ctx.save_for_backward(x)
        ctx.alpha = alpha
        return (x > 0).float()

    @staticmethod
    def backward(ctx, grad_output: torch.Tensor):
        (x,) = ctx.saved_tensors
        alpha = ctx.alpha
        surrogate_grad = 1.0 / (math.pi * (1.0 + (alpha * x) ** 2))
        return grad_output * surrogate_grad, None


class SigmoidSurrogate(torch.autograd.Function):
    """Sigmoid surrogate gradient (alternative, for fallback).

    Forward: Heaviside step
    Backward: σ'(αx) = α * σ(αx) * (1 - σ(αx))
    """

    @staticmethod
    def forward(ctx, x: torch.Tensor, alpha: float = 4.0) -> torch.Tensor:
        ctx.save_for_backward(x)
        ctx.alpha = alpha
        return (x > 0).float()

    @staticmethod
    def backward(ctx, grad_output: torch.Tensor):
        (x,) = ctx.saved_tensors
        alpha = ctx.alpha
        sig = torch.sigmoid(alpha * x)
        surrogate_grad = alpha * sig * (1 - sig)
        return grad_output * surrogate_grad, None


class LIFNeuron(nn.Module):
    """Leaky Integrate-and-Fire neuron with learnable τ and θ.

    Membrane update: V[t] = τ * V[t-1] + (1-τ) * I[t]
    Spike: S[t] = Θ(V[t] - θ)  (with surrogate gradient)
    Reset: V[t] = V[t] * (1 - S[t])  (soft reset)

    Parameters:
        tau: membrane time constant (learnable), init=0.25
        theta: firing threshold (learnable), init=0.5

    For θ warmup: call set_theta_warmup(value) before each epoch to
    override self.theta.data. After warmup, stop calling it and theta
    learns freely via gradients.
    """

    def __init__(self, tau_init: float = 0.25, theta_init: float = 0.5,
                 surrogate: str = "atan", surrogate_alpha: float = 2.0):
        super().__init__()
        # Learnable parameters
        self.tau = nn.Parameter(torch.tensor(tau_init))
        self.theta = nn.Parameter(torch.tensor(theta_init))
        self.surrogate = surrogate
        self.surrogate_alpha = surrogate_alpha

        # State (not parameters)
        self.v_mem = None
        self._spike_count = None   # accumulated spike count over T steps
        self._step_count = 0       # number of time steps processed
        self._sat_count = None     # accumulated saturation count

    def reset_state(self):
        """Reset membrane potential and spike statistics. Call before each forward pass."""
        self.v_mem = None
        self._spike_count = None
        self._step_count = 0
        self._sat_count = None

    def set_theta_warmup(self, theta: float):
        """Override theta.data for warmup scheduling. Gradient still flows through self.theta."""
        with torch.no_grad():
            self.theta.data.fill_(theta)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Args:
            x: [B, C, H, W] input current at one time step
        Returns:
            spike: [B, C, H, W] binary spike
        """
        # Initialize membrane potential on first step
        if self.v_mem is None:
            self.v_mem = torch.zeros_like(x)
            self._spike_count = torch.zeros(1, device=x.device)
            self._sat_count = torch.zeros(1, device=x.device)

        # Clamp tau to [0, 1) for stability
        tau_clamped = torch.clamp(self.tau, 0.0, 0.999)

        # Membrane update: V = τ*V + (1-τ)*I
        self.v_mem = tau_clamped * self.v_mem + (1 - tau_clamped) * x

        # Spike with surrogate gradient — use self.theta (Parameter) so gradient flows
        if self.surrogate == "atan":
            spike = ATanSurrogate.apply(self.v_mem - self.theta, self.surrogate_alpha)
        else:
            spike = SigmoidSurrogate.apply(self.v_mem - self.theta, self.surrogate_alpha)

        # Track statistics (detached, no gradient)
        with torch.no_grad():
            self._spike_count += spike.sum()
            self._sat_count += (self.v_mem > 2 * self.theta).sum()
            self._step_count += 1

        # Soft reset: V = V * (1 - S)
        self.v_mem = self.v_mem * (1 - spike.detach())

        return spike

    def get_firing_rate(self) -> float:
        """Get firing rate = total_spikes / (T * num_neurons)."""
        if self._spike_count is None or self._step_count == 0:
            return 0.0
        total_neurons = self._spike_count.numel() if self._spike_count.dim() > 0 else 1
        # spike_count is a scalar accumulator; need total neurons from last input
        # Approximate: use the spike count / (step_count * batch_size * channels * H * W)
        # But we only stored a scalar sum. Let's return the rate based on what we have.
        return 0.0  # Will be computed at model level

    def get_saturation_rate(self) -> float:
        """Get saturation rate = saturated_steps / (T * num_neurons)."""
        if self._sat_count is None or self._step_count == 0:
            return 0.0
        return 0.0  # Will be computed at model level


class PhotonToSpikeEncoder(nn.Module):
    """Convert RAW photon counts to Bernoulli spike trains.

    Physical model:
    1. RAW pixel values represent photon counts (after black level subtraction)
    2. Photon arrival follows Poisson distribution
    3. For each time step, generate Bernoulli spike: P(spike) = 1 - exp(-λ*T)
       where λ is the normalized photon rate

    For discrete T steps over total integration time:
    4. Per-step spike probability: p = λ/T (for small λ, approximates Poisson→Bernoulli)
    5. Generate T independent Bernoulli samples
    """

    def __init__(self, T: int = 4, black_level: float = 0.0,
                 gain: float = 1.0, normalize: bool = True):
        super().__init__()
        self.T = T
        self.black_level = black_level
        self.gain = gain
        self.normalize = normalize

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Args:
            x: [B, 4, H, W] RAW Bayer-packed values (R, G1, G2, B)
        Returns:
            spikes: [T, B, 4, H, W] Bernoulli spike train
        """
        # Subtract black level
        x = F.relu(x - self.black_level)

        # Apply gain
        x = x * self.gain

        # Normalize to [0, 1] per image (photon rate estimation)
        if self.normalize:
            # Per-image, per-channel normalization
            B, C, H, W = x.shape
            x_flat = x.view(B, C, -1)
            max_val = x_flat.amax(dim=-1, keepdim=True).clamp(min=1e-6)
            x = (x_flat / max_val).view(B, C, H, W)

        # Per-step spike probability: λ/T
        # Clamp to [0, 1] for valid probability
        p = (x / self.T).clamp(0, 1)

        # Generate T independent Bernoulli samples
        # Using straight-through estimator for gradient flow
        spikes = []
        for t in range(self.T):
            # Bernoulli sampling with STE
            if self.training:
                noise = torch.rand_like(p)
                spike = (p > noise).float()
                # STE: gradient flows through p
                spike = spike.detach() + p - p.detach()
            else:
                # Eval: Bernoulli sampling with the same p as training —
                # matches the train-time spike distribution exactly.
                # (Deterministic alternatives skew timing: with p = x/T <= 1/T,
                # at most one spike lands, all at t=0, starving downstream LIF
                # temporal accumulation and systematically underestimating acc.)
                # Reproducible: seed is fixed before eval and loader order is fixed.
                # NOTE: previous `(p > 0.5)` was dead code — p <= 1/T < 0.5 always,
                # so eval spike trains were all-zero (constant-class predictions).
                spike = torch.bernoulli(p)
            spikes.append(spike)

        return torch.stack(spikes)  # [T, B, C, H, W]


class CenterSurround(nn.Module):
    """Center-surround convolution with DoG (Difference of Gaussians) initialization.

    Biologically inspired: mimics retinal ganglion cell receptive fields.
    DoG kernel = G(center) - G(surround), provides edge detection prior.
    """

    def __init__(self, in_channels: int = 4, out_channels: int = 32,
                 kernel_size: int = 5, dog_sigma_c: float = 1.0,
                 dog_sigma_s: float = 2.0):
        super().__init__()
        self.in_channels = in_channels
        self.out_channels = out_channels
        self.kernel_size = kernel_size
        self.conv = nn.Conv2d(in_channels, out_channels, kernel_size,
                              padding=kernel_size // 2, bias=False)
        self.bn = nn.BatchNorm2d(out_channels)
        self.lif = LIFNeuron(tau_init=0.25, theta_init=0.5)

        self._init_dog_weights(dog_sigma_c, dog_sigma_s)
        self.reset_state()

    def reset_state(self):
        self.lif.reset_state()

    def set_theta_warmup(self, theta: float):
        self.lif.set_theta_warmup(theta)

    def _init_dog_weights(self, sigma_c: float, sigma_s: float):
        """Initialize conv weights with DoG kernels."""
        k = self.kernel_size
        ax = torch.arange(-(k // 2), k // 2 + 1).float()
        yy, xx = torch.meshgrid(ax, ax, indexing='ij')

        # DoG kernel
        gc = torch.exp(-(xx ** 2 + yy ** 2) / (2 * sigma_c ** 2))
        gs = torch.exp(-(xx ** 2 + yy ** 2) / (2 * sigma_s ** 2))
        dog = gc - gs  # center - surround
        dog = dog / (dog.abs().sum() + 1e-6)  # normalize

        # Replicate for each channel, create diverse filters
        with torch.no_grad():
            weight = torch.zeros(self.out_channels, self.in_channels, k, k)
            for i in range(self.out_channels):
                # Vary sigma slightly per filter for diversity
                scale = 1.0 + 0.2 * (i - self.out_channels / 2) / self.out_channels
                gc_i = torch.exp(-(xx ** 2 + yy ** 2) / (2 * (sigma_c * scale) ** 2))
                gs_i = torch.exp(-(xx ** 2 + yy ** 2) / (2 * (sigma_s * scale) ** 2))
                dog_i = (gc_i - gs_i) / (gc_i.abs().sum() + 1e-6)

                # Assign to all input channels (each filter sees all Bayer channels)
                weight[i] = dog_i.unsqueeze(0).repeat(self.in_channels, 1, 1)
                # Add small random perturbation for channel diversity
                weight[i] += 0.01 * torch.randn_like(weight[i])

            self.conv.weight.copy_(weight)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Args:
            x: [B, C, H, W] spike input
        Returns:
            spike: [B, C_out, H, W] spike output
        """
        out = self.conv(x)
        out = self.bn(out)
        return self.lif(out)


class SEWResNetBlock(nn.Module):
    """Spike-Element-Wise (SEW) ResNet block.

    Architecture: Conv → BN → LIF → Conv → BN → SEW(activation)

    SEW connection: out = SEW(residual, spike)
    SEW(a, b) = a + b - a*b  (spike addition, preserves binary spike property)
    """

    def __init__(self, channels: int, kernel_size: int = 3,
                 tau_init: float = 0.25, theta_init: float = 0.5):
        super().__init__()
        padding = kernel_size // 2
        self.conv1 = nn.Conv2d(channels, channels, kernel_size, padding=padding, bias=False)
        self.bn1 = nn.BatchNorm2d(channels)
        self.lif1 = LIFNeuron(tau_init=tau_init, theta_init=theta_init)
        self.conv2 = nn.Conv2d(channels, channels, kernel_size, padding=padding, bias=False)
        self.bn2 = nn.BatchNorm2d(channels)
        self.lif2 = LIFNeuron(tau_init=tau_init, theta_init=theta_init)

        self.reset_state()

    def reset_state(self):
        self.lif1.reset_state()
        self.lif2.reset_state()

    def set_theta_warmup(self, theta: float):
        self.lif1.set_theta_warmup(theta)
        self.lif2.set_theta_warmup(theta)

    @staticmethod
    def sew_function(a: torch.Tensor, b: torch.Tensor) -> torch.Tensor:
        """Spike-Element-Wise: a + b - a*b (AND-OR for binary spikes)."""
        return a + b - a * b

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        residual = x
        out = self.conv1(x)
        out = self.bn1(out)
        out = self.lif1(out)
        out = self.conv2(out)
        out = self.bn2(out)
        out = self.lif2(out)
        return self.sew_function(residual, out)


class RateReadout(nn.Module):
    """Rate coding readout: temporal mean → linear projection.

    Aggregates spike trains over T time steps to produce rate-coded features.
    """

    def __init__(self, in_channels: int, out_dim: int = 128):
        super().__init__()
        self.pool = nn.AdaptiveAvgPool2d(1)
        self.fc = nn.Linear(in_channels, out_dim)
        self.bn = nn.BatchNorm1d(out_dim)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Args:
            x: [T, B, C, H, W] spike train
        Returns:
            features: [B, out_dim] rate-coded features
        """
        # Temporal mean: rate = mean over T
        rate = x.mean(dim=0)  # [B, C, H, W]
        # Spatial pooling
        rate = self.pool(rate).flatten(1)  # [B, C]
        # Linear projection
        features = self.fc(rate)  # [B, out_dim]
        features = self.bn(features)
        return F.gelu(features)


class MuLawEncoder(nn.Module):
    """μ-law companding encoder (control system, no SNN).

    μ-law: y = sign(x) * log(1 + μ|x|) / log(1 + μ)
    Provides a simple non-linear encoding baseline for comparison.
    """

    def __init__(self, mu: float = 255.0, out_dim: int = 128, in_channels: int = 4):
        super().__init__()
        self.mu = mu
        self.pool = nn.AdaptiveAvgPool2d(1)
        self.fc = nn.Linear(in_channels, out_dim)
        self.bn = nn.BatchNorm1d(out_dim)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """μ-law encoding then linear projection."""
        # Normalize to [-1, 1]
        x = x.clamp(0, 1)
        x = 2 * x - 1
        # μ-law companding
        encoded = torch.sign(x) * torch.log1p(self.mu * x.abs()) / math.log1p(self.mu)
        # Pool and project
        encoded = self.pool(encoded).flatten(1)  # [B, C]
        features = self.fc(encoded)
        features = self.bn(features)
        return F.gelu(features)


class PhotonToSpikeSNN(nn.Module):
    """Full SNN frontend for Phase 0 pilot.

    Pipeline:
        RAW [B,4,H,W] → PhotonToSpikeEncoder → [T,B,4,H,W]
        → CenterSurround → [T,B,32,H,W]  (with LIF)
        → SEWResNet-1 → [T,B,32,H,W]     (with LIF)
        → SEWResNet-2 → [T,B,64,H,W]     (with LIF, channel change)
        → RateReadout → [B,128]
        → Linear → [B,8]
    """

    def __init__(self, config: dict):
        super().__init__()
        snn_cfg = config["model"]["system_a"]
        data_cfg = config["data"]

        T = snn_cfg["T"]
        in_ch = data_cfg["input_channels"]
        cs_cfg = snn_cfg["center_surround"]
        sew_cfg = snn_cfg["sew_resnet"]
        lif_cfg = snn_cfg["lif"]
        readout_cfg = snn_cfg["readout"]
        cls_cfg = snn_cfg["classifier"]

        self.T = T
        self.surrogate_alpha = snn_cfg["surrogate_alpha"]

        # Modules
        self.encoder = PhotonToSpikeEncoder(
            T=T,
            black_level=0.0,
            gain=1.0,
            normalize=True,
        )
        self.center_surround = CenterSurround(
            in_channels=in_ch,
            out_channels=cs_cfg["out_channels"],
            kernel_size=cs_cfg["kernel_size"],
        )
        # SEW-ResNet block 1 (same channels)
        self.sew_block1 = SEWResNetBlock(
            channels=sew_cfg["channels"][0],
            kernel_size=sew_cfg["kernel_size"],
            tau_init=lif_cfg["tau"],
            theta_init=lif_cfg["theta"],
        )
        # Channel transition conv (32 → 64)
        self.transition = nn.Conv2d(sew_cfg["channels"][0], sew_cfg["channels"][1],
                                    kernel_size=1, bias=False)
        self.transition_bn = nn.BatchNorm2d(sew_cfg["channels"][1])
        # SEW-ResNet block 2 (after channel change)
        self.sew_block2 = SEWResNetBlock(
            channels=sew_cfg["channels"][1],
            kernel_size=sew_cfg["kernel_size"],
            tau_init=lif_cfg["tau"],
            theta_init=lif_cfg["theta"],
        )
        # Rate readout
        self.readout = RateReadout(
            in_channels=sew_cfg["channels"][1],
            out_dim=readout_cfg["dim"],
        )
        # Classifier
        self.classifier = nn.Linear(cls_cfg["in_features"], cls_cfg["out_features"])

        # All LIF modules for easy access
        self.all_lifs = [
            ("center_surround", self.center_surround.lif),
            ("sew_resnet_1_lif1", self.sew_block1.lif1),
            ("sew_resnet_1_lif2", self.sew_block1.lif2),
            ("sew_resnet_2_lif1", self.sew_block2.lif1),
            ("sew_resnet_2_lif2", self.sew_block2.lif2),
        ]

        # Parameter count
        self.param_count = sum(p.numel() for p in self.parameters() if p.requires_grad)

    def reset_state(self):
        """Reset all LIF membrane potentials."""
        self.center_surround.reset_state()
        self.sew_block1.reset_state()
        self.sew_block2.reset_state()

    def set_theta_warmup(self, theta: float):
        """Set theta for all LIF neurons (warmup scheduling).
        Overrides theta.data — gradient still flows through self.theta in forward."""
        self.center_surround.set_theta_warmup(theta)
        self.sew_block1.set_theta_warmup(theta)
        self.sew_block2.set_theta_warmup(theta)

    def forward(self, x: torch.Tensor) -> tuple:
        """
        Args:
            x: [B, 4, H, W] RAW Bayer-packed input
        Returns:
            logits: [B, num_classes]
            features: [B, 128] (for analysis)
        """
        self.reset_state()

        # Encode to spike train
        spikes = self.encoder(x)  # [T, B, 4, H, W]

        # Process each time step — store detached outputs for monitoring only
        self._cs_outs = []   # center-surround spike outputs per step (detached)
        self._sr1_outs = []   # SEW-ResNet-1 spike outputs per step (detached)
        self._sr2_outs = []   # SEW-ResNet-2 spike outputs per step (kept in graph)
        for t in range(self.T):
            s = spikes[t]  # [B, 4, H, W]
            s = self.center_surround(s)  # [B, 32, H, W]
            self._cs_outs.append(s.detach())
            s = self.sew_block1(s)  # [B, 32, H, W]
            self._sr1_outs.append(s.detach())
            s = self.transition(s)
            s = self.transition_bn(s)
            s = self.sew_block2(s)  # [B, 64, H, W]
            self._sr2_outs.append(s)

        # Stack outputs for rate readout
        sr2_stack = torch.stack(self._sr2_outs)  # [T, B, 64, H, W]
        features = self.readout(sr2_stack)  # [B, 128]
        logits = self.classifier(features)  # [B, 8]

        return logits, features

    def get_firing_rates(self) -> Dict[str, float]:
        """Get per-layer firing rates: mean spike count / T."""
        rates = {}
        if hasattr(self, "_cs_outs") and self._cs_outs:
            # Firing rate = mean of spike outputs over T steps
            rates["center_surround"] = torch.stack(self._cs_outs).mean().item()
        if hasattr(self, "_sr1_outs") and self._sr1_outs:
            rates["sew_resnet_1"] = torch.stack(self._sr1_outs).mean().item()
        if hasattr(self, "_sr2_outs") and self._sr2_outs:
            rates["sew_resnet_2"] = torch.stack(self._sr2_outs).mean().item()
        return rates

    def get_grad_norms(self) -> Dict[str, float]:
        """Get gradient norm per layer (call after backward)."""
        norms = {}
        for name, param in self.named_parameters():
            if param.requires_grad and param.grad is not None:
                norms[name] = param.grad.norm(2).item()
        return norms

    def get_saturation_rates(self) -> Dict[str, float]:
        """Get membrane potential saturation rate per layer.
        Saturation = fraction of time steps where V_mem > 2*theta."""
        rates = {}
        for name, lif in self.all_lifs:
            if lif._sat_count is not None and lif._step_count > 0:
                # sat_count is accumulated over steps; need total neurons
                # We stored scalar sum, so compute rate = sat_count / (step_count * total_neurons_per_step)
                # But we don't have total_neurons_per_step stored.
                # Use v_mem shape from last step as approximation
                if lif.v_mem is not None:
                    total_neurons = lif.v_mem.numel()
                    rate = (lif._sat_count / (lif._step_count * total_neurons)).item()
                    rates[name] = rate
        return rates


class MuLawBaseline(nn.Module):
    """μ-law baseline (System B) — no SNN, just encoding + linear classifier."""

    def __init__(self, config: dict):
        super().__init__()
        cls_cfg = config["model"]["system_b"]["classifier"]
        data_cfg = config["data"]
        self.encoder = MuLawEncoder(
            mu=255.0,
            out_dim=cls_cfg["in_features"],
            in_channels=data_cfg["input_channels"],
        )
        self.classifier = nn.Linear(cls_cfg["in_features"], cls_cfg["out_features"])
        self.param_count = sum(p.numel() for p in self.parameters() if p.requires_grad)

    def forward(self, x: torch.Tensor) -> tuple:
        features = self.encoder(x)
        logits = self.classifier(features)
        return logits, features
