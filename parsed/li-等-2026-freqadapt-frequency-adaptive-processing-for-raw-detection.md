<!-- parsed from: Li 等 - 2026 - FreqAdapt Frequency-Adaptive Processing for RAW Detection.pdf -->
<!-- pages: 16 -->

## Page 1

FreqAdapt: Frequency-Adaptive Processing for RAW Object Detection
Hanxi Li1,2, Huiling Li3
1University of Science and Technology China, 2Li Auto Inc, 3Hunan University
lihanxi@mail.ustc.edu.cn, lhl@hnu.edu.cn
Abstract
Existing object detection methods predominantly utilize
sRGB inputs, which are compressed from RAW sensor data
using Image Signal Processors (ISP) originally designed
for visualization purposes. Compared to RGB images, RAW
images possess favorable noise characteristics and richer
information representation, which are crucial for object de-
tection, particularly under challenging conditions such as
adverse weather or low-light environments. In this paper,
we propose FreqAdapt, a lightweight module for adaptive
RAW data enhancement in the frequency domain. Unlike
traditional spatial domain processing methods, FreqAdapt
innovatively maps ISP operations to the Fourier frequency
domain and performs domain separation based on the physi-
cal properties of ISP operations, ensuring each operation is
performed in its most suitable domain. Meanwhile, through
an adaptive frequency domain encoder that jointly analyzes
amplitude spectrum, phase spectrum, and RAW image fea-
tures, we provide global context for ISP parameter prediction
and employ a learnable fusion mechanism to achieve adap-
tive feature enhancement. Extensive experiments on multiple
datasets with diverse lighting and weather conditions demon-
strate that FreqAdapt achieves state-of-the-art performance
while maintaining lightweight efficiency and good physical
interpretability. Furthermore, our module can be seamlessly
incorporated into existing object detection frameworks, pro-
viding a novel solution for visual perception tasks in the
RAW domain.
1. Introduction
Most computer vision tasks today are trained and eval-
uated on standard RGB (sRGB) images, largely due to the
widespread availability of public datasets such as COCO
[31] and ImageNet [12]. The manually designed Image
Signal Processing (ISP) pipeline converts high bit-depth
RAW sensor data into 8-bit sRGB images, aiming to pro-
duce images that offer superior quality for human visual
perception [22, 48]. It typically consists of a sequence of
operations such as demosaicing, white balance adjustment,
Detection
Network
FFT
Feature 
Encoder
Phase
iFFT
Adpative 
Fusion
Amp
Enhance 
Phase
Enhance 
Amp
Amplitude ISP 
Branch
（WB,Gamma,
et）
Phase ISP
Branch
(CCM,et)
Detection
Network
FFT
Feature 
Encoder
Phase
iFFT
Adpative 
Fusion
Amp
Enhance 
Phase
Enhance 
Amp
Amplitude ISP 
Branch
（WB,Gamma,
et）
Phase ISP
Branch
(CCM,et)
(a) A simplified illustration of FreqAdapt.
(b) Performance comparison of different method.
Figure 1. (a) Illustration of the core framework of our proposed
method, highlighting the frequency-domain processing pipeline
and domain separation strategy. (b) Comparison of detection per-
formance (mAP) and computational efficiency (parameters) with
existing RAW processing methods.
color correction, tone mapping, denoising, sharpening, and
gamma correction [40]. However, certain steps within the
ISP may introduce artifacts or degradation in image quality
[15], which can adversely impact the performance of down-
stream high-level vision tasks. For instance, demosaicing
can introduce color artifacts and blur fine patterns, tone map-
ping compresses the dynamic range causing loss of details
in shadows and highlights, and aggressive sharpening can
amplify noise and create halo artifacts around edges. These
limitations become particularly pronounced under challeng-
ing conditions such as low-light environments or adverse
weather, where preserving the original sensor information is
crucial for robust object detection.
Recent research has demonstrated the advantages of uti-
lizing RAW images for computer vision tasks [14, 45, 49].
arXiv:2608.03385v1  [cs.CV]  4 Aug 2026

## Page 2

Unlike processed RGB images, RAW data preserves the
complete sensor information with higher bit-depth, wider dy-
namic range, and physically meaningful noise characteristics
[21, 46, 47]. This rich information representation has proven
beneficial not only for low-level vision tasks such as super-
resolution and denoising [23, 26, 29], but increasingly for
high-level tasks including object detection and segmentation
[7, 33, 52, 53]. By directly processing RAW data, systems
can potentially reduce complexity, lower latency, and cut
computational costs—critical advantages for real-time appli-
cations such as autonomous driving [27].
However, existing RAW-based object detection methods
face several limitations. Most approaches require complex
model architectures and training procedures that cannot be
easily integrated as plug-and-play modules[8, 45]. They
employ computationally expensive parameter searching al-
gorithms and multi-stage training strategies[34, 53] , while
some methods require additional reference data such as
normal-light RGB images or camera metadata during train-
ing [9, 55]. While these methods demonstrate promising re-
sults on benchmark datasets, they tend to be computationally
expensive and introduce unnecessary design complexities,
making them impractical for real-world deployment where
efficiency and simplicity are crucial.
In this paper, we present FreqAdapt, a novel frequency-
domain adaptive processing module for RAW image en-
hancement. Our key insight is that different ISP operations
exhibit distinct mathematical properties in the frequency
domain that can be leveraged for more efficient and effec-
tive processing. Specifically, the Fourier transform [1, 38]
decomposes images into two orthogonal components: the
amplitude spectrum encoding energy distribution and con-
trast information [5, 51], and the phase spectrum preserv-
ing structural and edge information [43]. This decompo-
sition naturally aligns with the physical characteristics of
ISP operations: as illustrated in Fig. 1, intensity-related
operations such as gamma correction and white balance
can be formulated as multiplicative transformations on the
amplitude spectrum while preserving phase information in-
tact; whereas structure-related operations like Color Cor-
rection Matrix (CCM) and detail enhancement primarily
modify inter-channel relationships, manifesting as phase
adjustments in the frequency domain [5, 17].
Through this physics-inspired domain separation strategy,
we avoid the inherent information loss in spatial domain
processing. Meanwhile, we design an adaptive frequency
encoder that jointly analyzes amplitude spectrum, phase
spectrum, and raw image statistics to provide global context
for ISP parameter prediction, and employ a learnable fusion
mechanism to achieve adaptive feature enhancement. Ex-
tensive experiments demonstrate that FreqAdapt achieves
state-of-the-art performance on multiple challenging datasets
while maintaining efficiency. Furthermore, FreqAdapt can
be seamlessly integrated as a plug-and-play module into
existing detection frameworks, providing a principled yet
practical solution for RAW-based visual perception tasks. To
summarize, our main contributions are as follows:
• We propose FreqAdapt, a lightweight and novel frequency-
domain adaptive processing module that performs domain
separation based on the mathematical properties of ISP
operations in Fourier space, achieving efficient parallel
processing while maintaining physical interpretability.
• We design an adaptive parameter prediction mechanism
that jointly analyzes amplitude spectrum, phase spectrum,
and RAW statistical features to dynamically adjust ISP
operation parameters, ensuring robust performance under
diverse lighting conditions and scene types.
• We demonstrate superior performance with fewer param-
eters than existing methods on multiple RAW detection
benchmark datasets.
2. Related Work
2.1. Image Signal Processor
Image Signal Processing (ISP) transforms RAW sensor
data into visually appealing RGB images through a series
of operations. Traditional ISP pipelines typically consist
of sequential steps including demosaicing, white balance,
color correction, tone mapping, denoising, sharpening, and
gamma correction [11, 22, 37, 40]. While these manually de-
signed components produce high-quality images for human
perception [10, 19], the sequential processing paradigm can
introduce cumulative errors and information loss [13, 15],
which adversely affects downstream vision tasks. Recent
advances in deep learning have led to various approaches
to enhance or replace traditional ISPs [4, 24, 43, 50], pri-
marily following two main directions. The first direction
focuses on RAW-to-RGB mapping, where end-to-end learn-
ing methods directly map RAW to RGB images using neural
networks [20, 43, 56], trained on paired RAW-RGB datasets
to generate visually appealing images that align with hu-
man perception. The second emerging research direction
focuses on directly leveraging RAW data to enhance down-
stream vision tasks, where differentiable ISP modules enable
joint optimization with task-specific objectives [39, 44, 54].
However, such deep network models are often large and
computationally intensive, which limits their practicality in
real-world deployment, particularly on resource-constrained
devices.
2.2. RAW Object Detection
RAW images have demonstrated significant potential for
improving object detection performance beyond sRGB, par-
ticularly under challenging conditions such as low-light and
adverse weather [8, 13, 14, 28]. Unlike processed RGB
images, RAW data preserves complete sensor information

## Page 3

denoise
A
FFT
Feature Flatten
Feature
Encoder
Amp
Phase
iFFT
Adaptive
 Fusion
Linear
Relu
Linear
BN
Relu
Conv
BN
Relu
Conv
Adaptive Fusion
Conv
BN
Relu
Conv
BN
Relu
AvgPool
AvgPool
Conv
Relu
AvgPool
Amplitude/Phase Encoder
Freq Encoder
Conv
BN
Relu
Linear
Softmax
Sigmoid
Convolution
BatchNormal
Relu
Linear
Softmax
Sigmoid
AvgPool
AdaptiveAvgPool
...
...
γ
...
...
...
Thresholds
...
T
A −
γ
Brightness
Pixel Coordinates
Real
Shapening
2
∇⊗
⊗
Brightness
Predictor
Gamma
Correction
 Noise
Reduction
 Edage
Shapening
Detail
Enhancement
AmplitudeISPBranch
PhaseISPBranch
bright
A
wb
A
White
Balance
Color
Correction
  Matrix
cm
cφ
Brightness Predictor
Gamma Correction
 Noise Reduction
Edage Shapening
Detection
Network
G(u,v)
Conv
Sigmoid
Softmax
Conv
f
≥
s
[0,1]
β
0
ail
det
φ
γA
sharp
φ
denoise
A
FFT
Feature Flatten
Feature
Encoder
Amp
Phase
iFFT
Adaptive
 Fusion
Linear
Relu
Linear
BN
Relu
Conv
BN
Relu
Conv
Adaptive Fusion
Conv
BN
Relu
Conv
BN
Relu
AvgPool
AvgPool
Conv
Relu
AvgPool
Amplitude/Phase Encoder
Freq Encoder
Conv
BN
Relu
Linear
Softmax
Sigmoid
Convolution
BatchNormal
Relu
Linear
Softmax
Sigmoid
AvgPool
AdaptiveAvgPool
...
...
γ
...
...
...
Thresholds
...
T
A −
γ
Brightness
Pixel Coordinates
Real
Shapening
2
∇⊗
⊗
Brightness
Predictor
Gamma
Correction
 Noise
Reduction
 Edage
Shapening
Detail
Enhancement
AmplitudeISPBranch
PhaseISPBranch
bright
A
wb
A
White
Balance
Color
Correction
  Matrix
cm
cφ
Brightness Predictor
Gamma Correction
 Noise Reduction
Edage Shapening
Detection
Network
G(u,v)
Conv
Sigmoid
Softmax
Conv
f
≥
s
[0,1]
β
0
ail
det
φ
γA
sharp
φ
Figure 2. Architecture of FreqAdapt. Our framework decomposes RAW images into amplitude and phase spectra via FFT, processes them
through domain-specific ISP branches, and reconstructs the enhanced image via IFFT. The Frequency RAW Encoder jointly analyzes
amplitude spectrum, phase spectrum, and RAW image features to provide global context for adaptive parameter prediction in subsequent
ISP operations. The Amplitude ISP Branch handles intensity operations (white balance, brightness, gamma, noise reduction), while the
Phase ISP Branch manages structural operations (color correction, sharpening, detail enhancement). The Adaptive Fusion Module combines
frequency-enhanced and original images.
with higher bit-depth, wider dynamic range, and physically
meaningful noise characteristics. Existing RAW object de-
tection methods can be broadly divided into three categories.
First, early works perform vision tasks directly on RAW
images [58] without modeling camera noise, which limits
Performance. Second, ISP parameter retuning adapts con-
ventional pipelines to pre-trained sRGB detectors by adjust-
ing hyper-parameters via evolutionary algorithms [36] or
gradient-based optimization [54]; recent methods such as
DynamicISP [53] and AdaptiveISP [45] further realize per-
image dynamic control to handle varying conditions. Third,
end-to-end approaches jointly optimize the ISP and the de-
tector under the detection loss [2], with neural networks
generating task-specific ISP parameters, as in GenISP [34]
and RAW-Adapter [8].
Despite progress, these solutions largely retain sequen-
tial, spatial-domain processing, which can cause cumula-
tive information loss and often entails complex training and
high computational cost. Our FreqAdapt addresses these
limitations by operating in the frequency domain, aligning
ISP functions with amplitude (intensity) and phase (struc-
ture) components. This design mitigates the information
loss inherent in spatial-domain processing, while remaining
lightweight and plug-and-play for seamless integration with
existing detection frameworks, delivering superior perfor-
mance with practical efficiency.
3. Method
We propose a Fourier Adaptive Module that separates am-
plitude and phase components through Fourier transform, ex-
ecuting different ISP functions in appropriate domains based
on their characteristics to achieve adaptive RAW image en-
hancement. This section first introduces the fundamentals
of Fourier transform and our design motivation, then details
the network architecture.
3.1. Fourier Transform and Motivation
The Fourier transform converts images from the spatial
domain to the frequency domain, providing a novel perspec-
tive for image processing. For an input image I ∈RC×H×W ,
the 2D discrete Fourier transform is defined as:
F(I)(u, v) =
H−1
X
x=0
W −1
X
y=0
I(x, y) · e−2πi( ux
H + vy
W )
(1)
The Fourier transform decomposes the image into ampli-
tude spectrum A and phase spectrum Φ:
F(I) = A · eiΦ
(2)

## Page 4

where A = |F(I)| represents the amplitude and Φ = ∠F(I)
represents the phase. The amplitude spectrum primarily con-
tains brightness, contrast, and texture information, while
the phase spectrum encodes structural patterns, edges, and
spatial relationships. This decomposition allows us to de-
sign specialized processing branches for each component,
applying ISP operations where they are most effective.
Based on these characteristics, our motivations for design-
ing the Fourier Adaptive Module include:
Frequency-domain correspondence of ISP functions: Dif-
ferent ISP operations have clear correspondences in the fre-
quency domain. White balance and gamma correction pri-
marily affect the amplitude spectrum; sharpening and detail
enhancement mainly adjust high-frequency phase compo-
nents; noise predominantly exists in the high-frequency por-
tion of the amplitude spectrum. Operating in frequency
domain enables direct and precise control over specific fre-
quency bands through simple multiplicative masks. This
correspondence enables us to design targeted processing
strategies, ensuring each operation is applied in its most
suitable domain.
Global receptive field: The Fourier transform inherently
provides a global receptive field, with each frequency com-
ponent containing information from the entire image. In
contrast, spatial domain convolutions require stacking multi-
ple layers to achieve large receptive fields with complexity
O(k2 · H · W), while frequency domain operations only
require O(H · W) after the initial FFT transformation.
Computational efficiency: Many operations that require
iterative computation in the spatial domain can be imple-
mented through simple element-wise operations in the fre-
quency domain. For example, convolution corresponds to
multiplication in the frequency domain, and global color ad-
justments that would require processing every pixel in spatial
domain become simple channel-wise operations in frequency
domain, significantly reducing computational complexity.
3.2. Network Framework
Based on the above analysis, we design the network
framework shown in Fig. 2, consisting of four main com-
ponents: Frequency RAW Encoder, Amplitude ISP Branch,
Phase ISP Branch, and Adaptive Fusion Module.
3.2.1. Frequency RAW Encoder
The Frequency RAW Encoder serves as the feature extrac-
tion backbone that analyzes the input from multiple perspec-
tives to guide adaptive ISP parameter prediction. Its primary
purpose is to understand the global characteristics of the
image—such as overall brightness distribution, noise level,
color cast, and structural complexity—which are essential
for determining appropriate enhancement strategies.
The encoder processes three complementary inputs: the
amplitude spectrum capturing brightness and contrast infor-
mation, the phase spectrum encoding structural patterns and
edges, and the raw image providing spatial context. These
multi-modal features are combined through convolutional
networks and adaptive pooling to generate a global feature
vector that serves as a conditioning signal for all ISP opera-
tions. This design ensures each ISP function receives appro-
priate information—white balance utilizes amplitude-based
color distribution while sharpening leverages phase-based
edge information—enabling coordinated, image-specific pa-
rameter prediction across all processing branches.
3.2.2. Amplitude ISP Branch
The Amplitude ISP Branch specializes in brightness-
related enhancements. We process the amplitude spectrum
through a cascade of ISP operations, each targeting specific
image characteristics.
White Balance.
We correct color cast by applying
channel-wise scaling factors to the amplitude spectrum:
Awb = W ⊙A,
where
W = diag(wr, wg, wb)
(3)
The scaling factors [wr, wg, wb] are constrained to prevent
extreme color shifts, where W ∈R3×3 is a diagonal matrix
with channel-specific gains.
Brightness Enhancement. Global brightness is adjusted
by modulating low-frequency components:
Abright = Awb · (1 + β · Mlow)
(4)
where Mlow(u, v) = exp(−α(u2 +v2)) is a Gaussian mask
centered at zero frequency, and β ∈[0, 1] is the predicted
brightness factor.
Gamma Correction. We apply adaptive non-linear trans-
formation for contrast enhancement:
Aγ = Aγ
bright
(5)
Noise Reduction. We employ frequency-adaptive thresh-
olding to suppress noise while preserving details:
Adenoise(u, v) = max(Aγ(u, v) −T(u, v), 0)
(6)
The threshold T(u, v) varies across frequency bands:
T(u, v) = Tlow ·Mlow +Tmid·Mmid+Thigh·Mhigh (7)
where [Tlow, Tmid, Thigh] are adaptively predicted based on
noise level estimation.
Finally, a learned modulation network refines the pro-
cessed amplitude spectrum:
Afinal = Adenoise ⊙Mamp
(8)
where Mamp is an attention mask learned to selectively
enhance or suppress different frequency components based
on the denoised amplitude patterns.

## Page 5

3.2.3. Phase ISP Branch
The Phase ISP Branch manipulates phase spectrum to
enhance structural details and color relationships, leveraging
the fact that phase encodes edge and texture information.
Color Correction Matrix. We approximate color trans-
formation by modulating phase relationships:
Φccm = Φ + αccm · Reshape(C · Flatten(Φ))
(9)
where C ∈R3×3 is the predicted correction matrix with
αccm controlling the strength to maintain stability.
Edge Sharpening. High-frequency phase components
are selectively enhanced to sharpen edges:
Φsharp = Φccm + s · Mhigh ⊙∇2(Φccm)
(10)
where ∇2 denotes the Laplacian operator for edge detec-
tion, Mhigh is a high-frequency mask, and s is the adaptive
sharpening strength.
Detail Enhancement. Fine texture details in mid-to-high
frequencies are enhanced through adaptive phase modula-
tion:
Φdetail = Φsharp +α·Mdetail ⊙(Fdetail(Φsharp)) (11)
where Fdetail is a shallow CNN for texture enhancement, α
controls enhancement strength, and Mdetail is a band-pass
mask targeting texture frequencies.
Phase values are regularized to ensure validity:
Φfinal = Wrap(Φdetail, [−π, π])
(12)
3.2.4. Adaptive Fusion Module
The Adaptive Fusion Module intelligently combines the
frequency-enhanced result with the original input to preserve
naturalness while incorporating enhancements.
First, we reconstruct the enhanced image via inverse FFT:
Ifreq = IFFT(Afinal ⊙eiΦfinal)
(13)
The final output is obtained through learned adaptive
fusion:
Ioutput = Ifused ⊙Matt + Iraw ⊙(1 −Matt)
(14)
where
Ifused
=
wfreq · Ifreq + wraw · Iraw
with adaptive weights [wfreq, wraw],
and Matt
=
σ(CNNatt([Ifreq, Iraw])) is a spatial attention map that se-
lectively preserves enhancements.
The entire framework is end-to-end differentiable and
trained with detection loss, enabling joint optimization of
frequency-domain ISP operations and downstream detection
performance. Further details on the model architecture are
available in the supplementary material.
4. Experiments
4.1. Datasets
Extensive experiments were conducted on multiple RAW
object detection datasets to evaluate and compare the pro-
posed method with existing approaches.
LOD: The LOD dataset [18] contains 2,230 14-bit low-
light RAW images categorized into eight object classes. This
dataset is designed for detecting multiple categories of ob-
jects in low-light indoor and outdoor environments. It in-
cludes long (LOD-Normal) and short (LOD-Dark) exposure
images of the same scenes. The object classes are: car,
motorcycle, bicycle, chair, dining table, bottle, TV, and bus.
NOD: The NOD dataset [34] includes 14-bit RAW out-
door images taken under low-light conditions. It includes
7,200 images, with 3,200 captured by the Sony RX100
VII (NOD-Sony) and 4,000 by the Nikon D750 (NOD-
Nikon).The dataset is annotated with bounding boxes for
46,000 instances of people, bicycle, and car classes.
AROD: The AROD dataset [28] consists of 7,785 high-
resolution RAW images with 135,601 annotated instances
across 62 object categories. The dataset captures diverse in-
door and outdoor scenes under 9 distinct lighting and weather
conditions, including normal light, low-light, overexposure,
fog, rain, and snow. Each RAW image is provided with its
corresponding sRGB version, enabling evaluation of both
RAW and sRGB detection methods under challenging envi-
ronmental conditions.
4.2. Implementation Details
To better demonstrate the advantages of RAW in extreme
scenarios and align with practical applications, we down-
sampled all dataset inputs to approximately 2K resolution.
To validate the effectiveness of the proposed method across
different detectors and backbones, we employed a two-stage
Faster R-CNN detector [41] with ResNet50 [16] as the back-
bone for the LOD and NOD datasets. For the AROD dataset,
we utilized a two-stage Cascade R-CNN [3] detector with
ConvNeXt-T [32] as the backbone. Computational efficiency
evaluation experiments employed a single-stage RetinaNet
detector [30]. Our implementation is based on MMDetection
[6], with all models trained from scratch and evaluated on
NVIDIA A100 GPUs. Additional details regarding experi-
mental settings can be found in the supplementary material.
4.3. Comparison with State-of-the-Art Methods
We conduct comprehensive experimental comparisons
between FreqAdapt and various state-of-the-art methods in
terms of both performance and efficiency. The baseline
methods include RGB images converted from RAW using
the open-source RawPy [42] library with default ISP set-
tings, and RAW images processed through simple bilinear
interpolation for demosaicing. We compare against several

## Page 6

Table 1. Performance comparison across different datasets. Results are reported using mean Average Precision (mAP) and mAP at 50% IoU
(mAP50). The highest result is highlighted in bold, while the secondhighest is marked with an underline.
Method
LOD-Dark
LOD-Normal
NOD-Nikon
NOD-Sony
AROD
mAP
mAP50
mAP
mAP50
mAP
mAP50
mAP
mAP50
mAP
mAP50
RAW
24.4
47.2
31.4
58.2
26.3
49.7
25.8
50.6
18.7
28.6
sRGB
24.6
48.3
31.7
58.7
26.6
51.5
25.5
50.3
18.4
27.9
DynamicISP [53]
26.5
50.5
33.2
61.6
27.8
53.2
26.7
52.6
19.1
29.7
GenISP [34]
25.1
48.4
34.0
62.5
27.4
53.5
26.4
51,8
19.3
30.8
RAOD [52]
26.3
50.8
34.5
62.1
28.4
53.7
27.1
53.9
19.6
31.4
RAW-Adapter [8]
26.4
51.7
32.8
59.9
28.2
53.9
26.1
53.5
-
-
RAM [13]
27.0
51.2
34.6
62.5
28.7
54.0
26.2
53.2
20.6
32.9
FreqAdapt-T
26.5
50.5
32.4
57.6
28.1
53.1
26.6
50.9
20.3
32.1
FreqAdapt
27.2
52.6
35.1
62.7
29.4
54.8
27.3
53.7
21.3
33.8
recent RAW processing methods: DynamicISP [53], which
dynamically adjusts ISP parameters based on input char-
acteristics; GenISP [34] and RAOD [52], which generate
task-specific ISP parameters using convolutional neural net-
works; RAW-Adapter [8], which adapts RAW images to
the RGB domain through learnable adapter modules; and
RAM [13], which processes ISP functions in parallel rather
than sequentially. Additionally, we introduce FreqAdapt-T
(Tiny), a lightweight variant of FreqAdapt with reduced pa-
rameters (detailed architecture specifications are provided
in the supplementary material). All methods were evaluated
using identical data augmentation strategies and training
configurations to ensure fair comparison.
4.3.1. Performance Analysis
As shown in Tab. 1, FreqAdapt achieves state-of-the-art
performance across all evaluated datasets. On the challeng-
ing LOD-Dark dataset, our method attains 27.2 mAP and
52.6 mAP50, surpassing the second-best method RAM by
0.2% and 1.4% respectively. The improvement is more pro-
nounced on LOD-Normal (35.1 mAP, +0.5% over RAM),
demonstrating the robustness of our approach under varying
illumination conditions. Cross-camera generalization is val-
idated through NOD dataset evaluation, where FreqAdapt
achieves 29.4 mAP on NOD-Nikon (+0.7% over RAM) and
27.3 mAP on NOD-Sony (+1.1% over RAM). This con-
sistent improvement across different camera manufacturers
confirms our frequency-domain processing’s capability to
handle diverse sensor characteristics and noise patterns inher-
ent to various imaging systems. On the challenging AROD
dataset, FreqAdapt achieves 21.3 mAP and 33.8 mAP50, ex-
ceeding RAM by 0.7% and 0.9% respectively, demonstrating
the effectiveness of our method in adapting RAW data for
downstream detection tasks across extreme scenarios.
The consistent improvements across all datasets validate
our key insights regarding frequency-domain processing ad-
vantages. Through amplitude-phase decoupling, FreqAdapt
performs targeted enhancements by separately processing
amplitude and phase components, avoiding interference be-
tween different image characteristics.
Unlike fixed ISP
pipelines or learning-based methods with limited adaptabil-
ity, our frequency-domain approach enables fine-grained,
content-aware adjustments that better preserve task-relevant
information. Furthermore, the Frequency RAW Encoder
efficiently captures global frequency characteristics, provid-
ing superior feature extraction compared to spatial-domain
processing while maintaining computational efficiency.
4.3.2. Efficiency Analysis
Table 2. Comparison of Model Size, GFLOPS, and mAP on the
NOD-Sony. ‘Baseline’ represents the reference model, with values
indicating the additional time cost and parameters introduced by
each method.
Method
Params (M)
GFLOPs
mAP
mAP50
RAW (ResNet18)
Baseline(19.81)
Baseline(38.21)
25.3
51.4
RAW(ResNet50)
+16.56
+12.48
25.7
52.8
sRGB
-
-
25.1
52.3
RAOD [52]
+0.260
+2.73
26.5
54.4
RAM [13]
+0.141
+10.93
26.8
54.7
RAW-Adapter [8]
+0.76
+12.58
25.9
53.5
GenISP [34]
+0.116
+6.86
26.1
53.4
FreqAdapt-T
+0.014
+1.42
26.7
54.1
FreqAdapt
+0.019
+2.25
27.6
55.2
As shown in Tab. 2, the proposed FreqAdapt method
requires only +0.019M additional parameters and +2.25
GFLOPs computational overhead, achieving 27.6 mAP—a
+2.3% improvement over the baseline RAW input (25.3
mAP). Compared to other learnable methods, FreqAdapt
demonstrates remarkable efficiency: RAOD adds +0.260M
parameters for 26.5 mAP and RAM requires +0.141M pa-
rameters for 26.8 mAP, while our method achieves superior

## Page 7

LOD-Dark
NOD-Sony
AROD
(a) RAW
(b) sRGB
(c) GenISP [34]
(d) RAOD [52]
(e) RAM [13]
(f) FreqAdapt
(g) GT
Figure 3. Visual comparison of detection results across different methods on challenging scenarios from LOD-Dark (low-light), NOD-Sony
(nighttime), and AROD (adverse weather) datasets. Predictions with confidence scores above 0.3 are shown. FreqAdapt consistently
outperforms existing methods with more accurate detections under challenging conditions.
performance using merely 7.3% of RAOD’s parameters and
13.5% of RAM’s parameters. This efficiency advantage
stems from frequency-domain processing, which captures
global image characteristics more compactly than spatial-
domain approaches.
The comparison with ResNet50 further highlights our ef-
ficiency superiority. Upgrading from ResNet18 to ResNet50
introduces +16.56M parameters for only +0.4% mAP gain,
whereas FreqAdapt achieves +2.3% improvement with less
than 0.2% of ResNet50’s additional parameters. This demon-
strates that frequency-domain processing provides a more
parameter-efficient path to performance enhancement than
simply scaling model capacity.
4.3.3. Experiments with Frozen Detector
In practical scenarios, RAW image datasets are often too
limited to train large object detectors from scratch. A com-
mon practice involves utilizing pre-trained detectors trained
on extensive datasets. To evaluate FreqAdapt’s adaptabil-
ity in such settings, we conducted experiments with frozen
downstream detection networks, as shown in Tab. 3. We
employed RetinaNet with ResNet18 backbone for evaluation
due to its widespread adoption and computational efficiency.
FreqAdapt demonstrates superior adaptation capability,
achieving 14.9 mAP on NOD-Nikon (+0.7 over RAM, +3.1
over GenISP) and 18.6 mAP on NOD-Sony (+2.1 over RAM,
+0.4 over RAOD). The consistent improvements across both
camera types validate our method’s effectiveness in bridg-
ing the domain gap between RAW inputs and sRGB-trained
features. This superior performance stems from frequency-
domain processing’s ability to preserve both low-frequency
content expected by pre-trained networks and high-frequency
details crucial for detection. By separately optimizing am-
plitude and phase components, FreqAdapt maintains the
statistical properties required by the frozen detector while
enhancing task-relevant features, demonstrating its versatil-
ity across different training paradigms.
Table 3. Comparison of different approaches to frozen downstream
detection networks
NOD-Nikon
NOD-Sony
Method
mAP
mAP50
mAP
mAP50
GenISP[34]
11.8
28.5
13.8
31.8
RAOD [52]
13.9
32.9
18.2
38.7
RAM [13]
14.2
33.3
16.5
35.7
FreqAdapt
14.9
33.8
18.6
39.2
4.3.4. Qualitative Analysis
Fig. 4 presents qualitative detection results across three
challenging RAW datasets (LOD-Dark, NOD-Sony, and
AROD), demonstrating FreqAdapt’s superior performance
in diverse scenarios. On LOD-Dark (first row), underexpo-
sure causes other methods to suffer from missed detections
and false positives, while FreqAdapt successfully identi-
fies objects with results closely matching the ground truth.
For NOD-Sony nighttime scenes (second row), where sig-
nificant noise interference degrades detection performance,
FreqAdapt benefits from its frequency-domain denoising
capabilities to robustly detect pedestrians and cyclists that
remain invisible to other approaches. In the extreme condi-
tions of AROD (third row), featuring foggy and low-contrast
environments, FreqAdapt reliably detects vehicles at vari-
ous distances and traffic lights, whereas competing methods
exhibit notable failures in detecting distant or small objects.
The consistent superiority across all three datasets validates
our frequency-domain processing’s effectiveness in handling
underexposure, noise, and low contrast—the primary chal-
lenges in RAW-based object detection.

## Page 8

4.4. Ablation Studies
We conduct extensive ablation studies to validate the
design choices in FreqAdapt and analyze the contribution of
each component.
4.4.1. Comparison with Spatial Domain Processing
To validate the effectiveness of frequency-domain pro-
cessing over spatial-domain approaches, we implemented
a spatial-domain variant using the same ISP functions but
applied directly in the spatial domain. The spatial version
processes RAW images through sequential ISP operations
including white balance, color correction, gamma correc-
tion, and brightness adjustment, with separate parameter
prediction modules for each function.
As shown in Tab. 4, FreqAdapt significantly outper-
forms the spatial approach, achieving 27.2 mAP (+2.3) and
52.6 mAP50 (+4.2) on LOD-Dark, with more pronounced
improvements on LOD-Normal at 35.1 mAP (+3.2) and
62.7 mAP50 (+3.7). The superior performance stems from
frequency-domain processing’s inherent advantages: global
context awareness through frequency components enables
more effective parameter prediction, decoupled amplitude-
phase processing prevents interference between brightness
adjustments and structural enhancements, and frequency-
domain operations naturally handle noise and artifacts more
efficiently than spatial convolutions.
Table 4. Comparison of spatial and FreqAdapt on LOD-Dark and
LOD-Normal datasets.
Method
LOD-Dark
LOD-Normal
mAP
mAP50
mAP
mAP50
spatial
24.9
48.4
31.9
59.0
FreqAdapt
27.2
52.6
35.1
62.7
4.4.2. Component Analysis of FreqAdapt
To investigate the contribution of each module in Fre-
qAdapt, we conducted systematic ablation experiments on
the LOD-Dark dataset. As shown in 5, we evaluate four key
components through progressive addition. Starting with only
the Frequency RAW Encoder (24.6 mAP), we observe the
baseline performance of frequency-domain feature extrac-
tion. Adding the Phase ISP Branch (25.4 mAP, +0.8) demon-
strates modest improvement through structural enhancement.
The most significant gain comes from incorporating the Am-
plitude ISP Branch (26.9 mAP, +1.5), highlighting the crit-
ical importance of brightness and contrast adjustments in
low-light scenarios. Finally, the Adaptive Fusion Module
brings the performance to 27.2 mAP (+0.3), effectively com-
bining frequency-enhanced and original features.
The results reveal that while all components contribute
positively, the Amplitude ISP Branch provides the largest in-
dividual contribution (+1.5 mAP), confirming that amplitude-
domain processing for brightness, white balance, and noise
reduction is particularly crucial for dark image detection.
The Phase ISP Branch and Adaptive Fusion Module provide
complementary improvements, with their combined effect
demonstrating the advantage of our decoupled frequency-
domain design. The full model’s performance (27.2 mAP)
represents a +2.6 mAP improvement over the encoder-
only baseline, validating the effectiveness of our complete
pipeline. Due to space constraints, we have included ad-
ditional experimental results, visualizations, and ablation
analysis in the supplementary material.
Table 5. Ablation study of the proposed Modules on the LOD-Dark
Frequency RAW
Encoder
Phase ISP
Branch
Amplitude ISP
Branch
Adaptive Fusion
Module
mAP
✓
24.6
✓
✓
25.4
✓
✓
✓
26.9
✓
✓
✓
✓
27.2
5. Conclusion
We present FreqAdapt, a frequency-domain adaptive mod-
ule for RAW image enhancement in object detection. Lever-
aging Fourier properties, FreqAdapt reformulates ISP by
processing intensity-related operations (e.g., gamma correc-
tion, white balance, brightness) in the amplitude domain
and structure-related operations (e.g., color correction ma-
trix, sharpening, detail enhancement) in the phase domain,
enabling targeted, efficient computation and mitigating the
cumulative information loss of sequential spatial pipelines.
The key insight is that ISP functions naturally align with fre-
quency components—amplitude governs energy distribution
and contrast, while phase preserves structural and edge in-
formation—so an orthogonal decomposition processes each
in its most tractable domain while maintaining physical in-
terpretability. FreqAdapt is lightweight and plug-and-play,
integrating seamlessly into existing detectors without archi-
tectural changes or complex training. Extensive experiments
on challenging RAW detection benchmarks show consis-
tent gains over state-of-the-art methods with markedly lower
computation.
Although this study focuses on object detection, the pro-
posed method can be naturally extended to other visual per-
ception tasks, such as segmentation, tracking, and restoration,
providing an effective framework to better exploit the rich
information contained in RAW sensor data. For future work,
we aim to investigate the effectiveness of incorporating RAW-
domain inputs into end-to-end autonomous driving models,
particularly under extreme real-world conditions such as
adverse weather and low-light environments.

## Page 9

References
[1] E Oran Brigham. The fast Fourier transform and its applica-
tions. Prentice-Hall, Inc., 1988. 2
[2] Mark Buckler, Suren Jayasuriya, and Adrian Sampson. Re-
configuring the imaging pipeline for computer vision. In
Proceedings of the IEEE International Conference on Com-
puter Vision, pages 975–984, 2017. 3
[3] Zhaowei Cai and Nuno Vasconcelos. Cascade r-cnn: Delving
into high quality object detection. In Proceedings of the IEEE
conference on computer vision and pattern recognition, pages
6154–6162, 2018. 5
[4] Chen Chen, Qifeng Chen, Jia Xu, and Vladlen Koltun. Learn-
ing to see in the dark.
In Proceedings of the IEEE con-
ference on computer vision and pattern recognition, pages
3291–3300, 2018. 2
[5] Guangyao Chen, Peixi Peng, Li Ma, Jia Li, Lin Du, and
Yonghong Tian. Amplitude-phase recombination: Rethink-
ing robustness of convolutional neural networks in frequency
domain. In Proceedings of the IEEE/CVF international con-
ference on computer vision, pages 458–467, 2021. 2
[6] Kai Chen, Jiaqi Wang, Jiangmiao Pang, Yuhang Cao, Yu
Xiong, Xiaoxiao Li, Shuyang Sun, Wansen Feng, Ziwei Liu,
Jiarui Xu, et al. Mmdetection: Open mmlab detection toolbox
and benchmark. arXiv preprint arXiv:1906.07155, 2019. 5
[7] Linwei Chen, Ying Fu, Kaixuan Wei, Dezhi Zheng, and Felix
Heide. Instance segmentation in the dark. International
Journal of Computer Vision, 131(8):2198–2218, 2023. 2
[8] Ziteng Cui and Tatsuya Harada. Raw-adapter: Adapting pre-
trained visual model to camera raw images. In European
Conference on Computer Vision, pages 37–56. Springer, 2025.
2, 3, 6
[9] Ziteng Cui, Guo-Jun Qi, Lin Gu, Shaodi You, Zenghui Zhang,
and Tatsuya Harada.
Multitask aet with orthogonal tan-
gent regularity for dark object detection. In Proceedings of
the IEEE/CVF international conference on computer vision,
pages 2553–2562, 2021. 2
[10] Linhui Dai, Xiaohong Liu, Chengqi Li, and Jun Chen. Awnet:
Attentive wavelet network for image isp. In Computer Vision–
ECCV 2020 Workshops: Glasgow, UK, August 23–28, 2020,
Proceedings, Part III 16, pages 185–201. Springer, 2020. 2
[11] Mauricio Delbracio, Damien Kelly, Michael S Brown, and
Peyman Milanfar. Mobile computational photography: A
tour. Annual review of vision science, 7(1):571–604, 2021. 2
[12] Jia Deng, Wei Dong, Richard Socher, Li-Jia Li, Kai Li, and Li
Fei-Fei. Imagenet: A large-scale hierarchical image database.
In 2009 IEEE conference on computer vision and pattern
recognition, pages 248–255. Ieee, 2009. 1
[13] Shani Gamrian, Hila Barel, Feiran Li, Masakazu Yoshimura,
and Daisuke Iso. Beyond rgb: Adaptive parallel processing
for raw object detection. arXiv preprint arXiv:2503.13163,
2025. 2, 6, 7
[14] Jiasheng Guo, Xin Gao, Yuxiang Yan, Guanghao Li, and
Jian Pu.
Dark-isp: Enhancing raw image processing for
low-light object detection. In Proceedings of the IEEE/CVF
International Conference on Computer Vision, pages 9583–
9593, 2025. 1, 2
[15] Yanhui Guo, Fangzhou Luo, and Xiaolin Wu.
Learn-
ing degradation-independent representations for camera isp
pipelines.
In Proceedings of the IEEE/CVF Conference
on Computer Vision and Pattern Recognition, pages 25774–
25783, 2024. 1, 2
[16] Kaiming He, Xiangyu Zhang, Shaoqing Ren, and Jian Sun.
Deep residual learning for image recognition. In Proceed-
ings of the IEEE conference on computer vision and pattern
recognition, pages 770–778, 2016. 5
[17] Xuanhua He, Tao Hu, Guoli Wang, Zejin Wang, Run Wang,
Qian Zhang, Keyu Yan, Ziyi Chen, Rui Li, Chengjun Xie,
et al. Enhancing raw-to-srgb with decoupled style structure
in fourier domain. In Proceedings of the AAAI Conference on
Artificial Intelligence, pages 2130–2138, 2024. 2
[18] Yang Hong, Kaixuan Wei, Linwei Chen, and Ying Fu. Craft-
ing object detection in very low light. In BMVC, page 3, 2021.
5
[19] Andrey Ignatov, Radu Timofte, Sung-Jea Ko, Seung-Wook
Kim, Kwang-Hyun Uhm, Seo-Won Ji, Sung-Jin Cho, Jun-Pyo
Hong, Kangfu Mei, Juncheng Li, et al. Aim 2019 challenge on
raw to rgb mapping: Methods and results. In 2019 IEEE/CVF
International Conference on Computer Vision Workshop (IC-
CVW), pages 3584–3590. IEEE, 2019. 2
[20] Andrey Ignatov, Luc Van Gool, and Radu Timofte. Replacing
mobile camera isp with a single deep learning model. In
Proceedings of the IEEE/CVF conference on computer vision
and pattern recognition workshops, pages 536–537, 2020. 2
[21] Xin Jin, Jia-Wen Xiao, Ling-Hao Han, Chunle Guo, Ruixun
Zhang, Xialei Liu, and Chongyi Li. Lighting every darkness
in two pairs: A calibration-free pipeline for raw denoising. In
Proceedings of the IEEE/CVF International Conference on
Computer Vision, pages 13275–13284, 2023. 2
[22] Hakki Can Karaimer and Michael S Brown. A software
platform for manipulating the camera imaging pipeline. In
Computer Vision–ECCV 2016: 14th European Conference,
Amsterdam, The Netherlands, October 11–14, 2016, Proceed-
ings, Part I 14, pages 429–444. Springer, 2016. 1, 2
[23] Tom´aˇs Kerepeck`y and Filip ˇSroubek. D3net: Joint demosaick-
ing, deblurring and deringing. In 2020 25th International
Conference on Pattern Recognition (ICPR), pages 1–8. IEEE,
2021. 2
[24] Woohyeok Kim, Geonu Kim, Junyong Lee, Seungyong Lee,
Seung-Hwan Baek, and Sunghyun Cho. Paramisp: learned
forward and inverse isps using camera parameters. arXiv
preprint arXiv:2312.13313, 2023. 2
[25] Peter Kovesi et al. Image features from phase congruency.
Videre: Journal of computer vision research, 1(3):1–26, 1999.
3
[26] Bruno Lecouat, Thomas Eboli, Jean Ponce, and Julien Mairal.
High dynamic range and super-resolution from raw image
bursts. arXiv preprint arXiv:2207.14671, 2022. 2
[27] Zhihao Li, Ming Lu, Xu Zhang, Xin Feng, M Salman Asif,
and Zhan Ma. Efficient visual computing with camera raw
snapshots. IEEE Transactions on Pattern Analysis and Ma-
chine Intelligence, 46(7):4684–4701, 2024. 2
[28] Zhong-Yu Li, Xin Jin, Bo-Yuan Sun, Chun-Le Guo, and
Ming-Ming Cheng. Towards raw object detection in diverse

## Page 10

conditions. In Proceedings of the Computer Vision and Pat-
tern Recognition Conference, pages 8859–8868, 2025. 2,
5
[29] Chih-Hung Liang, Yu-An Chen, Yueh-Cheng Liu, and Win-
ston H Hsu. Raw image deblurring. IEEE Transactions on
Multimedia, 24:61–72, 2020. 2
[30] T Lin. Focal loss for dense object detection. arXiv preprint
arXiv:1708.02002, 2017. 5
[31] Tsung-Yi Lin, Michael Maire, Serge Belongie, James Hays,
Pietro Perona, Deva Ramanan, Piotr Doll´ar, and C Lawrence
Zitnick. Microsoft coco: Common objects in context. In
Computer Vision–ECCV 2014: 13th European Conference,
Zurich, Switzerland, September 6-12, 2014, Proceedings, Part
V 13, pages 740–755. Springer, 2014. 1
[32] Zhuang Liu, Hanzi Mao, Chao-Yuan Wu, Christoph Feicht-
enhofer, Trevor Darrell, and Saining Xie. A convnet for the
2020s. ieee. In CVF Conference on Computer Vision and
Pattern Recognition (CVPR), page 7, 2022. 5
[33] Bruce A Maxwell, Sumegha Singhania, Avnish Patel, Rahul
Kumar, Heather Fryling, Sihan Li, Haonan Sun, Ping He,
and Zewen Li. Logarithmic lenses: Exploring log rgb data
for image classification. In Proceedings of the IEEE/CVF
Conference on Computer Vision and Pattern Recognition,
pages 17470–17479, 2024. 2
[34] Igor Morawski, Yu-An Chen, Yu-Sheng Lin, Shusil Dangi,
Kai He, and Winston H Hsu. Genisp: Neural isp for low-
light machine cognition. In Proceedings of the IEEE/CVF
Conference on Computer Vision and Pattern Recognition,
pages 630–639, 2022. 2, 3, 5, 6, 7
[35] M Concetta Morrone and Robyn A Owens. Feature detection
from local energy. Pattern recognition letters, 6(5):303–313,
1987. 3
[36] Ali Mosleh, Avinash Sharma, Emmanuel Onzon, Fahim Man-
nan, Nicolas Robidoux, and Felix Heide. Hardware-in-the-
loop end-to-end optimization of camera image processing
pipelines. In Proceedings of the IEEE/CVF Conference on
Computer Vision and Pattern Recognition, pages 7529–7538,
2020. 3
[37] Jun Nishimura, Timo Gerasimow, Rao Sushma, Aleksandar
Sutic, Chyuan-Tyng Wu, and Gilad Michael. Automatic isp
image quality tuning using nonlinear optimization. In 2018
25th IEEE International Conference on Image Processing
(ICIP), pages 2471–2475. IEEE, 2018. 2
[38] Alan V Oppenheim and Jae S Lim. The importance of phase
in signals. Proceedings of the IEEE, 69(5):529–541, 2005. 2
[39] Haina Qin, Longfei Han, Weihua Xiong, Juan Wang, Wen-
tao Ma, Bing Li, and Weiming Hu.
Learning to exploit
the sequence-specific prior knowledge for image processing
pipelines optimization. In Proceedings of the IEEE/CVF Con-
ference on Computer Vision and Pattern Recognition, pages
22314–22323, 2023. 2
[40] Rajeev Ramanath, Wesley E Snyder, Youngjun Yoo, and
Mark S Drew. Color image processing pipeline. IEEE Signal
processing magazine, 22(1):34–43, 2005. 1, 2
[41] Shaoqing Ren, Kaiming He, Ross Girshick, and Jian Sun.
Faster r-cnn: Towards real-time object detection with region
proposal networks. Advances in neural information process-
ing systems, 28, 2015. 5
[42] Maik Riechert. Raw image processing for python, a wrapper
for libraw. Date accessed, 1(12):2022, 2014. 5
[43] Eli Schwartz, Raja Giryes, and Alex M Bronstein. Deepisp:
Toward learning an end-to-end image processing pipeline.
IEEE Transactions on Image Processing, 28(2):912–923,
2018. 2
[44] Ethan Tseng, Felix Yu, Yuting Yang, Fahim Mannan, Karl ST
Arnaud, Derek Nowrouzezahrai, Jean-Franc¸ois Lalonde, and
Felix Heide. Hyperparameter optimization in black-box im-
age processing using differentiable proxies.
ACM Trans.
Graph., 38(4):27–1, 2019. 2
[45] Yujin Wang, Tianyi Xu, Zhang Fan, Tianfan Xue, and Jinwei
Gu. Adaptiveisp: Learning an adaptive image signal pro-
cessor for object detection. Advances in Neural Information
Processing Systems, 37:112598–112623, 2024. 1, 2, 3
[46] Kaixuan Wei, Ying Fu, Jiaolong Yang, and Hua Huang. A
physics-based noise formation model for extreme low-light
raw denoising. In Proceedings of the IEEE/CVF Conference
on Computer Vision and Pattern Recognition, pages 2758–
2767, 2020. 2
[47] Kaixuan Wei, Ying Fu, Yinqiang Zheng, and Jiaolong Yang.
Physics-based noise modeling for extreme low-light photog-
raphy. IEEE Transactions on Pattern Analysis and Machine
Intelligence, 44(11):8520–8537, 2021. 2
[48] Chyuan-Tyng Wu, Leo F Isikdogan, Sushma Rao, Bhavin
Nayak, Timo Gerasimow, Aleksandar Sutic, Liron Ain-
Kedem, and Gilad Michael.
Visionisp: Repurposing the
image signal processor for computer vision applications. In
2019 IEEE International Conference on Image Processing
(ICIP), pages 4624–4628. IEEE, 2019. 1
[49] Haiyang Xie, Xi Shen, Shihua Huang, Qirui Wang, and Zheng
Wang.
Simrod: A simple baseline for raw object detec-
tion with global and local enhancements. arXiv preprint
arXiv:2503.07101, 2025. 1
[50] Yazhou Xing, Zian Qian, and Qifeng Chen. Invertible image
signal processing. In Proceedings of the IEEE/CVF con-
ference on computer vision and pattern recognition, pages
6287–6296, 2021. 2
[51] Kai Xu, Minghai Qin, Fei Sun, Yuhao Wang, Yen-Kuang
Chen, and Fengbo Ren. Learning in the frequency domain. In
Proceedings of the IEEE/CVF conference on computer vision
and pattern recognition, pages 1740–1749, 2020. 2
[52] Ruikang Xu, Chang Chen, Jingyang Peng, Cheng Li, Yibin
Huang, Fenglong Song, Youliang Yan, and Zhiwei Xiong.
Toward raw object detection: A new benchmark and a new
model. In Proceedings of the IEEE/CVF conference on com-
puter vision and pattern recognition, pages 13384–13393,
2023. 2, 6, 7
[53] Masakazu Yoshimura, Junji Otsuka, Atsushi Irie, and Takeshi
Ohashi.
Dynamicisp: dynamically controlled image sig-
nal processor for image recognition. In Proceedings of the
IEEE/CVF International Conference on Computer Vision,
pages 12866–12876, 2023. 2, 3, 6
[54] Ke Yu, Zexian Li, Yue Peng, Chen Change Loy, and Jinwei
Gu. Reconfigisp: Reconfigurable camera image processing
pipeline.
In Proceedings of the IEEE/CVF International
Conference on Computer Vision, pages 4248–4257, 2021. 2,
3

## Page 11

[55] Yin Zhang, Yongqiang Zhang, Zian Zhang, Man Zhang, Rui
Tian, and Mingli Ding. Isp-teacher: Image signal process
with disentanglement regularization for unsupervised domain
adaptive dark object detection. In Proceedings of the AAAI
Conference on Artificial Intelligence, pages 7387–7395, 2024.
2
[56] Zhilu Zhang, Haolin Wang, Ming Liu, Ruohao Wang, Jiawei
Zhang, and Wangmeng Zuo. Learning raw-to-srgb mappings
with inaccurately aligned supervision. In Proceedings of the
IEEE/CVF International Conference on Computer Vision,
pages 4348–4358, 2021. 2
[57] Bolei Zhou, Hang Zhao, Xavier Puig, Sanja Fidler, Adela Bar-
riuso, and Antonio Torralba. Scene parsing through ade20k
dataset. In Proceedings of the IEEE conference on computer
vision and pattern recognition, pages 633–641, 2017. 2
[58] Wei Zhou, Shengyu Gao, Ling Zhang, and Xin Lou. His-
togram of oriented gradients feature extraction from raw bayer
pattern images. IEEE Transactions on Circuits and Systems
II: Express Briefs, 67(5):946–950, 2020. 3

## Page 12

FreqAdapt: Frequency-Adaptive Processing for RAW Object Detection
Supplementary Material
A. Experiments Settings
In the experiments presented in Section 4, we employed
different configurations tailored to each dataset and evalua-
tion scenario. For the LOD and NOD datasets, we trained
Faster R-CNN using SGD optimizer with learning rate of
0.02, momentum of 0.9. The model was trained for 50
epochs with batch size of 4, employing a multi-step learn-
ing rate scheduler that decayed the learning rate at epochs
30 and 40. To evaluate computational efficiency, we used
RetinaNet as a single-stage baseline, trained with the same
SGD configuration and training schedule as Faster R-CNN.
For the AODRAW dataset, we utilized Cascade R-CNN
trained with Adam optimizer (learning rate of 0.001) and
batch size of 4. The training lasted 50 epochs with the same
multi-step scheduling strategy, applying learning rate decay
at epochs 30 and 40. Data augmentation strategies were con-
sistently applied across all experiments, including random
resizing and horizontal flipping to enhance model general-
ization. Model performance was evaluated using standard
COCO-style metrics, specifically mean Average Precision
(mAP) and mAP at IoU threshold of 0.5 (mAP50).
B. Additional experiments
B.1. ISP Function Ablation Study
Table 6. Quantitative ablation study of individual ISP functions on
the LOD-Dark dataset. Each row represents the performance when
a specific function is removed while all other functions remain
active.
Configuration
mAP
Params (K)
GFLOPs
Full ISP (Baseline)
27.2
19.41
2.26
Amplitude-domain ablations
w/o White Balance
27.0(-0.2)
18.83(-0.58)
2.26
w/o Gamma
25.2(-2.0)
18.88(-0.54)
2.26
w/o Brightness
26.4(-0.8)
18.87(-0.55)
2.26
w/o Noise Reduction
26.1(-1.1)
17.36(-2.06)
2.03(-0.22)
Phase-domain ablations
w/o CCM
26.5(-0.7)
18.73(-0.68)
2.26
w/o Sharpening
26.7(-0.5)
18.24(-1.17)
2.10(-0.15)
w/o Detail Enhancement
26.9(-0.3)
16.99(-2.42)
1.80(-0.46)
As shown in the Tab. 6, we present the contribution of
each ISP function module to the overall performance and
parameter efficiency on the LOD-Dark dataset. Among the
four amplitude-domain function modules, Gamma correc-
tion has the most significant impact, with mAP dropping by
2.0 after removal, indicating its critical role in low-light im-
age processing. This aligns with the importance of Gamma
correction in adjusting image brightness and contrast. Noise
suppression ranks second, with a performance drop of 1.1
mAP after removal, as noise is more pronounced in low-
light environments. This module consumes considerable
parameters and computational resources, reflecting the com-
plexity of noise processing. Brightness adjustment shows
a 0.8 mAP decrease when removed, demonstrating its con-
tribution to low-light enhancement. White balance has the
minimal impact, reducing only 0.2 mAP, possibly because
color correction is less important than brightness and noise
processing under low-light conditions.
The three phase-domain function modules have relatively
smaller overall impacts. CCM removal results in a 0.7 mAP
drop, the largest among phase-domain functions, indicating
that color transformation still plays a role in feature represen-
tation. Sharpening and detail enhancement have relatively
minor effects, causing 0.5 and 0.3 mAP drops respectively.
Amplitude-domain functions have a greater overall impact
on performance than phase-domain functions, indicating that
brightness and noise-related processing is more important
than frequency-domain detail processing under low-light
conditions.
B.2. Visualization of AROD Challenging Scenarios
As shown in Fig. 4, we present a comprehensive compari-
son of different methods under challenging weather condi-
tions including low-light, fog, and rain scenarios. For better
visualization, all images are displayed in RGB format, with
detection results annotated by respective methods.
The first row illustrates nighttime low-light conditions
featuring road infrastructure such as traffic signs and utility
poles. The second row presents a foggy urban street scene
where severely reduced visibility causes blurred building
contours, leading to missed detections of distant objects
by some methods. The third row depicts a rainy highway
scenario where visual interference and reflections from rain-
water result in varying degrees of false detections, producing
numerous false positive bounding boxes by other methods.
The detection results clearly demonstrate that directly
using sRGB images for detection suffers from severe perfor-
mance degradation under these extreme weather conditions.
While RAOD and RAM show some improvements, they
still exhibit notable deficiencies in target localization accu-
racy and detection completeness. In contrast, our proposed
FreqAdapt method achieves detection performance closer
to the Ground Truth across all three adverse scenarios, not
only reducing missed detections and false positives but also
improving the localization accuracy of bounding boxes.

## Page 13

Low-Night
Fog
Rain
(a) RAW
(b) sRGB
(c) GenISP [34]
(d) RAOD [52]
(e) RAM [13]
(f) FreqAdapt
(g) GT
Figure 4. Qualitative comparison on AROD dataset under three challenging weather conditions. From top to bottom: Low-Night, Fog, and
Rain scenarios.
These visualization results comprehensively validate the
robustness and effectiveness of FreqAdapt for object detec-
tion under diverse adverse weather conditions, demonstrat-
ing the crucial role of frequency-domain adaptive strategies
in enhancing detection performance.
B.3. Semantic Segmentation Evaluation
To further validate the generalization capability of our
proposed method across diverse perception tasks, we em-
ployed the ADE20K RAW dataset [8], a synthetic variant
derived from the original ADE20K dataset [57]. We main-
tained the same training and testing splits as the original
dataset. For semantic segmentation experiments, we adopted
SegFormer with the MIT-B0 backbone as our segmentation
framework. We trained all models using the Adam optimizer
with a batch size of 4. Training images were cropped to 512
× 512 pixels, and we performed 80,000 training iterations.
Table 7. Semantic segmentation performance on the ADE20K
RAW dataset. We report mIoU under three exposure conditions
using SegFormer with an MIT-B0 backbone.
Method
mIoU ↑
Dark
Normal
Over-exposed
GenISP
20.09
28.71
26.26
RAOD
19.39
28.07
26.40
RAM
20.08
28.70
26.47
FreqAdapt
20.33
30.17
27.94
Table 7 presents the semantic segmentation results on the
ADE20K RAW dataset under varying exposure conditions.
Our proposed FreqAdapt method consistently outperforms
all baseline approaches across all three exposure scenar-
ios. The superior performance stems from our frequency-
domain design: the amplitude branch handles brightness-
related adjustments (white balance, gamma, noise reduc-
Table 8. Comparison of FreqAdapt using RAW and sRGB inputs
on the NOD-Nikon and NOD-Sony datasets. FreqAdapt achieves
larger improvements with RAW inputs, which retain richer fre-
quency information.
Method
NOD-Nikon
NOD-Sony
mAP
mAP50
mAP
mAP50
RAW
26.3
49.7
25.8
50.6
sRGB
26.6
51.5
25.5
50.3
FreqAdapt (sRGB)
27.7
53.9
26.6
52.9
FreqAdapt (RAW)
29.4
54.8
27.3
53.7
tion) by selectively modulating different frequency compo-
nents, effectively enhancing dark regions while suppressing
noise through frequency-aware thresholding. Meanwhile,
the phase branch preserves structural information critical
for segmentation through edge-aware sharpening and detail
enhancement operations that work directly on frequency co-
efficients. The significant improvement under normal condi-
tions demonstrates that frequency-domain processing better
maintains semantic details compared to spatial-domain ISP
methods.
Fig. 5 shows semantic segmentation results on a normal-
exposure bedroom scene from ADE20K RAW. FreqAdapt
achieves notably more accurate segmentation compared to
baselines, with clearer object boundaries and better semantic
consistency, particularly visible in the wall-painting tran-
sitions and furniture edges. While GenISP, RAOD, and
RAM exhibit misclassifications and blurred boundaries, Fre-
qAdapt’s segmentation closely matches the ground truth,
demonstrating that frequency-domain processing better pre-
serves semantic details during RAW-to-RGB conversion.
B.4. FreqAdapt apply to RGB
Table 8 compares FreqAdapt’s performance on RAW ver-
sus sRGB images. The significant performance gap (29.4 vs

## Page 14

(a) Input
(b) GenISP
(c) RAOD
(d) RAM
(e) FreqAdapt
(f) GT
Figure 5. Visualization of semantic segmentation results on ADE20K RAW under normal exposure conditions.
27.7 mAP on NOD-Nikon) reveals a fundamental frequency-
domain advantage of RAW data. RAW images preserve
the complete frequency spectrum from the sensor, enabling
our amplitude branch to perform frequency-selective adjust-
ments (noise suppression, brightness modulation) and our
phase branch to enhance structural details without interfer-
ence from prior ISP processing. In contrast, sRGB images
have undergone irreversible frequency modifications through
demosaicing, tone mapping, and gamma correction, which
compress dynamic range and alter phase relationships. These
pre-existing frequency distortions limit FreqAdapt’s abil-
ity to perform targeted frequency-domain operations. The
3.1 mAP improvement on RAW versus only 1.1 mAP on
sRGB demonstrates that effective frequency-domain adapta-
tion requires access to unprocessed frequency information,
validating our design choice of operating directly on RAW
data.
C. Theoretical Basis for Amplitude-Phase De-
coupling
The proposed dual-branch architecture is not a heuristic
design but is deeply rooted in the physical and mathematical
properties of the Fourier transform. In signal processing,
the amplitude spectrum dictates the energy distribution and
global statistics of a signal, whereas the phase spectrum
encodes spatial locations, structural geometry, and inter-
signal correlations. Based on these principles, we explicitly
decouple the ISP pipeline into two specialized branches.
Amplitude Domain for Intensity and Noise. Opera-
tions governing global illumination, color temperature, and
contrast—namely White Balance, Brightness Enhancement,
and Gamma Correction—fundamentally alter the energy dis-
tribution of the image. For instance, brightness and white bal-
ance scale the DC and low-frequency energy, while Gamma
correction redistributes energy across the spectrum. There-
fore, they are naturally formulated as amplitude modulations.
Furthermore, random sensor noise predominantly manifests
as high-frequency energy perturbations. Isolating Noise Re-
duction in the amplitude domain allows for targeted energy
suppression (via thresholding) without displacing the under-
lying spatial structures, which are protected in the phase
domain.
Phase Domain for Structure and Correlation. Con-
versely, operations managing structural integrity and inter-
channel dependencies are assigned to the Phase ISP Branch.
First, the assignment of the Color Correction Matrix
(CCM) to the phase domain is supported by cross-spectral
analysis. Mathematically, inter-channel color relationships
are encoded in the cross-power spectrum:
SRG(ω) = FR(ω) · F ∗
G(ω) = AR · AG · ej(ϕR−ϕG) (15)
where the relative phase term (ϕR−ϕG) directly encodes the
color correlation between channels. When spatial-domain
CCM applies off-diagonal elements for color mixing, it in-
duces coupled amplitude-phase variations in the frequency
domain. Our approach leverages the key observation that
color casts primarily correspond to systematic phase dispar-
ities among RGB channels. By adjusting the inter-channel
phase relationships ∆ϕRG and ∆ϕRB, we achieve accurate
color correction via phase-induced channel realignment, in-
stead of amplitude scaling or mixing. This mechanism is
analogous to phase correlation for image registration, sharing
a similar alignment objective through distinct mathematical
pathways.
Second, the assignment of Edge Sharpening and Detail
Enhancement to the phase domain is guided by the well-
established theory of Phase Congruency [25, 35]. Tradi-
tional spatial sharpening amplifies high-frequency ampli-
tudes, which inevitably exacerbates noise. However, hu-
man visual perception of edges and details corresponds pre-
cisely to spatial locations where the Fourier components
are maximally in phase. By adjusting high-frequency phase
components to align structural patterns, we achieve precise
edge sharpening and detail enhancement without the noise-
amplification artifacts inherent to amplitude manipulation.
Through this principled decoupling, each ISP function is
adaptively learned in its most mathematically and physically
appropriate domain.
D. Limitations
Despite its effectiveness, FreqAdapt presents certain lim-
itations that warrant future investigation. First, regarding
spatial flexibility, while the inherent global receptive field of
the Fourier transform excels at holistic ISP adjustments, it
may be less optimal for highly localized, spatially varying
modulations required in scenes with complex, non-uniform

## Page 15

lighting. Second, regarding training stability, the gradient
flow through FFT/iFFT operations can be numerically un-
stable. This is particularly evident when processing RAW
images with extreme dynamic ranges, where the massive
energy disparity between the DC component and near-zero
high-frequency components can lead to unstable gradients
(e.g., singularities in phase calculation), necessitating rigor-
ous learning rate scheduling and gradient clipping. Finally,
regarding computational overhead and deployment, although
element-wise spectral operations are efficient, the 2D FFT
incurs an O(HW log(HW)) complexity and necessitates
storing complex-valued representations, increasing the mem-
ory footprint. Furthermore, frequency-domain operations
are highly sensitive to quantization errors, often demanding
higher numerical precision (e.g., FP32). This poses potential
challenges for deployment on edge devices strictly optimized
for low-precision (e.g., INT8) arithmetic.
E. Model architecture
Tab. 9 presents the detailed layer configurations for Fre-
qAdapt and its lightweight variant FreqAdapt-T. Both mod-
els share the same base channel dimension (nf=16) and core
architectural design, with the primary difference lying in
their ISP functionality coverage. FreqAdapt implements
comprehensive ISP operations including seven functions:
white balance, gamma correction, brightness adjustment,
noise reduction in the amplitude branch, and color correc-
tion matrix, sharpening, detail enhancement in the phase
branch. As shown in the Tab. 6 ablation study, FreqAdapt-
T streamlines the architecture by retaining only the essen-
tial ISP functions—white balance, gamma, brightness, and
CCM—while removing computationally intensive opera-
tions such as noise reduction, sharpening, and detail enhance-
ment. This selective removal of advanced ISP functions re-
duces the model complexity by approximately 35% in terms
of parameters while maintaining comparable performance on
standard lighting conditions, making FreqAdapt-T suitable
for real-time applications where computational efficiency is
prioritized.
F. Traditional Image Signal Processing Pipeline
The conventional ISP pipeline transforms raw sensor data
into RGB images through a series of specialized process-
ing stages. We outline the key operations in their typical
execution order:
Raw Preprocessing. Initial sensor corrections involve
black level subtraction to remove dark current offset and
establish the true zero-light reference point. Linearization
maps ADC output values to a linear radiometric space, cor-
recting any sensor non-linearities to ensure subsequent oper-
ations work with scene-linear intensity values.
Defective Pixel Correction. Malfunctioning sensor ele-
ments, including permanently dead pixels and temporarily
hot pixels from thermal noise, are identified and corrected
through interpolation from surrounding valid pixels, prevent-
ing these point defects from corrupting the final image.
Demosaicing.
The sparse color sampling from CFA
patterns (typically Bayer RGGB) is reconstructed into full-
resolution RGB channels. This interpolation process must
estimate missing color values at each pixel location while
minimizing artifacts such as false colors and maintaining
edge sharpness.
Denoising. Stochastic noise arising from photon statis-
tics and electronic readout is suppressed through spatial or
frequency filtering techniques. Modern approaches balance
noise reduction with detail preservation using edge-aware
filters or learned priors.
White Balance. Channel-specific gain adjustments com-
pensate for the spectral distribution of the scene illuminant,
ensuring achromatic objects appear neutral. These gains are
determined through automatic algorithms, manual settings,
or camera metadata.
Color Correction. 3×3 transformation matrix converts
device-dependent RGB values to a standard color space,
compensating for differences between the camera’s spectral
sensitivity functions and the target colorimetry.
Tone Mapping. High dynamic range scene radiance is
compressed to match display capabilities through global
or local operators that preserve perceptual contrast while
avoiding saturation in highlights and shadows.
Gamma Correction. The sRGB or other appropriate
transfer function is applied, converting linear intensities to a
perceptually uniform encoding that optimizes quantization
efficiency and ensures correct display reproduction.
Sharpening and Detail Enhancement. High-frequency
components are selectively amplified to compensate for lens
blur and demosaicing softness, typically using unsharp mask-
ing or gradient-based methods while avoiding overshoot
artifacts.
Compression and Encoding. The processed image un-
dergoes quantization to 8-bit depth and lossy compression
(JPEG, HEIF) for storage efficiency, potentially including
chroma subsampling and metadata preservation.

## Page 16

Table 9. Layer configurations of FreqAdapt and FreqAdapt-T. Each ConvBlock consists of Conv2d, BatchNorm2d, and ReLU layers.
Module
Layer
Type
FreqAdapt
FreqAdapt-T
Freq Encoder
1
Amplitude Conv
3→16, 3×3 kernel
3→16, 3×3 kernel
2
Amplitude Pool
2×2 kernel, stride 2
2×2 kernel, stride 2
3
Phase Conv
3→16, 3×3 kernel
3→16, 3×3 kernel
4
Phase Pool
2×2 kernel, stride 2
2×2 kernel, stride 2
5
RAW Statistics Conv
3→8, 3×3 kernel
3→8, 3×3 kernel
6
Fusion Conv
40→32, 1×1 kernel
40→32, 1×1 kernel
7
Adaptive Average Pooling
1×1 output
1×1 output
Amplitude ISP
1
WB Predictor
Linear: 32→16→3
Linear: 32→16→3
2
Brightness Predictor
Linear: 32→16→1
Linear: 32→16→1
3
Gamma Predictor
Linear: 32→16→1
Linear: 32→16→1
4
Noise Reduction
Linear + Conv layers
–
5
Frequency Modulator
Conv: 3→16→3, 1×1
Conv: 3→16→3, 1×1
6
Local Adapter
Conv: 3→16→3, 3×3
Conv: 3→16→3, 3×3
Phase ISP
1
CCM Predictor
Linear: 32→16→9
Linear: 32→16→9
2
Sharpening
Conv + edge detection
–
3
Detail Enhancement
Conv: 3→16→8→3
–
4
Phase Adjuster
Conv: 3→16→3, 1×1
Conv: 3→16→3, 1×1
5
Edge Enhancer
Conv: 3→8→1, 3×3
Conv: 3→8→1, 3×3
Fusion
1
Weight Predictor
Linear: 32→16→2
Linear: 32→16→2
2
Attention
Conv: 6→16→3, 1×1
Conv: 6→16→3, 1×1
3
Final Refinement
Conv: 3→16→3, 3×3
Conv: 3→16→3, 3×3
