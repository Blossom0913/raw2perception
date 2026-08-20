<!-- parsed from: Rothschild 等 - 2025 - R3 Deraining Directly in the Bayer Domain.pdf -->
<!-- pages: 9 -->

## Page 1

R3: Reconstruction, Raw, and Rain: Deraining Directly in the Bayer Domain
Nate Rothschild
Department of ECE
Technion, Israel
nate.emails.i@gmail.com
Moshe Kimhi
Department of CS
Technion, Israel
moshekimhi@cs.technion.ac.il
Avi Mendelson
Department of CS
Technion, Israel
mendlson@technion.ac.il
Chaim Baskin
School of ECE
Ben-Gurion University
chaimbaskin@bgu.ac.il
Abstract
Image reconstruction from corrupted images is crucial
across many domains.
Most reconstruction networks
are trained on post-ISP sRGB images, even though the
image-signal-processing pipeline irreversibly mixes colors,
clips dynamic range and blurs fine detail. This paper uses
the rain degradation problem as a ”use case” to show
that these losses are avoidable and show that learning di-
rectly on raw Bayer mosaics yields superior reconstruc-
tions. To substantiate the claim we (i) evaluate post-ISP
and Bayer reconstruction pipelines, (ii) curate RAW-RAIN,
the first public benchmark of real rainy scenes captured
in both 12-bit Bayer and bit-depth-matched sRGB, and
(iii) introduce Information Conservation Score (ICS), a
color-invariant metric that aligns more closely with hu-
man opinion than PSNR or SSIM. On the test split our
raw-domain model improves sRGB results by up to +0.99
dB PSNR and +1.2 % ICS, while running faster with lower
GFLOPs. The results advocate an ISP-last paradigm for
low-level vision and open the door to end-to-end learnable
camera pipelines.
1. Introduction
Image corruption reconstruction is a well studied field, has
very real world applications; automotive, security systems,
and photography. Rain distorts image information, degrad-
ing both visual aesthetics as well as compute information
extraction (i.e tracking, detection, segmentation, etc.). We
use deraining as a use case example to display the bene-
fits of reconstruction prior to the image signal processor.
The ISP pipeline is designed to produce visually pleasing
images for human consumption. However, from a restora-
tion standpoint, it is a lossy and irreversible transformation.
Demosaicing introduces interpolation artifacts and blends
spatially localized features. White balancing and color cor-
rection alter pixel intensities based on learned or estimated
illumination models, often distorting the true spectral distri-
bution. Furthermore, tone mapping and compression reduce
dynamic range and quantize fine-grained intensity differ-
ences. These processes collectively destroy or obscure the
low-level features and high-frequency details that are often
essential for distinguishing corruption from image content.
Consequently, reconstruction in the sRGB (we use sRGB
and RGB interchangeably, all work in the paper is done in
the sRGB space) domain becomes an ill-posed problem, re-
quiring the model to not only detect and remove corrupting
artifacts, but also to disentangle the impact of ISP transfor-
mations that are often scene- and device-dependent.
In this paper, we demonstrate the advantage of reconstruc-
tion done in the Bayer domain, significantly preserving in-
formation and fidelity. Samples of Bayer domain recon-
struction and sRGB reconstruction can be viewed in Fig 1.
Bayer images represent the closest approximation to the
original sensor measurement, preserving spatial and pho-
tometric information. Each pixel corresponds to a direct
photo-detection measurement with minimal transformation,
offering a linear response to scene illumination and full ac-
cess to high-frequency information before it is smoothed or
distorted by the ISP. Our contributions are:
1. We demonstrate the significance of reconstruction in the
Bayer domain over the post ISP domain.
2. We introduce a new Color-Invariant metric for image
fidelity, correlated with human preference.
3. We introduce a novel dataset comprising temporally syn-
chronized dual-camera video sequences captured in both
Bayer (raw) and sRGB (post-ISP) formats.
4.
We advocate for a shift in low-level vision tasks to-
ward pre-ISP processing, and demonstrate its benefits in the
1
arXiv:2509.24022v2  [cs.CV]  28 Dec 2025

## Page 2

Ground Truth
Corrupted
Bayer Reconstruction RGB Reconstruction
Figure 1. Columns Left-to-Right: Original (GT) image, Corrupted
(rain) image, Bayer pipeline reconstruction, sRGB pipeline recon-
struction
context of image deraining along with the added benefit of
lower power consumption.
2. Related Work
2.1. Raw/Bayer-Domain Image Processing
Processing directly in the raw Bayer domain has emerged as
a promising alternative to sRGB-based pipelines for tasks
where high-fidelity signal recovery is critical. Several stud-
ies have demonstrated the advantages of operating on raw
sensor data for denoising, reconstruction, and detection.
Liu et al. [12] introduced a learning-based denoising
pipeline that operates directly on raw Bayer data, proposing
Bayer pattern unification and Bayer-aware data augmenta-
tion to ensure robustness across different camera sensors.
Their work showed that denoising in the raw domain results
in significantly better fidelity than RGB-based denoising.
Zhou et al. [28] proposed raw Bayer pattern synthesis using
generative models to enable end-to-end vision system de-
sign from raw data, bypassing ISP entirely. Their results in-
dicate that models trained on synthetic Bayer images can ri-
val those trained on real sRGB images in downstream tasks
like detection.
In feature-level processing, Zhou et al. [27] showed that
extracting gradients directly from Bayer images preserves
critical edge information that is often blurred by demosaic-
ing, leading to more robust descriptors for matching and
recognition. In the context of high dynamic range (HDR)
imaging, Bayer-domain methods have also proven benefi-
cial. For example,Kang et al. [4] demonstrated that fusing
exposures before ISP yields better HDR reconstructions due
to the linear radiometric space of raw images. Schwartz
et al. [16] demonstrates object classification and semantic
segmentation in the RAW domain outperform the RGB do-
main. Schwartz et al. [15] goes a step further and replaces
the ISP, mapping the RAW domain directly to the sRGB
domain, by use of a neural network.
Despite these advantages, little attention has been given
to applying such raw-domain processing techniques to im-
age deraining.
To the best of our knowledge, our work
is the first to explore deraining directly on Bayer images
as a show case for image reconstruction. Our method en-
ables more accurate modeling of rain streaks and signif-
icantly improves reconstruction quality. While there has
been work done, regarding reconstruction in the Bayer do-
main, the work is done mostly in denoising, a statistically
well modeled form of corruption. In contrast, rain streaks
exhibit high-frequency, directional patterns and often intro-
duce spatial occlusions and intensity shifts that interact non-
trivially with the color filter array.
2.2. Single-Image Deraining
Single-image deraining is a well-studied problem, where
the objective is to recover a clean image from one de-
graded by rain streaks. Early approaches relied on hand-
crafted priors such as sparsity and low-rank assumptions
2

## Page 3

to separate rain from background content. More recently,
deep learning-based methods have become the dominant
paradigm. These include RainNet [22], DID-MDN [24],
and RESCAN [11], which leverage convolutional neural
networks (CNNs) to model the complex spatial patterns of
rain. Attention-based methods, such as RCDNet [18], fur-
ther improve performance by emphasizing relevant spatial
and channel features. However, nearly all these methods
operate on post-ISP sRGB images.
Some recent works Hu et al. [3] attempt to ad-
dress domain-specific generalization using synthetic rain or
Yasarla et al. [23] sensor-aware data augmentation, but they
still operate within the sRGB domain, where sensor-level
fidelity is lost.
2.3. Multi-view and Stereo Deraining & Recon-
struction
Early geometry-based studies already hinted that a second
viewpoint can help suppress rain artifacts. Kim et al. [5]
went further and combined temporally adjacent frames with
the opposite stereo view to inpaint rain-covered regions.
Although effective, classical methods depend on heuristic
matching and struggle with fine-scale streaks or heavy rain.
With deep learning,
stereo-aware deraining net-
works have emerged.
Zhang et al. proposed PRR-
Net/EPRRNet [25], which fuse semantic priors with binoc-
ular cues to refine rain removal.
Wei et al. introduced
StereoIRR [19], employing Dual-View Mutual Attention to
enhance cross-view feature interaction, while Wen et al. de-
veloped MQINet [20], a query–interaction transformer that
attains state-of-the-art stereo deraining accuracy. All these
methods operate on post-ISP sRGB images; none exploit
raw Bayer data, so they inherit the ISP’s nonlinear distor-
tions discussed in Section 2.2.
Stereo cues have likewise benefited other low-level re-
construction tasks. DAVANet [26] aggregates depth-aware
features for stereo deblurring; DiffStereo [1] introduces
high-frequency-aware diffusion modelling for stereo super-
resolution, deblurring and low-light enhancement. Dual-
camera pipelines have also been explored for burst denois-
ing–deblurring [17], further illustrating the complementary
nature of synchronized viewpoints.
To the best of our knowledge, no published work unifies rain
removal before any ISP step, nor evaluates such a model on
real Bayer images paired with matched sRGB images. By
learning directly on raw mosaics, releasing the first raw-rain
benchmark, and introducing the color-invariant ICS metric,
our study bridges the gap between sensor-level processing
and deraining, establishing a new baseline for ISP-last low-
level vision.
3. Methodology
Our deraining framework is designed to investigate the im-
pact of performing deraining in the raw sensor space against
the sRGB space. To facilitate this comparison, we process
dual-camera stereo image pairs using a custom software-
based ISP pipeline and a dedicated neural network architec-
ture for rain removal.
3.1. Software ISP Pipeline
To convert raw Bayer images into sRGB images for the
sRGB-space experiments, we developed a software ISP
pipeline that simulates key operations typically performed
in camera hardware.
This pipeline includes the follow-
ing sequential stages: black level subtraction, demosaic-
ing, lens shading, white balancing, color correction, global
tone mapping, local tone mapping, and gamma. Each stage
closely follows established methods to mimic realistic ISP
behavior, enabling a fair comparison between raw and post-
ISP representations.
Figure 2 illustrates the complete software ISP pipeline.
The pipeline ensures that Bayer/sRGB images fed into the
deraining network preserve photometric properties compa-
rable to standard camera outputs.
3.2. Deraining Model Architecture
Our goal is not to invent a new heavy-weight network but
to show that even a very small, textbook U-Net benefits
from operating on raw Bayer data. Therefore we propose
three architectures that follow the simplest design and still
deliver competitive performance. The three architectures
follow the same rough design as follows:
• Input stem. A single 3 \times 
3 convolution maps the image
to C \!=\!
32 features. We instantiate two stems that differ
only in the number of channels: 3 \
!\to \!
32 for RGB and
1 \
!\to \!
32 for the Bayer tensor. Apart from this first layer,
all remaining layers are identical across the two training
regimes.
• Backbone.
A four-level encoder–decoder U-Net with
stride-2 convolutions for down-sampling and bilinear up-
sampling in the decoder. Each level contains two Conv-
BN-ReLU blocks; no dilations or large kernels are used.
• Attention. For the CBAM model, a lightweight Con-
volutional Block Attention Module (CBAM) [21] is in-
serted at (i) the bottleneck and (ii) after each decoder up-
convolution. CBAM adds just 0.06 \,\mathrm {M} parameters (< 4\ %
of the total) yet sharpens rain-streak localisation.
• Output head. A final 3\times 
3 convolution restores the orig-
inal channel count (3 for RGB, 1 for Bayer) followed by
a residual “rain mask” summation: \p r ote c t \hat  I = \alpha _1 X + \alpha _2 \Delta .
Input to the models are original images,
sRGB
(B,3,H,W) or Bayer (B,1,H,W). The model outputs the in-
put image reconstructed (derained) of same dimensions.
3

## Page 4

(a) RGB Deraining Pipeline
(b) Bayer Domain Deraining Pipeline
Figure 2. Identical Pipeline Architectures, only deraining model location varies
The the model calculates α1 & α2 for each pixel in each
frame, this is to provide model stability and input informa-
tion retention throughout the model.
The three models are the UNET,
MONOCULAR
UNET, and CBAM. The UNET and MONOCULAR UNET
differ by use of stereo input vs single sensor input. The
UNET and CBAM differ by lowest level of the Unet being
standard convs vs. CBAM blocks.
3.3. Color-Invariant Reconstruction Metric
Conventional full-reference metrics—PSNR, SSIM, and
LPIPS—assume that the reference and the reconstruction
live in exactly the same radiometric space. This assump-
tion collapses in deraining because heavy rain corrupts
the statistics that drive the camera image-signal-processing
(ISP) stack.
A single streak can bias the auto–white-
balance; dense drizzle alters the color-correction matrix;
veiling glare fools the tone-mapper.
Figure 3 clearly
demonstrates this, the ground truth image generates white
balance/color correction different from the corrupt (rain)
image. When the reconstruction is applied, heavily affects
the white balance.
When done prior the ISP (Bayer re-
construction) we get a white balance similar to the ground
truth, while post-ISP correction retains the corrupted im-
ages white balance. Consequently, even if a method per-
fectly restores the raw Bayer measurements, running the re-
stored image through the ISP will yield a sRGB frame that
is systematically shifted—in brightness, color temperature
and local contrast—relative to an ISP pass computed from
the clean ground truth. Standard metrics then penalize the
algorithm for differences introduced after reconstruction:
• PSNR measures mean-squared error per pixel; any global
gain change, gamma offset or sub-pixel mis-registration
produces large penalties. While over-smoothing (loss of
detail) can often achieve high PSNR
• SSIM compares luminance, contrast and phase locally,
yet remains blind to frequency-domain losses (fine rain-
induced blur) and is still upset by unavoidable tone-
mapping differences.
• LPIPS embeds images with a network trained on Internet
sRGB photos; its channels are color-sensitive and brittle
to gamut shifts caused by per-image ISPs.
Hence these scores confound ISP variance with restora-
tion quality, rewarding color mimicry over information
preservation. For deraining—and any restoration that pre-
cedes a nonlinear, scene-dependent ISP—we require a met-
ric that discounts benign color-space shifts while remain-
ing sensitive to structural and spectral fidelity. We there-
fore introduce the Information Conservation Score (ICS),
which couples a color-agnostic multi-scale SSIM term with
a frequency-matching KL-divergence. ICS correlates far
better with human preference when the input undergoes
strong distortions or is evaluated across heterogeneous ISP
pipelines. We conducted thorough human trials, with a dou-
ble blind experiment. Displaying three images, the ground
truth, a Bayer pipeline reconstructed image, and a RGB
pipeline reconstructed image. The subject was tasked with
selecting a reconstructed image that appeared closer to the
ground truth. We found the highest correlation with the ICS
metric details under Table 1
Ground Truth
Corrupt Image
Bayer Pipeline
RGB Pipeline
Figure 3. Clockwise, Top-Left; Ground Truth, Rainy -
raindrops skew WB/CCM statistics, RGB Pipeline - rain removal
done after WB/CCM statistics, color similar to rainy image,
Bayer Pipeline - Rain removal prior ISP, WB/CCM statistics
similar to GT
PSNR, being a pixel-wise measure based on mean
squared error, is highly sensitive to minor spatial misalign-
ments, brightness shifts, or perceptual variations, and thus
4

## Page 5

Table 1. Human trial results, 12 subjects conducted a ”Two-alternative forced choice (2AFC) pairwise comparison test with reference” of
between 50-200 images reconstructed selection. First two columns are subjects image selection, the columns are mutually exclusive. Last
3 columns display the number of times the image with the higher metric was selected, for some images more than one metric was higher
for the selected image, explaining the overlap.
Subject
Bayer
RGB
ICS
SSIM
PSNR
Avg.
76.4%
23.6%
77.2%
73.4%
71.7%
fails to capture semantic or structural fidelity. SSIM par-
tially addresses this by comparing local patterns of lumi-
nance, contrast, and structure, but remains confined to the
spatial domain and is largely blind to degradations in the
image’s spectral composition—particularly the loss of high-
frequency components like fine textures and edges. LPIPS,
while perceptually motivated, relies on deep features that
were trained on sRGB images, making it similarly biased
toward color consistency.
For our task, the primary objective is to evaluate how
well structural information—such as edges, contours, and
fine details—is preserved through the deraining process,
irrespective of whether the output appears color-accurate,
similar to recent studies about the frequencies decomposi-
tion of images for deep learning [10].
To this end, we propose the Information Conservation
Score (ICS), which more faithfully quantifies the preserva-
tion of signal content by integrating both spatial and fre-
quency domain analyses. ICS combines a spatial-domain
term based on multi-scale SSIM (MS-SSIM), which cap-
tures perceptual structural similarity, with a frequency-
domain term based on the Kullback–Leibler (KL) diver-
gence between the normalized power spectra of the origi-
nal and reconstructed images. This dual-domain formula-
tion enables ICS to penalize not only spatial inconsistencies
but also frequency-domain distortions and spectral energy
loss—factors often overlooked by SSIM and entirely invis-
ible to PSNR.
Additionally, ICS is designed to be color-invariant and
phase-tolerant, making it better suited for applications
where exact color fidelity or pixel-wise alignment is less
relevant. Such scenarios include raw sensor processing, in-
verse problems in computational photography, and learned
image-to-image translation tasks, where outputs may ex-
hibit minor color or phase variations while still preserving
essential scene content. In these cases, SSIM and PSNR
may assign unfairly low scores to reconstructions that are
perceptually and structurally sound. ICS, by contrast, pro-
vides a more meaningful and discriminative assessment of
informational integrity.
Therefore, ICS offers a more comprehensive and inter-
pretable metric for evaluating image reconstruction quality,
particularly in settings where the preservation of informa-
tion, rather than strict pixel-level fidelity, is the primary ob-
jective.
The proposed Information Conservation Score (ICS)
Eq. 1 combines perceptual similarity with frequency-
domain fidelity:
  \tex t { I C S }(X, \hat {X}
) = \; & \
l
ambda \c do
t \t e
xt { MS -S
SIM}(X, \hat {X}) \notag \\ & + (1 - \lambda ) \cdot D_{\text {KL}}\left ( \tilde {P}_X(u,v,w) \,\big \|\, \tilde {P}_{\hat {X}}(u,v,w) \right ) \label {eq:ICS}
(1)
  \til de { P
}_X(u, v, w) = \f rac 
{
| \ma
thcal { F} \{I(x, y , x)\}(u, v, w) |^2}{\sum \limits _{u,v,w} | \mathcal {F}\{I(x, y, x)\}(u, v, w) |^2} \label {eq:normalized_power_spectrum} 
(2)
• MS-SSIM: Multi-scale SSIM captures structure at vari-
ous spatial resolutions.
• ˜PX(u, v, w):
Normalized 3D (2D for gray scale)
power spectrum of image X over frequency coordinates
(u, v, w).
• DKL: Kullback–Leibler divergence between spectral dis-
tributions.
• λ: Balancing coefficient.
Rain streaks are anisotropic, high–frequency structures.
Any derainer that aggressively smooths the image will score
well in pixel–wise metrics yet visibly blur textures and
edges. To guard against such “cheating” we compare the
normalized power spectra \protect \tilde  {P}_
X and \p r
otect \tilde  {P}_{\hat X}. This choice has
three key advantages:
1. Color and phase invariance.
The magnitude of the
Fourier transform ignores channel gains, hue shifts and
sub-pixel phase offsets introduced by different ISPs, let-
ting the metric focus on structural fidelity.
2. High-frequency sensitivity. Natural images exhibit a
1/f ^\alpha spectral decay, whereas rain removal often reduces
energy at large (u, v, w). The KL divergence acts like a
“histogram distance” between the two spectra, heavily
penalizing frequency bands whose energy has been sup-
pressed—precisely the symptom of over-smoothing.
3. Scale independence. Because we normalize each spec-
trum to a probability mass function, the comparison is
insensitive to global exposure or gain changes; it mea-
sures shape rather than absolute magnitude, comple-
menting MS-SSIM’s luminance/contrast terms.
5

## Page 6

Spectral KL as an information–loss proxy.
Let F{I}
denote the 2-D discrete Fourier transform and recall Parse-
val’s theorem, which equates spatial and frequency–domain
ℓ2 energy:
 
 \s
um _ {x, y
}
 I(
x,y)^2 \; =\
; \
s um _{u,v} \bigl |\mathcal {F}\{I\}(u,v)\bigr |^2 \;\;=\; E_I . 
Dividing every coefficient by the total energy converts
the power spectrum into a probability mass function1
pI(u, v) = ˜PI(u, v). When a derainer produces ˆI, the ques-
tion becomes: how much of the original spectral distribu-
tion is retained?
KL divergence bounds potential information loss. Rel-
ative entropy D_{\text { K L
}}( p_ I\| \!
p _
{\hat I}) = \sum _{u,v} p_I \log \tfrac {p_I}{p_{\hat I}} measures the
coding overhead incurred when one represents coefficients
drawn from pI with a code optimized for pˆI Cover and
Thomas [2]. By Gibbs’ inequality it is non-negative and
zero iff pI = pˆI. If high-frequency energy is suppressed
(typical over-smoothing), mass is shifted from the “tail” of
pI to its low-frequency bins, inflating DKL multiplicatively
with the logarithmic term:
  p_{\h at I}(u_h, v_h )\ !\ ll \!
p_{
I }(u_h,v_h) \;\Longrightarrow \; p_{I}\log \frac {p_I}{p_{\hat I}}\;\uparrow . 
Thus the KL term provides a soft lower bound on spec-
tral information lost, complementing the phase-aware MS-
SSIM factor.
Connection to MSE. Expanding the Taylor series of
DKL around pI
= pˆI gives, to second order, D_ {
\
t
e
xt 
{
K L
}}\!
\a
pp
rox \! \tfrac 12\!\sum _{u,v}\!\frac {\!\bigl (p_{\hat I}-p_I\bigr )^2}{p_I}, an ℓ2 distortion that is weighted inversely
by the original energy. Hence deviations in sparsely pop-
ulated, typically high-frequency bins are penalized more
strongly than the same absolute error in low frequen-
cies—precisely the behavior we desire to discourage blur
while remaining agnostic to color shifts.
In summary, the spectral KL component of ICS acts as
an information–theoretic safeguard against over-smoothing,
quantifying the expected penalty for discarding frequency
content that is critical for sharp, rain-free reconstruction.
We empirically show in Section 4 that this metric better
reflects perceptual and structural fidelity when models are
compared across raw and post-ISP domains.
3.4. Dataset Collection and Composition
To support our study on deraining in raw and sRGB spaces,
we collected a custom stereo dataset using a dual-camera
setup. The rig consists of two synchronized FLIR Blackfly
S 2.8MP cameras, each capable of capturing raw Bayer im-
ages. All frames were recorded using a fixed analog gain
1Because magnitudes are non-negative and sum to one, all axioms of a
PMF are satisfied.
of 1 to maintain consistent signal amplification across vary-
ing conditions. Exposure times were varied between 300 ms
and 10,000 ms to account for different lighting conditions
throughout the day, including both bright daylight and low-
light environments.
Data collection was carried out in a range of realistic
scenarios. Some scenes were recorded through a station-
ary glass window, while others were captured from within
a moving vehicle. To introduce a range of real-world rain
artifacts, we included sessions with and without windshield
wipers operating at different speeds. These variations en-
able evaluation of the model’s robustness to dynamic occlu-
sions and motion-induced artifacts.
Popular rain datasets are computer synthetically generated.
This rain dataset was collected by real world rain simula-
tion. For this purpose, we used a rain system, which scat-
ters water-rain-like droplets on the windshield and in depth
of the scene. The ground truth images were collected prior
to triggering the rain system, the rainy images collected im-
mediately after with the rain system triggered. A rig was
used to ensure spatial stability throughout the process.
Diversity of the data is paramount to achieving real world
results, Figure 4 demonstrates how wide the data is across
different measurements, mean value (lighting), variance
values (dynamic range), and how diverse the corrupted data
is compared to the ground truth by different metrics.
The dataset includes a total of 89 diverse training scenes,
30 identity training scenes, 10 held-out test scenes, 15 val-
idation scenes (no GT). Each scene consists of temporally
synchronized stereo image pairs in raw format. Each scene
is a video sequence of 300 frames for each camera, for a
total of 48,000 training frames, 18,000 identity frames,
6,000 test frames, 9,000 validation frames which include
driving scenes for evaluation.
Full RGB dataset
https://huggingface.co/datasets/realrainmaker/RAW-
RAIN-rgb
Full Bayer dataset
https://huggingface.co/datasets/realrainmaker/RAW-
RAIN-bayer
Train scene settings include 30 scenes behind glass win-
dow, 42 scenes within a vehicle, and 14 scenes in a vehicle
with wipers.
Training data location varies, 17 forest location, 28 city lo-
cation, 30 playground location, 11 parking lot location
Validation set (used for visual testing only) includes, 5 driv-
ing scenes, 8 scenes with local motion, 2 static scenes.
Rain intensity is categorized as light, medium or heavy rain.
The training set has 46 light rain, 29 medium rain, and 11
heavy rain scenes. Test set has 2 light rain, 6 medium rain,
and 2 heavy rain scenes. A broad overlook of the data can
be found in Table 2
6

## Page 7

1500
1750
2000
2250
2500
2750
3000
3250
0
2
4
6
8
10
12
14
16
Frequency
Image MEAN value (Train)
0.4
0.6
0.8
1.0
1.2
1.4
1e6
0
2
4
6
8
10
Frequency
Image VAR value (Train)
35.0
37.5
40.0
42.5
45.0
47.5
50.0
52.5
55.0
0
2
4
6
8
Frequency
PSNR (Train)
0.88
0.90
0.92
0.94
0.96
0.98
1.00
0
1
2
3
4
5
6
7
8
Frequency
SSIM (Train)
0.70
0.75
0.80
0.85
0.90
0.95
0
2
4
6
8
Frequency
ICS (Train)
Figure 4. Diverse Training Data. Metrics calculated for rainy im-
ages compared with GT
1700
1750
1800
1850
1900
1950
0
1
2
3
4
5
6
Frequency
Image MEAN value (Identity)
0.4
0.5
0.6
0.7
0.8
0.9
1.0
1.1
1e6
0.0
0.5
1.0
1.5
2.0
2.5
3.0
3.5
4.0
Frequency
Image VAR value (Identity)
Figure 5. Identity Data real-world driving scenes, where input
equal the gt. Allows for Synthetic data creation and training mod-
els for the identity operator
Table 2. RRS dataset statistics.
Split
Scenes
Frames
Rain dens.
Illum.
Train
86
48 000
light–heavy
day+evening
Identity
30
18 000
None
day
Val
15
9 000
light–heavy.
day+evening
Test
10
6 000
light–heavy
day+evening
4. Results
4.1. Experimental setting
Raw-Rain-Stereo (RRS). Table 2 summarises the pro-
posed dataset. All frames are 1080 \times 
1920 12-bit Bayer
(RGGB). The ISP described in Sec. 3 converts them to
12-bit sRGB for RGB experiments (we omit quantiza-
tion for fairer comparison).
Aside from the architecture
described in 3.2, we also compared results using simple
UNET [14] in both stereo and mono scenarios across 10
complex scenes. For all experiments, we use AdamW, ini-
tial 1\!\times \!10^{-4}, 600k iters, single batch, crops of 512^ 2. L1
Loss. Runtime ∼8 hours on RTX3090. We report PSNR,
SSIM and the proposed ICS.
4.2. Quantitative Comparison
We conducted exhaustive testing on 10 scenes (300 frames
each), using the balancing coefficient λ =
1
2. Pitting the
Bayer model against the RGB model. The results can be
viewed in the following table 3. First thing to notice is
the average across all scenes Bayer deraining outperforms
sRGB deraining. Scene 3 is an anomaly, with regard to the
standard metrics PSNR & SSIM, the models don’t seem
to have improved the images, this goes against visual in-
spection as shown in Fig 6. The ICS does capture the this
improvement. Lastly across the test set, ICS consistently
shows greater information conservation when deraining in
the Bayer domain. Further investigation for the desired bal-
ancing coefficient is required.
Ground Truth
Original
PSNR: 42.64, SSIM: 0.961, ICS: 0.863
Bayer Model
PSNR: 42.50, SSIM: 0.955, ICS: 0.900
RGB Model
PSNR: 41.12, SSIM: 0.929, ICS: 0.895
Figure 6. ICS reflects visual quality, where PSNR & SSIM fail.
Visually reconstructed images (Bottom Images) are less corrupt,
yet have lower PSNR\SSIM but higher ICS.
5. Conclusion
We showed that sensor-level deraining—learning directly
on raw Bayer mosaics outperforms conventional post-
ISP approaches.
On the new RAW-RAIN benchmark
our lightweight U-Net improves RGB baselines by up to
+0.99 dB PSNR and +1.2 % ICS; as well as requires only a
single-channel input, simplifying deployment on resource-
constrained hardware.
We publish the first public set of paired 12-bit Bayer
and bit-depth-matched sRGB rain scenes, enabling repro-
ducible research on pre-ISP restoration; We created the
Information Conservation Score (ICS), a color-invariant
metric that better aligns with human judgments than PSNR
or SSIM.
7

## Page 8

Table 3. Bayer vs RGB improvement (test split) across 10 test scenes.
Model
Domain
Scene 1
Scene 2
Scene 3
PSNR
SSIM
ICS↑
PSNR
SSIM
ICS↑
PSNR
SSIM
ICS↑
CBAM
Bayer
46.742
0.965
0.945
51.781
0.993
0.964
41.472
0.942
0.864
RGB
44.87
0.957
0.925
47.867
0.986
0.948
40.257
0.917
0.852
UNET
Bayer
45.91
0.962
0.939
52.084
0.992
0.963
41.562
0.943
0.874
RGB
45.911
0.973
0.937
50.663
0.992
0.96
41.01
0.934
0.876
MONO
Bayer
47.053
0.972
0.948
51.973
0.993
0.965
41.945
0.94
0.879
RGB
46.03
0.972
0.944
51.311
0.993
0.961
41.146
0.937
0.877
Original
40.992
0.897
0.886
44.317
0.966
0.921
41.756
0.954
0.814
Model
Domain
Scene 4
Scene 5
Scene 6
PSNR
SSIM
ICS↑
PSNR
SSIM
ICS↑
PSNR
SSIM
ICS↑
CBAM
Bayer
47.538
0.985
0.905
42.848
0.961
0.807
53.375
0.996
0.966
RGB
45.939
0.976
0.879
41.854
0.953
0.791
54.727
0.996
0.965
UNET
Bayer
47.769
0.986
0.912
43.915
0.963
0.814
53.518
0.995
0.969
RGB
46.108
0.986
0.909
42.756
0.963
0.812
54.755
0.995
0.968
MONO
Bayer
47.926
0.988
0.913
42.518
0.964
0.814
54.092
0.996
0.97
RGB
48.66
0.988
0.913
42.782
0.963
0.812
55.327
0.996
0.97
Original
42.517
0.959
0.833
40.166
0.934
0.758
45.841
0.97
0.94
Model
Domain
Scene 7
Scene 8
Scene 9
PSNR
SSIM
ICS↑
PSNR
SSIM
ICS↑
PSNR
SSIM
ICS↑
CBAM
Bayer
53.349
0.996
0.97
51.144
0.991
0.955
42.823
0.96
0.9
RGB
54.27
0.996
0.966
50.571
0.991
0.95
40.999
0.949
0.884
UNET
Bayer
53.46
0.995
0.972
50.937
0.993
0.958
41.675
0.964
0.899
RGB
54.437
0.992
0.969
51.381
0.992
0.956
42.456
0.961
0.893
MONO
Bayer
54.047
0.996
0.972
51.624
0.992
0.958
44.793
0.968
0.907
RGB
55.323
0.993
0.97
51.45
0.992
0.957
43.363
0.967
0.903
Original
45.57
0.971
0.94
47.947
0.985
0.92
36.837
0.896
0.839
Model
Domain
Scene 10
Average
PSNR
SSIM
ICS↑
PSNR
SSIM
ICS↑
CBAM
Bayer
47.636
0.984
0.93
47.87
0.977
0.92
RGB
47.491
0.984
0.924
46.884
0.97
0.908
UNET
Bayer
47.214
0.985
0.924
47.804
0.977
0.922
RGB
47.545
0.985
0.924
47.702
0.977
0.92
MONO
Bayer
47.214
0.987
0.926
48.318
0.979
0.925
RGB
47.682
0.985
0.925
48.307
0.978
0.923
Original
45.957
0.977
0.905
43.19
0.95
0.875
These findings advocate an ISP-last paradigm for low-
level vision: preserve raw sensor data until the final stage,
then apply a learnable or task-aware ISP. Future work in-
cludes joint training of ISP and restoration, extension to
other degradations (fog, low-light, motion blur), and inte-
gration with burst or multi-modal inputs for further gains in
fidelity and efficiency [8, 9], as well as benefits for other
domains such as noise in images [13] and labels [6, 7].
8

## Page 9

References
[1] Huiyun Cao, Yuan Shi, Bin Xia, Xiaoyu Jin, and Wenming
Yang. Diffstereo: High-frequency aware diffusion model for
stereo image restoration. arXiv preprint arXiv:2501.10325,
2025. 3
[2] T.M. Cover and J.A. Thomas. Elements of Information The-
ory. Wiley, 2012. 6
[3] Xiaowei Hu, Chi-Wing Fu, Lei Zhu, and Pheng-Ann Heng.
Depth-aware single image rain removal via a two-stage net-
work. In CVPR, 2019. 3
[4] Hee Kang, Suk Ho Lee, Ki Sun Song, and Moon Gi Kang.
Bayer-patterned hdr reconstruction using adaptive weighting
function. EURASIP Journal on Advances in Signal Process-
ing, 2014. 2
[5] Jin-Hwan Kim, Jae-Young Sim, and Chang-Su Kim. Stereo
video deraining and desnowing based on spatiotemporal
frame warping.
IEEE International Conference on Image
Processing, ICIP, 2015. 3
[6] Moshe Kimhi, Omer Kerem, Eden Grad, Ehud Rivlin, and
Chaim Baskin. Noisy annotations in semantic segmentation.
arXiv preprint arXiv:2406.10891, 2024. 8
[7] Moshe Kimhi, Shai Kimhi, Evgenii Zheltonozhskii, Or
Litany, and Chaim Baskin. Semi-supervised semantic seg-
mentation via marginal contextual information, 2024. 8
[8] Moshe Kimhi, Tal Rozen, Avi Mendelson, and Chaim
Baskin. Amed: Automatic mixed-precision quantization for
edge devices. Mathematics, 12(12), 2024. 8
[9] Moshe Kimhi, Idan Kashani, Avi Mendelson, and Chaim
Baskin. Hysteresis activation function for efficient inference,
2025. 8
[10] Moshe Kimhi, Erez Koifman, Ehud Rivlin, Eli Schwartz, and
Chaim Baskin. Waveclip: Wavelet tokenization for adaptive-
resolution clip, 2025. 5
[11] Xia Li, Jianlong Wu, Zhouchen Lin, Hong Liu, and Hongbin
Zha. Recurrent squeeze-and-excitation context aggregation
net for single image deraining. In CVPR, 2018. 3
[12] Jiaming Liu, Chihao Wu, Yuzhi Wang, Qin Xu, Yuqian
Zhou, Haibin Huang, Chuan Wang, Shaofan Cai, Yifan Ding,
Haoqiang Fan, and Jue Wang. Learning raw image denoising
with bayer pattern unification and bayer preserving augmen-
tation. In CVPR, 2019. 2
[13] Claudio Michaelis, Benjamin Mitzkus, Robert Geirhos,
Evgenia Rusak, Oliver Bringmann, Alexander S. Ecker,
Matthias Bethge, and Wieland Brendel. Benchmarking ro-
bustness in object detection: Autonomous driving when win-
ter is coming, 2020. 8
[14] Olaf Ronneberger, Philipp Fischer, and Thomas Brox. U-net:
Convolutional networks for biomedical image segmentation,
2015. 7
[15] Eli Schwartz, Raja Giryes, and Alex M. Bronstein. Deepisp:
Toward learning an end-to-end image processing pipeline.
IEEE Transactions on Image Processing, 28(2):912–923,
2019. 2
[16] Eli Schwartz, Alex M. Bronstein, and Raja Giryes. Isp dis-
tillation. IEEE Open Journal of Signal Processing, 4:12–20,
2023. 2
[17] Shayan Shekarforoush, Amanpreet Walia, Marcus Brubaker,
and
Alex
Levinshtein.
Dual-camera
joint
deblur-
ring–denoising. In CVPR, 2024. 3
[18] Tianyu Wang, Xin Yang, Ke Xu, Shaozhe Chen, Qiang
Zhang, and Rynson W. H. Lau. Spatial attentive single-image
deraining with a high quality real rain dataset.
In CVPR,
2019. 3
[19] Yanyan Wei, Zhao Zhang, Zhongqiu Zhao, Yang Zhao,
Richang Hong, and Yi Yang. Stereo image rain removal via
dual-view mutual attention. In ECCV, 2022. 3
[20] Yuanbo Wen, Tao Gao, Ziqi Li, Jing Zhang, and Ting Chen.
Multi-dimension queried and interacting network for stereo
image deraining. In ICCV, 2023. 3
[21] Sanghyun Woo, Jongchan Park, Joon-Young Lee, and In So
Kweon. Cbam: Convolutional block attention module. In
ECCV, 2018. 3
[22] Wenhan Yang, Robby T. Tan, Jiashi Feng, Jiaying Liu, Zong-
ming Guo, and Shuicheng Yan. Joint rain detection and re-
moval via iterative region dependent multi-task learning. In
CVPR, 2017. 3
[23] Rajeev Yasarla, Vishwanath A. Sindagi, and Vishal M. Patel.
Syn2real transfer learning for image deraining using gaus-
sian processes. In CVPR, 2020. 3
[24] He Zhang and Vishal M. Patel. Density-aware single image
de-raining using a multi-stream dense network. In CVPR,
2018. 3
[25] Kaihao Zhang, Wenhan Luo, Yanjiang Yu, Wenqi Ren, Fang
Zhao, Changsheng Li, Lin Ma, Wei Liu, and Hongdong Li.
Beyond monocular deraining: Parallel stereo deraining net-
work via semantic prior. In CVPR, 2021. 3
[26] Shangchen Zhou, Jiawei Zhang, Wangmeng Zuo, Haozhe
Xie, Jinshan Pan, and Jimmy Ren. Davanet: Stereo deblur-
ring with view aggregation. In CVPR, 2019. 3
[27] Wei Zhou, Ling Zhang, Shengyu Gao, and Xin Lou.
Gradient-based feature extraction from raw bayer pattern im-
ages. IEEE Transactions on Image Processing, 2020. 2
[28] Wei Zhou, Xiangyu Zhang, Hongyu Wang, Shenghua Gao,
and Xin Lou. Raw bayer pattern image synthesis for com-
puter vision-oriented image signal processing pipeline de-
sign. arXiv preprint arXiv:2110.12823, 2021. 2
Acknowledgments
We thank Visionary.ai for their joint work and collaboration
on this paper.
9
