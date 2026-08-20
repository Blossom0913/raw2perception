<!-- parsed from: Ye 等 - 2025 - Spatial-Frequency Aware for Object Detection in RAW Image.pdf -->
<!-- pages: 9 -->

## Page 1

Spatial-Frequency Aware for Object Detection in RAW Image
Zhuohua Ye1, Liming Zhang1, Hongru Han1
1University of Macau
yc37977@um.edu.mo, lmzhang@um.edu.mo, yc37462@um.edu.mo
Abstract
Direct RAW-based object detection offers great promise by
utilizing RAW data (unprocessed sensor data), but faces in-
herent challenges due to its wide dynamic range and linear
response, which tends to suppress crucial object details. In
particular, existing enhancement methods are almost all per-
formed in the spatial domain, making it difficult to effec-
tively recover these suppressed details from the skewed pixel
distribution of RAW images. To address this limitation, we
turn to the frequency domain, where features, such as ob-
ject contours and textures, can be naturally separated based
on frequency. In this paper, we propose Space-Frequency
Aware RAW Image Object Detection Enhancer (SFAE), a
novel framework that synergizes spatial and frequency rep-
resentations. Our contribution is threefold. The first lies in
the “spatialization” of frequency bands. Different from the
traditional paradigm of directly manipulating abstract spectra
in deep networks, our method inversely transforms individual
frequency bands back into tangible spatial maps, thus pre-
serving direct physical intuition. Then the cross-domain fu-
sion attention module is developed to enable deep multimodal
interactions between these maps and the original spatial fea-
tures. Finally, the framework performs adaptive nonlinear ad-
justments by predicting and applying different gamma param-
eters for the two domains.
Introduction
RAW images, as shown in Figure 1, are the direct output of
camera sensors. Specifically, they are captured as a single-
channel mosaic of light intensities, where each photosite is
filtered to receive red, green, or blue photon, commonly ar-
ranged in a Bayer pattern (e.g., RGGB). Thus, while tech-
nically single-channel, a RAW image contains the unpro-
cessed signals for all three primary colors. This primitive
format retains the complete information of the scene (Chen
et al. 2018; Zamir et al. 2020) and serves as the underlying
source for standard RGB (sRGB). This also makes it a theo-
retically optimal medium for high-level vision tasks such as
object detection. However, the RAW data faces great chal-
lenges in practice, because its high dynamic range and lin-
ear characteristics lead to skewed pixel distribution. Most
of the pixel information in RAW data is concentrated in the
low or high intensity range (Ljungbergh et al. 2023; Li et al.
2024), which causes the texture details of the object to be
suppressed in the images.
Figure 1: Illustration of the Image Signal Processor (ISP)
inside a camera.
The research for processing RAW data in the literature is
mainly divided into two streams. One stream only focuses
on the spatial domain and aims to replace the traditional im-
age signal processor (ISP). Research in this direction has
evolved from early U-Net-based models (Chen et al. 2018)
to more complex architectures (Dai et al. 2020) that em-
ploy multi-scale processing (Ignatov, Van Gool, and Tim-
ofte 2020) and wavelet transforms (Lamba and Mitra 2021),
and subsequently focused on lightweight designs (Chen and
Ma 2022; Ignatov et al. 2022, 2021) for real-time perfor-
mance. Another mainstream research explores hybrid meth-
ods that combine deep networks with interpretable ISP mod-
ules, such as learning to “unprocess” sRGB images through
ISP and denoising based on learning to simulate RAW data
(Brooks et al. 2019), or using the network to predict the pa-
rameters of the traditional ISP module (Conde et al. 2022),
or mapping the image to a device-independent space for pro-
cessing through a network-based ISP and then re-rendering
it to sRGB (Afifi et al. 2021).
While the above streams of research all start from RAW
data, they serve a very different goal. The RAW-to-sRGB
conversion pipeline is tailored for the human eye, employ-
ing complex operations, as in Figure 1, to produce percep-
tually pleasing images. However, what is optimal for hu-
man perception is not necessarily optimal for machine vi-
sion. This contradiction is particularly evident with sensor
noise. Although noise removal is critical for human vision,
arXiv:2508.01396v2  [cs.CV]  6 Aug 2025

## Page 2

Figure 2: The visualization of spatialized frequency band
maps. From top-left to bottom-right, the components are ar-
ranged from low frequency to high frequency.
the foundational work of Buckler et al. (Buckler, Jayasuriya,
and Sampson 2017) suggests that such RAW noise may
have little impact on high-level vision tasks. This implies
that human-centric processing, such as denoising, may not
be necessary for machine learning models, or even degrade
the information quality (e.g., through over-smoothing). This
motivates our work, which is dedicated to finding effective
ways specifically for machine vision-oriented tasks, rather
than simply improving the visual quality of sRGB images.
Since textures and fine details of objects naturally corre-
spond to mid- and high-frequency components of an image
(Oppenheim and Schafer 1975), a method that can selec-
tively act on these frequency bands is needed to recover the
hidden information. This is where the frequency domain per-
spective becomes invaluable. Unfortunately, almost all ex-
isting methods for enhancing RAW data for object detection
operate only in the spatial domain. These methods process
all pixel information uniformly, making it difficult for them
to separate the key frequency components for object detec-
tion from tilted RAW data, which often leads to unstable
training and inefficient feature extraction.
In the field of conventional computer vision, frequency
domain information has proven to be powerful for various
visual tasks. Techniques such as Fast Fourier Convolution
(FFC) have been used to efficiently obtain global recep-
tive fields and have achieved state-of-the-art (SOTA) per-
formance in applications such as image inpainting (Suvorov
et al. 2022). Although frequency information has also been
introduced into RAW data processing, such as using Fourier
domain to separate style and structure to enhance RAW to
sRGB conversion (He et al. 2024), these methods usually use
the Fourier spectrum directly, resulting in a domain gap with
spatial features. The motivation of our method is to bridge
this gap by introducing spatialized frequency band maps,
giving tangible spatial semantics to the frequency compo-
nents. Furthermore, we focus on developing targeted and
learnable modules that build on previous foundational re-
search, in particular, Buckler et al. (Buckler, Jayasuriya, and
Sampson 2017), who questioned the necessity of a com-
plete ISP pipeline for machine vision, arguing that only cer-
tain components, especially nonlinear transformations like
gamma correction, are necessary. Subsequent research on
object detection based on RAW format further confirmed
this view and further highlighted the key role of such ad-
justments in improving task performance (Ljungbergh et al.
2023; Xu et al. 2023).
In this paper, we propose a novel RAW image enhance-
ment framework: Spatial-Frequency Aware Enhancer
(SFAE). Our method introduces a parallel two-stream ar-
chitecture to simultaneously process the raw spatial image
and a novel representation we call spatialized frequency
band maps. These maps are generated by converting the
band-limited spectrum back to the spatial domain, giving
the abstract frequency components a concrete spatial se-
mantic, as shown in Figure 2. The core of our model is
a cross-domain attention fusion module. Inspired by mul-
timodal studies that fuses text domain and images domain
(Radford et al. 2021), we establish a multimodal dialogue
between spatial domain and frequency domain. This enables
the global spatial context to guide the enhancement of key
frequency details and vice versa, thereby achieving deep col-
laboration and complementarity of cross-domain informa-
tion to truly unleash the potential of RAW data. In addi-
tion, we extend the whole-image nonlinear gamma correc-
tion (Buckler, Jayasuriya, and Sampson 2017; Ljungbergh
et al. 2023; Li et al. 2024) into fine-grained adaptive gamma
correction, which predicts and applies independent gamma
parameters for the spatial domain image and each individ-
ual spatialized frequency band map, thus achieving highly
targeted enhancement.
Our contributions are summarized as follows.
• We introduce Spatialized Frequency Band Maps, a novel
representation that bridges the gap between abstract fre-
quency information and intuitive spatial features, en-
abling the targeted recovery of details suppressed in
RAW data.
• We introduce the concept of multimodal learning into
RAW based object detection via cross-domain attention
fusion mechanism, leveraging complementary informa-
tion from different domains (e.g., frequency and spatial)
to enhance detection performance.
• We propose a novel dual-domain adaptive enhance-
ment strategy. Our framework learns to apply distinct
gamma corrections not only to the spatial image but also,
uniquely, to each individual spatialized frequency band
map, providing highly fine-grained, content-aware con-
trol for optimal enhancement toward detection task.
Related Work
RAW data processing for high-level visual tasks
The early development of computer vision was deeply tied to
sRGB. Taking advantage of large-scale sRGB datasets such
as ImageNet (Deng et al. 2009) and a series of deep models
built on them (Ren et al. 2016), computer vision has made

## Page 3

great progress. Early RAW research focused on generating
visually pleasing sRGB images for human perception. How-
ever, its performance in challenging scenarios is limited due
to information loss during ISP processing. Subsequent re-
search began to customize ISPs for specific tasks. These hy-
brid approaches include using neural networks to predict the
parameters of traditional ISP modules, such as (Morawski
et al. 2022; Cui and Harada 2024; Liu et al. 2022). Despite
the innovations of these methods, they still suffer from the
problem of potential error accumulation during serial pro-
cessing. This has prompted a shift to directly using richer
RAW data for advanced vision tasks.
Simplification of ISP for high-level vision tasks
The role of traditional ISP in machine vision was first ques-
tioned by Buckler et al. (Buckler, Jayasuriya, and Sampson
2017). The core finding is that demosaic and gamma correc-
tion are the two critical steps in the image classification task.
Ljungbergh et al. (Ljungbergh et al. 2023), who propose
learnable Yeo-Johnson transformation, deepen this explo-
ration from classification tasks to more complex detection
tasks. They experimented in PASCALRAW dataset (Omid-
Zohoor et al. 2017). The experimental results strongly sup-
port Buckler et al.’s conclusion. In the work (Xu et al.
2023), they combine the gamma correction with their pro-
posed pixel-level nonlinear transformation method, which
also reinforces the significance of nonlinear transformation
in RAW based object detection task. Lu et al. (Lu and Mur-
mann 2024) even replace the whole ISP with their proposed
non-learning based method named Log-Gradient in the task
of RAW based image classification, which surprisingly have
a superior performance.
Frequency domain in computer vision task
Fourier transform can decompose an image into compo-
nents of different frequencies, which physically correspond
to different attributes of the image (Oppenheim and Schafer
1975). In deep learning, the use of frequency domain has
become an active research direction. In the field of image
restoration, Li et al. (Li et al. 2023) introduce Fourier layer
into the network to better model global illumination. Zhou
et al. (Zhou et al. 2023) designed a Transformer based fre-
quency domain model for image restoration, demonstrating
the great potential of frequency domain modeling.
In existing methods, the results of frequency domain anal-
ysis (such as spectrograms, phase and amplitude) are often
directly fed into the network, exhibiting a representational
gap with spatial domain features. In this paper, we introduce
the spatialized frequency band maps in spatial domain and
design a spatial-frequency cross-fusion attention for object
detection.
Method
The structure of our proposed SF-CFAE is illustrated in Fig-
ure 3, which consists of four parts: (1) Frequency Decom-
position and Spatialization module; (2) Spatial-Frequency
dual-branch Encoder; (3) Cross-Domain Attention Fusion
module; and (4) Frequency band Adaptive Nonlinear En-
hancement module.
Frequency Decomposition and Spatialization
Our methodology is rooted in a core insight: the physi-
cal contents of an image can be transformed into differ-
ent frequencies in the frequency domain. To take advantage
of this feature, we first need to decompose RAW images
IRAW ∈RB×C×H×W into different bands where B is the
batch size, C is the number of channels, H, W is the height
and width. First, we apply two-dimensional discrete Fourier
transform (DFT) to transform the image from spatial domain
to frequency domain:
F(u, v) =
H−1
X
x=0
W −1
X
y=0
IRAW(x, y) · e−j2π( ux
H + vy
W ).
(1)
• Band division: Inspired by octave analysis in signal pro-
cessing (11 2004), we divide the two-dimensional fre-
quency space into N annular frequency bands on a log-
arithmic scale. The boundaries for each band i (for i =
1, . . . , N), defined by normalized radii [flow,i, fhigh,i), are
generated from a maximum frequency fmax (typically
0.5). The upper bound is given by fhigh,i = fmax/2N−i,
while the lower bound is the upper bound of the preced-
ing band, flow,i = fhigh,i−1 for i > 1, with the first band
starting at zero (flow,1 = 0).
• Frequency filtering and spatialization: For each fre-
quency band Bi, we construct a binary mask Mi. The
value of this mask at frequency coordinate (u, v) is de-
fined as follows: if the corresponding frequency ρ =
√
u2 + v2 lies within the interval [flow,i, fhigh,i), then
Mi(u, v) = 1; otherwise, Mi(u, v) = 0. We then ap-
ply this mask to the centralized frequency spectrum Fshift
to isolate the spectral components in the i-th band:
Fshift,i = Fshift ⊙Mi .
(2)
where ⊙denotes element-wise multiplication.
In our method, we do not use frequency information
directly like existing methods. Instead, we reproject each
band-limited frequency component Fshift,i back into the spa-
tial domain. This is done via the inverse Fourier transform
(iFFT), which first requires iFFTShift to move the zero-
frequency component from the center back to the corner of
the spectrum, yielding a set of Spatialized Frequency Band
Maps Ifreq,i:
Ifreq,i = iFFT(iFFTShift(Fshift,i)) ∈RB×C×H×W .
(3)
This operation is critical because it gives the abstract fre-
quency information a concrete spatial semantics. For exam-
ple, Ifreq,high highlights the edges, noise and fine textures of
the images, while Ifreq,low appears blurred and captures the
overall structure and illumination of the image.
Finally, we obtain a set of N Spatialized Frequency
Band Maps, denoted as {Ifreq,i}N
i=1. Each map Ifreq,i
∈
RB×C×H×W represents a distinct spatialized frequency
band map of the original image.
Spatial-frequency dual-branch Encoder
To simultaneously leverage both the macroscopic spatial
structure and the microscopic frequency characteristics of
the image, we design a dual-branch parallel architecture.

## Page 4

Figure 3: Overview of the proposed SF-CFAE framework. The Spatial and Frequency Encoder, Cross Domain Attention Fusion,
Band and Spatial GM Prediction Head modules are further described in detail in the sub-figures corresponding to the same
colors. The dotted squares illustrate the gamma correction process.
• Spatial Branch: This branch directly processes the
RAW input image IRAW. We employ a Spatial Encoder,
which consists of stacked three CBAM ResBlocks to ex-
tract hierarchical spatial features. The encoder gradually
increases the receptive field through downsampling, cap-
turing multiscale spatial information ranging from local
textures to global context. Ultimately, it produces deep
spatial features zspa ∈RB×(N·C)× H
8 × W
8 .
• Frequency Branch: This branch processes the set of
N spatialized frequency band maps {Ifreq,i}N
i=1. For
practical implementation, these are concatenated along
the channel dimension to form a single input tensor of
shape RB×(N·C)×H×W . A Freqency Encoder stacked
with one Freq CBAM ResBlock and one CBAM Res-
Block is used to extract deep frequency features zfreq ∈
RB×(N·C)× H
8 × W
8 .
In particular, CBAM (Woo et al. 2018) Attention Module is
embedded within both CBAM ResBlock and Freq CBAM
ResBlock, which are used to construct the Frequency and
Spatial encoders to adaptively emphasize the most informa-
tive frequency bands and spatial regions. Furthermore, the
Instance Norm (Ulyanov, Vedaldi, and Lempitsky 2016) and
SELU (Klambauer et al. 2017) activation function are ap-
plied in series before CBAM and after Convolution.
Cross-Domain Attention Fusion
Simply adding or concatenating zspa and zfreq is an ineffi-
cient fusion strategy. To enable a deeper interaction between
the two domains, we adopt a multimodal fusion paradigm.
We treat the spatial features and our unique spatialized fre-
quency representations as two distinct modalities, fusing
them with a Cross-Domain Attention Fusion module. This
module includes two parallel Multi-Head Attention (MHA)
(Vaswani et al. 2017) operations: Frequency-Guided MHA
for the input of spatial domain feature uses LN(zspa) as the
query (q) and LN(zfreq) as the key (k) and value (v), the
frequency-enhanced spatial domain features z′
spa are com-
puted as:
z′
spa = MHA(LN(zspa), LN(zfreq), LN(zfreq))+zspa . (4)
where LN denotes LayerNorm (?). This process allows
global frequency signals (e.g. texture intensity, noise dis-
tribution) to guide the spatial feature map, enabling it to
focus on regions critical for the detection task. In con-
trast, the Spatial-Guided MHA for inputs of frequency do-
main features uses LN(zfreq) as q and LN(zspa) as k and

## Page 5

v, the spatial-context-enhanced frequency domain features
z′
freq are computed as:
z′
freq = MHA(LN(zfreq), LN(zspa), LN(zspa)) + zfreq .
(5)
This allows the model to dynamically adjust the emphasis
on different frequency components based on spatial layout
and object contours. Both z′
freq and z′
spa are subsequently
processed by the following network consisting of a Layer-
Norm and a Feed Forward Net (?) with a skip connection
as shown in Figure 3. Through this cross-domain attention
fusion mechanism, the features from the two branches are
no longer processed independently but rather achieve deep
synergy and complementarity.
Frequency band Adaptive Nonlinear Enhancement
Nonlinear transformations (e.g., gamma correction) are
crucial to unleash the potential of RAW data. Instead of
only applying transformation to spatial image, our method
also aims to achieve band-level adaptive enhancement.
We design two independent prediction heads, taking the
fused features z′
spa and z′
freq as input respectively. One
predicts a channel-wise gamma value for the original spatial
domain image: γorig
∈RB×C×1×1. The other predicts
a band-channel-wise gamma value for each spatialized
frequency band map: γfreq ∈RB×(N·C)×1×1.
We then apply these adaptive gamma corrections using a nu-
merically stable power function, denoted as SafePow(S, γ).
For a signal S, the enhanced signal S′ is computed as:
S′ = SafePow(S, γ) = sign(S) · (|S| + ϵ)γ.
(6)
where ϵ is a small constant (e.g., 1e−6) to prevent gradient
issues when raising zero to a power, and γ is the adaptively
predicted gamma parameter from our network.
As a result, we obtain two sets of enhanced outputs:
• Enhanced original image:
I′
orig = SafePow(IRAW, γorig).
(7)
• Enhanced frequency band maps, applied to each band in-
dividually:
I′
freq,i = SafePow(Ifreq,i, γfreq,i),
for i = 1, . . . , N.
(8)
The final step is to recombine the enhanced multi-branch
information into a single, optimized image. We first aggre-
gate the set of enhanced frequency band maps {I′
freq,i}N
i=1
by summing them to obtain a unified frequency-enhanced
image I′
freq,sum ∈RB×C×H×W :
I′
freq, sum =
N
X
i=1
I′
freq,i.
(9)
Next, this aggregated frequency-enhanced map is fused with
the spatial-enhanced image I′
orig by averaging to produce the
final enhanced image:
Ienhanced = AVG(I′
orig, I′
freq, sum).
(10)
This resulting image is subsequently fed into any standard
downstream object detector (e.g., YOLO (Redmon et al.
2016), Faster R-CNN (Ren et al. 2016)) for training and in-
ference.
Experiment
To comprehensively evaluate our proposed SFAE, we con-
duct extensive experiments on five publicly available RAW
image datasets. These datasets cover different imaging sen-
sors, lighting conditions, object categories, and annotation
characteristics, enabling us to fully test the effectiveness and
generalizability of our method in various scenarios.
Implementation Details & Datasets
We conduct our evaluations via MMdetection (Chen et al.
2019) on datasets: LOD (Hong et al. 2021), NOD-Nikon and
Sony (Morawski et al. 2022), and MultiRAW-Huawei and
iPhone (Li et al. 2024). Detail of these datasets are summa-
rized in the section Specification of Datasets in Appendix.
To demonstrate the wide applicability of our method,
we train RetinaNet (Lin et al. 2017) and Sparse R-CNN
(Sun et al. 2021) with ResNet-50 (He et al. 2016) as back-
bone on LOD and NOD datasets respectively, and also train
YOLOV8-m (Jocher, Chaurasia, and Qiu 2023) on Multi-
RAW dataset. The image pre-process, hyperparameter and
training setup are shown in the section Experiment Setup of
Appendix.
Experiment Results & Analysis
We compare our method with sRGB baseline and se-
lected SOTA RAW based object detection methods, includ-
ing GenISP (Morawski et al. 2022), Yeo-Johnson Trans-
form(Ljungbergh et al. 2023), RAW-Adapter (Cui and
Harada 2024), Adaptive Module (Xu et al. 2023), Log-
Gradient (Lu and Murmann 2024), and IA-ISP (Liu et al.
2022).
As demonstrated in Table 1, our proposed method,
SFAE, achieves competitive results against other competi-
tors across the three dark environment datasets. In particular,
our method achieves the highest performance across all three
datasets in terms of mAP, the most critical metric. Another
key observation from the baseline results is the instability
of directly using RAW data for object detection. Although
in some scenarios, such as on the NOD-Sony dataset, the
minimally processed RAW (28.3 mAP) can slightly outper-
form the sRGB Baseline (28.1 mAP), it can also lead to a
catastrophic performance collapse. This is evident in the re-
sults of the NOD-Nikon dataset, where the RAW achieves
only 14.3 mAP, a dramatic drop of over 11 points compared
to its sRGB counterpart. This volatility shows that RAW
data, despite containing richer information, is not inherently
“machine-friendly”.
As demonstrated in Table 2, while testing in a bright
dataset with extreme small and dense objects, our method
still achieves a performance with slight advantages in cer-
tain metrics, but consistently higher than the baseline perfor-
mance of sRGB in all metrics (mAP, mAP50, mAP75). This
strongly indicates that our method, by fully leveraging the

## Page 6

Method
LOD
NOD-Nikon
NOD-Sony
(RetinaNet R50)
(Sparse R-CNN R50)
(Sparse R-CNN R50)
mAP
mAP50
mAP75
mAP
mAP50
mAP75
mAP
mAP50
mAP75
sRGB
35.9
56.2
39.4
25.9
46.1
25.7
28.1
50.5
27.6
RAW
34.0
54.6
35.3
14.3
32.4
11.6
28.3
49.6
28.0
GenISP
34.9
57.9
33.9
27.7
49.5
27.0
31.0
52.7
30.8
Log-Gradient
30.4
51.3
31.5
24.2
43.6
27.3
25.3
46.7
23.9
Yeo-Johnson
36.8
58.0
40.1
26.4
47.3
25.3
28.0
49.9
27.9
Adaptive Module
37.0
58.5
38.4
28.3
49.5
28.2
29.9
52.5
29.5
RAW-Adapter
37.0
58.4
38.5
26.2
47.7
25.0
30.7
52.7
31.4
IA-ISP
37.2
59.9
38.6
29.3
50.8
29.4
30.5
52.8
31.1
Ours
39.7
59.1
44.9
29.7
51.5
29.8
31.8
54.0
31.3
Table 1: Quantitative comparison with baselines and SOTA methods on the LOD and NOD datasets. We report COCO metrics:
mAP (mean Average Precision across IOU from 50% to 95%), mAP50 (mAP at 50% IOU), and mAP75 (mAP at 50% IOU).
All methods are trained and tested on the specified detector for each dataset. The best results in each column are highlighted
in bold and the second-best are underlined. RetinaNet and Sparse R-CNN R50 refers to RetinaNet and Sparse R-CNN with
backbone ResNet-50 respectively.
Method
MultiRAW-Huawei
MultiRAW-iPhone
mAP mAP50 mAP75 mAP mAP50 mAP75
sRGB
17.3
30.6
16.7
29.1
47.5
29.7
RAW
15.4
27.3
14.9
28.8
46.9
28.8
GenISP
18.1
28.4
17.6
27.9
45.9
27.7
Log-Gradient
17.0
29.5
15.7
25.5
42.9
25.1
Yeo-Johnson
18.4
31.5
17.8
29.5
48.0
30.1
Adaptive Module
18.3
32.4
17.8
29.5
47.7
30.0
RAW-Adapter
—
—
—
30.4
49.8
31.6
IA-ISP
18.4
31.7
17.8
30.1
49.2
30.2
Ours
18.3
32.2
17.9
30.7
50.2
31.2
Table 2: Quantitative comparison on the MultiRAW datasets
using YOLOv8-m. These datasets feature bright scenes with
dense, small objects. The best results are in bold, second-
best are underlined. The dashed line (“—”) denotes NaN.
information hidden in each spatialized frequency band map
and interacting with spatial information via cross-domain at-
tention fusion, allows RAW based object detection to be not
only superior in dark environments but also robust in bright
ones.
As shown in Table 3, our leading precision is achieved
with the second lowest parameters, which proves the effi-
ciency of our model. This “high precision and low param-
eter” features make it very suitable for resource limited en-
vironments. Although the inference time of the current ver-
sion is about 0.1s longer than that of the fastest method of
its kind, we believe that this is a reasonable trade-off under
the design of pursuing accuracy. The focus of our model is
to verify the effectiveness of the architecture, and its low pa-
rameters provide great potential for future speed optimiza-
tion.
The histogram shown in Figure 4 indicates that, as de-
scribed in (Li et al. 2024) and (Ljungbergh et al. 2023), a
critical reason for the inferior performance of using RAW
image for object detection directly is that the pixel distribu-
Method
Params (M)
Time (s)
mAP
Genisp
0.12
0.19
31.0
Adaptive Module
0.07
0.20
37.0
Raw-Adapter
0.08
0.28
37.0
IA-ISP
0.03
0.25
38.0
Ours
0.04
0.33
39.7
Table 3: Comparison of size and inference time of different
deep network based enhancement methods on LOD dataset.
tion of RAW image is highly concentrated. The histogram
of RAW image here clearly shows the point. Moreover, this
abnormal distribution buries the rich information of RAW
image, resulting in the gradient vanishing effect, making
it difficult for the model to learn and converge. The pro-
cessed RAW image distributions produced by our method
closely resemble a Gaussian distribution, indicating that our
approach effectively harnesses the rich information inherent
in RAW data and mitigates the gradient vanishing problem.
Ablation Studies
In order to verify the effectiveness of each core component
in SF-CFAE and explore the influence of a different number
of frequency bands, we conducted a series of ablation exper-
iments. All experiments were performed on the LOD dataset
using the RetinaNet detector with ResNet-50 backbone.
In the component contribution analysis in Table 4, we
found that using the frequency domain branch (37.8 mAP)
alone was better than that of using spatial branch (36.9
mAP), which proved that the spatialized frequency band
map contains more effective information. However, without
the cross-domain attention fusion module, the performance
would be reduced to 37.1 mAP simply by using the fea-
tures of the two branches. Finally, our complete model in-
tegrates all components and achieves the best performance
(39.7 mAP), proving the effective synergy between various

## Page 7

Figure 4: The Histogram Analysis of RAW and Enhanced RAW by our method. The shown images are from Nikon-Sony
dataset. Red, Green and Blue curves are histogram of Red, Green, Blue channels respectively.
Spatial
Branch
Frequency
Branch
Cross-
Fusion
mAP
mAP50
mAP75
✓
×
×
36.9
58.3
36.6
✓
×
37.8
59.2
40.4
✓
✓
×
37.1
59.2
40.5
✓
✓
✓
39.7
59.1
44.9
Table 4: We analyze the contributions of our key compo-
nents on LOD dataset. ✓indicates the component is enabled.
modules.
Number of Bands (N)
mAP
mAP50
mAP75
2 Bands
37.8
58.1
39.1
4 Bands
38.2
58.6
40.9
6 Bands
38.8
59.6
40.3
8 Bands (Ours)
39.7
59.1
44.9
10 Bands
39.3
58.9
42.5
Table 5: Ablation study on the number of frequency bands
(N) on the LOD dataset.
In the exploration of the number of bands n in Table 5, we
found that the performance reached its peak when n = 8.
This indicates that a sufficient decomposition of the fre-
quency domain is necessary, but excessive frequency bands
(such as n = 10) leads to a slight drop in performance.
Therefore, we chose n = 8 as the standard configuration
for all experiments.
Conclusion
In this paper, we study the application of RAW images in
the object detection task. We propose a new method called
Spatial-Frequency Aware enhancer (SFAE). The core of this
method is that we decompose the image in the frequency
domain and spatialize each frequency band for the network
through iFFT and integrate the features in spatial and fre-
quency domain by leveraging a cross-domain attention fu-
sion module for multimodal synergy. Extensive experiments
have shown that our method can stably improve the perfor-
mance of a variety of detectors, surpassing existing SOTA
methods. Ablation study further confirmed the necessity of
the key components such as frequency domain branch and
cross-domain attention fusion. However, we acknowledge
that the computational complexity of our fusion module
leads to a modest increase in inference time. We leave the
optimization of this accuracy-speed trade-off as a direction
for future work. Overall, our work provides a new and effec-
tive solution for RAW image processing oriented to machine
vision.
References
11, A. S. 2004. Specification for octave-band and fractional-
octave-band analog and digital filters.
Afifi, M.; Abdelhamed, A.; Abuolaim, A.; Punnappurath,
A.; and Brown, M. S. 2021. Cie xyz net: Unprocessing im-
ages for low-level computer vision tasks. IEEE Transactions
on Pattern Analysis and Machine Intelligence, 44(9): 4688–
4700.
Brooks, T.; Mildenhall, B.; Xue, T.; Chen, J.; Sharlet, D.;
and Barron, J. T. 2019. Unprocessing images for learned
raw denoising. In Proceedings of the IEEE/CVF conference
on computer vision and pattern recognition, 11036–11045.
Buckler, M.; Jayasuriya, S.; and Sampson, A. 2017. Recon-
figuring the imaging pipeline for computer vision. In Pro-
ceedings of the IEEE International Conference on Computer
Vision, 975–984.
Chen, C.; Chen, Q.; Xu, J.; and Koltun, V. 2018. Learning
to see in the dark. In Proceedings of the IEEE conference on
computer vision and pattern recognition, 3291–3300.
Chen, H.; and Ma, K. 2022.
LW-ISP: A Lightweight
Model with ISP and Deep Learning.
arXiv preprint
arXiv:2210.03904.

## Page 8

Chen, K.; Wang, J.; Pang, J.; Cao, Y.; Xiong, Y.; Li, X.;
Sun, S.; Feng, W.; Liu, Z.; Xu, J.; et al. 2019. MMDetec-
tion: Open mmlab detection toolbox and benchmark. arXiv
preprint arXiv:1906.07155.
Conde, M. V.; McDonagh, S.; Maggioni, M.; Leonardis, A.;
and P´erez-Pellitero, E. 2022. Model-based image signal pro-
cessors via learnable dictionaries.
In Proceedings of the
AAAI Conference on Artificial Intelligence, volume 36, 481–
489.
Cui, Z.; and Harada, T. 2024. RAW-adapter: Adapting pre-
trained visual model to camera RAW images. In European
Conference on Computer Vision, 37–56. Springer.
Dai, L.; Liu, X.; Li, C.; and Chen, J. 2020. Awnet: Attentive
wavelet network for image isp. In European Conference on
Computer Vision, 185–201. Springer.
Deng, J.; Dong, W.; Socher, R.; Li, L.-J.; Li, K.; and Fei-
Fei, L. 2009. Imagenet: A large-scale hierarchical image
database. In 2009 IEEE conference on computer vision and
pattern recognition, 248–255. Ieee.
He, K.; Zhang, X.; Ren, S.; and Sun, J. 2016. Deep residual
learning for image recognition. 770–778.
He, X.; Hu, T.; Wang, G.; Wang, Z.; Wang, R.; Zhang, Q.;
Yan, K.; Chen, Z.; Li, R.; Xie, C.; et al. 2024. Enhancing
RAW-to-sRGB with decoupled style structure in Fourier do-
main. In Proceedings of the AAAI Conference on Artificial
Intelligence, volume 38, 2130–2138.
Hong, Y.; Wei, K.; Chen, L.; and Fu, Y. 2021. Crafting Ob-
ject Detection in Very Low Light.
Ignatov, A.; Chiang, C.-M.; Kuo, H.-K.; Sycheva, A.; and
Timofte, R. 2021. Learned smartphone isp on mobile npus
with deep learning, mobile ai 2021 challenge: Report. In
Proceedings of the IEEE/CVF Conference on Computer Vi-
sion and Pattern Recognition, 2503–2514.
Ignatov, A.; Timofte, R.; Liu, S.; Feng, C.; Bai, F.; Wang,
X.; Lei, L.; Yi, Z.; Xiang, Y.; Liu, Z.; et al. 2022. Learned
smartphone ISP on mobile GPUs with deep learning, mobile
AI & AIM 2022 challenge: report. In European Conference
on Computer Vision, 44–70. Springer.
Ignatov, A.; Van Gool, L.; and Timofte, R. 2020. Replac-
ing mobile camera isp with a single deep learning model. In
Proceedings of the IEEE/CVF conference on computer vi-
sion and pattern recognition workshops, 536–537.
Jocher, G.; Chaurasia, A.; and Qiu, J. 2023.
Ultralytics
YOLOv8.
Klambauer, G.; Unterthiner, T.; Mayr, A.; and Hochreiter,
S. 2017.
Self-normalizing neural networks.
In Proceed-
ings of the 31st International Conference on Neural Infor-
mation Processing Systems, NIPS’17, 972–981. Red Hook,
NY, USA: Curran Associates Inc. ISBN 9781510860964.
Lamba, M.; and Mitra, K. 2021. Restoring Extremely Dark
Images in Real Time.
In Proceedings of the IEEE/CVF
Conference on Computer Vision and Pattern Recognition
(CVPR), 3487–3497.
Li, C.; Guo, C.-L.; Zhou, M.; Liang, Z.; Zhou, S.; Feng, R.;
and Loy, C. C. 2023. Embedding Fourier for Ultra-High-
Definition Low-Light Image Enhancement. In ICLR.
Li, Z.; Lu, M.; Zhang, X.; Feng, X.; Asif, M. S.; and Ma,
Z. 2024. Efficient visual computing with camera raw snap-
shots. IEEE Transactions on Pattern Analysis and Machine
Intelligence, 46(7): 4684–4701.
Lin, T.-Y.; Goyal, P.; Girshick, R.; He, K.; and Doll´ar, P.
2017. Focal loss for dense object detection. In Proceedings
of the IEEE international conference on computer vision,
2980–2988.
Liu, W.; Ren, G.; Yu, R.; Guo, S.; Zhu, J.; and Zhang, L.
2022. Image-adaptive YOLO for object detection in adverse
weather conditions. In Proceedings of the AAAI conference
on artificial intelligence, volume 36, 1792–1800.
Ljungbergh, W.; Johnander, J.; Petersson, C.; and Felsberg,
M. 2023. Raw or cooked? object detection on raw images.
In Scandinavian Conference on Image Analysis, 374–385.
Springer.
Lu, Q.; and Murmann, B. 2024. Enhancing the energy ef-
ficiency and robustness of TinyML computer vision using
coarsely-quantized log-gradient input images. ACM Trans-
actions on Embedded Computing Systems, 23(3): 1–20.
Morawski, I.; Chen, Y.-A.; Lin, Y.-S.; Dangi, S.; He, K.; and
Hsu, W. H. 2022. Genisp: Neural isp for low-light machine
cognition. In Proceedings of the IEEE/CVF Conference on
Computer Vision and Pattern Recognition, 630–639.
Omid-Zohoor, A.; Young, C.; Ta, D.; and Murmann, B.
2017. Toward always-on mobile object detection: Energy
versus performance tradeoffs for embedded HOG feature
extraction. IEEE Transactions on Circuits and Systems for
Video Technology, 28(5): 1102–1115.
Oppenheim, A.; and Schafer, R. 1975. Digital Signal Pro-
cessing. Prentice Hall international editions. Prentice-Hall.
ISBN 9789380618388.
Radford, A.; Kim, J. W.; Hallacy, C.; Ramesh, A.; Goh, G.;
Agarwal, S.; Sastry, G.; Askell, A.; Mishkin, P.; Clark, J.;
et al. 2021. Learning transferable visual models from nat-
ural language supervision. In International conference on
machine learning, 8748–8763. PmLR.
Redmon, J.; Divvala, S.; Girshick, R.; and Farhadi, A. 2016.
You only look once: Unified, real-time object detection. In
Proceedings of the IEEE conference on computer vision and
pattern recognition, 779–788.
Ren, S.; He, K.; Girshick, R.; and Sun, J. 2016. Faster R-
CNN: Towards real-time object detection with region pro-
posal networks. IEEE transactions on pattern analysis and
machine intelligence, 39(6): 1137–1149.
Sun, P.; Zhang, R.; Jiang, Y.; Kong, T.; Xu, C.; Zhan, W.;
Tomizuka, M.; Li, L.; Yuan, Z.; Wang, C.; et al. 2021. Sparse
r-cnn: End-to-end object detection with learnable proposals.
In Proceedings of the IEEE/CVF conference on computer
vision and pattern recognition, 14454–14463.
Suvorov, R.; Logacheva, E.; Mashikhin, A.; Remizova, A.;
Ashukha, A.; Silvestrov, A.; Kong, N.; Goka, H.; Park, K.;
and Lempitsky, V. 2022. Resolution-robust large mask in-
painting with fourier convolutions. In Proceedings of the
IEEE/CVF winter conference on applications of computer
vision, 2149–2159.

## Page 9

Ulyanov, D.; Vedaldi, A.; and Lempitsky, V. 2016. Instance
Normalization: The Missing Ingredient for Fast Stylization.
arXiv preprint arXiv:1607.08022.
Vaswani, A.; Shazeer, N.; Parmar, N.; Uszkoreit, J.; Jones,
L.; Gomez, A. N.; Kaiser, Ł.; and Polosukhin, I. 2017. At-
tention is all you need. volume 30.
Woo, S.; Park, J.; Lee, J.-Y.; and Kweon, I. S. 2018. Cbam:
Convolutional block attention module. In Proceedings of the
European conference on computer vision (ECCV), 3–19.
Xu, R.; Chen, C.; Peng, J.; Li, C.; Huang, Y.; Song, F.;
Yan, Y.; and Xiong, Z. 2023.
Toward raw object detec-
tion: A new benchmark and a new model. In Proceedings
of the IEEE/CVF conference on computer vision and pattern
recognition, 13384–13393.
Zamir, S. W.; Arora, A.; Khan, S.; Hayat, M.; Khan, F. S.;
Yang, M.-H.; and Shao, L. 2020.
Cycleisp: Real image
restoration via improved data synthesis. In Proceedings of
the IEEE/CVF conference on computer vision and pattern
recognition, 2696–2705.
Zhou, M.; Huang, J.; Guo, C.-L.; and Li, C. 2023. Fourmer:
An efficient global modeling paradigm for image restora-
tion.
In International conference on machine learning,
42589–42601. PMLR.
