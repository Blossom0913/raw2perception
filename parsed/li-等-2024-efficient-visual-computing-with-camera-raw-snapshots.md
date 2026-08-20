<!-- parsed from: Li 等 - 2024 - Efficient Visual Computing with Camera RAW Snapshots.pdf -->
<!-- pages: 33 -->

## Page 1

1
Efficient Visual Computing with Camera RAW
Snapshots
Zhihao Li, Ming Lu, Xu Zhang, Xin Feng, M. Salman Asif, and Zhan Ma
Abstract—Conventional cameras capture image irradiance (RAW) on a sensor and convert it to RGB images using an image signal
processor (ISP). The images can then be used for photography or visual computing tasks in a variety of applications, such as public
safety surveillance and autonomous driving. One can argue that since RAW images contain all the captured information, the conversion
of RAW to RGB using an ISP is not necessary for visual computing. In this paper, we propose a novel ρ-Vision framework to perform
high-level semantic understanding and low-level compression using RAW images without the ISP subsystem used for decades.
Considering the scarcity of available RAW image datasets, we first develop an unpaired CycleR2R network based on unsupervised
CycleGAN to train modular unrolled ISP and inverse ISP (invISP) models using unpaired RAW and RGB images. We can then flexibly
generate simulated RAW images (simRAW) using any existing RGB image dataset and finetune different models originally trained in
the RGB domain to process real-world camera RAW images. We demonstrate object detection and image compression capabilities in
RAW-domain using RAW-domain YOLOv3 and RAW image compressor (RIC) on camera snapshots. Quantitative results reveal that
RAW-domain task inference provides better detection accuracy and compression efficiency compared to that in the RGB domain.
Furthermore, the proposed ρ-Vision generalizes across various camera sensors and different task-specific models. An added benefit of
employing the ρ-Vision is the elimination of the need for ISP, leading to potential reductions in computations and processing times.
Index Terms—Camera RAW, RAW-domain Object Detection, RAW Image Compression
✦
1
INTRODUCTION
C
ONVENTIONAL cameras capture visual information in a
scene and present it in the RGB (or equivalent YCbCr)
format for subsequent visual computing (e.g., semantic un-
derstanding and communication). This pipeline is prevalent
in a variety of applications [1]–[3], such as smart communi-
ties [4], and surveillance systems [5]. For instance, instanta-
neous RGB snapshots enable the detection of driving lanes
or pedestrians in advanced driver assistance systems [6] to
improve road safety and risk prevention.
The camera sensor and image signal processor (ISP) are
tightly coupled for traditional RGB-Vision, as illustrated in
Fig. 1a. First, a CMOS or CCD sensor records color pixels in
a Bayer pattern as a RAW image. Then, an ISP converts the
RAW image to RGB representation through a series of linear
and nonlinear steps (e.g., demosaicing, white balance, expo-
sure control, gamma correction, and JPEG compression) [7].
The compressed RGB images are then processed for various
This paper is supported in part by the National Natural Science Foundation
of China (62022038, U20A20184, 62171174), the Key project of Natural
Science Foundation of Chongqing, China under Grant No.CSTB2022NSCQ-
MSX0493, Chongqing Technology Innovation and Application Development
under Grant No.cstc2021jscx-dxwtBX0018. (Corresponding authors: Z. Ma
and X. Feng.)
Z. Li, M. Lu, and Z. Ma are with the School of Electronic Science
and Engineering, Nanjing University, Nanjing, Jiangsu, China. M. Lu
is also with the Interdisciplinary Research Center for Future Intelligent
Chips (Chip-X), Nanjing University, Suzhou, Jiangsu, China. E-mails: lizhi-
hao6@smail.nju.edu.cn, {minglu, mazhan}@nju.edu.cn
X. Zhang is with the University of Leeds, Leeds LS2 9JT, United Kingdom.
Email: x.zhang15@leeds.ac.uk
X. Feng is with the Chongqing University of Technology, Chongqing, China.
Email: xfeng@cqut.edu.cn
M. S. Asif is with the University of California Riverside, CA 92521. Email:
sasif@ece.ucr.edu
vision tasks and potentially stored for archival or review
purposes.
The classic RGB-Vision pipeline used in cameras for
decades has significant redundancies. As for the surveil-
lance video usage reported by leading video hosting firms,
less than 1 % of recorded videos are reviewed by human
subjects [8]. The transformation process of the ISP is not just
resource-intensive with additional hundreds of mW power
consumption [9]—but also introduces additional processing
delays. These delays are particularly detrimental in latency-
sensitive applications, such as autonomous vehicles. More-
over, domain discrepancy is inevitable if we train and test
models using RGB images generated from different ISPs,
adversely affecting the inference accuracy1.
This raises a
question why do we need the ISP to convert RAW images to the
human-perceivable RGB format?
In this work, we present a ρ-Vision framework2 to exe-
cute both high-level and low-level tasks directly on camera
RAW images. The key steps of ρ-Vision pipeline are illus-
trated in Fig. 1b. As an increasing number of artificial intel-
ligence (AI) chips are installed on cameras [10], it is feasible
to utilize in-camera AI chips for RAW image processing in
various tasks.
One fundamental challenge in developing models for
RAW-domain visual computing is the lack sufficient RAW
images and task-associated label annotations to train robust RAW-
domain models, since existing models are mainly developed
for the RGB domain, large-scale, publicly accessible datasets
consisting of RGB images (e.g., ImageNet [11]). On the other
1. Due to the space limitation, more details about this real-world
experiment using commodity hardware are provided in the supple-
mentary material.
2. Greek letter ρ represents the “RAW” for similar pronunciation.
arXiv:2212.07778v2  [cs.CV]  25 Jan 2024

## Page 2

2
AI Engine
Image Signal Processing (ISP)
Linear & 
Non-Linear
Transformations
car 0.6
J
P
E
G
J
P
E
G
Compressed
Bitstream
Object Detection
(a) Traditional RGB-Vision pipeline
AI Engine
car 0.6
Channel
Rearrange
Compressed
Bitstream
Sensor RAW
RGB
Rearranged
RAW
Neural 
Network
Legend
Object Detection
(b) The proposed ρ-Vision framework
Fig. 1: Cameras for visual computing tasks. (a) Traditional RGB-Vision framework (with in-camera ISP) executes tasks
with RGB images; (b) Proposed ρ-Vision framework (without conventional ISP) executes with RAW images directly.
hand, directly applying pre-trained RGB-domain models to
RAW images can lead to catastrophic performance degrada-
tion (see Table 2).
To address the challenges posed by dataset limitations,
we developed the Unpaired CycleR2R model. This model
leverages existing RGB images to generate simulated RAW
(simRAW) images. These simRAW images are produced
using inverse ISP (invISP) methods, with which fine-tuning
the existing RGB-domain models for RAW-domain tasks
with uncompromised performance is assured. Training the
Unpaired CycleR2R does not require paired RGB and RAW
images. Instead, we can use the existing large-scale RGB
dataset (e.g., 100,000 samples) and a much smaller RAW
dataset (e.g., 7,000 images) to fulfill the purpose. This is par-
ticularly valuable given the challenges and high costs of ac-
quiring a large-scale RAW image dataset (samples and label
annotations). The Unpaired CycleR2R not only transforms
the existing RGB dataset to its RAW-domain counterpart but
also allows us to reuse its labels for subsequent task models
directly, completely avoiding the tedious and expensive
labeling. We then run a RAW-domain YOLOv3 to process
RAW images, reporting better detection accuracy than the
corresponding RGB-domain YOLOv3 used in several ap-
plications [12]. We also extend a variational autoencoder
(VAE) based lossy/lossless RAW Image Compressor (RIC)
from the TinyLIC [13] for RAW image compression. The
resulting model shows superior performance to commercial
approaches in both lossy and lossless modes.
This paper makes the following contributions:
1) Unpaired CycleR2R for conversion between RAW and
RGB images. We train a CycleGAN to train an ISP for
RAW-to-RGB and an invISP for RGB-to-RAW transfor-
mation (R2R) using unpaired RGB and RAW images. Un-
supervised learning using unpaired samples makes our
approach much more accessible for practical implemen-
tation. In contrast, existing solutions (e.g., CycleISP [14],
CIE-XYZ Net [15], and MBISPLD [16]) are supervised
models that require paired RAW and RGB images (from
the same camera model).
• Instead of training a generic deep network for ISP and
invISP, we apply the modular unrolling to mimic func-
tional steps in ISP and invISP subsystems, to which
each step is motivated by imaging physics.
• Since the same scene can be mapped into the different
RAW samples by setting different brightness and color
temperature levels, we characterize the probabilistic
distribution of the illumination instead of using a fixed
setting to best represent the practical conditions for the
modeling of invISP/ISP.
2) RAW-domain models (in principle) can be obtained by
retraining corresponding RGB-domain models using the
simRAW images generated using the proposed invISP.
Such domain adaptation approaches [17]–[19] need to be
separately engineered for each individual task.
• In our experiments, we demonstrate that YOLOv3
and RIC finetuned using simRAW samples provide
outstanding performance for object detection and im-
age compression in the RAW domain. We can consis-
tently enhance their performance by further finetuning
simRAW-tuned models with limited real RAW images
from various camera models. Such a lightweight, few-
shot fine-tuning method generalizes our method for
camera-specific RAW-domain processing, which is at-
tractive for practitioners.
• To encourage the reproducible research, a labeled Mul-
tiRAW dataset that contains >7k RAW images ac-
quired using multiple camera sensors is made publicly
accessible for RAW-domain processing.
2
RELATED WORK
This section briefly reviews relevant approaches for camera
ISP, RAW image processing, and simRAW generation.
2.1
Camera ISP
Modern ISP converts sensor RAW data to RGB images using
a series of computations, as shown in Fig. 1a. First, linear
transformations, including demosaicing, white balance es-
timation, brightness adjustment, and color correction, are
applied to map native RAW input to an intermediate format
conforming to the CIE 1931 XYZ color space [20]. Subse-
quently, a sequence of nonlinear transformations translates
the image from XYZ to RGB color space. Typical nonlinear
operations include gamma correction and local transfor-
mations (e.g., denoising, sharpening, local tone mapping).
Then, a JPEG encoder is used to compress the RGB images
for storage or transmission. The entire processing pipeline of
such ISP subsystems is widely used in commodity cameras.
A white paper on the ISP system can be found here [21]. To
summarize, the ISP mainly converts sensor RAW samples to
human-perceivable RGB images, which induces redundant
computations, as discussed earlier.
2.2
RAW Image Processing
Although most image processing algorithms have been de-
veloped for RGB images, recent explorations on RAW im-
ages have revealed superior performance for various tasks

## Page 3

3
(e.g., denoising, deblurring) [14], [16], [22]. For instance,
Brooks et al. [23] applied the UPI, Zamir et al. [14] proposed
a CycleISP, Conde et al. [16] developed a learned dictionary-
based model to convert an RGB image to its RAW format
for denoising.
One challenge with processing RAW images is their
strong dependence on specific sensors and devices, which
makes the aforementioned methods difficult to generalize
to multiple sensors. Afifi et al. [15] suggested processing
images in device-independent CIE XYZ format that could
be easily mapped from the sensor-specific RAW image via
a colorimetric conversion. They not only reported perfor-
mance improvement for various low-level tasks (e.g., de-
noising, deblurring, and defocusing) but also demonstrated
the model generalization without requiring per-sensor su-
pervision.
Existing works mainly focus on the low-level process-
ing of RAW images. In this paper, we explore high-level
semantic understanding tasks (e.g., object detection and
segmentation). We also investigate low-level RAW image
compression (RIC) for two reasons: 1) RIC is a commodity
feature vastly used in cameras to ensure efficient storage and
exchange of image snapshots; 2) the studies of denoising
and deblurring in [14]–[16], [23] can be easily extended in
our framework. To the best of our knowledge, this work,
together with our earlier work in [24] offers the first study
on the lossy and lossless compression of RAW images.
2.3
simRAW Generation
RAW-domain visual computing has promising prospects, as
demonstrated by existing work, but training large neural
networks for RAW-Vision requires large annotated datasets
with RAW images. Collecting RAW images is somewhat
easy and straightforward. However, the associated annota-
tion labeling in the RAW domain is expensive and burden-
some. Also, when we refer to a dataset used for the vision
task, we generally assume the composite of the image sam-
ples and their label annotations. Thus, one approach is to
generate RAW images from prevalent labeled RGB datasets,
which requires reverse engineering the ISP, which we call in-
vISP. Earlier algorithms, such as InvGamma [25], assume the
availability of spectral characterization of a target camera to
train the reverse imaging pipeline. Recently, CycleISP [14]
and CIE-XYZ Net [15] suggested learning invISP module
by fully leveraging the nonlinear representative capacity of
underlying deep neural networks (DNNs). Training such
models requires a large number of paired RAW and RGB
images (e.g., DND dataset used by CycleISP [26] and MIT-
Adobe FiveK [27] used in CIE-XYZ Net).
DNNs trained to characterize invISP (and ISP, if ap-
plicable) are hardly interpretable. Brooks et al. [23] (UPI)
and Conde et al. [16] (MBISPLD) applied algorithm un-
rolling [28] to model modular components in the ISP
subsystem by leveraging imaging physics. Such modular
unrolling-based approaches were expected to require a
small number of sample pairs for training [16]. Yet, UPI and
MBISPLD still need paired RGB and RAW images, which
limits the application in converting existing RGB datasets
captured by unknown cameras, like BDD100K [29] into
RAW format.
We propose the “Unpaired CycleR2R” to properly model
the invISP and ISP functions. We not only follow the Cy-
cleGAN structure [17] to characterize the mapping func-
tions using unpaired RAW (instantaneously captured by
cameras) and RGB (obtained from existing datasets) images
in an unsupervised manner but also enforce the modu-
lar unrolling approach for more robust model derivation.
Though our method shares the general architecture of mod-
ular unrolling for invISP/ISP modeling with state-of-the-
art MBISPLD [16], our method suggests the use of a prob-
abilistic model to reflect non-bijective functional mapping
in ISP modules. This is because the same RGB may come
from a variety of RAWs acquired using different sensors or
the same sensor with different illumination settings, while
MBISPLD [16] strictly assumes the bijective mapping in the
ISP subsystem.
3
UNPAIRED CYCLER2R
This section presents details on how to easily simulate
realistic RAW (simRAW) images from existing RGB image
datasets.
3.1
Problem Definition and CycleGAN Approach
Existing work in [14], [15], [30] model the invISP process
from RGB to RAW (g : Y →X ) as a one-to-one mapping
in a supervised manner, for which a large number of paired
RAW and RGB images (from the same camera) are required.
Apparently, such a one-to-one mapping-based invISP does
not reflect the imaging circumstances in practice. For ex-
ample, the same scene may be acquired as two different
RAW samples because of different illumination settings,
but the resultant RGB image (after the ISP) would be the
same because the camera ISP is capable of making a proper
estimation of those settings for realistic rendering.
The proposed Unpaired CycleR2R learns a one-to-many
mapping of invISP through the introduction of the iillumi-
nation estimation module (IEM) that provides a distribution
of color temperature θ and brightness ϕ. Note that the use
of unpaired RAW and RGB images avoids the collection of
paired samples, making the solution more attractive and
generally applicable in vast scenarios. Figure 2a provides
an overview of the proposed Unpaired CycleR2R. We first
use the IEM to estimate the illumination distribution of a
scene. Then we sample a variety of θ and ϕ to simulate
different illumination conditions used in practice (Sec. 3.2).
These θ and ϕ are then used to generate various simRAW
samples for a given RGB input (Sec. 3.3). We use a set of
loss functions to guide the generation of realistic simRAW
images (Sec. 3.4).
3.2
Illumination Estimation Module (IEM)
The same scene may appear differently in the RAW domain
if different color temperature θ and brightness level ϕ are
used in the acquisition. The ISP module estimates the θ and
ϕ to generate properly-exposed RGB images under standard
color temperature (D65 standard [31]). This suggests the
one-to-many mappings from RGB to RAW and unknown
values of θ and ϕ used in the camera make the invISP an
ill-posed problem.

## Page 4

4
𝐼𝐸𝑀
𝜇𝜃
𝜎𝜃
𝜇𝜑
𝜎𝜑
sample from
~𝒩𝜇, 𝜎2
𝜃1
𝜑1
⋮
⋮
⋮
⋮
⋮
⋮
𝜃𝑛
𝜑𝑛
𝑔invISP
RGB
𝑦
𝑔invISP
𝑦
𝑦
shared
RAW
RAW
⋮
𝐷RAW
ℒ𝑎𝑑𝑣
ℒ𝑣𝑎𝑟
𝑓ISP
ℒ𝑐𝑦𝑐𝑙𝑒
⋮
⋮
𝑥
𝑦
𝐼𝐸𝑀
Illumination 
Estimation Module
𝑔invISP
𝑓ISP
Modular 
Unrolling ISP
Modular 
Unrolling invISP
𝐷RAW
Discriminator
𝑦, 𝑥
RGB, RAW Image
𝜃, 𝜑
Illumination Vector
(a) Unpaired CycleR2R Framework.
0
1
ITU-R BT.709
𝑔𝑔𝑎𝑚𝑚𝑎
𝒈𝒄𝒄(𝜽)
𝑔𝑏(𝜑)
𝑔𝑤𝑏(𝜃)
𝑤𝑑
𝑤𝑛
𝐸𝑐𝑐𝑚
−1
𝐸𝑏
−1
𝑤1
⋮
𝑤𝑖
⋮
𝐸𝑤𝑏
−1
𝑔𝑑
𝑓𝑔𝑎𝑚𝑚𝑎
𝑓𝑑
𝐸𝑤𝑏
𝐸𝑐𝑐
𝑓𝑤𝑏
𝐸𝑏
𝑓𝑏
𝒇𝒄𝒄
0
1
ITU-R BT.709
Gamma 
Correction
Color 
Correction
Brightness 
Adjustment
Auto White 
Balance
Demosaic
𝑦
RGB
𝑥
RAW
𝜌𝑑
𝜌𝑛
𝑏𝑔𝑎𝑖𝑛
𝑏𝑔𝑎𝑖𝑛
𝜌1
⋮
𝜌𝑛
⋮
𝑥𝑐𝑐
𝑥𝑏
𝑥𝑤𝑏
𝑥𝑑𝑒𝑚𝑜
RGB
RGB
RAW
RAW
𝑔invISP
𝑓ISP
(b) Detail architectures of ginvISP and fISP .
down
sample
𝐸𝑐𝑐𝑚
−1
𝐶𝐶𝑀𝑐𝑜𝑚𝑏
−1
𝐶𝐶𝑀𝑑
−1
𝐶𝐶𝑀𝑛−1
ො𝑥𝑑
ො𝑥𝑛
feature
extract
ො𝑥𝑑, ො𝑥𝑑
2, 𝜃
ො𝑥𝑛, ො𝑥𝑛2, 𝜃
𝑥𝑐𝑐
𝜌𝑑
𝜌𝑛
𝐶𝐶𝑀𝑑
𝐶𝐶𝑀𝑛
𝑥𝑏
𝒈𝒄𝒄(𝜽)
shared
learnable 
camera 
parameters
𝜃
𝜃
down
sample
𝐸𝑐𝑐𝑚
𝑤𝑑
𝑤𝑛
𝐶𝐶𝑀𝑐𝑜𝑚𝑏
𝐶𝐶𝑀𝑑
𝐶𝐶𝑀𝑛
ො𝑥𝑑
ො𝑥𝑛
feature
extract
ො𝑥𝑑, ො𝑥𝑑
2
ො𝑥𝑛, ො𝑥𝑛2
𝑥𝑏
𝐶𝐶𝑀𝑑
𝐶𝐶𝑀𝑛
𝑥𝑐𝑐
𝒇𝒄𝒄
(c) Color correction fcc and inverse gcc(θ).
Fig. 2: Unpaired CycleR2R. (a) Our framework consists of an illumination estimation module (IEM) (Sec. 3.2), modular
unrolling based ISP/invISP (Sec. 3.3) and unsupervised loss functions (Sec. 3.4). (b) The proposed framework simultane-
ously learns ginvISP: RGB →RAW, and fISP: RAW to →RGB with modular unrolling to best leverages the imaging physics
in ISP/invISP for more robust model derivation. (c) Color correction fcc in fISP and its inverse process gcc(θ) in ginvISP are
exemplified while other modules mostly follow the similar method.
To tackle the ill-posed problem, we propose the IEM
to estimate the original θ and ϕ. We assume that the θ
and ϕ follow the Gaussian distributions as N(µθ, σθ) and
N(µϕ, σϕ) [32]. The IEM consists of three convolutional
layers and two linear layers (see details in the supplemental
material). During the training phase, the θ and ϕ are ran-
domly sampled from Gaussian distribution and estimated
through the guidance of Ladv, Lvar and Lcycle jointly to
best simulate the real-world illumination.
3.3
Modeling of the ISP (invISP) via Modular Unrolling
Although it is possible to build a black box neural net-
work to represent the ISP/invISP functions, an interpretable
network design is preferred for robust inference and wide
generalization [16], [28]. Therefore, we use modular un-
rolling to mimic the imaging physics involved in ISP and to
build efficient fISP/ginvISP used in the Unpaired CycleR2R
framework.
Modern ISP systems in cameras are generally comprised
of five major steps from RAW input to corresponding RGB
output, as shown in Fig. 2b: demosaicing fd, auto white

## Page 5

5
balance fwb, brightness adjustment fb, color correction fcc,
and gamma correction fg. Thus the ISP function can be
expressed as:
fISP = fg ◦fcc ◦fb ◦fwb ◦fd,
(1)
y = fISP ◦x,
(2)
where y ∈Y denotes an RGB image, x ∈X denotes a RAW
image, and ◦denotes the function composition operation.
The invISP mirrors each step with illumination prior θ, ϕ as
ginvISP = gd ◦gwb(θ) ◦gb(ϕ) ◦gcc(θ) ◦gg,
(3)
x = ginvISP ◦y,
(4)
where we assume g = f −1, for simplicity.
3.3.1
Demosaicing
Color (RGB) pixels on an image sensor are typically ar-
ranged in a Bayer pattern, half green, one-quarter red,
and one-quarter blue (also called RGGB). To obtain a full-
resolution color image, various demosaicing algorithms [33]
have been developed in the past. For simplicity, we bi-
linearly upsample same-color pixels in close proximity to
obtain demosaiced image xdemo. Similarly, in invISP, we
reverse the process to mosaic xdemo for its RAW output as
xdemo = fd ◦x,
x = gd ◦xdemo.
(5)
3.3.2
Auto White Balance (AWB)
Cameras apply the white balance to ensure color con-
stancy, which requires accurate approximation of the color
temperature. Practical solutions often achieve this by aug-
menting the digital gains in Red and Blue channels [23],
[34]. For instance, various gain presets, {(Rgain, Bgain)} =
{(r1, b1), . . . , (rN, bN)}, can be defined for specific color
temperatures. These presets are linearly weighted for auto
white balance (AWB) because ambient illumination in real-
life scenarios often mixes radiance from different light
sources as
(rgain, bgain) = W · {(Rgain, Bgain)}T
= (
N
X
i=1
wiri,
N
X
i=1
wibi),
(6)
where W = {w1, . . . , wN} is the weighting vector, and N is
total number of gain presets. As seen, accurate AWB relies
on the proper choice of the wi, ri and bi in fwb to derive
[rgain, 1, bgain] which is then multiplied with every pixel in
the R, G, and B channels.
In general, the AWB function fwb in ISP maps the de-
mosaiced image xdemo into a white-balanced image xwb.
Given that AWB adjusts the global appearance of the image,
we downscale the native input xdemo to x↓
demo at a size of
128×128×3 for processing, with which we can significantly
reduce the space and time complexity. Specifically,
• Starting with x↓
demo, we generate a pre-AWB image
ˆxwbi by multiplying every channel with a preset gain
[ri, 1, bi]. In training, we randomly initialize ri, and bi
following
[23]. As suggested in [35], [36] for camera
AWB or color correction, ˆxwbi is paired with ˆx2
wbi for
learning.
• Then, we propose the Ewb(·) that shares the same
architecture with IEM, but with one-channel output, to
process {ˆxwbi, ˆx2
wbi} for weight derivation as
wi = Ewb({ˆxwbi, ˆx2
wbi}),
(7)
and subsequently the final AWB gain as in (6).
• Finally, instead of multiplying the AWB gain with every
pixel of xdemo directly, highlight-preserving transfor-
mation S(x, scalingFactor) is applied to avoid
highlight overflow [23] as
xwb = fwb ◦xdemo = S(xdemo, [rgain, 1, bgain]).
(8)
Correspondingly, for gwb in invISP, we reverse engineer
the fwb to derive [1/rgain, 1, 1/bgain]. As mentioned before,
the original color temperature is unknown in gwb. Therefore,
we model the inverse weights {ρ1, . . . , ρN} using E−1
wb with
the color temperature prior θ estimated by the IEM. Note
that E−1
wb (·) shares the same architecture with Ewb(·). The
processing steps are as follows.
• Apply preset inverse gain on downscaled input x↓
wb as
ˆxdemoi = [1/ri, 1, 1/bi] · x↓
wb.
• Derive the weight and inverse AWB gain as
ρi = E−1
wb ({ˆxdemoi, ˆx2
demoi, θ}),
(9)
and compute (1/rgain, 1/bgain) = P
i ρi · (1/ri, 1/bi).
• Generate xdemo as
xdemo = gwb(θ) ◦xwb = [
1
rgain
, 1,
1
bgain
] · xwb.
(10)
Such derivations of wi and ρi are also used in brightness
adjustment and color correction to characterize the non-
bijective mapping.
3.3.3
Brightness Adjustment (BA)
Existing ISPs usually adjust the brightness of overexposed
or underexposed RAW images by enforcing range-limited
global gain bgain to scale every pixel uniformly [37]. We use
a neural network Eb(·), which shares the same architecture
as Ewb(·), to derive bgain. We use a downscale and grayscale
version of xwb, denoted as x↓G
wb, because brightness ad-
justment is a global operation that does not require full-
resolution spatial and spectral details.
We compute bgain = β + α · tanh(Eb(x↓G
wb)), in the range
of [β −α, β + α] with α = 0.3 and β = 1, following the sug-
gestions in [23]. Finally, we also apply highlight-preserving
transformation S(·, ·) used in [23] to have xb:
xb = fb ◦xwb = S(xwb, bgain).
(11)
For gb in invISP, we reverse the adjustment on well-
exposed xb using 1/bgain. Considering that a series of
images captured in the same scene using different exposure
levels could be rectified to the same well-exposed image
after brightness adjustment, we introduce the brightness
prior ϕ to recover xwb as
bgain = β + α · tanh(E−1
b ({x↓G
b , ϕ})).
(12)
We multiply 1/bgain with xb to generate xwb as
xwb = gb ◦xb = 1/bgain · xb.
(13)

## Page 6

6
3.3.4
Color Correction (CC)
In practice, a 3 × 3 color correction matrix (CCM) is used
in camera ISPs to restore the colors of the acquired image
to match the human perception [15]. Similar to the AWB,
camera vendors usually preset CCMd and CCMn for day-
time and nighttime conversion, respectively [38]. The final
transformation fcc is often derived by linearly combining
the presets as
CCMmix = ωd · CCMd + ωn · CCMn.
(14)
As shown in Fig. 2c, this work relies on a neural network
Ecc(·) to produce respective ωd and ωn. We compute ωd as
ωd = Ecc({ˆxd, ˆx2
d}),
(15)
where ˆxd is computed by multiplying daytime CCM preset
with every color pixel in the down-sampled x↓
b of size
128 × 128 × 3 as ˆxd = CCMd · x↓
b. The same procedure
is applied to generate ˆxn, ˆx2
n and compute ωn. During
the training process, both CCMd and CCMn are randomly
initialized following the same setting defined for ri and bi
in fwb.
Then (14) is used to compute the CCMmix as
xcc = fcc ◦xb = CCMmix · xb.
(16)
The same xcc may be produced by different xb and
different CCM scaling. Thus, following the discussions for
gwb, we use E−1
cc (·) with color temperature prior θ to derive
inverse weights ρd and ρn of gcc, as ρd = E−1
cc ({ˆxd, ˆx2
d, θ})
and ρn = E−1
cc ({ˆxn, ˆx2
n, θ}). Thereafter we can easily obtain
CCM−1
mix as
CCM−1
mix = (ρd · CCMd + ρn · CCMn)−1.
(17)
Finally, we have
xb = gcc ◦xcc = CCM−1
mix · xcc.
(18)
3.3.5
Gamma Correction
Gamma correction is used to match the non-linear char-
acteristics of a display device or human perception [39].
We adopt the correction function recommended in ITU-R
BT. 709 standard [40], noted as fg, which is widely used in
commodity ISPs today [41]. Additional details are provided
in the supplementary material.
3.4
Training Loss
We use three loss functions, denoted as Ladv, Lcycle and
Lvar, to train the Unpaired CycleR2R. The overall loss used
to train our Unpaired CycleR2R can be written as
L = Ladv + Lcycle + Lvar.
(19)
First, a discriminator DRAW is applied to measure the
similarity between generated and real images. The discrim-
inator can be further decomposed as Dcolor and Dbright,
where Dcolor discriminates color discrepancy using 2D log-
chroma histogram [42] and Dbright discriminates brightness
discrepancy using 1D grayscale histogram. Dcolor stacks five
convolutional layers with Leaky ReLU [43] and Dbright uses
five linear layers. The outputs of Dcolor and Dbright are added
together as the output of DRAW. We update the parameters
of ginvISP and DRAW by minimizing the adversarial loss Ladv
given as
LG
adv = ∥1 −DRAW(ginvISP(y))∥2,
(20)
LD
adv = ∥1 −DRAW(x)∥2 + ∥DRAW(ginvISP(y))∥2,
(21)
Ladv = LG
adv + LD
adv.
(22)
A cycle-consistency loss Lcycle is used to indirectly
optimize θ and ϕ considering the assumption that RAW
images captured under all possible illumination settings of
the scene shall be converted into the same RGB sample.
Thus the reconstructed RGB from the simRAW, given as
y = fISP ◦ginvISP ◦y, should be as close to the original
RGB as possible, which gives us the following loss:
Lcycle = ∥y −y∥1.
(23)
The cycle-consistency constraint often leads to the one-
to-one mapping of ginvISP in optimization [44]. To assure
the one-to-many mapping of ginvISP in practice, another
variant loss Lvar is used with which we wish to enlarge
the distance between two simRAW images x1 and x2 under
two different illumination settings: (θ1, ϕ1) and (θ2, ϕ2).
To independently evaluate the distance of color and bright-
ness attributes, we measure the loss Lvar in YUV space
(x1 →{y1, u1, v1}, x2 →{y2, u2, v2}) as
Lvar = −∥{u1, v1} −{u2, v2}∥2
∥θ1 −θ2∥2
−∥y1 −y2∥2
∥ϕ1 −ϕ2∥2
.
(24)
4
RAW-DOMAIN TASK EXECUTION
The generated simRAW images can be used to train RAW-
domain models for various tasks. We discuss high-level
object detection and low-level image compression tasks, for
which we refine well-known models originally developed
for RGB images.
4.1
High-Level Object Detection
Object detectors [12], [46]–[49] have achieved great success
in detecting objects in RGB images. The performance of
off-the-shelf RGB-domain models such as YOLOv33 Fig. 3a
presents an example where object is not detected on RAW
image. The “Naive Baseline” in Table 2, 5 also show a sharp
loss in performance. This is counter-intuitive because sensor
RAW data with a larger dynamic range shall contain more
information on the physical scene than its ISP-processed
RGB sample.
We argue that the vastly diverse distribution of RAW
images significantly undermines the representation capacity
of DNNs originally trained using RGB samples. We first
use analytical approximation to show the impact of RAW
data distribution on both convolution (Conv) and batch
normalization (BN) layers commonly adopted in learned
detectors [12], [50]; and then apply the gamma correction
to regularize RAW image distribution for RAW-domain task
inference.
3. We use YOLOv3 because it is vastly used in products; but our
method can be easily extended to other object detectors.

## Page 7

7
RAW
Ours
RGB
(a) The impact on Conv layer.
𝑦BN
𝐴=41.67
𝑦BN
𝐴= 4.76
𝑦BN
𝐴= 7.14
same patch
𝑦BN
𝐴= 4.76
𝑦BN
𝐴= 3.85
𝑦BN
𝐴= 4.55
𝑦BN
𝐴= 3.01
𝑦BN
𝐴= 4.92
𝑦BN
𝐴= 4.67
RAW
Ours
RGB
𝑛= 2
𝑛= 1
𝑛= 3
𝑛= 2
𝑛= 1
𝑛= 3
𝑛= 2
𝑛= 1
𝑛= 3
𝑚= 1
𝑚= 2
𝑚= 3
𝑚: patch index
𝑛: mini-batch index
𝑘= 12.00
Var𝑛𝑦BN /𝐴2 = 41.67
𝑘= −5.27
Var𝑛𝑦BN /𝐴2 = 0.15
𝑘= −1.68
Var𝑛𝑦BN /𝐴2 = 0.72
(b) The impact on BN layer.
Fig. 3: Distribution impact of samples in native RAW, RGB, and Gamma-corrected (Ours) spaces. YOLOv3 is refined
specifically for each domain space to quantify the distribution impact. (a) The fitted histogram distribution using (25) is
shown in the lower right corner, where the RAW image has the largest value of k. As can be seen from the training loss
plotted in the lower left corner, the convergence speed of the RAW image is the slowest, leading to the missing of critical
objects during detection; (b) The variance of features across mini-batches with the same input patch is negatively correlated
to the convergence of a neural network [45]. For the investigation of feature variance after a BN layer, Var n[yBN], patches
with index m from mini-batches with index n are randomly sampled in each domain. As seen, a large k also leads to
imbalanced variance across mini-batches, causing an unstable training process. The yBN is calculated using (31)
4.1.1
Distribution Analysis of RAW Images
Distribution approximation using patches. In practice, an
input image x is often divided into non-overlapping small
patches P = {P 1, P 2, . . .} to train desired models for task
inference [12], [51]. For a patch P ∈P, its histogram can
be approximated using a Gaussian distribution N(µ, σ2).
To simplify modeling the distribution of pixel intensity p(x)
over the entire image using patches, we treat each patch P
as a superpixel with intensity µ and assume that the p(x)
can be approximated by p(µ).
Referring to the RAW snapshot depicted in the leftmost
subplot of Fig. 3a, most pixel patches are clustered in dark
and bright regions, which yield histogram peaks near 0 and
14. Therefore, p(µ) can be possibly hypothesized using a U-
shaped function. In the meantime, without losing generality
for image with proper exposure control, the mean of the
4. Sensor RAW images are normalized to the range of [0,1] for
processing.
entire image shall be close to the middle level of the dynamic
range, which, in other words, for normalized RAW image,
E[p(µ)] = 0.5. It then leads us to approximate p(µ) using a
quadratic function:
p(x) ≈p(µ) ≈kµ2 −kµ + k
6 + 1,
(25)
with 0 < k ≤12 to guarantee min{p(µ)} ≥0. Coinci-
dentally, (25) also models the histogram of normalized RGB
image very well but has the k < 0. As seen, k can be used
to characterize the distribution of the input image (RAW or
RGB). We next show that k impacts the performance of Conv
and BN layers analytically, which in turn, explains why
native YOLOv3 trained for RGB images cannot be directly
used to process RAW samples.
Effect of k on convergence. Suppose w ∈RS×S de-
notes the Conv kernel weights randomly initialized with
U(−η, η), η →0, and b is the Conv bias that is randomly

## Page 8

8
Fig. 4: Var n [yBN] /A2 vs. k.
initialized in same manner as the weights. Then a single
layer of CNN can be represented as
y = w ∗˜x + b,
(26)
where ˜x = x −0.5 shifts the center to zero. As for the
bounding box regression of the input patch P ∼N(µ, σ2)
in YOLOv3 [12], the loss function L is
L =
1
H × W (w ∗(P −0.5) + b −ˆy)2,
(27)
having ˆy as the ground truth label, and H/W as the
height/width of P .
For each training iteration, the weight w ∈w is updated
with learning rate α, i.e., w ←w −α ∂L
∂w. The stability
of parameter update is directly related to the variance of
the gradient Var [ ∂L
∂w] as shown in [50]. This variance is
approximately given as
Var [∂L
∂w] ≈C2Var [˜µ2] + D2Var [˜µ] + const,
(28)
where ˜µ = µ −0.5, C = 2 P w = 2S2E[w], and D is a
constant. Since w is randomly initialized with a small value
close to zero, E[w] ≈0, which simplifies (28) to:
Var [∂L
∂w] ≈D2Var [˜µ] + const = D2
180k + const.
(29)
This shows that the variance of the gradient is directly re-
lated to the parameter k. A larger k provides larger Var [ ∂L
∂w],
making the convergence of the Conv weights more difficult
and the CNN model unreliable. The proofs of (28) and (29)
are provided in the Supplemental Material.
Effect of k on batch normalization.
Batch Normaliza-
tion [52] (BN) randomly splits a batch of training samples
into mini-batches during training iteration to assure stabil-
ity. A BN layer is usually placed after a convolutional layer
in order to normalize the output features. Given an input
patch with index m from a mini-batch with index n of size
M, the output of the BN layer is given by:
yBN = BN(yℓmn) = γ yℓmn −Em[yℓmn]
p
Var m[yℓmn]
+ β,
(30)
where γ and β are learnable parameters, and yℓmn is the
feature of layer ℓ.
It is vital for the convergence of a neural network that
the mean and variance of features with the same input
patch are similar across mini-batches during training [45].
Thus, we can measure the convergence speed of a model
by the cross-batch variance Var n[yBN]. The larger Var n[yBN]
leads to the imbalance among mini-batches and thus yields
an unstable training gradient. In the following part, we
will demonstrate that Var n[yBN] increases significantly for
RAW images having larger k, which degrades the training
stability of the RAW-domain detector.
We will start by modeling the relationship between the
input patch P mn and yBN. As proven in [53], we have that
Em[yℓmn] is approximately 0 and its variance is approxi-
mately αl · Var m[yℓ−1mn], where αl is a constant when the
weight of layer l is fixed. Therefore, the relationship can be
recursively derived as follows:
yBN ≈
A
p
Var m[P mn −0.5] + β,
(31)
where A = γ ·yℓmn/ Qℓ
i=1
√αi is a constant when the input
patch P mn is fixed.
Next, we will model the variance Var n[yBN] across mini-
batches. Given (31), we simplify the variance as:
Var n[yBN] ≈A2 · Var
n [
1
p
Var m[P mn −0.5]].
(32)
Due to the limited batch size M, it is difficult to obtain
a closed-form probability distribution of P mn. Therefore,
we resort to sampling simulations for approximation. To
simplify the problem, we neglect the variance in a patch and
represent it with its mean value µ. We obtain the value of
Var n[yBN]/A2 using 5000 randomly-sampled mini-batches
that contain the same patch P mn characterized by p(µ)
in (25). The whole process is repeated 5000 times using
different randomly-sampled P mn to obtain the average
value of Var n[yBN]/A2. Figure 4 shows the quantitative
approximation between Var n[yBN]/A2 and k. It is clear that
Var n[yBN] increases significantly for larger values of k.
Remark. As seen, larger k induced by the RAW input
slows the convergence of convolutional weights and yields
unstable batch normalization, making the underlying model
unreliable and inefficient, which requires us to regularize
the distribution of RAW images for robust performance.
4.1.2
Distribution Regularization Using Gamma Correction
To eliminate the negative impact of a large k of a RAW
image for RAW-domain detection, we use a simple-yet-
efficient gamma correction defined in ITU-R BT.709 [40] to
reduce the k by brightening the dark area and darkening the
light area. As shown in the rightmost subplot of Fig. 3, those
sub-images generated by the gamma correction effectively
reduce the k of the original RAW input, making the con-
vergence of RAW-domain detector faster and the resultant
model more robust with better performance (see Table 5).
4.2
Low-Level RAW Image Compression
Applications often mandate the archival of images for after-
action review and analysis, leading to the desire for high-
efficiency image compression. Existing image codecs mainly
deal with RGB, monochrome, or YCbCr color spaces. In this

## Page 9

9
Rearrange
Normalize
Hyper
Prior
Main 
Encoder
Context
Model
Main Decoder
Lossy / Lossless
𝒙𝒇𝒊𝒍𝒆
ෝ𝒙𝒇𝒊𝒍𝒆/ 𝒙𝒇𝒊𝒍𝒆
ෝ𝒙/ 𝒙
Rearrange
Denormalize
𝒙
(a) RAW Image Compression (RIC) Architecture
𝒁𝟎
RSTBs
Conv
Conv
TConv
RSTBs
Conv
Conv
TConv
RSTBs
Conv
Conv
TConv
RSTBs
Conv
Conv
TConv
𝒁𝟏
𝒁𝟐
𝒁𝟑
𝒙𝟎
𝒙𝟏
𝒙𝟐
𝒙𝟑
𝒙
𝒁𝟒
Copy
MPU
MPU
MPU
MPU
MPU
Copy
Copy
Copy
(b) Lossless RIC Decoder
recover 𝑔𝑟
recover 𝑔𝑏
𝜔𝑔𝑟, 𝜇𝑔𝑟, 𝜎𝑔𝑟∈𝑍
Initial recover
𝜔𝑔𝑏, 𝜇𝑔𝑏, 𝜎𝑔𝑏∈𝑍
𝜆𝛼∈𝑍, 𝑔𝑟
recover 𝑟
𝜔𝑟, 𝜇𝑟, 𝜎𝑟𝜆𝛽∈𝑍
𝜆𝛾∈𝑍, 𝑔𝑟, 𝑔𝑏
recover 𝑏
𝜔𝑟, 𝜇𝑟, 𝜎𝑟𝜆𝛿∈𝑍
𝜆𝜖, 𝜆𝜁∈𝑍𝑟, 𝑔𝑟, 𝑔𝑏
(c) Multichannel Processing Unit (MPU)
Fig. 5: RAW Image Compression (RIC). (a) Similar TinyLIC architectures are used for both lossy and lossless RIC. More
details about the lossy pipeline are in [13]. (b) The detailed architecture of the lossless decoder. Zi, i ∈[0, 4] aggregates
low-resolution information to characterize the logistic distribution for element probability derivation. The probability is
used for both encoding (blue) and decoding (orange). In decoding, x are gradually recovered with progressive decoding;
(c) Multichannel Processing Unit (MPU) is devised to process the element in xi with the probability derived from the
Zi under a predefined order, e.g., gr →gb →r →b. Arithmetic decoding is omitted. Residual Swin Transformer Blocks
(RSTBs) are stacked to aggregate and embed necessary information. The Conv and TConv stand for the convolutional and
transposed convolutional layer respectively.
section, we explore the feasibility of encoding RAW images
directly. We suggest using learned image compression for
this purpose, not only because of its superior coding effi-
ciency [13], [54], [55] but also its flexibility to support the
coding of various image sources.
4.2.1
Lossy RAW Image Compression (RIC)
We extend the TinyLIC proposed in [13] for lossy RIC with
the following amendments shown in Fig. 5a:
1) Rearrangement: First, we follow [56] to rearrange Bayer
RAWs to RGGB presentation. At each pixel position, its
spectral components, e.g., (R, G, G, B), are stacked for
compression, which is similar to the pixel of (R, G, B)
used in default TinyLIC;
2) Normalization: We normalize the original Bayer RAW
files through linearization using
x =
xfile −blackLev
saturationLev −blackLev,
(33)
where xfile is the Bayer RAW collected by an image
sensor, and x is normalized RAW in the range of [0, 1].
saturationLev and blackLev indicate the dynamic
range of image pixels, which can be directly retrieved
from the EXIF metadata of the RAW input.
The saturationLev is related to the bit depth sup-
ported by the specific camera for RAW acquisition. It is the
same for all RAW images captured by the same camera.
We choose to embed the blackLev coefficients globally
(e.g., 1 × 16 = 16 bits present < 0.03 % of the total bits
used by a 512 × 512 image) to ensure the encoder-decoder
consistency. Stacking RGGB components could let the lossy
RIC explicitly learn the inter-spectral or inter-color corre-
lations. As will be shown later, our lossy RIC significantly
outperforms the traditional methods on RAW encoding. For
other imaging patterns, e.g., RYYB used in the Huawei P30
Pro can be processed similarly.

## Page 10

10
4.2.2
Lossless RIC
Numerous applications need to cache RAW images loss-
lessly for future processing (e.g., professional photography,
safety-critical event record, etc.). We further extend the lossy
RIC to support the lossless mode.
Multiresolution Decoding. In lossy RIC, the processing
steps in the main encoder-decoder pair are symmetrically
mirrored [13]. In lossless RIC, we redesign the main decoder
while keeping the same main encoder as in lossy RIC.
Instead of decoding the full-resolution reconstruction in one
shot, we gradually decode the pixels to refine the image
resolution from x0 to x4 (x4 = x) in Fig. 5b. As seen,
the compression performance is improved by exploiting
the correlations from previously-decoded neighbors. Such
progressive decoding enables the low-resolution preview
that is not available in existing approaches [57], [58] but is a
highly-desired tool in commercial cameras.
The lossless decoding of xi, i ∈[1, 4] is organized as:
1) The xi is dyadically upsampled from xi−1 with 2×
scaling at each dimension, i.e., each pixel in xi−1 is
expanded to four pixels arranged in a local 2×2 patch
in xi;
2) As in Fig. 5b, the upper-left pixel of each 2×2 patch
of xi is directly filled using the corresponding pixel of
xi−1 (highlighted with red box), while the other three
pixels in each 2×2 patch of xi is decoded using the
conditional probability of logistic distribution that is
characterized by the Zi;
Note that a special case is made for the processing of
x0 since there are no available pixels from a lower reso-
lution scale. As a result, Z0 is generated by parsing the
compressed bitstream only.
Multichannel Processing. As seen, Z5 thoroughly ag-
gregates information from the lower resolution scale, which
is then input into the Multichannel Processing Unit (MPU)
to encode/decode pixels in a predefined order to fully ex-
ploit the cross-channel correlations. Here, we use r, gr, gb, b
to represent four Bayer pattern channels. For the MPU
in Fig 5c, only Z is used to derive the probability of gr
samples for its encoding and decoding first. Then both Zi
and previously-processed samples are used to process gb,
r, and b sequentially. Here we parameterize the sample
distribution P as a mixture of logistic distribution Pl [59]:
P(gr | Z) =
XK
k=1 ωgrk · Pl(gr | µgrk, σgrk)
P(gb | Z, gr) =
XK
k=1 ωgbk · Pl(gb | ˜µgbk, σgbk)
P(r | Z, gr, gb) =
XK
k=1 ωrk · Pl(r | ˜µrk, σrk)
P(b | Z, gr, gb, r) =
XK
k=1 ωbk · Pl(b | ˜µbk, σbk),
(34)
where the ˜µ builds the cross channels dependency:
˜µgbk = µgrk + λαk · gr,
˜µrk = µrk + λβk · gr + λγk · gb,
˜µbk = µbk + λδk · gr + λϵk · gb + λζk · r.
(35)
The logistic function Pl(x|µ, σ) can be easily calculated
using {sigmoid( x−µ+1/2s
σ
) - sigmoid( x−µ−1/2s
σ
)} with s =
5. The subscript index i is omitted in Zi for general assumption.
saturationLev-blackLev. Parameters µ, σ, ω and λ are
a part of the prior Z and we set K = 10 as in [59], [60].
In training, we only need to minimize the entropy loss
L = −E [log P(r, gr, gb, b | Z)] for lossless compression.
5
EXPERIMENTAL RESULTS
This section presents experiments where we execute tasks
using RAW images directly.
5.1
Experiment Setup
We first list the RAW and RGB image datasets used in
experiments, and then discuss the setup of the proposed
Unpaired CycleR2R to generate simRAW images.
5.1.1
Datasets
MultiRAW is a high-resolution RAW image dataset acquired
using popular camera sensors. Specifically, the entire dataset
was shot using five cameras fixed on the car dashboard
at different times (day and night) and geolocations (rural,
tunnel, and urban areas) to simulate real-life autonomous
driving. Having RAW images from different cameras allows
us to validate the generalization of the proposed method.
Table 1 provides details about 7,469 RAW images that
cover a variety of application scenarios (mobile/ indus-
trial/autopilot), imaging Bayer patterns ( RGGB/RYYB),
and bit depths (e.g., 10/12/16/24). All RAW images could
be converted to RGB counterparts using the correspond-
ing in-camera ISP. Fine-grained detection and segmentation
bounding boxes for cars, persons, traffic lights, and traffic
signs are labeled manually by a third-party professional
image labeling firm.
Among the RAW images captured by iPhone XSmax,
Huawei P30pro, asi 294mcpro, and the LUCID TRI054S,
we randomly selected 30 % samples as the test set and
the remaining ones as the training set. For RAW images
acquired by Oneplus 5t, we use all of them for testing.
BDD100K [29] is one of the largest autonomous driving
datasets. It contains 100 k RGB images taken in diverse
scenes such as city streets, residential areas, and highways,
making object detection more challenging and close to real-
life scenarios. We follow the official data splitting of 70 k,
10 k, and 20 k images for training, validation, and testing,
respectively. To avoid the discrepancy of traffic signs cap-
tured in BDD100K (e.g., collected across tens of different
countries) and MultiRAW (e.g., collected mainly in mainland
China) datasets, we only conducted training and testing on
the “car” category that has the largest number of objects
(e.g., >55 %) and presents the smallest differences.
Flicker2W [63] is widely used to train learned image
compressors [13]. Although we collected more than 7k sam-
ples in MultiRAW, its size is less than that of RGB image
datasets (e.g., 100k in BDD100K) used in popular tasks. To
train robust models, we apply our Unpaired CycleR2R to
generate simRAW images using popular RGB datasets. For
example, all RGB samples in BDD100K and Flickr2W are
converted to RAW images to retrain existing RGB-domain
models.

## Page 11

11
TABLE 1: MultiRAW Dataset: A collection of 7,469 labeled RAW images from five diverse camera sensors. The dataset
covers various settings (e.g., Bayer pattern, bit depth) and application scenarios.
Camera
Usage
Bayer Pattern
Bit Depth
Task
Scenarios
No. of Images
iPhone XSmax
Mobile
RGGB
12
Detection, Segmentation
Day
1153
Huawei P30pro
Mobile
RYYB
12
Detection
Day, Night
3004
asi 294mcpro
Industrial
RGGB
14
Detection
Day, Night
2950
Oneplus 5t
Mobile
RGGB
10
Detection
Day
101
LUCID TRI054S
Autopilot
RGGB
24
Detection
Day, Tunnel
261
TABLE 2: Recall and Average Precision (AP) of Object Detection on the testing set of iPhone RAWs. RGB detector
is trained using original RGB images in BDD100K [29] (e.g., RGBb); Various simRAW datasets associated with RGBb are
generated using different methods which are simply marked as simRAWb to train the RAW detector. The testing RAW
images in iPhone RAW RAWi and their paired RGB images in RGBi converted using built-in iPhone ISP are tested
accordingly. All detectors are shared with the same head, i.e., YOLOv3 [12] and the same backbone, i.e., MobileNetV2 [61]
for a fair comparison. ♠Baselines, ♦Domain Adaptation Solutions, ■invISP Methods, ⋆Ours.
Method
invISP Training
Detector Training
Detector Testing
Recall
AP
♠Naive Baseline
-
RGBb
RAWi
67.5
51.1
♠RGB Baseline
-
RGBb
RGBi
74.7
55.6
♦DA-Faster (CVPR’18) [62]
-
RGBb, RAWi
RAWi
13.7
12.9
♦MS-DAYOLO (ICIP’21) [18]
-
RGBb, RAWi
RAWi
31.2
29.7
♦AT (CVPR’22) [19]
-
RGBb, RAWi
RAWi
68.9
53.2
■InvGamma (ICIP’19) [25]
RGBi, RAWi
simRAWb
RAWi
68.6
48.7
■CycleISP (CVPR’20) [14]
RGBi, RAWi
simRAWb
RAWi
71.6
52.7
■CIE-XYZ Net (TPAMI’21) [15]
RGBi, RAWi
simRAWb
RAWi
72.2
53.0
■MBISPLD (AAAI’22) [16]
RGBi, RAWi
simRAWb
RAWi
73.0
53.7
⋆Unpaired CycleR2R
RGBb, RAWi
simRAWb
RAWi
76.1
59.1
0
20
40
60
80
100
Percentage of used data
0
20
40
60
80
AP
0.0
36.7
53.1
69.973.7
78.4
82.5
59.2
61.6
72.0
80.682.6
83.5
85.2
scratch
pretrained
(a) iPhone XSmax.
0
20
40
60
80
100
Percentage of used data
0
20
40
60
AP
2.9
44.1
56.8
63.8
67.5
69.5
75.5
47.2
67.5
68.671.573.7
75.6
77.3
scratch
pretrained
(b) Huawei P30pro.
0
20
40
60
80
100
Percentage of used data
0
20
40
60
80
AP
1.6
50.1
59.2
67.070.1
74.0
78.5
51.9
62.1
69.3
75.777.2
78.2
81.6
scratch
pretrained
(c) asi 294mcpro.
Fig. 6: Few-shot model finetuning using limited camera RAWs. The “pretrained” YOLOv3 is pretrained using samples
in simRAWb generated by our invISP, and the “scratch” model is first randomly initialized and then directly trained using
labeled real RAW images from a specific camera model.
5.1.2
Training Unpaired CycleR2R for simRAW Generation
We first train our Unpaired CycleR2R to generate simRAW
images to finetune/retrain existing RGB-domain models
for RAW-domain tasks. For example, unpaired RGB and
iPhone RAW images that were respectively chosen from
the BDD100K [29] (without knowledge of camera sensors)
and MultiRAW datasets are used to train the Unpaired
CycleR2R for the high-level detector. We also use the orig-
inal Flicker2W [63] along with the random iPhone RAW
images to train the Unpaired CycleR2R for the low-level
compressor.
We train the model using randomly selected patches
of size 512 × 512 and batch size 8. We applied random
scaling and reflection to augment the training data. A single
NVIDIA 3090Ti was used for 20, 000 iterations of an Adam
optimizer with a learning rate 5 · 10−4. The discriminators
were set with a learning rate at 5 · 10−5. The momentum for
Adam is set to {0.9, 0.99}. Finally, ginvISP from the Unpaired
CycleR2R framework was used to produce simRAWb and
simRAWf images using RGB images in BDD100K [29] and
Flicker2W [63].

## Page 12

12
TABLE 3: The lossless compression results on MultiRAW.
Method
Camera
Latency (s)
BPP
Encoder Decoder
CinemaDNG
iPhone XSmax
(RGGB/12 bits)
4032 × 3024
0.49
0.52
9.51
JPEG XL
19.73
6.38
5.46
FLIF
38.67
8.76
5.46
PNG
0.44
0.24
7.98
Lossless RIC-1 %
1.35
0.78
5.29
Lossless RIC-100 %
5.21
CinemaDNG
Huawei P30pro
(RYYB/12 bits)
4032 × 3024
0.42
0.46
9.52
JPEG XL
21.37
6.67
5.62
FLIF
41.67
9.56
5.60
PNG
0.39
0.22
7.93
Lossless RIC-1 %
1.32
0.79
5.16
Lossless RIC-100 %
5.12
CinemaDNG
asi 294mcpro
(RGGB/14 bits)
4144 × 2822
0.40
0.44
18.85
JPEG XL
9.37
2.91
1.46
FLIF
18.83
4.26
1.36
PNG
0.32
0.17
2.86
Lossless RIC-1 %
1.83
0.81
0.77
Lossless RIC-100 %
0.75
5.2
RAW-domain Object Detection
This section shows that the object detector trained on sim-
RAW images can directly process real-life RAW images
and provide good accuracy. Then, we discuss how the
performance of a simRAW-pretrained detector can be fur-
ther improved by the few-shot finetuning using a limited
number of labeled real RAW images from a camera used in
a specific application scenario. Our results show that such
a few-shot fine-tuned detector consistently outperforms the
model trained from scratch using the same set of real RAW
images.
Training RAW-domain detector. We chose the popular
YOLOv3 as our baseline object detector [12] and the preva-
lent MobileNetv2 [61] as the backbone.
• RAW-domain YOLOv3 can be trained using simRAWb
set
generated
from
the
RGB
samples
(RGBb)
in
BDD100K using various invISP methods [14]–[16], [25]
(see Table 2). We trained YOLOv3 using SGD with the
batch size at 8, a momentum of 0.9, and a weight decay
of 10−4. A learning rate of 0.02 was used in training for
30 epochs.
• RAW-domain YOLOv3 can also be retrained using un-
paired RGBb and RAWi sets of respective BDD100K and
iPhone RAW (a subset of MultiRAW) through the use
of domain adaptation (DA) techniques following their
official settings [18], [19], [62].
We tested the trained models on the test set of RAWi.
Remark. For the invISP methods listed in Table 2 that
strictly required RGB-RAW pairs from a specific camera
model, we fine-tuned their pre-trained models using our
MultiRAW dataset by applying the same training settings
used to train our Unpaired Cycle R2R model (i.e. epochs,
training patches).
Comparative Studies. Table 2 reports the object detec-
tion accuracy in the RAW domain. In general, our model
achieves SOTA performance with a large margin (more
than 5.4 %). DA approaches in [18], [62] failed to learn the
0.00
0.02
0.04
0.06
0.08
0.10
Bit-rate (bpp)
40
41
42
43
44
45
46
47
48
PSNR (dB)
Lossy RIC-1%
Lossy RIC-50%
Lossy RIC-100%
HEVC (10bit)
HEVC (8bit)
VVC (12bit)
VVC (8bit)
Fig. 7: Rate-distortion Performance of Lossy RIC. These
testing RAW images are from our MultiRAW dataset and
distortion is measured in the RAW domain. All RICs are pre-
trained with simRAW images and fine-tuned using a limited
number of real captured RAWs. Lossy RIC-1 %, Lossy RIC-
50 % and Lossy RIC-100 % denote 1 %, 50 % and 100 % real
RAW samples are used for fine-tuning. HEVC and VVC
Intra coders are evaluated for comparison.
effective mapping between RAW and RGB samples. This
is mainly because the domain difference between RAW
and RGB samples is fundamentally different from that be-
tween two RGB sets studied in [18], [62]. A self-supervised
learning approach was proposed [19] by introducing more
generic representation features, which then boosted the
performance noticeably. However, the sizeable training re-
sources (96 G GPU memory for five days) limit its adop-
tion in practical applications. And as we mentioned above,
previous invISP methods [14]–[16], [25] modeled a known
camera could not convert the RGB from an unknown camera
properly. More importantly, our model is the only one
exceeding the RGB baseline that is widely deployed in prac-
tical applications. These results offer promising prospects
for RAW-domain task inference, for which existing RGB-
domain models are retrained using samples in simRAWb
that are generated using the Unpaired CycleR2R. In contrast,
directly feeding RAW images to the RGB-domain detector
presents inferior performance as exemplified in the Naive
Baseline that lacks any RAW-domain knowledge.
The performance of simRAW-pretrained YOLOv3 can
be further improved by few-shot learning using a limited
number of labeled real RAW images from a specific cam-
era model. As shown in Fig. 6, the detection accuracy is
improved consistently for three cameras. We also provide
the model accuracy when training YOLOv3 from scratch,
for which the model is first randomly initialized and then
trained using the same labeled real RAWs. The results show
that fine-tuning simRAW-pretrained YOLOv3 consistently
outperforms training the model from scratch. More specif-
ically, 2.7 % - 59.2 % AP improvement for iPhone XSmax,
1.8 % - 44.3 % for Huawei P30pro, and 3.1 % - 50.4 % for

## Page 13

13
asi 294mcpro clearly reveals the advantages of pretraining a
model using simRAW images.
Implementation convenience. Given that our method
does not require paired RAW and RGB samples to train the
invISP for the generation of simRAW images, it is much
easier for practitioners to use our method to promote RAW-
domain tasks. Furthermore, generated simRAW images can
also be used to train/finetune models for other tasks, such
as the segmentation method discussed in the supplementary
material.
Note
that
most
of
the
domain
adaptation
ap-
proaches [18], [62] need to modify the underlying model
for each individual task manually. For example, Chen et
al. [62] changed the predictor head of bounding box (bbox)
and Li et al. [19] added bbox relevant loss functions which
makes the migration to other tasks without bbox prediction
impractical. In contrast, our method just retrains existing
RGB-domain models (deployed in practice) to process RAW
inputs. This makes our method suitable for various tasks,
including detection and segmentation. Please see the sup-
plementary material for more details.
5.3
RAW Image Compression (RIC)
This section presents results for RAW Image Compression
(RIC) as a typical low-level task. Similar to Sec. 5.2, we first
demonstrate the feasibility and performance of simRAW-
pretrained RIC, and then illustrate further improvement by
few-shot finetuning using real RAW images.
Training RAW-domain RIC. We use unpaired RGB and
RAW samples from Flicker2W and iPhone RAW datasets
to train the Unpaired Cycle R2R and generate simRAW
images. Given that we do not need to label the semantic
cues for high-level tasks, we use less than 1 % (i.e., 10) real
and random RAW images to train our model. We present
this challenging setting to demonstrate that our method can
be fine-tuned using a small number of real images, which
can be especially useful in real-world settings with limited
training data.
Then we follow the same procedure in Sec. 5.1 to convert
native RGB images in Flicker2W [63] to simRAW images (i.e.
simRAWf) for the training of lossy and lossless RIC models,
marked as Lossy RIC-1 % and Lossless RIC-1 %. We also
fine-tune these simRAW-pretrained models with more real
RAW data for further improvement (see Lossy and Lossless
RIC-100 %).
All RIC training threads run on a single NVIDIA 3090Ti
GPU for a total of 400 epochs. Adam optimizer with the
learning rate of 10−4 and batch size of 8 for each iteration.
For lossy RIC, eight models are trained to provide 8 different
bit rates (or quality levels). A pre-trained high-rate model is
used to initialize the weights and to train a model for the
lossless mode.
Comparative studies of Lossy RIC. We compare our
Lossy RIC with HEVC Intra and VVC Intra through the
compression of MultiRAW test set. Because traditional video
codecs cannot handle the RAW images directly, we decom-
pose the spectral channels (RGrGbB) of a RAW image into
an RGB image i.e., RGrB and a residual image rg = Gb -
Gr following the Apple ProRes RAW setting, which then
can be encoded by HEVC Intra, VVC Intra, respectively.
TABLE 4: Ablation of modular components of Unpaired
CycleR2R. KL divergence was assessed between real and
simulated RAW images. Additionally, Recall and Average
Precision (AP) metrics were evaluated using various RAW-
domain detectors. These detectors were trained on sim-
RAW images, generated by adapting modular settings in
Unpaired CycleR2R, including Auto White Balance (AWB),
Brightness Adjustment (BA) and Color Correction (CC),
Illumination Estimation Module (IEM) and variance loss
Lvar.
Method
AWB BA CC IEM+Lvar KL Recall AP
InvGamma [25]
-
-
-
-
0.25
68.6
47.7
CycleISP [14]
-
-
-
-
0.08
71.6
52.7
CIE-XYZ Net [15]
-
-
-
-
0.13
72.2
53.0
MBISPLD [16]
-
-
-
-
0.11
73.0
53.7
Unpaired CycleR2R
✓
0.12
71.9
53.6
✓
✓
0.10
72.5
54.9
✓
✓
✓
0.09
74.9
56.1
✓
✓
✓
✓
0.06
76.1
59.1
Here, we apply the reference software models of HEVC
and VVC for intra-compression (i.e., HEVC 16.226 and VTM
11.07). Note that we perform the linearization on the RAW
image by scaling the pixels in [0, 1] range. We then scale
them to different bit depths before feeding them into the
HEVC or VVC Intra coder. Since both HEVC and VVC can
support higher bit depth beyond 8-bit precision, we have
also tried out the 10-bit and 12-bit precision. As such, we
can alleviate the quantization loss as much as possible. All
other parameters in HEVC and VVC intra-encoders are kept
same as default.
Figure 7 shows the rate-distortion performance of RAW
image compression. As seen, even simRAW-pretrained lossy
RIC (i.e., Lossy RIC-1 %) largely outperforms state-of-the-art
12-bit VVC. When we use more real RAW images to fine-
tune the pretrained lossy RIC, the compression efficiency
is further improved as reported for Lossy RIC-50 % and
Lossy RIC-100 % that provide 2–3 dB PSNR gains over 8 bits
HEVC Intra, 1–2 dB gains over 12 bits VVC Intra across a
wide bit rate range.
Figure 8 presents the reconstructions and closeups gen-
erated by the HEVC Intra, VVC Intra, and our Lossy RIC-
100 %. As seen, our method noticeably improves the subjec-
tive quality with sharper textures and lesser noise.
Comparative studies of Lossless RIC. Table 3 shows a
comparison of our approach and other lossless codecs for
the test samples in MultiRAW set, in terms of the bits per
pixel (BPP). For PNG, JPEG XL, and FLIF designed for RGB
images, we use the same evaluation strategy by splitting it
into two images for compression. First, our Lossless RIC-
1 % trained on simRAWf only already outperforms PNG
(a widely-used RGB compressor) with 35–74 % reduction
in BPP and CinemaDNG (a professional RAW compressor)
with 45–96 % reduction in BPP, for three different cameras.
Compared with JPEG XL and FLIF, our method offers up to
6. https://vcgit.hhi.fraunhofer.de/jct-vc/HM
7. https://vcgit.hhi.fraunhofer.de/jvet/VVCSoftware VTM

## Page 14

14
12 bpp
0.015 bpp
0.015 bpp
0.016 bpp
0.017 bpp
0.015 bpp
-
44.15 dB
44.28 dB
44.79 dB
45.14 dB
46.35 dB
Ground Truth
HEVC-8bits
HEVC-10bits
VVC-8bits
VVC-12bits
Ours
Fig. 8: Qualitative Visualization. Reconstructions and close-ups of the HEVC, VVC, and our method. Corresponding bpp
and PSNR are marked. Gamma correction and brightness adjustment have been applied for a better view. Zoom for better
details.
48 % reduction in BPP, but our method runs much faster
for both encoding and decoding. Furthermore, the small
gap of (< 2 %) between Lossless RIC-100 % and Lossless
RIC-1 % reveals that our Unpaired CycleR2R is capable
of characterizing and embedding sufficient RAW-domain
knowledge using a very small amount of real RAW images.
Furthermore, the simRAW images produced by our invISP
are able to train a generic lossless RAW image compressor.
This makes our solution very attractive for practical situa-
tions with limited real training data.
6
ABLATION STUDIES
In this section, we first provide additional discussion on the
modular components of invISP. Then we study the impact of
gamma correction and illumination on RAW-domain detec-
tion. Finally, we presents the progressive decoding ability of
our lossless RIC and ρ-Vision’s hardware implementation.
6.1
Modular Components of Unpaired CycleR2R
Table 4 employs the Kullback-Leibler (KL) divergence
alongside Recall and Average Precision (AP) to evaluate
the impact of modular components within the Unpaired
CycleR2R framework. The KL divergence assesses the dis-
tribution similarity between the color channels of simulated
(simRAW) and real captured RAW images, with lower val-
ues indicating higher resemblance. This statistical measure
is crucial for determining the realism of simRAW images
utilized for training vision models. In addition to the KL
divergence, Recall, and AP metrics are calculated by execut-
ing the task upon the same real RAW dataset. Here, various
detectors are trained on simRAW images by activating or
deactivating certain modules of our model. These metrics
demonstrate that each module significantly influences task
accuracy. The Illumination Estimation Module (IEM), in
particular, markedly increases the AP from 56.1 % to 59.1 %.
This improvement is credited to IEM’s advanced simulation
of diverse lighting conditions, which is more representative
of real-world scenarios than traditional methods that often
TABLE 5: Impact of Gamma Correction (GC) on object de-
tection for different cameras and different object classes.
Domain
Camera
Vehicle
Person
Tr. Sign
Tr. Light
mAP
RGB
i-12
82.6
34.9
72.7
54.0
61.1
RAW w/o GC
79.2
25.3
70.2
48.6
55.8
RAW w/ GC
81.1
33.5
73.8
55.0
60.8
RGB
HW-12
75.3
38.4
62.2
49.5
56.4
RAW w/o GC
74.3
33.7
61.4
49.4
54.7
RAW w/ GC
75.5
39.4
62.0
50.9
57.0
RGB
asi-14
76.2
34.0
66.4
60.7
58.3
RAW w/o GC
60.2
18.5
49.7
46.8
43.8
RAW w/ GC
79.0
42.2
71.8
63.8
64.2
i-12 ←iPhone XSmax (12 bits); HW-12 ←Huawei P30pro (12 bits);
asi-14 ←asi 294mcpro (14 bits).
Tr. Sign ←Traffic Sign; Tr. Light ←Traffic Light.
rely on fixed illumination settings for ISP/invISP modeling.
We give some visualization samples in the Supplementary,
showcasing the module’s contribution to producing training
data that closely mirrors genuine imaging conditions.
6.2
Gamma Correction
We prove analytically in Sec. 4.1.2 that directly feeding linear
RAW images into the detector typically leads to inferior de-
tection performance. We then suggest the gamma correction
approach adjusts the input distribution and subsequently
boosts the performance of RAW-domain detection. Here we
offer a quantitative evaluation of the gamma correction.
For a fair comparison, we train three detectors shar-
ing the same head (YOLOv3 [12]) and backbone (Mo-
bileNetV2 [61]) using the training samples in the proposed
MultiRAW dataset. Specifically, we train an RGB-domain
detector (i.e., RGB in Table 5) using the RGB images that
are converted from the RAW samples with in-camera ISP,
and use it to test RGB images as well. We also train two
RAW-domain detectors where one option, RAW w/ GC in
Table 5, applies the gamma correction to adjust training
RAW samples prior to the training, and the other one, RAW
w/o GC in Table 5, keeps using the same RAW samples
without change.

## Page 15

15
0.08 bpp / 36.77 dB
0.14 bpp / 40.07 dB
0.38 bpp / 44.13 dB
1.34 bpp / 49.96 dB
5.13 bpp / GT
0.15 s / 28.67 dB
0.26 s / 31.43 dB
0.37 s / 34.60 dB
0.52 s / 38.24 dB
0.68 s / GT
Fig. 9: Progressive Decoding. The gradual reconstruction of RAW images and their corresponding RGB images converted
by an in-camera ISP. Bits per pixel (bpp) / PSNR (dB) is shown under RAW images. Decoding latency (s) / PSNR (dB) is also
listed below RGB images. PSNR is derived against the GT (ground truth). Gamma correction and brightness adjustment
have been applied for a better view. Zoom for more details.
TABLE 6: Comparative analysis of object detection per-
formance under different illumination conditions across
various object sizes.
Scenarios Domain mAPsmall
mAPmedium
mAPlarge
mAP
Day
RGB
19.1
54.9
73.6
58.5
RAW
21.2
57.8
74.7
60.5
Night
RGB
17.0
49.1
63.1
56.1
RAW
28.2
54.5
67.7
59.8
As seen, without gamma correction, the performance of
the RAW-domain detector is inferior to that of the RGB-
domain detector with a noticeable gap. The gamma cor-
rection significantly improves the detection results even
exceeding the RGB-domain model, further confirming the
analytical proof in Sec. 4.1.2. The performance improvement
is larger for asi 294mcpro camera sensor that has a 14-bit
dynamic range, suggesting that fine-grained spatial details
in shadow and highlight parts can be well retained in high-
bit-precision RAW samples for better object detection.
6.3
Illumination Influence on Detection Accuracy
The influence of illumination conditions on object detection
accuracy was systematically evaluated across various object
scales. The performance metrics, detailed in Table 6, reveal
notable improvements when using RAW data for detection,
especially under complex nighttime conditions (+3.7). This
improvement is particularly pronounced for small objects
(+11.2), where the RAW format’s extended dynamic range
facilitates the discernment of details often lost in standard 8-
bit RGB images due to brightness clipping or overexposure.
Figure 10 further visualizes the detection results under
various challenging illumination scenarios, such as direct
sunlight, night lens flare, and complex lighting with mul-
tiple sources. As seen, RAW-domain processing can better
preserve details in both bright and shadow areas which are
typically overlooked in standard 8-bit RGB images due to
brightness clipping or overexposure.
6.4
Progressive Decoding
Our lossless RIC model supports progressive decoding to
refine the image resolution gradually, which enables the
low-resolution preview of high-resolution RAW and RGB
images (converted by the in-camera ISP). Such a prompt
low-resolution preview (see the visualization in Fig. 9) is
a useful add-on function for applications like professional
photography. As also shown in Fig. 9, we can observe
the restoration of high-frequency details gradually. Another
useful takeaway of such progressive decoding is its inherent
network transmission friendliness, with which we can still
decode partial bitstream received at the client for display or
consumption [64].
6.5
Hardware Implementation
We deployed our ρ-Vision framework on the Axera-Tech
AX620A SoC, which facilitated a direct comparison between
RAW-domain visual computing and conventional ISP pro-
cessing methods. Utilizing YOLOv8-S and the MultiRAW
dataset as our benchmark, the experimental outcomes un-
derscore the superiority of ρ-Vision. Specifically, we ob-
served a 3% increase in detection accuracy, coupled with
substantial reductions in latency (72%), power consumption
(62%), and memory usage (36%). Notably, these enhance-
ments were achieved without necessitating complex modi-
fications to the network model architecture. The benefits of
our approach become even more evident under challenging
conditions, such as in low-light and high dynamic range
scenarios. Detailed results and further analyses can be found
in our supplementary materials.
7
CONCLUSION
In this paper, we demonstrate that performing high-level
vision tasks and low-level image compression on the cam-
era RAW images is practically feasible and efficient. In

## Page 16

16
Facing the Sun
Night Lens Flare
Complex Lighting
Lower 8 Bits of RAW Image
Higher 8 Bits of RAW Image
8-bit RGB
Fig. 10: Visualizing the detection results under challenging illumination conditions for the RAW domain and RGB
domain methods. The first column displays the lower 8 bits of the RAW data, which retains the shadow details often lost
in standard 8-bit RGB images due to brightness clipping. The second (middle) column presents the higher 8 bits of the
RAW data, which contains the details in the bright areas. The third column uses the 8-bit RGB for detection. Detection
results are overlaid for comparative study.
this way, the ISP modules, which are incorporated into
cameras for decades, can be completely bypassed, thus
promising an alternative and encouraging paradigm for
image/video acquisition, processing, and display. Our Un-
paired CycleR2R is able to effectively characterize, embed,
and transfer necessary knowledge between unpaired RGB
and camera RAW samples to build the mapping between
RGB and RAW spaces in an unsupervised manner. This
enables us to conveniently generate sufficient simRAW im-
ages to retain/finetune popular RGB-domain neural models
deployed in existing products for RAW-domain task ex-
ecutions. We present extensive experiments on high-level
object detection and low-level image compression tasks in
the RAW domain, which show better performance can be
achieved in RAW domain compared to the RGB domain.
One potential future direction is to develop similar models
for processing RAW videos. We will make our MultiRAW
dataset and Unpaired CycleR2R code publicly accessible for
reproducible research at https://njuvision.github.io/rho-v
ision upon the acceptance of this work.
8
ACKNOWLEDGEMENT
We are very grateful for those pioneering explorations
in [14]–[16] which inspire this work.
REFERENCES
[1]
X. Lin, X. Wang, and W. Yang, “From motion to magic: Real-time
virtual-real stage effects via 3d motion capture,” Metaverse, vol. 4,
no. 2, 2023. 1
[2]
R. Wang and N. Hua, “The image artistry of vr film “killing a
superstar”,” Metaverse, vol. 4, no. 2, 2023. 1
[3]
Y. Yang, Z. Hao, W. Peng, K. Tang, and M. Fang, “Multi-task super
resolution method for vector field critical points enhancement,”
Metaverse, vol. 3, no. 1, p. 8, 2022. 1
[4]
X. Zhang, Y. Zhao, G. Min, W. Miao, H. Huang, and Z. Ma,
“Intelligent video ingestion for real-time traffic monitoring,” ACM
Trans. Sen. Netw., vol. 18, no. 3, sep 2022. 1
[5]
T. D. R¨aty, “Survey on contemporary remote surveillance systems
for public safety,” IEEE Transactions on Systems, Man, and Cybernet-
ics, Part C (Applications and Reviews), vol. 40, no. 5, pp. 493–515,
2010. 1
[6]
R. Okuda, Y. Kajiwara, and K. Terashima, “A survey of technical
trend of adas and autonomous driving,” in Technical Papers of 2014
International Symposium on VLSI Design, Automation and Test. IEEE,
2014, pp. 1–4. 1

## Page 17

17
[7]
D. J. Brady, L. Fang, and Z. Ma, “Deep learning for camera data
aquisition, control and image estimation,” Advances in Optics and
Photonics, Sept. 2020. 1
[8]
J. Honovich, “Live video monitoring usage statistics,” 2015.
[Online]. Available: https://ipvm.com/reports/live-video-monit
oring-usage-statistics 1
[9]
M. Buckler, S. Jayasuriya, and A. Sampson, “Reconfiguring the
imaging pipeline for computer vision,” in Proceedings of the IEEE
International Conference on Computer Vision, 2017, pp. 975–984. 1
[10] AI
Camera,
“Ambarella
unveils
two
new
ai
chip
families for 4k security cameras,” 2021. [Online]. Available:
https://venturebeat.com/ai/ambarella-unveils-two-new-ai-chi
p-families-for-4k-security-cameras/ 1
[11] J. Deng, W. Dong, R. Socher, L.-J. Li, K. Li, and L. Fei-Fei, “Ima-
geNet: A Large-Scale Hierarchical Image Database,” in CVPR09,
2009. 1
[12] J. Redmon, S. Divvala, R. Girshick, and A. Farhadi, “You only look
once: Unified, real-time object detection,” in 2016 IEEE Conference
on Computer Vision and Pattern Recognition (CVPR), 2016, pp. 779–
788. 2, 6, 7, 8, 11, 12, 14
[13] M. Lu and Z. Ma, “High-efficiency lossy image coding through
adaptive neighborhood information aggregation,” arXiv preprint
arXiv:2204.11448, 2022. 2, 9, 10
[14] S. W. Zamir, A. Arora, S. Khan, M. Hayat, F. S. Khan, M.-H. Yang,
and L. Shao, “Cycleisp: Real image restoration via improved data
synthesis,” in Proceedings of the IEEE/CVF Conference on Computer
Vision and Pattern Recognition, 2020, pp. 2696–2705. 2, 3, 11, 12, 13,
16
[15] M. Afifi, A. Abdelhamed, A. Abuolaim, A. Punnappurath, and
M. S. Brown, “CIE XYZ Net: Unprocessing images for low-level
computer vision tasks,” IEEE Transactions on Pattern Analysis and
Machine Intelligence, 2021. 2, 3, 6, 11, 12, 13, 16
[16] M. V. Conde, S. McDonagh, M. Maggioni, A. Leonardis, and
E. P´erez-Pellitero, “Model-based image signal processors via
learnable dictionaries,” in AAAI, 2022. 2, 3, 4, 11, 12, 13, 16
[17] J.-Y. Zhu, T. Park, P. Isola, and A. A. Efros, “Unpaired image-to-
image translation using cycle-consistent adversarial networks,” in
Proceedings of the IEEE international conference on computer vision,
2017, pp. 2223–2232. 2, 3
[18] M. Hnewa and H. Radha, “Multiscale domain adaptive yolo for
cross-domain object detection,” in 2021 IEEE International Confer-
ence on Image Processing (ICIP).
IEEE, 2021, pp. 3323–3327. 2, 11,
12, 13
[19] Y.-J. Li, X. Dai, C.-Y. Ma, Y.-C. Liu, K. Chen, B. Wu, Z. He,
K. Kitani, and P. Vajda, “Cross-domain adaptive teacher for object
detection,” in Proceedings of the IEEE/CVF Conference on Computer
Vision and Pattern Recognition, 2022, pp. 7581–7590. 2, 11, 12, 13
[20] H. C. Karaimer and M. S. Brown, “A software platform for ma-
nipulating the camera imaging pipeline,” in European Conference
on Computer Vision.
Springer, 2016, pp. 429–444. 2
[21] N.
A,
“Understanding
the
image
signal
processor
and
isp
tuning
-
pathpartnertech.”
[Online].
Available:
https://www.pathpartnertech.com/camera-tuning-understandi
ng-the-image-signal-processor-and-isp-tuning/ 2
[22] R. M. Nguyen and M. S. Brown, “Raw image reconstruction using
a self-contained srgb-jpeg image with only 64 kb overhead,” in
Proceedings of the IEEE Conference on Computer Vision and Pattern
Recognition, 2016, pp. 1655–1663. 3
[23] T. Brooks, B. Mildenhall, T. Xue, J. Chen, D. Sharlet, and J. T.
Barron, “Unprocessing images for learned raw denoising,” in
Proceedings of the IEEE Conference on Computer Vision and Pattern
Recognition, 2019, pp. 11 036–11 045. 3, 5
[24] Z. Li, H. Liu, L. Yang, and Z. Ma, “In-camera raw compression: A
new paradigm from image acquisition to display,” in 54th Asilomar
Conference on Signals, Systems and Computers, 2020. 3
[25] S. Koskinen, D. Yang, and J.-K. K¨am¨ar¨ainen, “Reverse imaging
pipeline for raw rgb image augmentation,” in 2019 IEEE Interna-
tional Conference on Image Processing (ICIP).
IEEE, 2019, pp. 2896–
2900. 3, 11, 12, 13
[26] T. Plotz and S. Roth, “Benchmarking denoising algorithms with
real photographs,” in 2017 IEEE Conference on Computer Vision
and Pattern Recognition (CVPR).
Los Alamitos, CA, USA: IEEE
Computer Society, jul 2017, pp. 2750–2759. [Online]. Available:
https://doi.ieeecomputersociety.org/10.1109/CVPR.2017.294 3
[27] V. Bychkovsky, S. Paris, E. Chan, and F. Durand, “Learning photo-
graphic global tonal adjustment with a database of input / output
image pairs,” in CVPR 2011, 2011, pp. 97–104. 3
[28] V. Monga, Y. Li, and Y. C. Eldar, “Algorithm unrolling: Inter-
pretable, efficient deep learning for signal and image processing,”
IEEE Signal Processing Magazine, vol. 38, no. 2, pp. 18–44, 2021. 3, 4
[29] F. Yu, H. Chen, X. Wang, W. Xian, Y. Chen, F. Liu, V. Mad-
havan, and T. Darrell, “Bdd100k: A diverse driving dataset for
heterogeneous multitask learning,” in Proceedings of the IEEE/CVF
Conference on Computer Vision and Pattern Recognition, 2020, pp.
2636–2645. 3, 10, 11
[30] A. Abdelhamed, M. A. Brubaker, and M. S. Brown, “Noise flow:
Noise modeling with conditional normalizing flows,” in Proceed-
ings of the IEEE/CVF International Conference on Computer Vision,
2019, pp. 3165–3173. 3
[31] N. Ohta and A. Robertson, “Cie standard colorimetric system,”
Colorimetry: Fundamentals and applications, pp. 63–114, 2006. 3
[32] J. M. Hollas, Modern spectroscopy.
John Wiley & Sons, 2004. 4
[33] X. Li, B. Gunturk, and L. Zhang, “Image demosaicing: A system-
atic survey,” in Visual Communications and Image Processing 2008,
vol. 6822.
SPIE, 2008, pp. 489–503. 5
[34] A. Gijsenij, T. Gevers, and J. van de Weijer, “Computational color
constancy: Survey and experiments,” IEEE Transactions on Image
Processing, vol. 20, no. 9, pp. 2475–2489, 2011. 5
[35] M. Afifi and M. S. Brown, “What else can fool deep learning?
addressing color constancy errors on deep neural network
performance,” in 2019 IEEE/CVF International Conference on
Computer Vision, ICCV 2019, Seoul, Korea (South), October 27 -
November 2, 2019.
IEEE, 2019, pp. 243–252. [Online]. Available:
https://doi.org/10.1109/ICCV.2019.00033 5
[36] G. D. Finlayson, M. Mackiewicz, and A. Hurlbert, “Color correc-
tion using root-polynomial regression,” IEEE Transactions on Image
Processing, vol. 24, no. 5, pp. 1460–1470, 2015. 5
[37] Z. Zhou, N. Sang, and X. Hu, “Global brightness and local contrast
adaptive enhancement for low illumination color image,” Optik,
vol. 125, no. 6, pp. 1795–1799, 2014. 5
[38] S. Wolf, Color correction matrix for digital still and video imaging
systems.
National Telecommunications and Information Admin-
istration Washington, DC, 2003. 6
[39] H. Farid, “Blind inverse gamma correction,” IEEE transactions on
image processing, vol. 10, no. 10, pp. 1428–1433, 2001. 6
[40] M. Stokes, “A standard default color space for the internet-srgb,”
http://www. color. org/contrib/sRGB. html, 1996. 6, 8
[41] F. Drago, K. Myszkowski, T. Annen, and N. Chiba, “Adaptive
logarithmic mapping for displaying high contrast scenes,” in
Computer graphics forum, vol. 22, no. 3.
Wiley Online Library,
2003, pp. 419–426. 6
[42] J. T. Barron and Y.-T. Tsai, “Fast fourier color constancy,” in
Proceedings of the IEEE conference on computer vision and pattern
recognition, 2017, pp. 886–894. 6
[43] B. Xu, N. Wang, T. Chen, and M. Li, “Empirical evaluation
of rectified activations in convolutional network,” arXiv preprint
arXiv:1505.00853, 2015. 6
[44] T. Park, A. A. Efros, R. Zhang, and J.-Y. Zhu, “Contrastive learning
for unpaired image-to-image translation,” in European conference on
computer vision.
Springer, 2020, pp. 319–345. 6
[45] J. Liu, J. Tang, and G. Wu, “Adadm: Enabling normalization for
image super-resolution,” arXiv preprint arXiv:2111.13905, 2021. 7,
8
[46] T.-Y. Lin, P. Doll´ar, R. Girshick, K. He, B. Hariharan, and S. Be-
longie, “Feature pyramid networks for object detection,” in Pro-
ceedings of the IEEE CVPR, 2017, pp. 2117–2125. 6
[47] Q. Chen, Y. Wang, T. Yang, X. Zhang, J. Cheng, and J. Sun, “You
only look one-level feature,” in Proceedings of the IEEE/CVF con-
ference on computer vision and pattern recognition, 2021, pp. 13 039–
13 048. 6
[48] R. Girshick, “Fast r-cnn,” in Proceedings of the IEEE international
conference on computer vision, 2015, pp. 1440–1448. 6
[49] S. Ren, K. He, R. Girshick, and J. Sun, “Faster r-cnn: Towards real-
time object detection with region proposal networks,” Advances in
neural information processing systems, vol. 28, 2015. 6
[50] Y. Wu and K. He, “Group normalization,” in Proceedings of the
European conference on computer vision (ECCV), 2018, pp. 3–19. 6, 8
[51] J. Wang, K. Sun, T. Cheng, B. Jiang, C. Deng, Y. Zhao, D. Liu, Y. Mu,
M. Tan, X. Wang et al., “Deep high-resolution representation learn-
ing for visual recognition,” IEEE transactions on pattern analysis and
machine intelligence, vol. 43, no. 10, pp. 3349–3364, 2020. 7
[52] S. Ioffe and C. Szegedy, “Batch normalization: Accelerating deep
network training by reducing internal covariate shift,” in Interna-

## Page 18

18
tional conference on machine learning.
PMLR, 2015, pp. 448–456.
8
[53] Y. Liu, J. Ge, C. Li, and J. Gui, “Delving into variance transmission
and normalization: Shift of average gradient makes the network
collapse,” arXiv preprint arXiv:2103.11590, 2021. 8
[54] T. Chen, H. Liu, Z. Ma, Q. Shen, X. Cao, and Y. Wang, “End-to-end
learnt image compression via non-local attention optimization and
improved context modeling,” IEEE Trans. Image Processing, vol. 30,
pp. 3179–3191, 2021. 9
[55] M. Lu, P. Guo, H. Shi, C. Cao, and Z. Ma, “Transformer-based
image compression,” IEEE Data Compression Conf., Jan. 2022. 9
[56] J. Liu, C.-H. Wu, Y. Wang, Q. Xu, Y. Zhou, H. Huang, C. Wang,
S. Cai, Y. Ding, H. Fan et al., “Learning raw image denoising with
bayer pattern unification and bayer preserving augmentation,” in
Proceedings of the IEEE Conference on Computer Vision and Pattern
Recognition Workshops, 2019, pp. 0–0. 9
[57] F. Mentzer, E. Agustsson, M. Tschannen, R. Timofte, and L. V. Gool,
“Practical full resolution learned lossless image compression,” in
Proceedings of the IEEE/CVF conference on computer vision and pattern
recognition, 2019, pp. 10 629–10 638. 10
[58] S. Cao, C.-Y. Wu, and P. Kr¨ahenb¨uhl, “Lossless image compression
through super-resolution,” arXiv preprint arXiv:2004.02872, 2020.
10
[59] F. Mentzer, E. Agustsson, M. Tschannen, R. Timofte, and L. V. Gool,
“Practical full resolution learned lossless image compression,” in
Proceedings of the IEEE/CVF conference on computer vision and pattern
recognition, 2019, pp. 10 629–10 638. 10
[60] S. Cao, C.-Y. Wu, and P. Kr¨ahenb¨uhl, “Lossless image compression
through super-resolution,” arXiv preprint arXiv:2004.02872, 2020.
10
[61] M. Sandler, A. Howard, M. Zhu, A. Zhmoginov, and L.-C. Chen,
“Mobilenetv2: Inverted residuals and linear bottlenecks,” in Pro-
ceedings of the IEEE conference on computer vision and pattern recogni-
tion, 2018, pp. 4510–4520. 11, 12, 14
[62] Y. Chen, W. Li, C. Sakaridis, D. Dai, and L. Van Gool, “Domain
adaptive faster r-cnn for object detection in the wild,” in Proceed-
ings of the IEEE conference on computer vision and pattern recognition,
2018, pp. 3339–3348. 11, 12, 13
[63] J. Liu, G. Lu, Z. Hu, and D. Xu, “A unified end-to-end
framework for efficient deep image compression,” arXiv preprint
arXiv:2002.03370, 2020. 10, 11, 13
[64] H. Danyali and A. Mertins, “Highly scalable image compression
based on spiht for network applications,” in Proceedings. Interna-
tional Conference on Image Processing, vol. 1, 2002, pp. I–I. 15
Zhihao Li (Member, IEEE) received his B.S. and
Master degrees in the School of Electronic Sci-
ence and Engineering from Nanjing University,
Jiangsu, China, in 2020 and 2023 respectively.
His current research focuses on raw image sig-
nal processing and event camera. He is a co-
recipient of the 2nd International Illumination Es-
timation Challenge and the CVPRW 2022 Night
Image Rendering Challenge Runner-up solution.
Ming Lu (Member, IEEE) is an Associate Re-
searcher in the School of Electronic Science and
Engineering, Nanjing University, Jiangsu, China.
He received his B.S. and Ph.D. degrees in the
School of Electronic Science and Engineering
from Nanjing University, Jiangsu, China, in 2016
and 2023 respectively. His current research fo-
cuses on deep learning-based image/video cod-
ing. He is a co-recipient of the 2018 ACM SIG-
COMM Student Research Competition Final-
ist, the 2020 IEEE MMSP Image Compression
Grand Challenge Best Performing Solution, and the 2023 IEEE WACV
Best Algorithms Paper Award.
Xu Zhang (Member, IEEE) is a Lecturer with
the School of Computing, Faculty of Engineering
and Physical Sciences, University of Leeds, LS2
9JT, United Kingdom. He received the BS de-
gree in communication engineering from the Bei-
jing University of Posts and Telecommunications,
China, in 2012 and the Ph.D. degree in com-
puter science from the Department of Computer
Science and Technology, Tsinghua University,
China, in 2017. He worked at Nanjing University
and the University of Exeter before joining the
University of Leeds. His research interests include AI for computing and
networking, multimedia communication, and Internet of Things. He was
a recipient of the EU Marie Skłodowska-Curie Individual Fellowships
and a co-recipient of the 2019 IEEE Broadcast Technology Society Best
Paper Award.
Xin Feng (Senior Member, IEEE) received her
B.S. degree in computer science and technol-
ogy from Chongqing University in 2004. She
conducted her postgraduate study from 2004
to 2006 and got the Ph.D. degree in com-
puter applications from Chongqing University in
2011. She is currently an associate professor at
Chongqing University of Technology. She stud-
ied at New York University as a postdoctoral from
2014 to 2016. Her research falls in the area of
computer vision, image, and video processing.
Her current research interests cover object detection, and multi-object
tracking for visual perception in auto-driving.
M. Salman Asif (Senior Member, IEEE) re-
ceived the B.Sc. degree from the University of
Engineering and Technology, Lahore, Pakistan,
and the M.S and Ph.D. degrees from the Georgia
Institute of Technology, Atlanta, GA, USA. He is
currently an associate professor with the Univer-
sity of California Riverside, Riverside, CA, USA.
Prior to that, he was a Postdoctoral Researcher
with Rice University, Houston, TX, USA, and a
Senior Research Engineer with Samsung Re-
search America, Dallas. His research interests
include computational imaging, signal/image processing, computer vi-
sion, and machine learning. He was the recipient of the NSF CAREER
Award, Google Faculty Award, Hershel M. Rich Outstanding Invention
Award, and UC Regents Faculty Fellowship and Development Awards.
Zhan Ma (Senior Member, IEEE) is a Profes-
sor in the School of Electronic Science and En-
gineering, Nanjing University, Jiangsu, 210093,
China. He received his Ph.D. from New York
University, New York, in 2011 and his B.S. and
M.S. from the Huazhong University of Science
and Technology, Wuhan, China, in 2004 and
2006 respectively. From 2011 to 2014, he has
been with Samsung Research America, Dallas,
TX, and Futurewei Technologies, Inc., Santa
Clara, CA, respectively. His research focuses
include learned image/video coding and computational imaging. He was
awarded the 2018 PCM Best Paper Finalist, the 2019 IEEE Broadcast
Technology Society Best Paper Award, the 2020 IEEE MMSP Grand
Challenge Best Image Coding Solution, the 2023 IEEE WACV Best
Algorithms Paper Award, and the 2023 IEEE Circuits and Systems
Society Outstanding Young Author Award.

## Page 19

1
Supplemental Materials - Efficient Visual
Computing with Camera RAW Snapshots
Zhihao Li, Ming Lu, Xu Zhang, Xin Feng, M. Salman Asif, and Zhan Ma
Abstract—In this supplementary material, we provide addi-
tional information to further evidence the generalization of the
proposed ρ-Vision for various functionalities. Specifically, we first
compare the RGB-Vision and ρ-Vision frameworks using a real-
world hardware implementation in Sec. S.I. Then, we provide
details of our Unpaired CycleR2R in Sec. S.II and give proofs
of some equations in Sec. S.III. In addition, we demonstrate
the advantages of running classification and segmentation in the
RAW domain directly in Sec. S.IV and Sec. S.V, respectively. At
last, we show more visualization results in Sec. S.VI.
Index Terms—Camera RAW, RAW-domain Object Detection,
RAW Image Compression
S.I. A REAL-WORLD HARDWARE IMPLEMENTATION
A. Hardware System for Comparative Benchmark
A commodity hardware platform is used to assess the
efficiency of RAW-domain visual computing as illustrated
in Fig. S1a. It is built upon the Axera-Tech AX620A SoC
with a quad-core Arm Cortex-A7 processor, an NPU (Neural
Processing Unit), an ISP (Image Signal Processor), and other
subsystems. This AX620A SoC is primarily used to process
images and videos for vision tasks. Its ISP has two modes:
one is the Standard mode (AX620A ISP), and the other is
the AI mode (AX620A AI ISP). When using AX620A AI
ISP, onboard NPU is utilized to run various neural algorithms
like NN (Neural Network) denoising, by which AX620A SoC
claims its outstanding performance for low-light imaging.
We use the same RAW samples in the MultiRAW dataset
for a fair evaluation. The YOLOv8-S, recommended by the
AX620A SoC specification, exemplifies the detection task. Its
default settings are assumed for consistency and reproducibil-
ity. Upon completing the training of YOLOv8-S, its model
is quantized into INT-8 precision using AX620A’s official
quantization tool and subsequently deployed on AX620A’s
NPU for inference.
Metrics such as mAP, latency, power consumption, and
memory usage are collected for quantitative comparison. With
this aim, when executing the YOLOv8-S, a UC96B power
meter is connected to the AX620A SoC to collect the power
usage, latency is measured using a timer library (C++), and
the memory consumption is reported using the default memory
monitoring tool provided by the AX620A SoC.
• ρ-Vision trains YOLOv8-S using RAW samples (from the
iPhone XSmax, a subset of the MultiRAW dataset). Then,
such a RAW-domain YOLOv8-S is quantized using the
abovementioned rules and deployed on the NPU for de-
tection. For task inference, RAW images are fed directly
to the neural model (without requiring ISP computations).
AI-
Chip
Power Meter
(a) Hardware Platform
RAW Images
(Train Set)
CNN
Quantized 
CNN
Train CNN
RAW Images
(Test Set)
Quantized 
CNN
AX620A NPU
Evaluation
Training
Testing
(b) ρ-Vision Framework
RAW Images
(Train Set)
AX620A ISP
(Tuned)
RGB Images
(Train Set)
CNN
Quantized 
CNN
Train CNN
RAW Images
(Test Set)
AX620A ISP
(Tuned)
RGB Images
(Test Set)
Quantized 
CNN
AX620A NPU
Evaluation
Training
Testing
(c) RGB-Vision Framework
+3%
-72%
-62%
-36%
0
0.5
1
1.5
mAP
Latency
Power Cost
Memory
Normalized Average
Value
RGB-Vision
ρ-Vision
(d) Average Gains
Fig. S1: RGB-Vision vs. ρ-Vision. (a) The hardware system
uses AX620A AI SoC. A UC96B power meter is connected
for measurement; (b) ρ-Vision framework trains and tests
models using RAW images directly, completely bypassing
the ISP; (c) Traditional RGB-Vision framework requires the
ISP to generate RGB images for model training and testing;
(d) Average Gains of ρ-Vision to RGB-Vision. Metrics
are normalized to the results generated by the RGB-Vision
pipeline.
Following the common practice, 70 % RAW images are
used to train RAW-domain YOLOv8-S, and the remaining
30 % RAW images are tested using quantized YOLOv8-S
on NPU. Fig. S1b plots the processing steps in ρ-Vision.
• RGB-Vision applies the AX620A ISP onboard to convert
RAW images to their corresponding RGB formats for
subsequent computations. The training and testing split is
the same as in the ρ-Vision paradigm. The RGB-vision
arXiv:2212.07778v2  [cs.CV]  25 Jan 2024

## Page 20

2
iPhone →AX620A (D)
iPhone →AX620A (T)
AX620A (T) →AX620A (T)
iPhone →iPhone
Fig. S2: Impact of ISP used in RGB-Vision on the detection task. The setup of “Training ISP→Testing ISP” indicates
the “Training ISP” used to generate RGB images for training and the “Testing ISP” used to generate RGB images for testing
respectively. Default parameters used by the ISP are marked with “(D)” and expert-tuned parameters used by the ISP are
annotated with “(T)”. The first two columns illustrate domain discrepancies when training and testing using different ISPs,
while the last two columns demonstrate how ISP quality (with expert tuning) affects object detection accuracy. Zoom for better
details.
TABLE S1: Detection performance for various ISP combinations.
Domain
Training ISP
Testing ISP
Car
Person
Traffic Light
Traffic Sign
mAP
RGB-Vision
iPhone
AX620A (Default)
0.324
0.022
0.134
0.213
0.173
iPhone
AX620A (Tuned)
0.696
0.108
0.523
0.253
0.397
AX620A (Tuned)
AX620A (Tuned)
0.788
0.225
0.661
0.443
0.529
iPhone
iPhone
0.798
0.219
0.693
0.474
0.546
ρ-Vision
-
-
0.796
0.241
0.655
0.490
0.546
processing pipeline is pictured in Fig. S1c.
All associated hardware drivers, system images, benchmark
code, and datasets will soon be available at https://njuvision.
github.io/rho-vision to encourage reproducible research.
B. Experimental Analysis
Overall Evaluation. Fig. S1d showcases the efficacy of
the proposed ρ-Vision paradigm. Compared to RGB-Vision, it
provides a notable 3 % detection accuracy increase. The same
YOLOv8-S is just retrained using RAW images without any
dedicated network model engineering. It reduces the latency by
72 %, a critical advancement for autonomous driving applica-
tions. Furthermore, the 62 % reduction in power consumption
presents significant advantages of ρ-Vision for AIoT devices,
where energy efficiency is crucial. The 36 % decrease in mem-
ory usage also enables the deployment of ρ-Vision on lower-
cost embedded devices. The performance improvement owes
to better-preserving scene information in the RAW domain.
The skipping of ISP generally avoids the extra computations
and memory caching, leading to a noticeable cost and latency
reduction. These promise the encouraging potential of ρ-
Vision in advancing computer vision applications for better
task performance, faster response, and less cost.
Impact of ISP used in RGB-Vision Paradigm. In Fig. S1c,
the AX620A ISP is expert-tuned. This is because default
settings used in AX620A ISP cannot provide a decent result,
which motivates us to study the impact of various ISP config-
urations on task efficiency. The ISP used in the iPhone XSmax
is also evaluated as Apple experts deliberately calibrate it for
outstanding quality. Note that the ISP is only required in the
RGB-Vision framework.
Similarly, we use iPhone RAW images from the MultiRAW
dataset in experiments. We have different ISP combinations for
RGB-Vision to train and test RGB images (converted from the

## Page 21

3
same set of iPhone RAWs). The training and testing split is
the same for either RGB-domain or RAW-domain processing.
As in Table S1 for the RGB-Vision category, the training
ISP converts iPhone RAW images to the corresponding RGB
samples to train YOLOv8-S, while the testing ISP is used to
generate RGB samples (from iPhone RAW images) for testing
previously trained YOLOv8-S.
The setup using the same iPhone ISP to generate RGB
images for training and testing provides the best performance
(see the last row of RGB-Vision in Table S1). Although we
have tried our best to fine-tune the AX620A ISP to mimic the
iPhone ISP, the setup using the same AX620A ISP (Tuned)
to generate RGB images for training and testing is inferior to
the case using the iPhone ISP that is deliberately calibrated
by Apple imaging experts, e.g., 0.529 vs. 0.546 mAP. The
detection performance is sharply degraded if we use different
ISPs to generate training and testing RGB samples (see 1st
and 2nd rows of Table S1 in RGB-Vision), suggesting that
the ISP configuration is vital for task performance.
Fig. S2 visualizes detection results on testing images, further
confirming the observations in Table S1 where inappropriate
use of ISPs would lead to catastrophic performance degrada-
tion (see missing objects in the first column).
By contrast, under the ρ-Vision setup, YOLOv8-S is trained
and tested on iPhone RAW images directly. The average
detection performance is the same as using the iPhone ISP for
both training and testing in RGB-vision. More importantly,
expert tuning or dedicated calibration of ISP is no longer
required. All of these suggest the encouraging prospects of
using ρ-Vision in vision tasks.
Challenging Imaging Conditions are additionally exam-
ined to compare the efficiency of ρ-Vision and RGB-Vision
pipelines. Two representative contexts are considered: the low-
light illumination with high-noise levels and the scenario with
high dynamic range (HDR) conditions.
Low-light illumination with high noise scenario is evaluated
with object classification. We closely follow [S1] to perform
the task, which involves training a MobileNet-V1 using noise-
augmented ImageNet samples, then testing real-world noisy
images acquired using a Google Pixel camera under low-
light/high-noise conditions.
As for RGB-Vision, we directly train an RGB-domain
MobileNet-V1 using the ImageNet dataset (RGBIN) (with
noise augmentation). In the meantime, we respectively use
AX620A ISP and AX620A AI-ISP to transform RAW images
acquired using Google Pixel camera (RAWGP) to the corre-
sponding RGB datasets, e.g., RGBAX and RGBAX−AI to test
aforementioned RGB-domain MobileNet-V1.
As for ρ-Vision, we first train our Unpaired CycleR2R
model using clean RAW and RGB images from the Google
Pixel and ImageNet datasets, i.e., RAWGP and RGBIN, re-
spectively. Then, we use the invISP module in this Unpaired
CycleR2R to convert RGB images in ImageNet to simulated
RAW samples, i.e., simRAWIN, to train the RAW-domain
MobileNet-V1. The same noise augmentation is performed
upon simRAWIN. Such a RAW-domain MobileNet-V1 tests
RAW samples directly from RAWGP.
Evaluations presented in Table S2 clearly evidence the supe-
riority of ρ-Vision paradigm. Notable reductions are reported
for power consumption, memory footprint, and computational
latency, owing to removing the ISP subsystem in the proposed
ρ-Vision framework.
ρ-Vision only requires 0.006 J for task inference, compared
to 0.128 and 0.162 J consumed by RGB-Vision methods
using AX620A ISP and AX620A AI ISP. Furthermore, it
exhibits the lowest latency at 2.71 ms, a substantial decrease
from the 48.65 ms and 64.75 ms observed with the methods
using AX620A ISP and AX620A AI ISP. This is because
small-size images, e.g., 224×224, are used in the classifier,
but ISPs must process images with the original resolution
(2560×1440). Such a sharp increase in data volume increases
power consumption, memory footprint, and latency.
ρ-Vision also presents better classification accuracy. We
attribute it to noise separation and suppression in the RAW
domain being more tractable than in the RGB domain (after
a serial nonlinear transformation) [S1].
Notably, the AX620A AI ISP does not enhance classifica-
tion performance under such extreme low-light conditions, as
AX620A AI ISP models are typically trained for some specific
cameras and may not generalize well to a new camera from
the above discussions.
HDR conditions are studied with the detection task. 24-bit
LUCID TRI054S RAW images (RAWLT) covering the tunnel
exit scenes are used. These HDR scenes are often encountered
when driving through the tunnel and simultaneously experienc-
ing extraordinarily bright and dark regions.
As for ρ-Vision, we train the RAW-domain detector
(YOLOv8-S) using RAWLT. In contrast, RAW samples in
RAWLTare first converted to RGB counterparts using the
AX620A ISP to train the RGB-domain detector used in the
RGB-Vision framework.
Besides the reductions in power consumption, memory foot-
print, and latency, the ρ-Vision framework achieves superior
mAP across all categories, particularly in detecting traffic
lights and signs (e.g., labeled as “Tr. L.” and “Tr. S.”) in
Table S3. The improvement in mAP indicates the enhanced
capability of the ρ-Vision to discern features in HDR con-
ditions. This is essential for applications such as autonomous
driving, where accurate and prompt traffic detection is crucial.
The combination of reduced latency, lower power con-
sumption, and memory usage, along with higher mAP scores,
affirms the effectiveness of the ρ-Vision framework in chal-
lenging HDR scenarios, highlighting its potential for real-
world applications where both performance and efficiency are
of paramount importance.
S.II. DETAILS OF THE UNPAIRED CYCLER2R
A. Architecture of Basic Neural Network
Table S4 details the architecture of the basic neural network
E (·) used in Unpaired CycleR2R. This basic network E (·)
consists of five layers in total and is used for IEM (Illumi-
nation Estimation Module), AWB (Auto White Balance), BA
(Brightness Adjustment), and CC (Color Correction). The first
layer applies the 5×5 convolution with 32 channels, and the

## Page 22

4
TABLE S2: Classification Accuracy of RGB-Vision and ρ-Vision Frameworks Under Low-Light Conditions. Latency
measures the total processing duration by both the ISP and model, as well as the power consumption (Power.) and memory
requirements (Mem.) for each method, besides the Top-1 classification accuracy (Acc.). *The results of Google Pixel ISP are
copied from the paper [S1]. The “invISP” is used in ρ-Vision to generate simulated RAW samples to train the classifier, while
RGB-vision methods do not require this step. RGB-Vision methods train the RGB-domain classifier using RGB images from
the ImageNet dataset (RGBIN) while ρ-Vision trains the RAW-domain classifier using simulated RAW images generated using
the invISP. RAW images acquired by Google Pixel (RAWGP) [S1] under extreme low-light conditions are used for evaluation.
In the RGB-Vision pipeline, these RAW images are converted using different ISPs to RGB samples for using the RGB-domain
classifier, while in the ρ-vision paradigm, these RAW images are directly fed to the RAW-domain classifier.
Method
invISP
Classifier
Latency
Power.
Mem. Acc.
Train
Train
Test
ISP
Model
RGB-Vision w/ AX620A ISP
-
RGBIN
RGBAX
48.65 ms 2.73 ms
0.128 J 65 MB
0.0
RGB-Vision w/ AX620A AI-ISP
-
RGBIN
RGBAX-AI
64.75 ms 4.36 ms
0.162 J 81 MB
0.0
RGB-Vision w/ *Google Pixel ISP
-
RGBIN
RGBGP
-
-
-
-
1.4
ρ-Vision
RGBIN, RAWIN
simRAWIN
RAWGP
0 ms
2.71 ms
0.006 J 25 MB 19.8
TABLE S3: Comparative Analysis of RGB-Vision and ρ-Vision Frameworks in High Dynamic Range (HDR) Scenarios.
The RAW-domain detector is calibrated with 24-bit LUCID TRI054S RAW images (RAWLT). The RGB-domain detector is
trained and evaluated on RGB images generated using AX620A ISP (RGBAX). Latency encompasses the total processing time
of both the ISP and the detection model. We present the power consumption (Power.) and memory footprint (Mem.) alongside
the mean Average Precision (mAP). Abbreviations “Tr. L.” and “Tr. S.”, denote traffic light and traffic sign, respectively.
Framework
Detector
Latency
Power.
Mem.
APCar
APTr. L
APTr. S
mAP
Train
Test
ISP
Model
RGB-Vision
RGBAX
RGBAX
48.55 ms
17.07 ms
0.152 J
55 MB
81.3
27.9
61.2
56.8
ρ-Vision
RAWLT
RAWLT
0 ms
18.18 ms
0.058 J
35 MB
84.8
35.5
69.7
63.3
subsequent two layers use 3×3 convolutions and 64 channels.
The final two layers use simple linear layers instead.
The example of “Conv: k5c32s2” stands for a convolutional
layer having convolutions with spatial kernel size at 5×5
(k5), 32 channels (c32), and a stride of two based spatial
downsampling (s2) at both dimensions. The same convention
is applied to the linear layer (Linear) and average pooling layer
(Avg Pool). “Leaky RELU” [S4] is used as the activation, and
“Mean” stands for the average operator in the spatial domain
for each channel. Considering the output channel of E (·) is
specific for different purposes across aforementioned modular
components, we mark it using a predefined variable Cout.
B. Architectures of Discriminators
As in the main paper, Dcolor and Dbright are applied to
measure the similarity between generated and real images.
Dcolor stacks five convolutional layers with Leaky ReLU [S4]
and Dbright uses five linear layers instead to process 1D
grayscale histogram. Details of kernel size, channels, and
strides are listed in Tabel. S4.
C. Gamma Correction Standard
Gamma correction matches the non-linear characteristics of
a display device or human perception [S3]. We adopt the
correction function recommended in ITU-R BT. 709 stan-
dard [S4], noted as fg, which is widely used in commodity
ISPs today [S4].
y = fg ◦xcc
=
(
12.92 · xcc,
xcc ≤0.00304,
1.055 · x1/2.4
cc
−0.055,
xcc > 0.00304.
(S1)
Correspondingly, the inverse function gg is:
xcc = gg ◦xg
=







y
12.92,
y ≤0.04045,
y + 0.055
1.055
2.4
,
y > 0.04045.
(S2)
S.III. DETAILS OF Distribution Analysis of RAW images
A. The proof of the equation (28)
We start from the loss function L:
L =
1
H × W (w ∗(P −0.5) + b −ˆy)2 ,
(S3)
where w ∈RS×S is the convolution kernel with kernel size
S.
Then the partial derivative of w ∈w could be formulated
as:
∂L
∂w =
1
H × W
H
X
j=0
W
X
i=0
2 (yij −ˆy) (xij+mn −0.5)
(S4)

## Page 23

5
where xij+mn ∈P and mn is the shift position of w accord-
ing to the kernel center of w. yij is the convolution output
at position ij. To calculate yij, we define xw
ij as a window
of P with the same size of w located at ij. Considering the
similarity among adjacent pixels, for a neighborhood pixel of
xij, i.e., xneibor ∈xw
ij, we have xneibor = xij + δ, where
δ follows a Gaussian distribution with zero mean. Thus, yij
could be expanded as:
yij = (xij −0.5)
X
w + +
X
wδ.
(S5)
For simplify, we use ˜x and ˜µ to replace x −0.5 and µ −0.5,
respectively. Besides, we set A = P w, B = + P wδ, C =
2A, D = 2 (B −ˆy). Having yij = A˜x + B, the ∂L
∂w will be:
∂L
∂w = 2E [(y −ˆy) (x −0.5)]
= 2E [(A˜x + B −ˆy) ˜x]
= 2E

A˜x2 + (B −ˆy)˜x

= 2E [A] E
˜x2
+ 2(E [B] −ˆy)E [˜x]
= 2A(˜µ2 −σ2) + 2(b −ˆy)˜µ
= C(˜µ2 −σ2) + D˜µ.
(S6)
Since µ and σ are independent and we only concern with
the impact of p (µ), we set Var

σ2
to a constant. Then the
variance could be expanded as:
Var
∂L
∂w

= Var

C ˜µ2 + D˜µ

+ Var

Cσ2
= E
h C ˜µ2 + D˜µ
2i
−E

C ˜µ2 + D˜µ
2
+ const
= E

C2˜µ4
+
E

CD˜µ3
+ E

D2˜µ2
−
 E

C ˜µ2
+
E [D˜µ]
2 + const
= E
h C ˜µ22i
−
 E

C ˜µ22
+ E
h
(D˜µ)2i
−(E [D˜µ])2 + const
= Var

C ˜µ2
+ Var [D˜µ] + const
= C2Var

˜µ2
+ D2Var [˜µ] + const.
(S7)
TABLE S4: Network settings of Unpaired CycleR2R.
Basic Encoder E (·)
Discriminator Dcolor
Discriminator Dbright
Conv: k5c32s2
Conv: k4c64s2
Linear: c1024
Leaky RELU
Leaky RELU
Leaky RELU
Avg Pool: s2
Conv: k4c128s2
Linear: c1024
Conv: k3c64s2
Leaky RELU
Leaky RELU
Leaky RELU
Conv: k4c256s2
Linear: c256
Avg Pool: s2
Leaky RELU
Leaky RELU
Conv: k3c64s1
Conv: k4c512s2
Linear: c256
Leaky RELU
Leaky RELU
Leaky RELU
Mean
Conv: k4c1s2
Linear: c1
Linear: c256
Mean
-
Linear: cCout
-
-
B. The proof of the equation (29)
Given the µ following the distribution in (25), the Var [˜µ]
could be written as:
Var [˜µ] = Var [µ −0.5] = Var [µ]
=
Z 1
0
[µ −E (µ)]2 p (µ) dµ
=
Z 1
0
(µ −0.5)2 (kµ2 −kµ + k
6 + 1)dµ
= F(µ = 1) −F(µ = 0)
= ( 1
21 −
k
720) −(−k
144 −1
24)
=
k
180 + 1
12,
(S8)
where F (µ) = k

µ5
5 −µ4
2 + µ3
12 −µ2
8

+ k
18
 µ −1
2
3 .
Thus, Var
 ∂L
∂w

will be:
Var
∂L
∂w

≈D2Var [˜µ] + const
= D2
 k
180 + 1
12

+ const
= D2 k
180 + const.
(S9)
S.IV. RAW-DOMAIN CLASSIFICATION
In this section, we present the application of our Unpaired
CycleR2R model for the classification task in the RAW
domain.
A. Datasets and Baselines
We utilize the identical dataset for training and testing as
in [S1]. For generating the training set, we use ImageNet [S3]
to generate simulated RAW images with noises. As for testing,
a real-world RAW dataset captured by a Google Pixel camera,
e.g., RAWGP, is used. This dataset collects images acquired
with low-light conditions spanning a range of illumination
from 1 lux to 200 lux and containing 1103 images in 40
categories.
We employed the MobileNet-V1 [S4] for classification as
suggested by [S1].
As for the proposed ρ-Vision, Unpaired CycleR2R is first
trained using RGB images in ImageNet (RGBIN) and Google
Pixel RAWs (RAWGP) to generate a simulated RAW dataset
(simRAWIN). This simRAWIN
is augmented with noises
and applied to train the RAW-domain classifier MobileNet-
V1. Consequently, the trained RAW-domain MobileNet-V1
examines the testing RAWs from RAWGP for task inference.
As for the Anscombe ISP method proposed in
[S1],
ImageNet RGB images (RGBIN) undergo mosaic operations
to generate simulated RAWs, which are then injected with
Gaussian-Poisson noise to produce noisy simRAWs. The train-
ing has two steps: First, the Anscombe ISP is trained with
paired noisy RAW and clean RGB images. Second, Anscombe
ISP and Imagenet pre-trained MoblieNet-V1 are jointly trained
using noisy simRAWs and classification label annotations.
During the testing, the Anscombe ISP converts Google Pixel

## Page 24

6
TABLE S5: Classification Accuracy On Google Pixel RAW images.
Method
invISP
Classifier
Top-1 Acc.
Top-5 Acc.
# Parameters
FLOPs
Train
Train
Test
Anscombe ISP*[S1]
-
RGBAns-ISP
RGBAns-ISP
33.1
58.4
4.28
282
Mosaic RAW*[S1]
-
simRAWIN
RAWGP
27.0
52.5
4.23
181
Unpaired CycleR2R
RGBIN, RAWGP
simRAWIN
RAWGP
35.5
72.1
4.23
181
* Both the Anscombe ISP and Mosaic RAW apply simple mosaic operations to generate RAW samples from the corresponding RGB
images. They don’t need to train the invISP.
Input Image
Noise Channel
Grad-CAM
Noise
Clean
w/ Noise Input
w/ Clean Input
w/ Noise Input
w/ Clean Input
RGB
RAW
RGB
RAW
Fig. S3: Visualization of Classifier Response to Noisy and Clean Inputs The “RGB” rows represent the processing using
the Anscombe ISP [S1] where it inputs the RGB image for classification; In contrast, the “RAW” rows stand for the processing
using Unpaired CycleR2R where the RAW images are directly processed. Noise is augmented upon the clean inputs to form
Noisy samples. The “Noise Channel” is the feature channel in the shallow layer “Conv2d 0” that presents the maximum
difference when processing the noise and clean inputs respectively. The Grad-CAM [S2] visualizations are based on the last
convolutional layer “Conv2d 13 pointwise”. A comparison between the “Noise Channel” under different inputs reveals that
the RAW-domain classifier is adept at extracting noise patterns, effectively separating noise from the signal, which results
in Grad-CAM visualizations that more closely resemble the clean input. In contrast, the RGB-domain classifier struggles
to disentangle noise from the signal due to the complex non-linear processing by the Anscombe ISP, leading to significant
deviations in Grad-CAM under noisy conditions and consequently to misclassification.

## Page 25

7
RAW images (RAWGP) to the corresponding RGB format
(RGBAns-ISP) for classification.
As for the Mosaic RAW method [S1], ImageNet images
are simply mosaiced to drive RAW samples to form the
simRAWIN. Noise is then augmented onto the simRAWIN to
train the RAW-domain classifier. Subsequently, samples in
(RAWGP) are tested directly.
Note that noise augmentation closely follows the studies
in [S1] for all approaches.
B. Comparative Studies of RAW-domain Classification
Table S5 reports the image classification under low-light
illumination with high noises. The proposed ρ−V ision using
Unpaired CycleR2R demonstrates the compellingly superior
performance to the approaches, e.g., Anscombe ISP and Mo-
saic RAW, provided by [S1].
The gain of the proposed Unpaired CycleR2R to the Mosaic
RAW owes the better characterization of real-life RAW images
in training/devising the invISP to generate realistic simRAWs.
The Mosaic RAW approach [S1], instead, only applies the
basic mosaicking by simply neglecting the impacts of gamma
correction and white balance that are vital in the transforma-
tion between RGB and RAW space..
The improvement of the Anscombe ISP to the Mosai RAW
is due to the mapping between a noisy RAW image and the
corresponding clean RGB sample offered by the Anscombe
ISP, which significantly helps the subsequent task.
The gain of the proposed Unpaired CycleR2R to the
Anscombe ISP is attributed to the better noise separation
and suppression in the RAW domain. This improvement is
visually corroborated in Fig. S3, where the “Noise Channel”
columns under the Unpaired CycleR2R method (RAW row)
exhibit a more apparent distinction between noisy and clean
features. The efficacy of our model in noise modeling and
separation in the RAW domain, as proofed in
[S1], is
further evidenced by the Grad-CAM visualizations. These
visualizations of noisy inputs are similar to those generated
from clean inputs, illustrating the model’s ability to preserve
essential image characteristics despite noise. In contrast, the
Anscombe ISP (RGB row) reveals a significant disparity in the
Grad-CAM outputs when comparing noisy and clean inputs,
which may lead to classification errors.
Our Unpaired CycleR2R achieves this superior noise
discrimination without increasing computational complexity,
thereby maintaining the same level of FLOPs as the Mosaic
RAW (lower than the Anscombe ISP).
S.V. RAW-DOMAIN SEGMENTATION
In the main text of this paper, the detection task is success-
fully executed in the RAW domain with superior performance
to that using the same RGB-domain model. Here we explore
the feasibility of RAW-domain segmentation. Similar to the
discussions in Sec. 5.2 and 6.2, we first demonstrate that
the segmentation model trained with simRAW images can
directly infer the segmentation cues upon the real RAW
images. Second, a few-shot finetuning simRAW-pretrained
segmentation model using limited labeled real RAW images
further improves its performance and shows consistent gains to
the model trained from scratch. Finally, ablation studies show
that gamma correction is also vital for segmentation tasks in
the RAW domain.
A. Datasets
Cityscapes [S5] is a large-scale dataset recorded in different
urban streets in Europe containing 5,000 frames with high-
quality pixel-level segmentation annotations. Considering the
different traffic signs in China where the MultiRAW is cap-
tured, we use a communal subset including road, building,
fence, traffic light, sky, person, car, truck, and bus for evalu-
ation. Following the setup in Sec. 5.2 of the main paper, we
convert the RGB samples, a.k.a RGBc, into simRAW image set
simRAWc to train/refine RAW-domain segmentation model.
B. Training Details
We use the famous HRNetv2 [S5] as our segmentation
network. All segmentation models are optimized by a SGD
optimizer with 0.9 momentum, 5 × 10−4 weight decay and
initial learning rate of 10−2 dropped into 10−4 linearly. The
batch size is set as 8, and inputs are randomly cropped into
512 × 1024 with random flip augmentation. The experiments
are conducted using an Nvidia 3090Ti GPU.
C. Comparative Studies of RAW-domain Segmentation
Table S6 and Fig. S4 compares our Unpaired CycleR2R
and other methods using invISP approach [S1, S1, S1, S2] and
domain-adaptation (DA) solution [S6, S7]. It can be seen that
Unpaired CycleR2R outperforms the state-of-the-art CycleISP
by a significant margin of 7 mIoU and improves the IoU across
all classes of objects. More gains are presented against other
approaches.
Our model also surpasses the RGB Baseline on mIoU. Note
that this RGB Baseline is prevalent in real-world applications.
Such a convincing performance suggests the potential for
RAW-domain segmentation. We also observe the lower IoU
for some specific classes of objects between our method and
the RGB Baseline. This is probably due to the optimization
strategy for maximizing the overall performance but not bal-
ancing each class. This is an interesting topic for future study.
Apparently, inputting real RAW images to the RGB-domain
segmentation model directly for task execution is a failure, as
exemplified in the Naive Baseline, e.g., mIoU of 11.1 versus
the mIoU of 47.5 in the RGB Baseline, which is due to the
large discrepancy between the RGB-domain and RAW-domain
models.
Implementation
Friendliness.
As
aforementioned
in
Sec. 5.2, our method could generate simRAW images to train
task-dependent models. However, DA-based approaches [S1,
S1] designed for object detection tasks could not be applied
to segmentation tasks. And DA-based segmentation meth-
ods [S6, S7] could not support the detection task either.

## Page 26

8
RAW image
■InvGamma [S2]
■CycleISP [S1]
■CIE-XYZ [S1]
■MBISPLD [S1]
Ground-truth
♦DAFormer [S6]
♦HRDA [S6]
♠RGB Baseline
⋆Ours
Road
Build.
Fence
Tr. L.
Sky
Person
Car
Truck
Bus
N/A.
Fig. S4: Qualitative Visualization of Pretrained RAW Segmentation Model. Example predictions show better recognition
of buildings, sky, and traffic lights by our Unpaired CycleR2R on Cityscapes RGB →iPhone RAW. Gamma correction and
brightness adjustment have been applied to RAW images for a better view.

## Page 27

9
TABLE S6: mIoU (Mean Intersection over Union) of Segmentation on the testing set of iPhone RAW images. RGB-domain
segmentation model is trained using original RGB images in Cityscapes [S5] (e.g., RGBc); Various simRAW datasets associated
with RGBc are generated using different methods which are marked as simRAWc to train RAW-domain segmentation model.
The testing RAW images in iPhone RAW RAWi and their paired RGB images in RGBi converted using built-in iPhone ISP
are tested accordingly. HRNetv2 [S5] is used as the base segmentation model. ♠Baselines, ♦Domain Adaptation Solutions,
■invISP Methods, ⋆Ours.
Method
invISP
Segmentor
Road Build. Fence Tr. L. Sky Person Car Truck Bus mIoU
Train
Train
Test
♠Naive Baseline
-
RGBc
RAWi
0.3
21.6
14.8
5.7
20.7
0.4
30.0
0.4
6.2
11.1
♠RGB Baseline
-
RGBc
RGBi
89.6
65.1
35.6
20.7 96.1
11.1
62.9 21.5 25.3 47.5
♦DAFormer (CVPR’22) [S6]
-
RGBc, RAWi RAWi
75.8
49.5
15.2
1.5
90.0
5.3
58.3
0.2
6.3
32.9
♦HRDA (ECCV’22) [S7]
-
RGBc, RAWi RAWi
73.8
69.1
38.5
12.3 80.6
15.0
51.2 16.2 20.9 42.0
■InvGamma (ICIP’19) [S2]
RGBi, RAWi
simRAWc
RAWi
47.5
55.7
31.2
8.3
90.0
7.3
23.9 11.2 17.6 32.5
■CycleISP (CVPR’20) [S1]
RGBi, RAWi
simRAWc
RAWi
84.8
63.9
35.0
18.0 86.3
9.7
55.7 18.0 20.6 43.6
■CIE-XYZ Net (TPAMI’21) [S1] RGBi, RAWi
simRAWc
RAWi
78.7
64.4
36.7
3.0
84.2
5.4
48.6
2.3
15.4 37.6
■MBISPLD (AAAI’22) [S1]
RGBi, RAWi
simRAWc
RAWi
72.5
60.8
39.4
7.3
78.6
13.3
41.0 17.7 20.8 39.0
⋆Unpaired CycleR2R
RGBc, RAWi
simRAWc
RAWi
88.9
70.5
40.9
24.7 95.5
21.4
64.3 19.1 30.0 50.6
Build. ←Building; Tr. L. ←Traffic Light.
0
20
40
60
80
100
Percentage of used data
20
30
40
50
60
70
mIoU
21.4
33.5
43.044.2
48.8
56.8
64.1
50.651.2
53.8
55.9
57.3
62.9
67.6
scratch
pretrained
Fig. S5: Few-shot finetuning using limited camera RAWs.
The simRAW-pretrained HRNetv2 [S5] is obtained by using
samples in simRAWc generated by our Unpaired CycleR2R,
which is then finetuned using limited camera RAW images;
and the “scratch” model is randomly initialized and then
trained using the same number of labeled real RAW images.
D. Comparative Studies of Few-Shot Finetuning
The performance of the simRAW-pretrained segmentation
model could be further boosted by feeding more real labeled
RAW images. We further finetune our segmentation model
using our MultiRAW dataset (iPhone XSmax) with all classes.
As depicted in Fig. S5, the segmentation accuracy is improved
and consistently outperforms the scratch model which is
initialized randomly and then trained using the same labeled
real RAW images.
S.VI. EXTRA QUANTITATIVE VISUALIZATION
In Fig. S6, we present a visual comparison between our
simulated RAW images and real RAW images. We also offer
more qualitative visualizations of our lossy RIC at low Bits-
rate and high Bits-rate in Fig. S7 and Fig. S8 respectively.
Similar to the results in the main content of this work,
we can clearly observe the subjective improvements of the
proposed lossy RIC compared to the HEVC and VVC. Es-
pecially for the traffic light and car information, our lossy
RIC provides sharper and less noisy reconstructions closer
to the ground truth samples. Also, we give visualizations of
progressive decoding using our lossless RIC within various
cameras in Fig. S9-S11. Our lossless RIC could provide low-
resolution previews for different cameras (iPhone XSmax,
Huawei P30pro, and asi 294mcpro) and different scenes (both
daylight and nighttime), which is helpful for professional
photography and network transmission.
REFERENCES
[S1] S. Diamond, V. Sitzmann, F. Julca-Aguilar, S. Boyd,
G. Wetzstein, and F. Heide, “Dirty pixels: Towards end-
to-end image processing and perception,” ACM Transac-
tions on Graphics (TOG), vol. 40, no. 3, pp. 1–15, 2021.
3, 4, 5, 6, 7
[S2] R. R. Selvaraju, M. Cogswell, A. Das, R. Vedantam,
D. Parikh, and D. Batra, “Grad-cam: Visual explanations
from deep networks via gradient-based localization,” in
Proceedings of the IEEE international conference on
computer vision, 2017, pp. 618–626. 6
[S3] J. Deng, W. Dong, R. Socher, L.-J. Li, K. Li, and
L. Fei-Fei, “Imagenet: A large-scale hierarchical image
database,” in 2009 IEEE conference on computer vision
and pattern recognition.
Ieee, 2009, pp. 248–255. 5

## Page 28

10
µφ −2σφ
µφ −σφ
µφ
µφ + σφ
µφ + 2σφ
φ
µθ −2σθ
µθ −σθ
µθ
µθ + σθ
µθ + 2σθ
θ
real RAW
(a) simRAW is a superset of real RAW data
µφ −3σφ
µφ
µφ + 3σφ
φ
µθ −3σθ
µθ
µθ + 3σθ
θ
(b) simRAW examples
(c) Testing RGB
(d) Random real RAW images from multiRAW dataset
(e) simRAW w/o IEM
(f) simulating RAW images by injecting noise to E−1(·) outputs w/o using IEM
Fig. S6: Evaluation of the Illumination Estimation Module (IEM). Demosaicing has been applied to all images to enhance
visibility. (a) Adapting IEM to generate the simRAW’s coverage using the mean color, where the color of each point ϕi,
θj represents the average color of a simRAW generated by sampled illumination parameters ϕi, θj. In contrast, red markers
indicate the average color of real RAW images. It clearly reveals that adapting IEM can cover all real-world illumination
conditions in real RAW data. (b) simRAW examples generated by our Unpaired CycleR2R with various ϕ, θ, illustrating the
IEM’s ability to produce a wide range of illumination variations. (c) The corresponding RGB image fed into the invISP of
our Unpaired CycleR2R, which is from the BDD100K dataset. (d) Random real RAW images from the multiRAW dataset,
displaying the natural variability in illumination and color temperature. (e) Simulating a RAW image without using IEM, which
can only produce a single simRAW per RGB input due to the absence of probabilistic illumination estimation. (f) Simulating
RAW images by injecting noise to E−1(·) outputs, which can produce multiple simRAW samples without requiring IEM but
demonstrate unrealistic diversity induction in RAW Images. E−1(·) is defined in invISP (see Fig. 2 in the main paper).
[S4] A. G. Howard, M. Zhu, B. Chen, D. Kalenichenko,
W. Wang, T. Weyand, M. Andreetto, and H. Adam,
“Mobilenets: Efficient convolutional neural networks
for
mobile
vision
applications,”
arXiv
preprint
arXiv:1704.04861, 2017. 5
[S5] M. Cordts, M. Omran, S. Ramos, T. Rehfeld, M. En-
zweiler, R. Benenson, U. Franke, S. Roth, and B. Schiele,
“The cityscapes dataset for semantic urban scene under-
standing,” in Proc. of the IEEE Conference on Computer
Vision and Pattern Recognition (CVPR), 2016. 7, 9
[S6] L. Hoyer, D. Dai, and L. Van Gool, “Daformer: Im-
proving network architectures and training strategies for
domain-adaptive semantic segmentation,” in Proceedings
of the IEEE/CVF Conference on Computer Vision and
Pattern Recognition, 2022, pp. 9924–9935. 7, 8, 9
[S7] ——, “Hrda: Context-aware high-resolution domain-
adaptive
semantic
segmentation,”
arXiv
preprint
arXiv:2204.13132, 2022. 7, 9

## Page 29

11
HEVC
HECV-10bits
Ours
0.010 bpp / 41.73 dB
0.010 bpp / 42.28 dB
0.010 bpp / 44.89 dB
VVC
VVC-12bits
GT
0.010 bpp / 42.94 dB
0.010 bpp / 43.87 dB
12 bpp / -
Fig. S7: Qualitative Visualization of Lossy RIC at Low Bits-rate. Reconstructions and close-ups of the HEVC, VVC, and
our method. Corresponding bpp and PSNR are marked. Gamma correction and brightness adjustment have been applied for a
better view. Zoom for better details.

## Page 30

12
HEVC
HECV-10bits
Ours
0.031 bpp / 44.73 dB
0.031 bpp / 46.05 dB
0.032 bpp / 48.46 dB
VVC
VVC-12bits
GT
0.032 bpp / 45.25 dB
0.032 bpp / 46.95 dB
12 bpp / -
Fig. S8: Qualitative Visualization of Lossy RIC at High Bits-rate. Reconstructions and close-ups of the HEVC, VVC, and
our method. Corresponding bpp and PSNR are marked. Gamma correction and brightness adjustment have been applied for a
better view. Zoom for better details.

## Page 31

13
0.14 bpp / 25.55 dB
0.21 bpp / 29.08 dB
0.48 bpp / 34.78 dB
1.53 bpp / 44.12 dB
5.62 bpp / GT
0.13 s / 22.46 dB
0.24 s / 25.75 dB
0.35 s / 30.93 dB
0.50 s / 37.45 dB
0.67 s / GT
0.05 bpp / 31.98 dB
0.11 bpp / 35.64 dB
0.33 bpp / 40.81 dB
1.17 bpp / 48.76 dB
4.46 bpp / GT
0.11 s / 20.58 dB
0.22 s / 22.32 dB
0.36 s / 24.13 dB
0.58 s / 26.76 dB
0.73 s / GT
Fig. S9: Qualitative Visualization of Lossless RIC Progressive Decoding (iPhone XSmax). The gradual reconstruction of
RAW images and their corresponding RGB images converted by an in-camera ISP. Bits per pixel (bpp) / PSNR (dB) is shown
under RAW images. Decoding latency (s) / PSNR (dB) is also listed below RGB images. PSNR is derived against the GT
(ground truth). Gamma correction and brightness adjustment have been applied for a better view. Zoom for more details.

## Page 32

14
0.07 bpp / 34.41 dB
0.13 bpp / 38.60 dB
0.36 bpp / 44.27 dB
1.20 bpp / 51.06 dB
4.32 bpp / GT
0.13 s / 24.85 dB
0.23 s / 28.48 dB
0.34 s / 33.24 dB
0.59 s / 38.75 dB
0.74 s / GT
0.05 bpp / 31.70 dB
0.11 bpp / 34.77 dB
0.37 bpp / 39.78 dB
1.40 bpp / 45.96 dB
5.45 bpp / GT
0.18 s / 24.34 dB
0.23 s / 26.32 dB
0.36 s / 27.88 dB
0.58 s / 29.95 dB
0.71 s / GT
Fig. S10: Qualitative Visualization of Lossless RIC Progressive Decoding (Huawei P30pro). The gradual reconstruction
of RAW images and their corresponding RGB images converted by an in-camera ISP. Bits per pixel (bpp) / PSNR (dB) is
shown under RAW images. Decoding latency (s) / PSNR (dB) is also listed below RGB images. PSNR is derived against the
GT (ground truth). Gamma correction and brightness adjustment have been applied for a better view. Zoom for more details.

## Page 33

15
0.03 bpp / 29.67 dB
0.08 bpp / 33.23 dB
0.25 bpp / 36.85 dB
1.08 bpp / 43.69 dB
3.58 bpp / GT
0.12 s / 19.67 dB
0.23 s / 22.18 dB
0.34 s / 25.26 dB
0.59 s / 29.89 dB
0.82 s / GT
0.02 bpp / 31.68 dB
0.04 bpp / 35.41 dB
0.09 bpp / 40.65 dB
0.37 bpp / 48.04 dB
1.05 bpp / GT
0.12 s / 20.49 dB
0.23 s / 22.57 dB
0.39 s / 25.42 dB
0.60 s / 29.72 dB
0.80 s / GT
Fig. S11: Qualitative Visualization of Lossless RIC Progressive Decoding (asi 294mcpro). The gradual reconstruction of
RAW images and their corresponding RGB images converted by an in-camera ISP. Bits per pixel (bpp) / PSNR (dB) is shown
under RAW images. Decoding latency (s) / PSNR (dB) is also listed below RGB images. PSNR is derived against the GT
(ground truth). Gamma correction and brightness adjustment have been applied for a better view. Zoom for more details.
