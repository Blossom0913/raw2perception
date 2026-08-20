<!-- parsed from: Majee 等 - 2026 - DRIFT Deep Restoration ISP Fusion and Tone-mapping.pdf -->
<!-- pages: 10 -->

## Page 1

DRIFT: Deep Restoration, ISP Fusion, and Tone-mapping
Soumendu Majee ∗
Joshua Peter Ebenezer∗
Abhinau K. Venkataramanan
Weidi Liu
Thilo Balke
Zeeshan Nadir
Sreenithy Chandran
Seok-Jun Lee
Hamid Rahim Sheikh
Samsung Research America
DRIFT (Deep Restoration, ISP Fusion, and Tone-mapping
DRIFT-MFP
Raw EV0 frames
Raw EV−frames
Fusion
Inference time tunable outputs
RGB HDR image
Tone-mapped 
sRGB image
DRIFT-TM
Deep Restoraon
Deep Tone-mapping
Tuning Inputs
ISP Fusion
RGB Restored 
Exposures
Figure 1. Overview of the proposed Drift Pipeline. In the first part of DRIFT, DRIFT-MFP performs deep restoration of the the multi-frame
raw data comprising of regular (EV0) and short (EV-) exposures and outputs single RGB restored frames for each of the two exposures.
The Fusion ISP then fuses the exposures together to form a single frame HDR RGB image. Finally, DRIFT-TM performs efficient tone-
mapping on the HDR RGB image to produce the final sRGB tone-mapped image. Our method allows for passing tuning inputs during
inference to adjust the appearance of the final output.
Abstract
Smartphone cameras have gained immense popularity with
the adoption of high-resolution and high-dynamic range
imaging. As a result, high-performance camera Image Sig-
nal Processors (ISPs) are crucial in generating high-quality
images for the end user while keeping computational costs
low. In this paper, we propose DRIFT (Deep Restoration,
ISP Fusion, and Tone-mapping): an efficient AI mobile
camera pipeline that generates high quality RGB images
from hand-held raw captures. The first stage of DRIFT is
a Multi-Frame Processing (MFP) network that is trained
using a adversarial perceptual loss to perform multi-frame
alignment, denoising, demosaicing, and super-resolution.
Then, the output of DRIFT-MFP is processed by a novel
deep-learning based tone-mapping (DRIFT-TM) solution
that allows for tone tunability, ensures tone-consistency
with a reference pipeline, and can be run efficiently for
high-resolution images on a mobile device. We show quali-
tative and quantitative comparisons against state-of-the-art
MFP and tone-mapping methods to demonstrate the effec-
tiveness of our approach.
1. Introduction
Improvements in mobile camera technology continue to
drive smartphone sales and have made convenient and
high-quality digital photography accessible to millions of
people[7]. The small size of mobile cameras, while offering
portability and convenience, also poses significant engineer-
ing challenges to producing high-quality photographs[7,
43]. Typically, mobile cameras are used in a handheld man-
ner, where the sensor captures noisy, raw frames in Bayer,
Tetra (2x2 neighbors share the same color), or Hexadeca
(4x4 neighbors share the same color) format.
The raw
frames are processed by the camera’s Image Signal Process-
ing (ISP) pipeline that fuse the raw frames, and apply a se-
quence of restoration and enhancements before delivering
the final image to the user’s gallery.
* Equal Contribution
1
arXiv:2604.03402v2  [eess.IV]  12 Apr 2026

## Page 2

Broadly, a multi-frame camera ISP may be functionally
divided into two stages. First, a Multi-Frame Processing
(MFP) system takes multiple noisy raw frames as input
and performs alignment, denoising, demosaicing, and op-
tionally, super-resolution, yielding a linear RGB image as
its output[38, 43].
Although handshake motion may in-
troduce motion blur to input frames, multiple frames from
a handheld capture contain additional information due to
the availability of different views of the same scene. As
a result, aligning and combining them offers benefits such
as improved detail recovery, super-resolution, and high
dynamic range.Camera imaging, especially high dynamic
range imaging, is able to capture a wide dynamic range from
real scenes. However, modern display devices and print me-
dia are limited in the dynamic range they can display. This
necessitates approaches that can map a high-dynamic-range
image into a low-dynamic image with desirable brightness,
contrast, and color suitable for display or print media. These
demands are met by the second stage of the ISP, which
is tone-mapping. Tone-mapping converts linear luminance
data from the output of MFP into visually appealing im-
ages suitable for displays with limited dynamic range[25].
By compressing the dynamic range, adjusting contrast and
clarity, modifying colors, and reducing haze, tone-mapping
aligns images with human visual perception.
In this paper, we propose DRIFT (Deep Restoration, ISP
Fusion, and Tone-mapping), a unified AI-driven camera
ISP solution that integrates multi-frame denoising, super-
resolution, and tone-mapping into a cohesive framework.
DRIFT-MFP and DRIFT-TM are intentionally presented to-
gether as a unified system because restoration artifacts often
dominate final perceptual quality after tone-mapping, and
tone-mapping design must account for restoration outputs,
HDR compression, and tiling behavior. Optimizing these
components independently leads to suboptimal results in
practice, as illustrated in Fig. 9.
1. Multi-Frame Denoising and Super-Resolution: We
propose a robust denoising and super-resolution network
(DRIFT-MFP) that learns to process multiple frames to
effectively suppress noise and improve detail. In order to
achieve this, we use an efficient architecture with a stabi-
lized GAN training objective using discriminator feature
matching.
2. Tone-mapping Integration: Our method seamlessly in-
tegrates tone-mapping with denoising to enhance the dy-
namic range and visual appeal of the final image. We
propose an AI based tone-mapping architecture (DRIFT-
TM) that ensures tone-consistency with a reference
pipeline as well as tunability of the tone-mapping op-
erator without retraining the AI model.
3. Efficiency and Scalability: The proposed approach is
designed to be computationally efficient, making it suit-
able for fast processing on mobile devices.
2. Related Work
2.1. Multi-Frame processing
Early work on handheld multi-frame image alignment and
denoising [38, 43] relied on classical, hand-designed meth-
ods to align multiple frames, remove outliers, and blend
them to achieve a denoised result.
Deep-learning based
methods can instead rely on priors learnt during training
to denoise the image more effectively. BIP-Net [9] used
deformable convolutions in its architecture to align multi-
ple frames to a base frame. Burstormer [10] introduced a
“reference-based feature enrichment” block. General pur-
pose architectures such as Restormer [49] and NAFNet [5]
have been proposed to solve a wide variety of tasks, in-
cluding image denoising and restoration. We chose to use
NAFNet as the core architecture for our work due to its ef-
ficiency as well as its strong performance on benchmarks.
NAFNets have seen wide acceptance, as evidenced by their
use by winning teams in the NTIRE 2025 challenges on raw
image restoration, super-resolution, and burst HDR [6, 23].
Surprisingly, we found that even without using the loss
functions proposed in this work, NAFNet outperforms cus-
tom architectures such as Burstormer and BIPNet on met-
rics. However, we do find that for images with significant
global motion, Restormer performs in-network registration
much better than NAFNET. This is expected as transformer
architectures have global receptive fields and can hence cor-
rect global motions better.
2.2. Loss Functions
Image restoration and super-resolution tasks typically use a
fidelity loss (Ldata) such as the L1 loss or the L2 loss that
encourages the network to produce images that are close to
the ground-truth in the pixel space. Prior work has demon-
strated the L1 loss produces sharper results than the L2
loss [15], hence we use it in this work.
When applied to image restoration tasks, conditional ad-
versarial training [16, 18] consists of two networks - the
generator (G) and the discriminator (D) - playing the fol-
lowing minmax game:
min
G max
D Ex,y [L (G (x) , y) + log D (G (x))] +
Ex,y [log (1 −D (G (x)))] ,
(1)
where x and y denote the input and ground-truth respec-
tively, and L denotes a “reconstruction loss” between the
generator’s output and the ground truth.
Perceptual losses [19] are based on an empirical observa-
tion that internal feature layers of a deep network (VGG16
or VGG19 [37]) trained to perform image classification
on ImageNet (a large image database) [8] encode high-
level perceptual and semantic information about images.
Building on the foundations of the VGG perceptual loss,
2

## Page 3

LPIPS [53] trained a linear weighting of deep feature ac-
tivation differences to predict the perceived differences be-
tween images, as determined by a user study. However, use
of this perceptual loss often results in artifacts [13, 22].
We posit that artifacts generated by perceptual losses
may be attributed, in part, to the domain gap between image
classification (which VGG was trained for) and the raw im-
age restoration task [31]. This domain gap may lead to arti-
facts. In addition, since the VGG network is frozen during
generator training, optimization with respect to LPIPS may
converge prematurely if the network’s output and ground-
truth induce similar activations in the pretrained VGG net-
work. Based on these hypotheses, instead use discriminator
feature matching [36, 40] for the first time in a raw multi-
frame image restoration task.
2.3. Tone-mapping
Tone-mapping is an essential component of a mobile im-
age processing pipeline that converts a high dynamic range
(HDR) linear image with high bit-depth into a lower dy-
namic range image that can be displayed on a commercial
device. [4, 7, 25].
Various classical tone-mapping operators have been pro-
posed in the literature [14, 27, 28, 30, 35]. Typically, tone-
mapping is performed as a sequential application of various
blocks relating to dynamic range compression, contrast en-
hancement, etc. In order to achieve the best tone-mapping
quality, it is important to run the various tone-mapping
blocks at full-resolution, high bit-depth, or more scales in
multi-scale decomposition based blocks.
This creates a
challenge in running high-fidelity tone-mapping pipelines
on mobile devices while balancing run-time and memory
requirements. With advances in deep learning, there has
been a growing interest in the development of tone-mapping
operations using deep learning [17, 45, 50] based on semi-
supervised [17, 39] and supervised learning [21, 34, 51, 52].
However, a fundamental challenge with existing deep learn-
ing (DL) based methods is the computational cost and lack
of options to tune different aspects of the tone such as local
contrast, brightness, and HDR region recovery [51, 52]. Ad-
ditionally, when input images are presented to these tone-
mapping operators in tiled form (e.g., to save memory in
high resolution imaging pipelines), they do not guarantee
consistent tone across different input tiles.
In this work, we solve these challenges by proposing a
novel deep network to perform tonemapping in an efficient
manner. The solution also allows for tunability after de-
ployment, and we incorporate global information into the
network that prevents it from generating tiling artifacts.
Figure 2. Overview of the training and inference pipelines for
DRIFT-MFP. During training, we model handshake motions using
homographies from real data and apply them to tripod captures
of corresponding short exposure and long exposure images with
equalized brightness.
Tunable AI Enhancement
Contrast
Fusion
TM Output
Lite Contrast :1
Exposure : 0
DRIFT AI TM Model
DRIFT: TM (Inference)
Metadata
TM input
Tuning Inputs
Modulate
Reference Tone
TM Output
Dynamic
Scales
…
Contrast:0
Fusion
Color Correcon
TM input
Metadata
CCM+
gamma
CCM+
gamma
CCM+
gamma
Exposure:N-1
Exposure:0
Contrast:1
Contrast:N-1
Contrast
Exposure:1
Modulate
CCM+
gamma
Lite Contrast :0
CCM+
gamma
Tone-map Lite
Fusion
Weight-maps
Contrast
Gain-Maps
Exposure :1
Loss
CCM+
gamma
CCM+
gamma
CCM+
gamma
Figure 3. Overview of the training and inference pipelines for
DRIFT-TM. We train DRIFT-TM using a computationally expen-
sive referenece tone-map. DRIFT-TM learns the residual enhance-
ments from a light-weight tonemap allowing more robust learning
as well as tunability by modulating the enhancements.
Low-res
Full Input
Full resolution Tile
ResBlock
Pool 2x
ResBlock
Up 2x
ResBlock
Metadata
MLP
ResBlock
Pool 2x
…
K Times
Metadata tensor
Global tensor
(No spatial 
dimension)
Concat
ResBlock
Pool 2x
Up 2x
MLP
Concat
Concat
…
N Times
Local Encoder
Decoder
Global Encoder
Combine
Metadata
Encoder
Pool 2x
ResBlock
Pool 2x
ResBlock
Pool 2x
ResBlock
ResBlock
Up 2x
ResBlock
Up 2x
ResBlock
Up 2x
ResBlock
Up 2x
ResBlock
Up 2x
ResBlock
ResBlock
Pool 2x
ResBlock
Pool 2x
ResBlock
ResBlock
Concatenation along multiple dimensions of a tensor
A multi-layer-perceptron block consisting on 
sequential linear layers, non-linearities
Residual block comprising sequential convolution, non-
linearity, normalization
Pooling layer
Upsampling layer
Figure 4. DRIFT Tone-map network architecture. We incorpo-
rate a local encoder that encodes a full-resolution image per tile,
a global encoder that encodes a low-resolution full image, and a
metadata encoder to encode capture metadata.
3.
Multi-Frame
Denoising
and
Super-
Resolution
3.1. Network Architecture
Inspired by their use in NTIRE 2025 challenges [6, 11], we
use a NAFNet [5] as the core multi-frame processing ar-
chitecture. The NAFNet was configured to accept 11 RGB
3

## Page 4

noisy frames (33 total channels) as inputs and output a sin-
gle RBG image. NAFNets are free of non-linear activa-
tion functions and use simple normalization and convolu-
tion layers, which make them highly suited for efficient on-
mobile implementation. For example, the deformable con-
volutions used by networks such as Burstormer are not na-
tively supported currently on Snapdragon NPUs [33], and
transformer blocks in networks such as Restormer are pro-
hibitively slow. To support super-resolution, all input low-
resolution RGB frames were upscaled using Bilinear inter-
polation before passing to the NAFNet. The same approach
was used with all other baseline networks discussed in Sec.
5.1. In this manner, the networks were adapted to super-
resolution without modifying their core architectures. For
adversarial training, we used a Patch-GAN discriminator
[18].
3.2. Dataset
We collected a dataset of 1300 paired input and ground truth
12MP images on a tripod using a Samsung Galaxy S24 Ul-
tra, following [1, 20, 26, 32, 44]. The inputs were captured
as 11 frames with exposure times and ISOs determined by
the camera’s autoexposure. The ground truth was created by
blending (averaging) and demosaicing 11 “long-exposure”
frames. The ISO of the long exposure images was fixed
at 50 and their exposure was automatically calculated such
that they matched the brightness of the input images. We
refer to them as “long exposure” since the low ISO value
typically necessitates a longer exposure time compared to
that of the inputs.
We then collected a dataset of 1200 11-frame handheld
captures and computed the global homographies between
each frame and the first (“reference”) frame following [20].
These homography matrices model real human hand-shake
motion, which is absent in tripod captures. By applying real
homographies on tripod captured data, we synthesize real-
istic hand-motion. Notably, while Khan et al. [20] sampled
homography matrices independently at random for each in-
put frame, we modeled temporal correlations in handshake
motion by sampling groups of 10 homographies from the
handheld capture set and applying them to the 10 non-
reference frames in each input burst. In this way we create
a dataset of noisy Bayer frames as inputs, and a clean RGB
image (aligned with the input reference frame) as ground
truth, with accurate sensor noise characteristics and simu-
lated handheld motion. In addition, for the super-resolution
task, input frames were bilinearly downscaled by a factor of
4× as in prior work [2].
3.3. Adversarial Perceptual Loss
Unlike a pretrained frozen VGG network, a discriminator
network continually adapts during training (due to the back-
propagated discriminator loss) to be more sensitive to dif-
ferences between the generator’s outputs and ground truth
images. Hence, unlike a pretrained classification network,
internal feature activations of the discriminator are expected
to be relevant to the restoration task at hand, and can be in-
troduced as a training objective to stabilize GAN training
and increase realism [36, 40]. Since post-activation features
σ(FDi) may be zeroed out (e.g. ReLU activations) or sup-
pressed (e.g. Sigmoid activations) to compress information
for subsequent network stages, and has been shown to be
less informative for image restoration tasks[41], we use the
difference between pre-activation features at each layer to
compute the loss metric, which we term the “Adversarial
Perceptual Loss” (APL).
LAP L =
N
X
i=1
∥FDi (G (x)) −FDi (y)∥1 ,
(2)
where FDi denotes the feature representation of the dis-
criminator D at stage i.
Hence, the overall optimization objective for the genera-
tor is
LG = Ldata + λ1LGAN + λ2LAP L.
(3)
3.4. Fusion
We capture an EV- frame with an exposure of 1/8th that
of the EV0 frames to enable HDR imaging. It is aligned
to the EV0 reference frame using homography estimation
[12]. We follow Mertens et al.[29] and [3] to fuse the re-
stored long-exposure RGB image with the short exposure
image. Any local-motion based mismatches between the
exposures are handled by a de-ghosting step.
4. Tone-mapping
We introduce a novel deep learning-based tone-mapping ar-
chitecture that ensures tone-consistency with a reference
pipeline, tunability, and efficient high-resolution process-
ing. Unlike conventional DL tone-mapping methods that
predict the final RGB image directly, our architecture pre-
dicts residual enhancements to a lightweight baseline tone-
map. This simplifies the network’s task and leverages func-
tional decomposition: the baseline handles global color and
exposure, while the network refines contrast and HDR de-
tails. Additionally, our method allows tunable enhancement
at inference time, making it suitable for mobile deployment.
The overall training and inference pipelines are illustrated
in Fig. 3.
4.1. Reference Tone-map
To achieve the desired characteristics in brightness, con-
trast, and color reproduction, we first built a fine-tuned com-
putationally complex non-DL reference tone-map pipeline.
This is shown in the bottom half of Fig. 3.
The refer-
ence tone-mapping pipeline utilizes synthetic exposure fu-
4

## Page 5

Figure 5. Denoising results across various scenes. For each scene (row), the columns correspond to: (a) The low-quality input image, (b)
BIPNet, (c) MPRNet (d)Burstormer, (e) Restormer (f) NAFNet (g) Our proposed method DRIFT-MFP, and (h) The Ground Truth (GT).
Our method consistently outperforms the baselines in terms of visual quality and fidelity to the GT.
Figure 6. 4x SR results across various scenes. NAFNET trained with LPIPS achieves the best FID score but produces artifacts as seen in
the second row while our method maintains fidelity to GT without generating unnatural artifacts.
sion [24, 28, 46] combined with various color, contrast, and
brightness adjustment blocks to create the individual expo-
sures. In addition, the method consists of blocks to adjust
contrast and brightness after exposure fusion.
4.2. Tone-map Lite
To enable efficient inference-time tonemapping, we use
“Tone-map Lite”, a non-DL algorithm that computes a
light-weight tone-map with a desired reference processing
order. Tone-map Lite is designed to be a light-weight ver-
sion of the reference tone-map that can match the subjective
“feel” of the reference tone-map in terms of approximate
brightness and color. Specifically, Tone-map Lite predicts
two tone-mapped images that approximately correspond to
the darkest and brightest frames generated in the reference
tone-map for exposure fusion.
The two outputs of Tone-map Lite, which correspond
to dark and bright synthesized exposures, may be denoted
by
 SY
0 , SC
0

and
 SY
1 , SC
1

respectively, where the super-
scripts (Y, C) denote the image in the luma and chroma
channels respectively.
4.3. Network Architecture
Fig. 4 describes the DRIFT-TM network architecture. The
network takes a linear HDR image as input and outputs fu-
sion weight and gain maps as outputs, which are used to
enhance the output of Tone-map Lite to match the reference
tone-map. Since tone-map computation depends both on lo-
cal and global image content, our architecture incorporates
separate encoders that capture global and local image fea-
tures. The global encoder processes a low-resolution ver-
sion of the full input image to generate global features. This
operation is performed once per image. The local encoder
may process the full-resolution image in tiles, since mem-
ory may be limited on mobile devices. This operation is per-
formed once for each tile. The global encoding allows us to
get global image information even for light-weight network
architectures with limited receptive field: this prevents tile-
to-tile tone inconsistency and improves robustness. The net-
work also inputs capture metadata that is processed through
a separate metadata encoder that is run once per a full-frame
image. Categorical metadata entries such as sensor/pipeline
type are encoded with one-hot encoding. Quantitative meta-
data values such as ISO, exposure-time are normalized be-
5

## Page 6

fore encoding. Since sensor type and capture lighting con-
ditions have a big impact on the noise levels and the desired
enhancement level in tone-map, this approach enables us to
train one network spanning various capture conditions and
sensors types.
4.4. Tunable Tone Enhancement
The weight and gain maps output by the network are mod-
ulated based on a tuning inputs to fine-tune the final output
as desired without retraining the network. The weight/gain
map outputs of the network are the Luma fusion weights:
W Y , the Chroma fusion weights: W C
0 , W C
1 , and the Luma
contrast gain-map: G.
Let Gϕ : [0, 1] →[0, 1] denote a lookup-table (LUT)
used to modulate fusion weights. By applying it on the
model’s output, modulated fusion weights are given by
˜
W Y = Gϕ (W Y ).
(4)
Similarly, let Hθ0 : [0, 1] →[0, 1] and Hθ1 : [0, 1] →
[0, 1] denote LUTs used to modulate the synthesized expo-
sures generated by Tone-map Lite. Hence, the modulated
exposures are given by
˜
SY
0 = Hθ0(SY
0 ),
(5)
˜
SY
1 = Hθ1(SY
1 ).
(6)
The output of fusion in YCbCr space is given by:
IY =
˜
W Y ⊙˜
SY
0 + (1 −
˜
W Y ) ⊙˜
SY
1 ,
(7)
IC = W C
0 ⊙SC
0 + W C
1 ⊙SC
1 ,
(8)
where IY and IC denote the image in the luma and chroma
channels respectively.
The final contrast-enhanced tone-
mapped image in YCbCr space is given by:
˜IY = IY ⊙˜G,
(9)
˜IC = IC
(10)
where ˜IY and ˜IC denote the image luma and chroma chan-
nels respectively, ⊙denotes a point-wise multiplication,
and ˜G denotes the modulated contrast gain-map given by
˜G = (1 −S) + S ⊙G,
(11)
where S denotes a point-wise strength map. The point-wise
strength-map can be increased for all pixels in order to in-
crease local contrast everywhere in the image or S can be
adjusted on certain parts of the image based on semantic
content. Finally, both outputs (IY , IC) and (˜IY , ˜IC) are
converted to the RGB domain images I, ˜I. The ability to
independently choose the LUTs Gϕ, Hθ0, and Hθ1, and
the strength map S at inference-time without retraining the
model enables tunable tonemapping in DRIFT-TM. We use
identity mappings as default initializations for the LUTs as
well as to obtain our results in the following section.
4.5. Loss Function
During training, we run the reference tone-map twice: once
with contrast enhancement blocks off and once with them
turned on. This gives us two different ground truth targets:
let us refer to them as y0 and y1 respectively. The loss is cal-
culated between the two ground truths and the two outputs
with and without contrast enhancement:
L =
X
t∈{L1,SSIM}
Lt
 I, y0
+ Lt(I, y1).
(12)
Minimizing the loss with the two ground truths y0 and y1
allow the network to effectively learn the orthogonal op-
erations of HDR-control/brightness-adjustment and local-
contrast adjustment.
As a consequence, modulating the
weight and gain maps using the tuning LUTs can specifi-
cally target HDR-control/brightness-adjustment and local-
contrast adjustment.
4.6. Dataset
We gathered 2000 handheld 12MP raw captures using Sam-
sung Galaxy S25 and S25 Ultra across various light levels.
Each raw frame was processed to generate an HDR linear
RGB image, which was then passed through the reference
tone-map pipeline to create input-ground-truth pairs. For
DRIFT-TM training, 512x512 patches were randomly ex-
tracted from the full 12MP images.
Method
LPIPS
FID
PSNR
SSIM
BIPNET [9]
0.09
11.68
36.32
0.97
Burstormer [10]
0.04
6.18
37.06
0.98
MPRNet [48]
0.08
12.40
36.76
0.97
Restormer [49]
0.05
8.49
36.36
0.97
NAFNet (L1)
0.10
29.00
35.48
0.90
NAFNet (L1+GAN)
0.15
45.42
34.01
0.88
NAFNet (L1+GAN+LPIPS)
0.04
6.230
37.55
0.97
DRIFT-MFP
0.05
10.734
37.49
0.97
Table 1. Quantitative Evaluation of Multi-frame Denoising
Method
LPIPS
FID
PSNR
SSIM
BIPNET [9]
0.16
21.91
34.79
0.94
FBANet [42]
0.19
21.60
32.05
0.94
Burstormer [10]
0.09
12.27
35.07
0.95
MPRNet [48]
0.13
21.53
35.19
0.95
Restormer [49]
0.12
16.28
35.25
0.95
NAFNet (L1)
0.11
17.82
37.75
0.96
NAFNet (L1+GAN)
0.11
17.42
37.83
0.96
NAFNet (L1+GAN+LPIPS)
0.07
8.00
37.00
0.95
DRIFT-MFP
0.10
20.84
36.22
0.94
Table 2. Evaluation of Multi-frame 4x Super-Resolution
6

## Page 7

NAFNET
Same
DRIFT-MFP
User Preference
28.2%
8.8%
63.0%
Table 3.
Results of user study on DRIFT-MFP denoising and
super-resolution
5. Results
5.1. Multi-Frame Denoising and Super-Resolution
We compare our method against prior art on multi-frame
denoising and super-resolution in Tab. 1 and Tab. 2 on a
held-out test set of 150 12MP images. For both tasks, we
retrained all baseline networks on the same training dataset
as DRIFT-MFP for a fair comparison. Qualitative compar-
ison between our method and several baselines is shown in
Fig. 5 and Fig. 6. The NAFNet results shown in the Figures
correspond to the network trained using GAN and LPIPS
losses. As shown, particularly in Fig. Fig. 6 (g), we find that
the LPIPS loss term creates a characteristic grid-like pattern
artifact which boosts its FID and PSNR scores, but is visu-
ally unpleasant. Another example is shown in the supple-
mentary material. In order to validate this, we conducted a
user study on 60 random crops of images from the test set of
the multi-frame denoising and super-resolution task, since it
is a super-set of the two DRIFT-MFP tasks discussed here.
Eleven image quality experts participated in the user study.
A majority of responses favored DRIFT-MFP, and the gen-
eral feedback on the study was that the grid-like pattern can
appear as detail when masked by high-texture regions, but
can be very distracting on flat areas. Results of the user
study are shown in Tab. 3.
5.2. Tone Mapping
5.2.1. Non-Reference Comparison
In this section we compare our method against other
state-of-the art methods in tone-mapping that have been
pre-trained:
IQATM [17], Self-TMO [39], and TMO-
GAN [52]. Since Self-TMO [39] and TMO-GAN [52] were
not able to run on our hardware on the full 12MP resolution
images, we implemented a 4x4 tiling processing with 50
pixels overlap regions. In Fig. 7 we evaluated the methods
using the TMQI [47] Tone Mapped Image Quality Index
which provides an overall quality index, TMQI-Q, a struc-
tural fidelity index, TMQI-S, and a statistical naturalness
index, TMQI-N. Fig. 7 shows qualitative results of each
method, while Tab. 5 shows quantitative metrics.
From
this analysis, we observe that DRIFT-TM and the refer-
ence tonemap (which provides ground-truth) achieve high-
est subjective quality.
5.2.2. Reference comparisons
In Tab. 5, we compare DRIFT-TM and state-of-the-art deep-
learning (DL) tone-mapping methods in their ability to
IQATM
Self-TMO
TMO-GAN
DRIFT-TM
GT
Figure 7. Non-reference tone-mapping methods comparisons. Our
method consistently outperforms the other ones in visual quality.
LLF-LUT
TMO-GAN
DRIFT-TM
GT
Figure 8. Visual comparison with state-of-the-art supervised learn-
ing based tone-mapping methods (top: image, bottom: difference
map from GT). The results indicate that the both LLF-LUT and
TMO-GAN have an inferior ability to match the tone-mapping op-
eration to the GT compared to our proposed method.
Method
TMQI-Q
TMQI-S
TMQI-N
IQATM [17]
0.805
0.713
0.330
Self-TMO [39]
0.759
0.725
0.091
TMO-GAN [52]
0.801
0.757
0.253
DRIFT-TM
0.845
0.791
0.421
GT
0.847
0.792
0.432
Table 4. Quantitative results of the non-reference comparison ex-
periments with the TMQI metric.
match the reference tone-map. All methods were trained
on the same dataset to match the reference tone-map out-
put and evaluated on a held-out test set of 100 images. The
evaluation metric was the similarity with the GT/reference
tone-map in terms of PSNR and SSIM. Sec. 5.2.3 shows the
quantitative metrics for each method: DRIFT-TM shows su-
perior values in both PSNR and SSIM metrics indicating it
can learn to match the reference in a more robust manner.
Qualitative comparisons are illustrated in Fig. 8.
7

## Page 8

Method
PSNR
SSIM
LLF-LUT ([51])
30.89
0.95
TMO-GAN ([52])
30.83
0.96
DRIFT-TM (w/o maps)
34.06
0.98
DRIFT-TM (w/o global and meta)
39.66
0.99
DRIFT-TM (w/o meta)
40.43
0.99
DRIFT-TM
40.59
0.99
Table 5. Quantitative results comparing the prior methods with our
proposed method and its ablation study variations.
DRIFT-MFP+TM w/o codesign
DRIFT-MFP+TM w/ codesign
Figure 9. Illustration showing the value of co-designing DRIFT-
MFP and DRIFT-TM. Co-designing allows us to adjust the
contrast-enhancement and rendering strengths based on the noise
levels in the input and DRIFT-MFP output resulting in reduced
noise and artifact enhancement in the sky regions as shown.
5.2.3. Ablation Study
We conducted an ablation study to evaluate the impact of
individual components in our method, as detailed in Sec. 4.
We highlight improvements from (a) residual learning (b)
using a global image information, and (c) encoding image
metadata. Results are presented in Tab. 5 and Fig. 10 with
ablations labeled as w/o maps, w/o global and meta, and w/o
meta data. Removing each feature individually, we demon-
strating that all three components enhance the final image
quality of DRIFT-TM. In addition, in Fig. 11, we show the
effect of incorrect meta-data during inference.
5.2.4. Tunability
As outlined in Sec. 4, our method enables fine-tuning of the
final output using the same trained model. This is demon-
strated by adjusting tuning inputs to control contrast and
HDR effects, with an example shown in Fig. 12. Further de-
tails on tunable tone enhancement are provided in Sec. 4.4.
5.3. Mobile Device Inference
The NAFNet architecture used by DRIFT-MFP processes
an 11-frame 12-MP resolution burst in 3.2 seconds on the
Neural Processing Unit (NPU) of a Snapdragon Qualcomm
8 Elite chipset. The EV−anlaysis happens in parallel on
the CPU. DRIFT-Tonemap runs in 0.5 s. Since the tone-
map-lite and tunable enhancement computation happens on
a CPU, it runs in parallel with the tone-map network (which
runs on NPU), with only the last tile compute observable.
DRIFT-TM w/o maps
DRIFT-TM w/o global and meta
DRIFT-TM w/o meta data
DRIFT-TM
GT
DRIFT-TM w/o maps
DRIFT-TM w/o global and meta
DRIFT-TM w/o meta data
DRIFT-TM
GT
Figure 10.
Visual comparison for ablation study (top: image,
bottom: difference map from GT). While the complete proposed
method, DRIFT-TM, produces a visual match to the GT, the abla-
tions show progressively more deviation such as tiling artifacts in
”DRIFT w/o global and meta” as well as large color deviations in
”DRIFT w/o maps”.
DRIFT-TM meta low
DRIFT-TM meta high
DRIFT-TM
GT
Figure 11. Visual comparison showing incorrect metadata at infer-
ence: Top (image), bottom (GT difference map). ”Meta low/high”
denote DRIFT-TM inference with altered ISO/exposure. Incor-
rect metadata is non-catastrophic, but accurate metadata improves
tone-mapping precision.
DRIFT-TM: Low contrast
DRIFT-TM: Medium contrast DRIFT-TM: High contrast
DRIFT-TM: Low HDR
DRIFT-TM: Medium HDR
DRIFT-TM: High HDR
Figure 12. Illustration of our method’s tunability: left shows con-
trast adjustment; right shows HDR effect adjustment.
6. Conclusion
We present a novel end-to-end pipeline of deep learning-
based blocks for image restoration,
super-resolution,
and tone-mapping that runs in less than 4s on a mobile
device.
Our efficient DRIFT-MFP restoration method
identified and solved key shortcomings in the use of
perceptual losses and was preferred in a user study. Our
DRIFT-TM tone-map algorithm mimics a computation-
ally complex algorithm while retaining key benefits of
non-DL methods such as tunability and tile consistency.
8

## Page 9

References
[1] Josue Anaya and Adrian Barbu. Renoir – a dataset for real
low-light image noise reduction. Journal of Visual Commu-
nication and Image Representation, 51:144–154, 2018. 4
[2] Goutam Bhat, Martin Danelljan, Luc Van Gool, and Radu
Timofte.
Deep burst super-resolution.
In Proceedings of
the IEEE/CVF Conference on Computer Vision and Pattern
Recognition (CVPR), pages 9209–9218, 2021. 4
[3] Peter J Burt and Edward H Adelson. A multiresolution spline
with application to image mosaics. ACM Transactions on
Graphics (ToG), 2(4):217–236, 1983. 4
[4] Xim Cerda-Company, C Alejandro Parraga, and Xavier
Otazu. Which tone-mapping operator is the best? a com-
parative study of perceptual quality. Journal of the Optical
Society of America A, 35(4):626–638, 2018. 3
[5] Liangyu Chen, Xiaojie Chu, Xiangyu Zhang, and Jian Sun.
Simple Baselines for Image Restoration. In Computer Vision
– ECCV 2022, pages 17–33. Springer Nature Switzerland,
Cham, 2022. Series Title: Lecture Notes in Computer Sci-
ence. 2, 3
[6] Marcos Conde et al.
Ntire 2025 challenge on raw im-
age restoration and super-resolution. In Proceedings of the
Computer Vision and Pattern Recognition Conference, pages
1148–1171, 2025. 2, 3
[7] Mauricio Delbracio, Damien Kelly, Michael S Brown, and
Peyman Milanfar.
Mobile computational photography: A
tour. Annual review of vision science, 7(1):571–604, 2021.
1, 3
[8] Jia Deng, Wei Dong, Richard Socher, Li-Jia Li, Kai Li,
and Li Fei-Fei. Imagenet: A large-scale hierarchical image
database. In 2009 IEEE Conference on Computer Vision and
Pattern Recognition, pages 248–255, 2009. 2
[9] Akshay Dudhane, Syed Waqas Zamir, Salman Khan, Fa-
had Shahbaz Khan, and Ming-Hsuan Yang.
Burst image
restoration and enhancement. In Proceedings of the ieee/cvf
Conference on Computer Vision and Pattern Recognition,
pages 5759–5768, 2022. 2, 6
[10] Akshay Dudhane, Syed Waqas Zamir, Salman Khan, Fa-
had Shahbaz Khan, and Ming-Hsuan Yang.
Burstormer:
Burst image restoration and enhancement transformer.
In
2023 IEEE/CVF Conference on Computer Vision and Pat-
tern Recognition (CVPR), pages 5703–5712. IEEE, 2023. 2,
6
[11] Egor Ershov et al. Ntire 2025 challenge on night photogra-
phy rendering. In 2025 IEEE/CVF Conference on Computer
Vision and Pattern Recognition Workshops (CVPRW), pages
1505–1515, 2025. 3
[12] Martin A Fischler and Robert C Bolles.
Random sample
consensus: a paradigm for model fitting with applications to
image analysis and automated cartography. Communications
of the ACM, 24(6):381–395, 1981. 4
[13] Zhichao Fu, Yingbin Zheng, Tianlong Ma, Hao Ye, Jing
Yang, and Liang He. Edge-aware deep image deblurring.
Neurocomputing, 502:37–47, 2022. 3
[14] Eduardo S. L. Gastal and Manuel M. Oliveira.
Domain
transform for edge-aware image and video processing. ACM
Trans. Graph., 30(4), 2011. 3
[15] Ian Goodfellow. Deep learning, 2016. 2
[16] Ian J Goodfellow, Jean Pouget-Abadie, Mehdi Mirza, Bing
Xu, David Warde-Farley, Sherjil Ozair, Aaron Courville, and
Yoshua Bengio. Generative adversarial nets. Advances in
neural information processing systems, 27, 2014. 2
[17] Cheng Guo and Xiuhua Jiang. Deep tone-mapping opera-
tor using image quality assessment inspired semi-supervised
learning. IEEE Access, 9:73873–73889, 2021. 3, 7
[18] Phillip Isola, Jun-Yan Zhu, Tinghui Zhou, and Alexei A
Efros. Image-to-image translation with conditional adver-
sarial networks. In Proceedings of the IEEE conference on
computer vision and pattern recognition, pages 1125–1134,
2017. 2, 4
[19] Justin Johnson, Alexandre Alahi, and Li Fei-Fei. Perceptual
losses for real-time style transfer and super-resolution. In
European conference on computer vision, pages 694–711.
Springer, 2016. 2
[20] Fadeel Sher Khan, Joshua Ebenezer, Hamid Sheikh, and
Seok-Jun Lee. Mfsr-gan: Multi-frame super-resolution with
handheld motion modeling. In Proceedings of the Computer
Vision and Pattern Recognition Conference, pages 800–809,
2025. 4
[21] Yuma Kinoshita and Hitoshi Kiya. Convolutional neural net-
works considering local and global features for image en-
hancement. In 2019 IEEE International Conference on Im-
age Processing (ICIP), pages 2110–2114. IEEE, 2019. 3
[22] Patrick Krawczyk, Marvin Gaertner, Andreas Jansche, Timo
Bernthaler, and Gerhard Schneider. Artifact generation when
using perceptual loss for image deblurring. TechRxiv, 2023.
3
[23] Sangmin Lee et al. Ntire 2025 challenge on efficient burst
hdr and restoration: Datasets, methods, and results. In Pro-
ceedings of the Computer Vision and Pattern Recognition
Conference, pages 1002–1017, 2025. 2
[24] Ru Li, Shuaicheng Liu, Guanghui Liu, and Bing Zeng. Hy-
brid synthesis for exposure fusion from hand-held camera
inputs. In 2019 IEEE International Conference on Image
Processing (ICIP), pages 4639–4643. IEEE, 2019. 5
[25] Kede Ma, Hojatollah Yeganeh, Kai Zeng, and Zhou Wang.
High dynamic range image compression by optimizing tone
mapped image quality index. IEEE Transactions on Image
Processing, 24(10):3086–3097, 2015. 2, 3
[26] Pavan C Madhusudana, Jing Li, Zeeshan Nadir, Hamid R
Sheikh, and Seok-Jun Lee.
Mobile aware denoiser net-
work (madnet) for quad bayer images. In Proceedings of
the IEEE/CVF Conference on Computer Vision and Pattern
Recognition, pages 44–52, 2024. 4
[27] Rafał Mantiuk, Scott Daly, and Louis Kerofsky.
Display
adaptive tone mapping.
ACM Trans. Graph., 27(3):1–10,
2008. 3
[28] Tom Mertens, Jan Kautz, and Frank Van Reeth. Exposure
fusion. In 15th Pacific Conference on Computer Graphics
and Applications (PG’07), pages 382–390. IEEE, 2007. 3, 5
[29] Tom Mertens, Jan Kautz, and Frank Van Reeth. Exposure
fusion: A simple and practical alternative to high dynamic
range photography. In Computer graphics forum, pages 161–
171. Wiley Online Library, 2009. 4
9

## Page 10

[30] Josselin Petit and Rafał K Mantiuk. Assessment of video
tone-mapping:
Are cameras’ s-shaped tone-curves good
enough? Journal of Visual Communication and Image Rep-
resentation, 24(7):1020–1030, 2013. 3
[31] Gustav
Grund
Pihlgren,
Konstantina
Nikolaidou,
Prakash
Chandra
Chhipa,
Nosheen
Abid,
Rajkumar
Saini, Fredrik Sandin, and Marcus Liwicki. A systematic
performance analysis of deep perceptual loss networks:
Breaking transfer learning conventions.
arXiv preprint
arXiv:2302.04032, 2023. 3
[32] Nikolay Ponomarenko, Lina Jin, Oleg Ieremeiev, Vladimir
Lukin, Karen Egiazarian, Jaakko Astola, Benoit Vozel,
Kacem Chehdi, Marco Carli, Federica Battisti, and C.-C.
Jay Kuo. Image database TID2013: Peculiarities, results and
perspectives. Signal Processing: Image Communication, 30:
57–77, 2015. 4
[33] Qualcomm.
Qualcomm
AI
Runtime
SDK.
https : / / docs . qualcomm . com / bundle /
publicresource / topics / 80 -
63442 -
10/SNPE_general_revision_history.html,,
2025. Accessed: 2025-11-13. 4
[34] Aakanksha Rana, Praveer Singh, Giuseppe Valenzise, Fred-
eric Dufaux, Nikos Komodakis, and Aljosa Smolic. Deep
tone mapping operator for high dynamic range images. IEEE
Transactions on Image Processing, 29:1285–1298, 2019. 3
[35] Erik Reinhard. High dynamic range imaging. In Computer
Vision: A Reference Guide, pages 558–563. Springer, 2021.
3
[36] Tim Salimans, Ian Goodfellow, Wojciech Zaremba, Vicki
Cheung, Alec Radford, and Xi Chen. Improved techniques
for training gans. Advances in neural information processing
systems, 29, 2016. 3, 4
[37] Karen Simonyan and Andrew Zisserman. Very deep convo-
lutional networks for large-scale image recognition. arXiv
preprint arXiv:1409.1556, 2014. 2
[38] Marius Tico. Multi-frame image denoising and stabilization.
In 2008 16th European Signal Processing Conference, pages
1–4. IEEE, 2008. 2
[39] Chao
Wang,
Bin
Chen,
Hans-Peter
Seidel,
Karol
Myszkowski, and Ana Serrano. Learning a self-supervised
tone mapping operator via feature contrast masking loss.
In Computer Graphics Forum, pages 71–84. Wiley Online
Library, 2022. 3, 7
[40] Ting-Chun Wang, Ming-Yu Liu, Jun-Yan Zhu, Andrew Tao,
Jan Kautz, and Bryan Catanzaro. High-resolution image syn-
thesis and semantic manipulation with conditional gans. In
2018 IEEE/CVF Conference on Computer Vision and Pat-
tern Recognition, pages 8798–8807, 2018. 3, 4
[41] Xintao Wang, Ke Yu, Shixiang Wu, Jinjin Gu, Yihao Liu,
Chao Dong, Yu Qiao, and Chen Change Loy. Esrgan: En-
hanced super-resolution generative adversarial networks. In
Proceedings of the European conference on computer vision
(ECCV) workshops, pages 0–0, 2018. 4
[42] Pengxu Wei, Yujing Sun, Xingbei Guo, Chang Liu, Guanbin
Li, Jie Chen, Xiangyang Ji, and Liang Lin. Towards real-
world burst image super-resolution: Benchmark and method.
In Proceedings of the IEEE/CVF International Conference
on Computer Vision, pages 13233–13242, 2023. 6
[43] Bartlomiej Wronski, Ignacio Garcia-Dorado, Manfred Ernst,
Damien Kelly, Michael Krainin, Chia-Kai Liang, Marc
Levoy, and Peyman Milanfar. Handheld multi-frame super-
resolution. ACM Transactions on Graphics (ToG), 38(4):1–
18, 2019. 1, 2
[44] Fang Xu, Jinghong Liu, Yueming Song, Hui Sun, and Xuan
Wang. Multi-Exposure Image Fusion Techniques: A Com-
prehensive Review. Remote Sensing, 14(3):771, 2022. Num-
ber: 3 Publisher: Multidisciplinary Digital Publishing Insti-
tute. 4
[45] Qirui Yang, Yinbo Li, Yihao Liu, Peng-Tao Jiang, Fangpu
Zhang, Qihua Cheng, Huanjing Yue, and Jingyu Yang.
Learning differential pyramid representation for tone map-
ping. arXiv preprint arXiv:2412.01463, 2024. 3
[46] Xuejie Yang, Huamiao Zheng, and Yonggang Su. High dy-
namic range image tone mapping based on variational image
decomposition and color correction. Optics & Laser Tech-
nology, 181:111873, 2025. 5
[47] Hojatollah Yeganeh and Zhou Wang. Objective quality as-
sessment of tone-mapped images. IEEE Transactions on Im-
age Processing, 22(2):657–667, 2013. 7
[48] Syed Waqas Zamir, Aditya Arora, Salman Khan, Munawar
Hayat, Fahad Shahbaz Khan, Ming-Hsuan Yang, and Ling
Shao. Multi-stage progressive image restoration. In Pro-
ceedings of the IEEE/CVF Conference on Computer Vision
and Pattern Recognition (CVPR), pages 14821–14831, 2021.
6
[49] Syed Waqas Zamir, Aditya Arora, Salman Khan, Mu-
nawar Hayat, Fahad Shahbaz Khan, and Ming-Hsuan Yang.
Restormer: Efficient transformer for high-resolution image
restoration.
In Proceedings of the IEEE/CVF Conference
on Computer Vision and Pattern Recognition (CVPR), pages
5728–5739, 2022. 2, 6
[50] Feng Zhang, Ming Tian, Zhiqiang Li, Bin Xu, Qingbo Lu,
Changxin Gao, and Nong Sang.
Lookup table meets lo-
cal laplacian filter: pyramid reconstruction network for tone
mapping. Advances in Neural Information Processing Sys-
tems, 36:57558–57569, 2023. 3
[51] Feng Zhang, Haoyou Deng, Zhiqiang Li, Lida Li, Bin Xu,
Qingbo Lu, Zisheng Cao, Minchen Wei, Changxin Gao,
Nong Sang, et al.
High-resolution photo enhancement in
real-time: A laplacian pyramid network. IEEE Transactions
on Pattern Analysis and Machine Intelligence, 2025. 3, 8
[52] Junbin Zhang,
Yixiao Wang,
Hamidreza Tohidypour,
Mahsa T Pourazad, and Panos Nasiopoulos. A generative
adversarial network based tone mapping operator for 4k hdr
images.
In 2023 international conference on computing,
networking and communications (ICNC), pages 473–477.
IEEE, 2023. 3, 7, 8
[53] Richard Zhang, Phillip Isola, Alexei A Efros, Eli Shecht-
man, and Oliver Wang. The unreasonable effectiveness of
deep features as a perceptual metric. In Proceedings of the
IEEE conference on computer vision and pattern recogni-
tion, pages 586–595, 2018. 3
10
