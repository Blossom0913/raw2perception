<!-- parsed from: Liu 等 - 2026 - NEC-Diff Noise-Robust Event-RAW Complementary Diffusion.pdf -->
<!-- pages: 10 -->

## Page 1

NEC-Diff: Noise-Robust Event–RAW Complementary Diffusion for Seeing
Motion in Extreme Darkness
Haoyue Liu1†, Jinghan Xu1†, Luxin Feng1, Hanyu Zhou2, Haozhi Zhao1, Yi Chang1*, Luxin Yan1
1 National Key Lab of Multispectral Information Intelligent Processing Technology
School of Artificial Intelligence and Automation, Huazhong University of Science and Technology
2 School of Computing, National University of Singapore
{liuhy, xujinghan, fengluxin, yichang}@hust.edu.cn, hy.zhou@nus.edu.sg
Abstract
High-quality imaging of dynamic scenes in extremely low-
light conditions is highly challenging. Photon scarcity in-
duces severe noise and texture loss, causing significant image
degradation. Event cameras, featuring a high dynamic range
(120 dB) and high sensitivity to motion, serve as powerful
complements to conventional cameras by offering crucial
cues for preserving subtle textures. However, most existing
approaches emphasize texture recovery from events, while
paying little attention to image noise or the intrinsic noise of
events themselves, which ultimately hinders accurate pixel re-
construction under photon-starved conditions. In this work,
we propose NEC-Diff, a novel diffusion-based event–RAW
hybrid imaging framework that extracts reliable information
from heavily noisy signals to reconstruct fine scene struc-
tures. The framework is driven by two key insights: (1) com-
bining the linear light-response property of RAW images with
the brightness-change nature of events to establish a physics-
driven constraint for robust dual-modal denoising; and (2)
dynamically estimating the SNR of both modalities based on
denoising results to guide adaptive feature fusion, thereby
injecting reliable cues into the diffusion process for high-
fidelity visual reconstruction. Furthermore, we construct the
REAL (Raw and Event Acquired in Low-light) dataset which
provides 47,800 pixel-aligned low-light RAW images, events,
and high-quality references under 0.001–0.8 lux illumination.
Extensive experiments demonstrate the superiority of NEC-
Diff under extreme darkness. The project are available at:
https://github.com/jinghan-xu/NEC-Diff.
1. Introduction
In extremely dark environments, the limited number of pho-
tons reaching the sensor causes conventional cameras to suf-
fer from severe noise and loss of texture details. Although
†Equal contribution. *Corresponding author.
(a) Challenges of LLIE under photon-starved conditions
(b) The main idea of NEC-diff
The enhancement results
Low-light image
Excessive denoising
Insufficient denoising
vs.
Illumination
Prior
RAW image
Events
Boundary
Constraints
From RAW
From events
Contidition
Complementary
fusion
Diffuison process
Intensity
Consistency
RAW
denoise
Events
denoise
Appearance
Boundary
SNR map
SNR map
Figure 1. Illustration of problem and main idea. (a) LLIE methods
suffer from a trade-off between texture preservation and noise
suppression. (b) Events effectively complement textures but in-
troduce additional noise. NEC-Diff exploits the characteristics of
both events and RAW images to achieve robust denoising while
preserving textures, fusing features guided by SNR and injecting
them into the diffusion model to achieve high-fidelity results.
extending the exposure time can collect more photons to
improve image quality, it inevitably leads to motion blur
in dynamic scenes. Increasing camera gain amplifies both
signal and noise, further degrading the signal-to-noise ratio
(SNR). Consequently, achieving high-quality imaging of dy-
namic scenes under extremely low-light conditions remains
highly challenging.
Existing low-light image enhancement (LLIE) methods
[1–7] have made notable progress in general low-light scenar-
ios, but they still face significant limitations under extreme
1
arXiv:2603.20005v1  [cs.CV]  20 Mar 2026

## Page 2

darkness and exposure constraints. On one hand, textures
that have been lost cannot be faithfully recovered; on the
other, achieving a balance between noise suppression and
texture preservation is difficult, often resulting in residual
noise or oversmoothed details, as shown in Fig 1 (a).
To improve noise modeling, several studies utilize RAW
images [8–14] as input. Compared with sRGB images, RAW
data preserves more unprocessed information and avoids the
nonlinear transformations of the image signal processing
(ISP) pipeline, thereby facilitating more accurate noise mod-
eling and improved enhancement quality. However, RAW
imaging still follows the global exposure paradigm and thus
cannot fundamentally solve the information loss caused by
short exposure in dynamic scenes, limiting its performance.
Event cameras [15, 16], which asynchronously respond to
illumination changes, feature a high dynamic range (120 dB)
and microsecond-level temporal resolution. They are highly
sensitive to motion edges and can effectively complement
texture information missing in conventional frames under
fast motion. Consequently, many works [17–21] fuse sRGB
images and events to improve low-light imaging. Some
methods further mitigate image noise via motion consis-
tency [22] and SNR estimation [23, 24], or suppress both
event and image noise through filtering [25, 26]. However,
such filtering or single-network solutions struggle to achieve
precise denoising while preserving weak signals, thereby
limiting imaging quality under extreme darkness. EvRAW
[27] introduces an event–RAW hybrid approach focusing
on detail and color recovery, yet it pays limited attention
to sensor noise. The severe noise present in both event and
frame modalities under low-light conditions raises a funda-
mental question: how can we effectively remove noise from
dual-modal degraded signals to restore fine scene details?
To address these issues, we propose a diffusion-based
event–RAW hybrid imaging framework, NEC-Diff. Our de-
sign focuses on two key aspects: (1) modeling and suppress-
ing noise in severely degraded signals, and (2) efficiently
fusing dual-modal features for high-fidelity imaging. Unlike
previous methods [17–26], we adopt RAW images as input,
which provide richer scene information and more tractable
noise distributions. The NEC-Diff framework consists of
three modules: Event–RAW Collaborative Noise Suppres-
sion (ECNS), SNR-Guided Reliable Information Extraction
(SRIE), and Cross-Modal Attentive Diffusion (CAD).
The main idea of NEC-diff is illustrated in Fig. 1 (b).
First, to tackle the severe noise in both modalities, the key in-
sight of the ECNS is to exploit the complementary strengths
of events and frames to mutually assist in denoising. Since
RAW images are linearly correlated with illumination, while
event data are dominated by photon shot noise under low-
light conditions [28, 29], the illumination prior provided by
RAW images can effectively guide event denoising. Mean-
while, the bottleneck in image denoising arises from the chal-
lenge of distinguishing signal from noise in weakly textured
regions; denoised events, in turn, provide high-dynamic-
range edge cues, aiding noise suppression in images without
oversmoothing subtle textures. Furthermore, we design an
intensity consistency loss based on the physical relation-
ship between clean RAW images and corresponding events
to better constrain the denoising process. Events exhibit
high dynamic range and strong responses to motion edges
and local variations, whereas images provide stable global
brightness and texture information. To fully exploit their
complementary advantages, we design the SRIE to robustly
extract reliable information from both modalities by dynami-
cally selecting features from the modality with higher SNR.
The CAD further leverages cross-modal attention to fuse
these reliable features and injects them as conditional in-
puts into a diffusion model, enabling robust and high-quality
reconstruction in extremely low-light conditions.
Since existing datasets [17, 23–26, 30] provide only
sRGB data, and RealRE [27] offers event–RAW pairs but
lacks low-light cases, we build a coaxial imaging system and
construct the Raw and Event Acquired in Low-light (REAL)
dataset. REAL contains pixel-aligned triplets of low-light
RAW images, low-light events, and high-quality sRGB GTs,
with illumination levels ranging from 0.01 lux to 0.8 lux.
Overall, Our main contributions are summarized as follows:
• We provide a novel solution to the noise–texture trade-off
inherent in photon-starved imaging, leveraging the texture
cues from events and the illumination-consistency rela-
tionship between RAW images and events to effectively
disentangle sensor noise and preserve fragile signals in
extremely dark environments.
• By examining the complementary signal behaviors of
events and RAW images—events deliver high-fidelity
edge responses and RAW images preserve holistic bright-
ness, we introduce NEC-Diff, which adaptively selects
reliable cross-modal features based on their SNR and in-
jects them into a diffusion model, achieving high-quality
imaging under extreme darkness.
• We construct the REAL dataset comprising pixel-aligned
RAW, event, and sRGB triplets, serving as a valuable
benchmark for advancing low-light imaging research. Ex-
tensive experiments demonstrate that NEC-Diff achieves
state-of-the-art performance across multiple datasets.
2. Related Work
Frame-based Low-light Imaging. Frame-based low-light
imaging techniques, such as low-light image enhancement
(LLIE), have been extensively explored. According to the
input type, LLIE methods can be broadly categorized into
two types: sRGB-based [1–7] and RAW-based [8–14] ap-
proaches. Compared with RAW images, sRGB images un-
dergo a series of visual corrections in the ISP pipeline, mak-
2

## Page 3

Illumination Prior
i
E
e
E
Boundary Constraints
Event-RAW Collaborative Noise Suppression
EV-Denoise
RAW-Denoise
cons
L
Frame SNR
Event SNR
SNR-guided Reliable Information Extraction
Cross-modal Attentive Diffusion
Softmax
Event weights
Frame weights
...
Qf
Frame encoder
Event encoder
Qe
Kf
Vf
Ke
Ve
Events
Raw Image
DDIM
Condition
fused
F
...
fused
F
|
(
)
,
=
-1
|
(
)
1-
fused
F
…
…
x0
x1
xT
xT-1
DDIM
cons
L
Element-wise product
Channel concatenate
Intensity consistency loss
Forward diffusion
Reverse denoising
Gaussian blur
1
1
1
1
2
1
1
1
1
1
1
1
1
1
1
1
1
1
Frame features
Event features
Event SNR map
Frame SNR map
}
}
Processed RAW image
Event edges
500×
Texture preservation cue
Patch index
SNR
0
0
0.3
0.6
0.9
100
200
300
400
Distribution of Patch Mean SNR
0
0.3
0.6
0.9
SNR
Patch index
0
100
200
300
400
Distribution of Patch Mean SNR
Figure 2. The architecture of NEC-diff includes an Event-RAW Collaborative Noise Suppression (ECNS), a SNR-Guided Reliable
Information Extraction (SRIE), and a Cross-Modal Attentive Diffusion (CAD). The ECNS jointly exploits illumination priors from RAW
images and texture cues from events for cross-modal denoising. The SRIE adaptively selects high-SNR features from both modalities. The
CAD integrates reliable features via cross-modal attention into a diffusion model for high-quality reconstruction.
ing them more consistent with human visual perception.
However, under extremely low-light conditions, the SNR of
images drops sharply, and the ISP pipeline instead becomes
a burden—both the original signals and noise are distorted
by nonlinear transformations, making it more difficult to sep-
arate signal from noise during enhancement. Hence, RAW
images serve as a more suitable input for extreme low-light
enhancement. Single-stage methods [10, 31, 32] directly
learn a mapping from noisy RAW data to clean sRGB im-
ages, while multi-stage methods [12, 13, 33, 34] decouple
this mapping into multiple nonlinear transformation pro-
cesses, further improving the final imaging quality.
Although existing RAW-based methods have achieved
promising results, the short exposure required for imaging
dynamic scenes further reduces the number of photons cap-
tured by the sensor, making it difficult to recover reasonable
results when the signal is severely lacking.
Event-based Low-light Imaging. Benefiting from the high
dynamic range and temporal resolution of event cameras,
directly reconstructing images from events has become an
efficient approach [35–38]. DVS-Dark [37] attempts to im-
prove nighttime performance through domain adaptation,
transferring knowledge learned from daytime data. NER-
Net [39, 40] explicitly models the non-ideal event responses
in darkness—such as trailing effects and noise—and adopts
a low threshold setting to further enhance low-light recon-
struction. Nevertheless, since events only record changes in
scene brightness, they cannot accurately recover intensity
information in smooth regions where no events are triggered.
Recently, event–frame hybrid methods demonstrates
strong potential for high-precision imaging under low-light
conditions. Several methods [17, 19, 20] directly fuse fea-
tures from events and frames; however, these approaches
often overlook the impact of sensor noise on low-light im-
age quality, leading to unstable fusion results in ultra-dark
scenes. EvLowLight [22] reduces the interference of image
noise from a motion consistency perspective, while EvLight
[23] utilizes events to supplement regions with low signal-
to-noise ratio in images, yet neither addresses event noise.
ELEDNet [25] and RETINEV [26] further employ low-pass
filtering and CNNs to process event noise. However, simple
low-pass filtering or standalone event-denoising networks
struggle to simultaneously preserve weak signals and achieve
accurate noise suppression, thereby limiting their generaliza-
tion and robustness in extremely low-light environments.
This work integrates the illumination priors of RAW im-
ages with the texture cues of events for collaborative denois-
ing, where SNR-guided fusion and diffusion-based recon-
struction enable robust imaging under extreme darkness.
3. Event–RAW Complementary Diffusion
3.1. Framework Overview
The core challenge of imaging in photon-starved environ-
ments lies in robustly suppressing noise while preserving
the weak textures of the scene. We propose the Event–RAW
Complementary Diffusion framework (Fig. 2), integrating
noise suppression, complementary fusion, and diffusion-
based enhancement. We first analyze noise properties under
photon-starved conditions, using RAW illumination priors to
guide event denoising. Denoised high-dynamic event edges
then facilitate texture–noise separation in frames, mitigating
3

## Page 4

Grayscale values
Event count
ev/pix/s
A B C D E F
G H
I
A B C D E
F G H
I
A
B C D
E
F
G
H
I
(a) Denoised raw image of the gray card
(b) Event frame of the gray card
(c) Correlation between regional grayscale values and event noise
Figure 3. Correlation between event noise density and illumination
under low-light conditions. (a) Denoised RAW image indicating
illumination intensity across different regions. (b) Event noise
density under varying illumination levels. (c) Statistical analysis of
event noise density across regions of the gray card.
over-smoothing. We further use dual-modality SNR informa-
tion to guide robust cross-modal fusion. Finally, a diffusion
model reconstructs high-quality outputs, providing strong
robustness and detail preservation in extreme darkness.
3.2. Event-RAW Collaborative Noise Suppression
Illumination-guided Event Denoising. Under low-light
conditions, shot noise becomes the dominant source of back-
ground activity (BA) in event cameras, with a density more
than 50 times higher than other types of noise [28, 29]. Such
noise events approximately follow a Poisson distribution
and are closely correlated with illumination, as illustrated in
Fig. 3. Under a 0.5 lux lighting condition, we simultaneously
captured the same grayscale chart using both a frame camera
and an event camera. It can be observed that the density of
event noise increases with illumination intensity, showing
a positive correlation between the two. Meanwhile, RAW
images without ISP processing exhibit a linear response
with ambient illumination. This observation inspires us to
leverage the illumination prior provided by RAW images to
guide the event denoising process. To this end, we design
an event denoising network similar to EDformer [41], which
takes the RAW image and raw events as inputs and outputs
denoised events. Considering that low-light RAW images
inherently contain noise, we employ a simple and efficient
Gaussian blur to suppress it. We avoid using more sophisti-
cated denoising methods since the event denoising process
only requires a coarse indication of regional illumination
rather than precise denoising results.
Event-assisted Image Denoising. Image denoising under
low-light conditions is challenging because it requires pre-
serving weak signals while removing noise. Event cameras
can capture brightness changes with high temporal precision
and are highly sensitive to motion edges and structural de-
tails, providing reliable edge priors for image denoising. We
leverage the high-dynamic edge information from denoised
events to guide the image denoising process, suppressing
noise while maintaining texture and structural integrity, thus
achieving a more balanced denoising performance under ex-
tremely low-light conditions. We devise an event-assisted
module building upon the architecture of [42],
Intensity Consistency. To ensure the effectiveness of both
event and frame denoising modules, we further introduce an
intensity consistency constraint between RAW images and
events, designed through physical modeling of the signal
formation process. We first model their respective noise
generation processes. The RAW image captured by the
frame camera can be expressed as [11]:
R = KI + KNp + Nread + Nd,
(1)
where, R denotes the pixel value of the RAW image, K is the
overall gain, and I represents the number of photoelectrons
proportional to the illumination. Np, Nread, and Nd denote
the photon shot noise, readout noise, and quantization noise,
respectively. Based on this model, we denote the noise-free
signal component of the RAW image by ˜R = KI.
Under extremely low-light conditions, the observed raw
discrete event stream E(t) is modeled as [43]:
E(t) = 1
C log
I(t) + bpr
I(t −∆t) + bpr
,
(2)
where bpr is the photoreceptor bias term, and C is the event
contrast threshold. However, the ideal condition for an event
camera to generate an event at pixel (x, y) is given by [44]:
log I(x, y, t) −log I(x, y, t −∆t) = pC,
(3)
where p ∈{−1, 1} is the event polarity. For brevity, the
spatial coordinates (x, y) are omitted hereafter. From this,
the ideal accumulated event stream ˜E(t) is derived as:
˜E(t) = 1
C log
KI(t)
KI(t −∆t) = 1
C log
˜R(t)
˜R(t −∆t)
.
(4)
Building on the physical models above, we jointly op-
timize the denoising modules by enforcing strict intensity
consistency between their outputs. Specifically, let ˆR(t) and
ˆE(t) denote the denoised RAW image and refined event
stream, respectively. Ideally, these predictions should satisfy
the logarithmic relationship derived in Eq. 4. To leverage this
intrinsic physical correspondence as a complementary con-
straint, we introduce an intensity consistency loss computed
directly from the network outputs:
Lcons =

ˆE(t) · C −log
ˆR(t) + ϵ
ˆR(t −∆t) + ϵ

1
,
(5)
where C represents a learnable scaling factor adapting the
physical contrast threshold, and ϵ is a small constant to
prevent numerical instability. This loss enforces that the
4

## Page 5

Patch 1
Patch 2
Patch 3
Patch 4
Patch 1
Patch 2
Patch 3
Patch 4
Mean SNR
(a) Raw image  
(b) SNR map of raw image
(c) Events
(d) SNR map of events
(e) SNR Comparison Across Different Regions
Figure 4. SNR Comparison between RAW and Event Modalities.
(a) and (c) show the visualizations of the RAW image and events,
while (b) and (d) present their SNR maps. (e) compares the SNR
of the image and events across different regions. It can be observed
that in dark regions with rich textures, the event SNR is higher,
whereas in smooth areas, the event SNR approaches zero.
brightness change between consecutive denoised frames
matches the event amplitudes, ensuring physical consistency
and structural alignment across the two modalities.
3.3. SNR-Guided Reliable Information Extraction
Under extremely low-light conditions, the image and event
modalities exhibit notable differences in signal reliability
across spatial regions. As illustrated in Fig. 4, the SNR of
the image is mainly affected by illumination, with brighter
regions exhibiting higher signal quality. In contrast, events
are more reliable around edge and texture regions but tend
to be absent in smooth areas. Compared with popular hybrid
LLIE methods such as EvLight [23], which solely relies on
image SNR as a weighting basis to supplement information
in low-SNR image regions with events, we simultaneously
consider the SNR of both modalities during information
extraction, effectively mitigating information loss. For in-
stance, in dark smooth-textured regions where events are
nearly absent, greater emphasis should be placed on the
weak signals provided by the image.
To implement this, we propose a SNR-guided reliable
information extraction module, which models the signal reli-
ability of both image and event modalities. Specifically, we
use the denoised outputs from the previous stage to compute
SNR maps for both image and event modalities. Let Min
denote the original input and Mden the denoised result; then
the SNR map for each modality is defined as:
MSNR = 10 · log
M 2
in
(Min −Mden)2 + ϵ,
(6)
The resulting SNR maps provide an intuitive measure of
signal reliability at each spatial location. We then process
the image and event SNR maps jointly using a lightweight
network, and apply a channel-wise softmax to generate the
final spatial weight maps Wimg and Wevt. The normalized
weight maps are then applied to the corresponding modality
features via element-wise multiplication:
Fimg-w = Fimg ⊙Wimg,
Fevt-w = Fevt ⊙Wevt.
(7)
This mechanism allows the network to focus on the high-
confidence regions of each modality while adaptively sup-
pressing noise-dominated areas, thereby improving robust-
ness and detail fidelity in low-light scenarios. Building on
this, we further construct a cross-modal fusion mechanism
in the next section to fully exploit the complementary infor-
mation from both event and image modalities.
3.4. Cross-Modal Attentive Diffusion
In Sec. 3.3, we extract reliable features from both image and
event modalities using the SNR-guided mechanism. Event
features respond strongly to dynamic edges and local detail
variations, while image features provide more stable global
brightness and texture information. To fully leverage the
complementary strengths of these two modalities, we design
a Cross-modal attentive diffusion module to achieve adaptive
feature fusion and reconstruction.
Specifically, the weighted image features Fimg-w and
weighted event features Fevt-w obtained in the previous stage
are fed into a bidirectional cross-modal attention module for
feature interaction:
AE = Softmax

QIK⊤
E
√
d

VE, AI = Softmax

QEK⊤
I
√
d

VI, (8)
where Q, K, and V denote queries, keys, and values, and
d is the feature dimension. Through this bidirectional inter-
action, the event modality supplements image features with
details and dynamic responses at motion edges, while the
image modality provides stable absolute brightness distribu-
tions to guide event features in flat regions. This ensures a
balanced representation that preserves both global brightness
consistency and local detail fidelity.
The interacted features are then concatenated along the
channel dimension to obtain a unified multi-modal repre-
sentation Ffused, which preserves structural information and
illumination priors while forming a joint feature suitable for
the diffusion model.
During the diffusion-based reconstruction stage, the fused
multi-modal feature Ffused serves as a conditional input to
5

## Page 6

(c) Visual examples of REAL 
(b) Dataset Distribution 
(a) Hardware Setup 
Intensity
Event frame
RAW Image
GT (overlap)
Distributions of Illumination and Platform Motion Speed
Event camera
ND filter
Beam splitter
Frame camera
500×
500×
500×
500×
Raw Mean Intensity (under low-light conditions)
RAW vs. GT Brightness Distribution
GT Mean Intensity
Illumination
Distributions of Illumination and Platform Motion Speed
500×
500×
500×
500×
500×
1000×
Figure 5. Details of the REAL dataset. (a) Hardware setup of the coaxial imaging system. (b) Distributions of image-pair brightness and
platform motion speed. (c) Visualization of representative data pairs.
guide the noise prediction network ϵθ, which predicts the
noise at each timestep based on the current state xt:
ˆϵθ = ϵθ(xt, Ffused, t).
(9)
The image is then progressively reconstructed following
the deterministic DDIM sampling process:
xt−1 = DDIM(xt, ˆϵθ, αt),
(10)
By employing this deterministic sampling strategy, the model
substantially reduces diffusion steps while maintaining sta-
ble reconstruction. The fused cross-modal features offer
strong conditioning cues, enabling the diffusion model to
progressively recover the true image distribution in low-SNR
regions and achieve a balanced improvement in physical con-
sistency, structural integrity, and texture fidelity.
3.5. Optimization
Loss Function. We adopt a two-stage training strategy. In
the first stage, the image and event noise suppression mod-
ules are trained independently, without introducing the other
modality, to reduce the training burden for the subsequent
DDIM stage. The dataset and training configurations fol-
low [41, 42] . In the second stage, cross-modal consistency
constraints are incorporated for joint training. Specifically,
three loss terms are employed: the pixel reconstruction loss
Lrec, the gradient-preserving loss Lgrad, and the physical con-
sistency loss Lcons defined previously. The overall loss is
formulated as:
Ltotal = Lrec + λgradLgrad + λconsLcons,
(11)
where λgrad = 10 and λcons = 0.5 are hyperparameters
balancing the contributions of each term. The consistency
loss Lcons ensures that the ECNS module produces reliable
pre-denoised outputs, while the reconstruction and gradi-
ent losses guide the network to match ground truth in both
intensity and edge structures.
Implementation Details. We optimize all model parameters
using the Adam optimizer with an initial learning rate of
1 × 10−4 for 50 epochs. Input images are cropped to 256 ×
256 patches before being fed into the network. The forward
diffusion process is set to 1000 steps. All experiments are
conducted on a single NVIDIA RTX 4090 GPU.
4. REAL Dataset
Capturing aligned visual data under extremely low-light and
dynamic scenes is challenging, especially when pursuing
precise spatial correspondence, reliable timing, and phys-
ically accurate dark-scene responses. To address this, we
design a coaxial multi-sensor imaging system and emulate
ultra-low illumination in real outdoor environments through
controlled optical attenuation, avoiding artifacts typically
introduced by synthetic degradation, as shown in Fig. 5 (a).
Fig. 5 (b) and (c) show the statistical characteristics and
visualization results of the dataset, respectively. To charac-
terize the illumination level and enhancement difficulty, we
randomly crop spatially corresponding regions from each
low-light RAW image and its paired normally exposed ref-
erence, and compute their mean intensity values. Analysis
reveals that reference images are 300 × to 500 × brighter
than the RAW inputs on average, highlighting the severe
photon-starvation regime and the extremely large gain and
noise-suppression demand imposed on enhancement models.
Illumination statistics further indicate that approximately
70% of the scenes fall below 0.3 lux, confirming the extreme
darkness covered by our dataset. Data are collected using
a vehicle-mounted platform across diverse motion condi-
tions. To balance motion sharpness with photon collection,
we adopt a speed-aware exposure strategy: 1 ms for high-
speed motion, 2 ms for moderate motion, and up to 5 ms in
slow-motion scenes.
In summary, the dataset reflects real-world extreme low-
illumination conditions with controlled camera motion and
exposure scheduling to avoid blur. The dataset contains
severely photon-limited inputs and large exposure gaps to
6

## Page 7

Input
NEC-diff (Ours)
GT
RID
LightenDiffusion
NER-Net
EvLowLight 
500×
REAL
500×
LLRVD-simu
500×
20×
20×
Figure 6. Visual comparison between other SOTA methods and the proposed NEC-diff across different datasets.
the reference. Beyond low-level enhancement, we provide
annotations for downstream high-level tasks, including ob-
ject detection and semantic segmentation. This creates a
realistic and challenging benchmark for low-light enhance-
ment and event-based imaging. Dataset details are provided
in the supplementary material.
5. Experiments
5.1. Datasets and Experimental Settings
Datasets. We evaluate all methods on both synthetic and real
datasets. For the synthetic evaluation, we use the RAW video
dataset LLRVD [45] and generate noisy events using V2E
[46], named LLRVD-simu. For the real evaluation, since
there is no publicly available event-RAW low-light dataset,
we conduct experiments on the proposed REAL dataset.
Comparison Methods. We conduct a comprehensive com-
parison against four categories of SOTA methods, including
sRGB-based, RAW-based, event-based, and event–frame
hybrid approaches. The sRGB-based methods include Light-
enDiffusion [47], RetinexFormer [6], SCI [1], LFPVs [48],
and SDSD [49]. The RAW-based methods consist of Noise-
Modelling [42], LED [50], PAP + HB [51], and BRVE [52].
The event-based methods include E2VID+ [53] and NER-
Net [39].
The hybrid methods comprise EvLight [23],
EvLowLight [22], and ELEDNet [25]. For methods that
take sRGB images as input, RAW images are converted into
sRGB space using the camera’s recorded ISP parameters.
To ensure fairness, all methods are fine-tuned separately on
both the LLRVD-simu and REAL datasets.
Table 1. Quantitative comparison on LLRVD and REAL datasets.
Input
Method
LLRVD-simu
REAL
PSNR↑
SSIM↑
LPIPS↓
PSNR↑
SSIM↑
LPIPS↓
sRGB Only
SDSD [49]
16.52
0.350
0.429
17.11
0.295
0.520
SCI [1]
17.71
0.444
0.586
21.26
0.576
0.340
RetinexFormer [6]
20.92
0.768
0.325
21.38
0.456
0.411
LightenDiffusion [47]
21.64
0.818
0.265
22.19
0.714
0.282
LFPVs [48]
17.86
0.626
0.406
20.09
0.637
0.312
RAW Only
PAP + HB [51]
27.15
0.821
0.137
22.47
0.723
0.309
LED [50]
25.78
0.823
0.153
16.48
0.628
0.364
BRVE [52]
27.58
0.817
0.137
21.87
0.717
0.334
RID [42]
26.76
0.825
0.127
22.72
0.729
0.258
Event Only
E2VID+ [53]
12.53
0.512
0.342
14.78
0.472
0.368
NER-Net [39]
14.78
0.655
0.236
15.93
0.601
0.320
Event-sRGB
EvLowLight [22]
18.85
0.756
0.303
20.20
0.674
0.323
EvLight [23]
17.06
0.677
0.291
21.20
0.626
0.277
ELEDNet [25]
18.65
0.703
0.327
21.58
0.662
0.400
Event-RAW
NEC-Diff (Ours)
27.74
0.828
0.125
24.51
0.742
0.201
5.2. Comparison Experiments
Comparison on Synthetic Dataset. Fig. 6 (top two rows)
and Tab. 1 present the qualitative and quantitative compar-
isons on the LLRVD-simu dataset. Given the relatively sim-
ple noise distribution in simulated data, RAW-based meth-
ods yield superior performance on this dataset. In contrast,
sRGB- and event-only approaches suffer from artifacts in
extremely dark or smooth regions. Compared to other SOTA
methods, NEC-Diff delivers balanced luminance and sharp
edges for enhanced image quality.
Comparison on Real Dataset. Fig. 6 (bottom two rows)
and Tab. 1 show the comparison results on the REAL dataset.
This dataset closely reflects authentic, intricate low-light sce-
narios. sRGB-based methods exhibit pronounced noise resid-
uals, whereas RAW-based approaches effectively mitigate
image noise but incur luminance imbalances and edge blur-
ring. Event-only and hybrid methods falter in reconstructing
7

## Page 8

Table 2. Ablation study of each module on the REAL dataset.
ECNS
SRIE
CAD
PSNR ↑
SSIM ↑
LPIPS ↓
✓
✓
21.06
0.653
0.278
✓
✓
23.24
0.698
0.243
✓
✓
22.53
0.671
0.265
✓
✓
✓
24.51
0.742
0.201
(a) Iteration process
(b) Qualitative comparison
w/o ER and 
Epoch
Reconstruction Loss
cons
L
w/ ER and 
cons
L
w/
, w/o ER
cons
L
w/o
, w/ ER
cons
L
w/o ER and 
cons
L
w/ ER and 
cons
L
Note: ER denotes feeding the other modality as input to the event and RAW denoising networks.
Fusion feature
Figure 7. Effectiveness of ECNS. (a) ECNS effectively enhances
the quality of reconstructed details. (b) Effects of cooperative
denoising and consistency loss.
plausible colors. In stark contrast, NEC-Diff exhibits marked
superiority across multiple dimensions of visual quality.
5.3. Ablation Study and Discussion
Effectiveness of Collaborative Noise Suppression. We
evaluate the effectiveness of the ECNS module. As shown
in Fig. 7 (a), the red curve denotes denoising without cross-
modal input or consistency loss, while the blue curve rep-
resents the full ECNS. The complete module consistently
achieves lower reconstruction loss and yields finer textures
during training. As illustrated in Fig. 7 (b), single-modal
denoising leads to blurred textures, and using only cross-
modal input or consistency loss brings limited gains. When
both are jointly applied, ECNS effectively suppresses noise
while preserving fine details, significantly improving image
quality. Tab. 2 further demonstrates the importance of the
ECNS, as removing it leads to a 3.45 dB drop in PSNR.
Effectiveness of SNR-guided fusion We analyze the effec-
tiveness of different fusion strategies by statistically evaluat-
ing the event SNR, image SNR, and reconstruction quality
on the REAL test dataset, as shown in Fig. 8. Compared
with direct fusion, the image SNR-guided fusion performs
better when the image quality is relatively high, but degrades
in regions where both the image and event SNRs are low.
This is because the strategy tends to rely more on event
features when the image quality deteriorates, thereby dis-
carding the weak yet useful information that may still exist
in the image. In contrast, the dual SNR-guided fusion strat-
egy jointly considers the reliability of both modalities and
achieves consistent improvements in all regions, increasing
the average PSNR by 0.76 dB and 0.43 dB over the direct
and image-guided strategies, respectively.
(a) Direct fusion 
(b) Image SNR-guided Fusion (c) Dual SNR-guided Fusion
Max: 25.17 dB
Min: 23.07 dB
Avg: 23.75 dB
Max: 25.73 dB
Min: 22.83 dB
Max: 26.34 dB
Min: 23.12 dB
Avg: 24.08 dB
Avg: 24.51 dB
25
26
24
23
25
26
24
23
25
26
24
23
26
25
24
0.2
1.00.8
0.4
0.6
0.2
0.4 0.6
0.8 1.0
0.2
1.00.8
0.4
0.6
0.2
1.00.8
0.4
0.6
0.2
0.4 0.6
0.8 1.0
0.2
0.4 0.6
0.8 1.0
Figure 8. Effectiveness of SNR-guided fusion. Compared with
(a) direct fusion and (b) image SNR-guided fusion, (c) dual SNR-
guided fusion achieves the best performance.
NER-Net
EvLowLight
RID
NEC-diff (Ours)
Input image
Input events
NER-Net EvLowLight RID
Ours
NIQE Score↓
(a) visual comparisons
(b) Quantitative results
500×
Figure 9. (a) Visual comparisons and (b) quantitative results in
dynamic scenes under extremely low-light nighttime conditions.
Generalization for Unseen Nighttime Scenes. We eval-
uated six real nighttime sequences with moving objects.
Fig. 9 (a) shows our method yields superior texture and
color fidelity, confirming strong generalization to unseen
data. Quantitatively, Fig. 9 (b) reports NIQE scores [54]
across varying illuminations, where NEC-Diff consistently
outperforms all competitors.
Limitation and Future Work. While the intensity consis-
tency loss effectively enhances denoising for both modalities,
learning the event threshold C from data implies that varying
thresholds in practical applications may degrade noise sup-
pression accuracy and limit generalization. To address this,
future work will explore test-time adaptation [55] to fine-
tune parameters during inference, enabling robust adaptation
to threshold-induced distribution shifts.
6. Conclusion
In this work, we introduce NEC-Diff, a diffusion-based hy-
brid imaging framework that leverages the complementary
strengths of event and RAW images for robust reconstruction
in extreme darkness. It incorporates a physics-driven denois-
ing constraint via illumination correlations between modal-
ities, enabling reliable structure extraction from severely
degraded signals. Additionally, SNR-guided adaptive fu-
sion dynamically balances contributions, allowing the dif-
fusion process to prioritize trustworthy data and preserve
fine details. The proposed method significantly outperforms
state-of-the-art approaches. We will release a large-scale
paired dataset of low-light events, RAW images, and high-
quality GTs to the community, facilitating broader research
in extreme low-light imaging.
8

## Page 9

Acknowledgments. This work was supported by the Na-
tional Natural Science Foundation of China under Grant
U24B20139, National Key Research and Development Pro-
gram of China under Grant 2024YFB3909901, the Hubei
Province Science Foundation of Distinguished Young Schol-
ars under Grant JCZRJQ202500097.
References
[1] Long Ma, Tengyu Ma, Risheng Liu, Xin Fan, and Zhongx-
uan Luo. Toward fast, flexible, and robust low-light image
enhancement. In IEEE Conf. Comput. Vis. Pattern Recog.,
pages 5637–5646, 2022. 1, 2, 7
[2] Wenhui Wu, Jian Weng, Pingping Zhang, Xu Wang, Wenhan
Yang, and Jianmin Jiang. Uretinex-net: Retinex-based deep
unfolding network for low-light image enhancement. In IEEE
Conf. Comput. Vis. Pattern Recog., pages 5901–5910, 2022.
[3] Xiaogang Xu, Ruixing Wang, Chi-Wing Fu, and Jiaya Jia. Snr-
aware low-light image enhancement. In IEEE Conf. Comput.
Vis. Pattern Recog., pages 17714–17724, 2022.
[4] Yue Cao, Ming Liu, Shuai Liu, Xiaotao Wang, Lei Lei, and
Wangmeng Zuo. Physics-guided iso-dependent sensor noise
modeling for extreme low-light photography. In IEEE Conf.
Comput. Vis. Pattern Recog., pages 5744–5753, 2023.
[5] Zhexin Liang, Chongyi Li, Shangchen Zhou, Ruicheng Feng,
and Chen Change Loy. Iterative prompt learning for unsuper-
vised backlit image enhancement. In Int. Conf. Comput. Vis.,
pages 8094–8103, 2023.
[6] Yuanhao Cai, Hao Bian, Jing Lin, Haoqian Wang, Radu Tim-
ofte, and Yulun Zhang. Retinexformer: One-stage retinex-
based transformer for low-light image enhancement. In Int.
Conf. Comput. Vis., pages 12504–12513, 2023. 7
[7] Wenjing Wang, Huan Yang, Jianlong Fu, and Jiaying Liu.
Zero-reference low-light enhancement via physical quadruple
priors. In IEEE Conf. Comput. Vis. Pattern Recog., pages
26057–26066, 2024. 1, 2
[8] Chen Chen, Qifeng Chen, Minh N Do, and Vladlen Koltun.
Seeing motion in the dark. In Int. Conf. Comput. Vis., pages
3185–3194, 2019. 2
[9] Haiyang Jiang and Yinqiang Zheng. Learning to see moving
objects in the dark. In Int. Conf. Comput. Vis., pages 7324–
7333, 2019.
[10] Shuhang Gu, Yawei Li, Luc Van Gool, and Radu Timofte.
Self-guided network for fast image denoising. In Int. Conf.
Comput. Vis., pages 2511–2520, 2019. 3
[11] Kaixuan Wei, Ying Fu, Jiaolong Yang, and Hua Huang. A
physics-based noise formation model for extreme low-light
raw denoising. In IEEE Conf. Comput. Vis. Pattern Recog.,
pages 2758–2767, 2020. 4
[12] Minfeng Zhu, Pingbo Pan, Wei Chen, and Yi Yang. Eemefn:
Low-light image enhancement via edge-enhanced multi-
exposure fusion network. In AAAI Conf. Artif. Intell., vol-
ume 34, pages 13106–13113, 2020. 3
[13] Xin Jin, Ling-Hao Han, Zhen Li, Chun-Le Guo, Zhi Chai, and
Chongyi Li. Dnf: Decouple and feedback network for seeing
in the dark. In IEEE Conf. Comput. Vis. Pattern Recog., pages
18135–18144, 2023. 3
[14] Hai Jiang, Binhao Guan, Zhen Liu, Xiaohong Liu, Jian Yu,
Zheng Liu, Songchen Han, and Shuaicheng Liu. Learning to
see in the extremely dark. arXiv preprint arXiv:2506.21132,
2025. 2
[15] Patrick Lichtsteiner, Christoph Posch, and Tobi Delbruck.
A 128 ×128 120 db 15 µs latency asynchronous temporal
contrast vision sensor. IEEE J. Solid-State Circuits, 43(2):566–
576, 2008. 2
[16] Guillermo Gallego, Tobi Delbr¨uck, Garrick Orchard, Chiara
Bartolozzi, Brian Taba, Andrea Censi, Stefan Leutenegger,
Andrew J Davison, J¨org Conradt, Kostas Daniilidis, et al.
Event-based vision: A survey. IEEE Trans. Pattern Anal.
Mach. Intell., 44(1):154–180, 2020. 2
[17] Yu Jiang, Yuehang Wang, Siqi Li, Yongji Zhang, Minghao
Zhao, and Yue Gao. Event-based low-illumination image
enhancement. IEEE Trans. Multimedia, 26:1920–1931, 2023.
2, 3
[18] Lin Liu, Junfeng An, Jianzhuang Liu, Shanxin Yuan, Xiangyu
Chen, Wengang Zhou, Houqiang Li, Yan Feng Wang, and
Qi Tian. Low-light video enhancement with synthetic event
guidance. In AAAI Conf. Artif. Intell., volume 37, pages
1692–1700, 2023.
[19] Chunyan She, Fujun Han, Chengyu Fang, Shukai Duan,
and Lidan Wang. Exploring fourier prior and event collab-
oration for low-light image enhancement. arXiv preprint
arXiv:2508.00308, 2025. 3
[20] Xuejian Guo, Zhiqiang Tian, Yuehang Wang, Siqi Li,
Yu Jiang, Shaoyi Du, and Yue Gao. Eretinex: Event camera
meets retinex theory for low-light image enhancement. arXiv
preprint arXiv:2503.02484, 2025. 3
[21] Kanghao Chen, Zixin Zhang, Guoqiang Liang, Lutao Jiang,
Zeyu Wang, and Ying-Cong Chen. Event-guided consistent
video enhancement with modality-adaptive diffusion pipeline.
In Adv. Neural Inform. Process. Syst., 2025. 2
[22] Jinxiu Liang, Yixin Yang, Boyu Li, Peiqi Duan, Yong Xu,
and Boxin Shi. Coherent event guided low-light video en-
hancement. In Int. Conf. Comput. Vis., pages 10615–10625,
2023. 2, 3, 7
[23] Guoqiang Liang, Kanghao Chen, Hangyu Li, Yunfan Lu, and
Lin Wang. Towards robust event-guided low-light image
enhancement: a large-scale real-world event-image dataset
and novel approach. In IEEE Conf. Comput. Vis. Pattern
Recog., pages 23–33, 2024. 2, 3, 5, 7
[24] Kanghao Chen, Guoqiang Liang, Yunfan Lu, Hangyu Li, and
Lin Wang. Evlight++: Low-light video enhancement with an
event camera: A large-scale real-world dataset, novel method,
and more. IEEE Trans. Pattern Anal. Mach. Intell., 2025. 2
[25] Taewoo Kim, Jaeseok Jeong, Hoonhee Cho, Yuhwan Jeong,
and Kuk-Jin Yoon. Towards real-world event-guided low-light
video enhancement and deblurring. In Eur. Conf. Comput.
Vis., pages 433–451, 2024. 2, 3, 7
[26] Lei Sun, Yuhan Bao, Jiajun Zhai, Jingyun Liang, Yulun
Zhang, Kaiwei Wang, Danda Pani Paudel, and Luc Van Gool.
Low-light image enhancement using event-based illumination
estimation. arXiv preprint arXiv:2504.09379, 2025. 2, 3
[27] Wenli Zheng, Huiyuan Fu, Xicong Wang, Hao kang, Chuan-
ming Wang, Jin Liu, Zekai Xu, Heng Zhang, and Huadong
9

## Page 10

Ma. Evraw: Event-guided structural and color modeling for
raw-to-srgb image reconstruction. In ACM Int. Conf. Multi-
media, pages 209–218, 2025. 2
[28] Shasha Guo and Tobi Delbruck. Low cost and latency event
camera background activity denoising. IEEE Trans. Pattern
Anal. Mach. Intell., 45(1):785–795, 2022. 2, 4
[29] Rui Graca and Tobi Delbruck.
Unraveling the paradox
of intensity-dependent dvs pixel noise.
arXiv preprint
arXiv:2109.08640, 2021. 2, 4
[30] Peiqi Duan, Boyu Li, Yixin Yang, Hanyue Lou, Minggui Teng,
Xinyu Zhou, Yi Ma, and Boxin Shi. Eventaid: Benchmarking
event-aided image/video enhancement algorithms with real-
captured hybrid dataset. IEEE Trans. Pattern Anal. Mach.
Intell., 2025. 2
[31] Chen Chen, Qifeng Chen, Jia Xu, and Vladlen Koltun. Learn-
ing to see in the dark. In IEEE Conf. Comput. Vis. Pattern
Recog., pages 3291–3300, 2018. 3
[32] Mohit Lamba and Kaushik Mitra. Restoring extremely dark
images in real time. In IEEE Conf. Comput. Vis. Pattern
Recog., pages 3487–3497, 2021. 3
[33] Xingbo Dong, Wanyan Xu, Zhihui Miao, Lan Ma, Chao
Zhang, Jiewen Yang, Zhe Jin, Andrew Beng Jin Teoh, and
Jiajun Shen. Abandoning the bayer-filter to see in the dark. In
IEEE Conf. Comput. Vis. Pattern Recog., pages 17431–17440,
2022. 3
[34] Haofeng Huang, Wenhan Yang, Yueyu Hu, Jiaying Liu, and
Ling-Yu Duan. Towards low light enhancement with raw
images. IEEE Trans. Image Process., 31:1391–1405, 2022. 3
[35] Henri Rebecq, Rene Ranftl, Vladlen Koltun, and Davide
Scaramuzza. Events-to-video: Bringing modern computer
vision to event cameras. In IEEE Conf. Comput. Vis. Pattern
Recog., pages 3857–3866, 2019. 3
[36] Lin Wang, S. Mohammad Mostafavi I., Yo-Sung, and Kuk-
Jin Yoon. Event-based high dynamic range image and very
high frame rate video generation using conditional generative
adversarial networks. In IEEE Conf. Comput. Vis. Pattern
Recog., pages 10081–10090, 2019.
[37] Song Zhang, Yu Zhang, Zhe Jiang, Dongqing Zou, Jimmy
Ren, and Bin Zhou. Learning to see in the dark with events.
In Eur. Conf. Comput. Vis., pages 666–682, 2020. 3
[38] Siying Liu and Pier Luigi Dragotti. Sensing diversity and
sparsity models for event generation and video reconstruction
from events. IEEE Trans. Pattern Anal. Mach. Intell., 2023. 3
[39] Haoyue Liu, Shihan Peng, Lin Zhu, Yi Chang, Hanyu Zhou,
and Luxin Yan. Seeing motion at nighttime with an event
camera. In Proceedings of the IEEE/CVF Conference on Com-
puter Vision and Pattern Recognition, pages 25648–25658,
2024. 3, 7
[40] Haoyue Liu, Jinghan Xu, Shihan Peng, Yi Chang, Hanyu
Zhou, Yuxing Duan, Lin Zhu, Yonghong Tian, and Luxin Yan.
Ner-net+: Seeing motion at nighttime with an event camera.
IEEE Trans. Pattern Anal. Mach. Intell., 47(6):4768–4786,
2025. 3
[41] Bin Jiang, Bo Xiong, Bohan Qu, M Salman Asif, You Zhou,
and Zhan Ma. Edformer: Transformer-based event denoising
across varied noise levels. In Eur. Conf. Comput. Vis., pages
200–216, 2024. 4, 6
[42] Feiran Li, Haiyang Jiang, and Daisuke Iso. Noise modeling in
one hour: Minimizing preparation efforts for self-supervised
low-light raw image denoising. In IEEE Conf. Comput. Vis.
Pattern Recog., pages 5699–5708, 2025. 4, 6, 7
[43] Ruiming Cao, Dekel Galor, Amit Kohli, Jacob L Yates, and
Laura Waller. Noise2image: noise-enabled static scene recov-
ery for event cameras. Optica, 12(1):46–55, 2025. 4
[44] Federico Paredes-Vall´es and Guido CHE De Croon. Back to
event basics: Self-supervised learning of image reconstruction
for event cameras via photometric constancy. In IEEE Conf.
Comput. Vis. Pattern Recog., pages 3446–3455, 2021. 4
[45] Ying Fu, Zichun Wang, Tao Zhang, and Jun Zhang. Low-
light raw video denoising with a high-quality realistic motion
dataset. IEEE Transactions on Multimedia, 25:8119–8131,
2022. 7
[46] Yuhuang Hu, Shih-Chii Liu, and Tobi Delbruck. v2e: From
video frames to realistic dvs events. In IEEE Conf. Comput.
Vis. Pattern Recog., pages 1312–1321, 2021. 7
[47] Hai Jiang, Ao Luo, Xiaohong Liu, Songchen Han, and
Shuaicheng Liu. Lightendiffusion: Unsupervised low-light
image enhancement with latent-retinex diffusion models. In
Eur. Conf. Comput. Vis., pages 161–179, 2024. 7
[48] Xiaogang Xu, Jiafei Wu, Qingsen Yan, Jiequan Cui, Richang
Hong, and Bei Yu. Learnable feature patches and vectors
for boosting low-light image enhancement without external
knowledge. In Int. Conf. Comput. Vis., pages 7761–7770,
2025. 7
[49] Ruixing Wang, Xiaogang Xu, Chi-Wing Fu, Jiangbo Lu, Bei
Yu, and Jiaya Jia. Seeing dynamic scene in the dark: A high-
quality video dataset with mechatronic alignment. In Int.
Conf. Comput. Vis., pages 9700–9709, 2021. 7
[50] Xin Jin, Jia-Wen Xiao, Ling-Hao Han, Chunle Guo, Ruixun
Zhang, Xialei Liu, and Chongyi Li. Lighting every darkness
in two pairs: A calibration-free pipeline for raw denoising. In
Int. Conf. Comput. Vis., pages 13275–13284, 2023. 7
[51] Yi Zhang, Hongwei Qin, Xiaogang Wang, and Hongsheng Li.
Rethinking noise synthesis and modeling in raw denoising.
In Int. Conf. Comput. Vis., pages 4593–4601, 2021. 7
[52] Gengchen Zhang, Yulun Zhang, Xin Yuan, and Ying Fu. Bi-
narized low-light raw video enhancement. In Proceedings of
the IEEE/CVF Conference on Computer Vision and Pattern
Recognition, pages 25753–25762, 2024. 7
[53] Timo Stoffregen, Cedric Scheerlinck, Davide Scaramuzza,
Tom Drummond, Nick Barnes, Lindsay Kleeman, and Robert
Mahony. Reducing the sim-to-real gap for event cameras. In
Eur. Conf. Comput. Vis., pages 534–549, 2020. 7
[54] Anish Mittal, Rajiv Soundararajan, and Alan C. Bovik. Mak-
ing a “completely blind” image quality analyzer. IEEE Sign.
Process. Letters, 20(3):209–212, 2012. 8
[55] Hoonhee Cho, Taewoo Kim, Yuhwan Jeong, and Kuk-Jin
Yoon. Tta-evf: test-time adaptation for event-based video
frame interpolation via reliable pixel and sample estimation.
In IEEE Conf. Comput. Vis. Pattern Recog., pages 25701–
25711, 2024. 8
10
