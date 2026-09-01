"""
Phase 1 pilot model: Photon-to-Spike SNN frontend -> calibration -> frozen R50
-> FCOS-style detection head, plus reconstruction decoder for L_recon.

SNN components (ATanSurrogate, LIFNeuron, PhotonToSpikeEncoder, CenterSurround,
SEWResNetBlock) are imported VERBATIM from the phase0 implementation whose SG
convergence is already validated (PHASE0_GATE_VERDICT.md).

Architecture:
  RAW [B,4,H,W]
    -> PhotonToSpikeEncoder            [T,B,4,H,W]
    -> CenterSurround + SEW1 + 1x1 + SEW2 (rate, spatial preserved)
    -> rate map [B,64,H,W]
    -> Calibration (DWConv3x3 + BN + GELU; 1x1 -> 3ch + BN)
    -> frozen resnet50 conv1..layer2   [B,512,H/8,W/8]
    -> FCOS head (cls: 8, reg: ltrb)
  ReconDecoder: rate map -> L1 reconstruction of normalized 4ch RAW.
"""

import os
import sys
import math

import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision

# Reuse validated phase0 SNN components — load under a distinct module name
# (phase0 file is also called model.py; a plain `import model` would collide)
import importlib.util

_PHASE0_MODEL = os.path.join(os.path.dirname(__file__), "..", "..",
                             "phase0-sg-pilot", "src", "model.py")
_spec = importlib.util.spec_from_file_location("phase0_model", _PHASE0_MODEL)
_p0 = importlib.util.module_from_spec(_spec)
sys.modules.setdefault("phase0_model", _p0)
_spec.loader.exec_module(_p0)
ATanSurrogate = _p0.ATanSurrogate
LIFNeuron = _p0.LIFNeuron
PhotonToSpikeEncoder = _p0.PhotonToSpikeEncoder
CenterSurround = _p0.CenterSurround
SEWResNetBlock = _p0.SEWResNetBlock


class Calibration(nn.Module):
    """Align SNN rate-map features to the frozen R50 input distribution.

    DWConv(64->64, groups=64) + BN + GELU, then 1x1 conv to 3ch + BN.
    """

    def __init__(self, in_ch: int = 64, mid_ch: int = 64):
        super().__init__()
        self.dw = nn.Conv2d(in_ch, in_ch, 3, padding=1, groups=in_ch, bias=False)
        self.bn1 = nn.BatchNorm2d(in_ch)
        self.pw = nn.Conv2d(in_ch, 3, 1, bias=False)
        self.bn2 = nn.BatchNorm2d(3)

    def forward(self, x):
        x = F.gelu(self.bn1(self.dw(x)))
        return self.bn2(self.pw(x))


class FrozenR50(nn.Module):
    """Frozen ImageNet-pretrained ResNet-50 truncated at layer2 (stride 8)."""

    def __init__(self):
        super().__init__()
        try:
            r50 = torchvision.models.resnet50(
                weights=torchvision.models.ResNet50_Weights.IMAGENET1K_V1)
        except Exception:
            # Offline fallback: random init (recorded if used)
            r50 = torchvision.models.resnet50(weights=None)
        self.stem = nn.Sequential(r50.conv1, r50.bn1, r50.relu,
                                  r50.maxpool, r50.layer1)
        self.layer2 = r50.layer2
        for p in self.parameters():
            p.requires_grad_(False)
        self.eval()

    def train(self, mode=True):
        # Keep BN in eval mode — backbone is frozen
        super().train(False)
        return self

    def forward(self, x):
        # NOTE: no torch.no_grad() here — the computational graph must stay
        # alive so detection-loss gradients flow THROUGH the frozen backbone
        # to the calibration layer and SNN frontend (params stay frozen via
        # requires_grad_(False); BN stays in eval mode via train() override).
        return self.layer2(self.stem(x))


class FCOSHead(nn.Module):
    """Single-level (stride 8) anchor-free head. cls: num_classes logits;
    reg: ltrb distances in input pixels, softplus-activated.

    Softplus (not linear) is REQUIRED: a linear output at init produces ~half
    negative ltrb values -> decoded boxes are inverted (x1 > x2) -> area
    clamp(min=0) in GIoU kills the gradient -> reg loss dead-pins at 1.0
    (found in R100 first run, epoch 0-8 reg == 1.0000). Softplus guarantees
    ltrb > 0 (valid boxes) with nonzero gradient everywhere.
    """

    def __init__(self, in_ch: int = 512, num_classes: int = 8, hidden: int = 128):
        super().__init__()
        self.cls_tower = nn.Sequential(
            nn.Conv2d(in_ch, hidden, 3, padding=1), nn.GroupNorm(8, hidden),
            nn.ReLU(inplace=True),
            nn.Conv2d(hidden, hidden, 3, padding=1), nn.GroupNorm(8, hidden),
            nn.ReLU(inplace=True),
        )
        self.reg_tower = nn.Sequential(
            nn.Conv2d(in_ch, hidden, 3, padding=1), nn.GroupNorm(8, hidden),
            nn.ReLU(inplace=True),
            nn.Conv2d(hidden, hidden, 3, padding=1), nn.GroupNorm(8, hidden),
            nn.ReLU(inplace=True),
        )
        self.cls_out = nn.Conv2d(hidden, num_classes, 3, padding=1)
        self.reg_out = nn.Conv2d(hidden, 4, 3, padding=1)
        # Bias init: cls prior ~ -log((1-0.01)/0.01) for focal stability
        nn.init.constant_(self.cls_out.bias, -math.log((1 - 0.01) / 0.01))
        # reg bias: softplus(b) ≈ 4px half-width at init (sensible prior for
        # 128px inputs; typical object ~8-30px)
        nn.init.constant_(self.reg_out.bias, math.log(math.expm1(4.0)))

    def forward(self, x):
        cls = self.cls_out(self.cls_tower(x))
        reg = F.softplus(self.reg_out(self.reg_tower(x)))
        return cls, reg


class ReconDecoder(nn.Module):
    """Decode SNN rate map back to normalized 4ch RAW (for L_recon)."""

    def __init__(self, in_ch: int = 64):
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv2d(in_ch, 64, 3, padding=1), nn.BatchNorm2d(64), nn.GELU(),
            nn.Conv2d(64, 32, 3, padding=1), nn.BatchNorm2d(32), nn.GELU(),
            nn.Conv2d(32, 4, 1),
        )

    def forward(self, rate_map):
        return self.net(rate_map)


class SNNFrontend(nn.Module):
    """Photon-to-Spike SNN frontend producing a spatial rate map (no pooling).

    Same module structure/hyperparams as phase0 PhotonToSpikeSNN, minus the
    pooled readout/classifier: detection needs dense features.
    """

    def __init__(self, T=4, in_ch=4, cs_out=32, sew_channels=(32, 64),
                 lif_tau=0.25, lif_theta=0.5, cs_kernel=5, sew_kernel=3):
        super().__init__()
        self.T = T
        self.encoder = PhotonToSpikeEncoder(T=T, black_level=0.0, gain=1.0,
                                            normalize=True)
        self.center_surround = CenterSurround(
            in_channels=in_ch, out_channels=cs_out, kernel_size=cs_kernel)
        self.sew_block1 = SEWResNetBlock(channels=sew_channels[0],
                                         kernel_size=sew_kernel,
                                         tau_init=lif_tau, theta_init=lif_theta)
        self.transition = nn.Conv2d(sew_channels[0], sew_channels[1],
                                    kernel_size=1, bias=False)
        self.transition_bn = nn.BatchNorm2d(sew_channels[1])
        self.sew_block2 = SEWResNetBlock(channels=sew_channels[1],
                                         kernel_size=sew_kernel,
                                         tau_init=lif_tau, theta_init=lif_theta)
        self.all_lifs = [
            ("center_surround", self.center_surround.lif),
            ("sew_resnet_1_lif1", self.sew_block1.lif1),
            ("sew_resnet_1_lif2", self.sew_block1.lif2),
            ("sew_resnet_2_lif1", self.sew_block2.lif1),
            ("sew_resnet_2_lif2", self.sew_block2.lif2),
        ]

    def reset_state(self):
        self.center_surround.reset_state()
        self.sew_block1.reset_state()
        self.sew_block2.reset_state()

    def set_theta_warmup(self, theta):
        self.center_surround.set_theta_warmup(theta)
        self.sew_block1.set_theta_warmup(theta)
        self.sew_block2.set_theta_warmup(theta)

    def forward(self, x):
        """x: [B,4,H,W] -> rate map [B,C2,H,W]"""
        self.reset_state()
        spikes = self.encoder(x)  # [T,B,4,H,W]
        cs_outs, sr1_outs, sr2_outs = [], [], []
        for t in range(self.T):
            s = spikes[t]
            s = self.center_surround(s)
            cs_outs.append(s.detach())
            s = self.sew_block1(s)
            sr1_outs.append(s.detach())
            s = self.transition_bn(self.transition(s))
            s = self.sew_block2(s)
            sr2_outs.append(s)
        rate_map = torch.stack(sr2_outs).mean(dim=0)  # [B,C2,H,W]
        self._monitor = {
            "center_surround": torch.stack(cs_outs).mean().item(),
            "sew_resnet_1": torch.stack(sr1_outs).mean().item(),
            "sew_resnet_2": torch.stack(sr2_outs).mean().item(),
        }
        return rate_map

    def firing_rates(self):
        return dict(getattr(self, "_monitor", {}))

    def saturation_rates(self):
        rates = {}
        for name, lif in self.all_lifs:
            if lif._sat_count is not None and lif._step_count > 0 and lif.v_mem is not None:
                total_neurons = lif.v_mem.numel()
                rates[name] = (lif._sat_count /
                               (lif._step_count * total_neurons)).item()
        return rates


class SNNDetector(nn.Module):
    """System A: full method — SNN frontend + calibration + frozen R50 + head."""

    def __init__(self, config):
        super().__init__()
        m = config["model"]["system_a"]
        self.frontend = SNNFrontend(
            T=m.get("T", 4), in_ch=4,
            cs_out=m["center_surround"]["out_channels"],
            sew_channels=tuple(m["sew_resnet"]["channels"]),
            lif_tau=m["lif"]["tau"], lif_theta=m["lif"]["theta"],
        )
        sew_ch = m["sew_resnet"]["channels"][1]
        self.calibration = Calibration(in_ch=sew_ch)
        self.backbone = FrozenR50()
        self.head = FCOSHead(in_ch=512, num_classes=config["data"]["num_classes"])
        self.decoder = ReconDecoder(in_ch=sew_ch)
        self.stride = 8

    def set_theta_warmup(self, theta):
        self.frontend.set_theta_warmup(theta)

    def forward(self, x):
        rate_map = self.frontend(x)          # [B,C,H,W]
        feat = self.backbone(self.calibration(rate_map))  # [B,512,H/8,W/8]
        cls_logits, ltrb = self.head(feat)
        recon = self.decoder(rate_map)
        return {"cls": cls_logits, "ltrb": ltrb, "recon": recon,
                "rate_map": rate_map}

    def firing_rates(self):
        return self.frontend.firing_rates()

    def saturation_rates(self):
        return self.frontend.saturation_rates()


class StrongCalibration(nn.Module):
    """C1 (CAPACITY_ALIGNMENT_PLAN.md): calibration with the SAME architecture
    and comparable parameter count as the Direct control's stem, so that the
    only remaining variable between C1 and B-Direct is the SNN frontend
    (rate map vs continuous RAW input)."""

    def __init__(self, in_ch: int = 64):
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv2d(in_ch, 32, 3, padding=1), nn.BatchNorm2d(32), nn.GELU(),
            nn.Conv2d(32, 3, 3, padding=1), nn.BatchNorm2d(3),
        )

    def forward(self, x):
        return self.net(x)


class SNNStrongCalDetector(nn.Module):
    """C1: SNN frontend (unchanged, 64ch rate map) + StrongCalibration
    (capacity-aligned to Direct stem) + frozen R50 + head.

    Isolates H1 (calibration capacity) via B-SNN vs C1, and H2 (SNN layers)
    via C1 vs C2."""

    def __init__(self, config):
        super().__init__()
        m = config["model"]["system_a"]
        self.frontend = SNNFrontend(
            T=m.get("T", 4), in_ch=4,
            cs_out=m["center_surround"]["out_channels"],
            sew_channels=tuple(m["sew_resnet"]["channels"]),
            lif_tau=m["lif"]["tau"], lif_theta=m["lif"]["theta"],
        )
        sew_ch = m["sew_resnet"]["channels"][1]
        self.calibration = StrongCalibration(in_ch=sew_ch)
        self.backbone = FrozenR50()
        self.head = FCOSHead(in_ch=512, num_classes=config["data"]["num_classes"])
        self.decoder = ReconDecoder(in_ch=sew_ch)
        self.stride = 8

    def set_theta_warmup(self, theta):
        self.frontend.set_theta_warmup(theta)

    def forward(self, x):
        rate_map = self.frontend(x)
        feat = self.backbone(self.calibration(rate_map))
        cls_logits, ltrb = self.head(feat)
        recon = self.decoder(rate_map)
        return {"cls": cls_logits, "ltrb": ltrb, "recon": recon,
                "rate_map": rate_map}

    def firing_rates(self):
        return self.frontend.firing_rates()

    def saturation_rates(self):
        return self.frontend.saturation_rates()


class DirectRateDetector(nn.Module):
    """C2: RAW -> PhotonToSpikeEncoder (same params as B-SNN) -> temporal mean
    (plain average over T, NO LIF / no SNN layers) -> Direct stem -> frozen
    R50 + head.

    Isolates H3 (Bernoulli encoding itself) via C2 vs B-Direct: the only
    variable is whether the stem input is a Bernoulli rate map or the
    continuous RAW."""

    def __init__(self, config):
        super().__init__()
        m = config["model"]["system_a"]
        self.encoder = PhotonToSpikeEncoder(T=m.get("T", 4), black_level=0.0,
                                            gain=1.0, normalize=True)
        self.stem = nn.Sequential(
            nn.Conv2d(4, 32, 3, padding=1), nn.BatchNorm2d(32), nn.GELU(),
            nn.Conv2d(32, 3, 3, padding=1), nn.BatchNorm2d(3),
        )
        self.backbone = FrozenR50()
        self.head = FCOSHead(in_ch=512, num_classes=config["data"]["num_classes"])
        self.stride = 8

    def forward(self, x):
        spikes = self.encoder(x)          # [T,B,4,H,W]
        rate = spikes.mean(dim=0)         # [B,4,H,W] — plain temporal mean
        feat = self.backbone(self.stem(rate))
        cls_logits, ltrb = self.head(feat)
        return {"cls": cls_logits, "ltrb": ltrb, "recon": None,
                "rate_map": None}

    def firing_rates(self):
        return {}

    def saturation_rates(self):
        return {}


class DirectDetector(nn.Module):
    """System B (control): no SNN — RAW directly through a trainable
    conv calibration to 3ch, then same frozen R50 + head. Lower-bound
    baseline analogous to 'Direct RAW + R50' in the plan."""

    def __init__(self, config):
        super().__init__()
        self.stem = nn.Sequential(
            nn.Conv2d(4, 32, 3, padding=1), nn.BatchNorm2d(32), nn.GELU(),
            nn.Conv2d(32, 3, 3, padding=1), nn.BatchNorm2d(3),
        )
        self.backbone = FrozenR50()
        self.head = FCOSHead(in_ch=512, num_classes=config["data"]["num_classes"])
        self.stride = 8

    def forward(self, x):
        feat = self.backbone(self.stem(x))
        cls_logits, ltrb = self.head(feat)
        return {"cls": cls_logits, "ltrb": ltrb, "recon": None, "rate_map": None}

    def firing_rates(self):
        return {}

    def saturation_rates(self):
        return {}
