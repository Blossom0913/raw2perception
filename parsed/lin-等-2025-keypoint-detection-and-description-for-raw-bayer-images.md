<!-- parsed from: Lin 等 - 2025 - Keypoint Detection and Description for Raw Bayer Images.pdf -->
<!-- pages: 7 -->

## Page 1

Keypoint Detection and Description for Raw Bayer Images
Jiakai Lin, Jinchang Zhang, and Guoyu Lu
Abstract— Keypoint detection and local feature description
are fundamental tasks in robotic perception, critical for applica-
tions such as SLAM, robot localization, feature matching, pose
estimation, and 3D mapping. While existing methods predomi-
nantly operate on RGB images, we propose a novel network that
directly processes raw images, bypassing the need for the Image
Signal Processor (ISP). This approach significantly reduces
hardware requirements and memory consumption, which is
crucial for robotic vision systems. Our method introduces two
custom-designed convolutional kernels capable of performing
convolutions directly on raw images, preserving inter-channel
information without converting to RGB. Experimental results
show that our network outperforms existing algorithms on raw
images, achieving higher accuracy and stability under large
rotations and scale variations. This work represents the first
attempt to develop a keypoint detection and feature description
network specifically for raw images, offering a more efficient
solution for resource-constrained environments.
I. INTRODUCTION
Keypoint detection and local feature description play a
critical role in the fields of robotics and computer vision,
serving as fundamental components for a variety of tasks,
such as Simultaneous Localization and Mapping (SLAM)
[20], localization [14], motion estimation [10], and 3D recon-
struction [13]. These tasks are essential for enabling robots
to perceive, navigate, and interact with environments. Partic-
ularly, the frontend processing of keypoints is indispensable
for accurate and efficient downstream applications, where the
precision and robustness of keypoint detection and feature
extraction directly impact the overall system performance.
Raw image data, directly output from the camera sensor,
offers significant advantages over traditional RGB images in
robotics tasks. By performing keypoint detection and feature
description directly on raw images, we can bypass the Im-
age Signal Processor (ISP), reducing hardware requirements
and computational overhead. Additionally, raw images use
only one-third of the memory compared to RGB images,
making them highly beneficial for real-time applications on
resource-constrained robots where efficient processing and
minimal hardware dependency are crucial. The development
of keypoint detection and feature description has seen the
emergence of classic algorithms like SIFT and ORB, as well
as deep learning methods such as SuperPoint, DISK, and
ALIKED. While these algorithms have been successful on
RGB and grayscale images, their performance often degrades
with significant changes in rotation or scale. Additionally,
when processing raw images, current methods either convert
them to RGB, introducing errors and requiring an ISP, or split
Jiakai Lin, Jinchang Zhang, Guoyu Lu are with the University of Georgia.
guoyulu62@gmail.com.
them into four channels for convolution, neglecting important
information exchange between channels.
We propose a novel network that performs keypoint de-
tection and feature description extraction directly on raw
images. By developing specialized convolutional kernels to
process the raw image format, it preserves inter-channel
information and avoids errors introduced by ISP processing.
Operating directly on Bayer images not only retains the most
original image information but also ensures the robustness of
feature extraction, particularly in cases of rotation and scale
variations, while also improving computational efficiency
and resource utilization. Existing methods that simply split
Bayer images into four independent channels for convolution
overlook the potential interaction between these channels.
The distribution of each channel in a Bayer image is not
independent but interrelated. As a result, channel separation
leads to information loss, failing to capture the important
relationships between the channels. Our proposed method, by
designing specialized convolution kernels, operates directly
on the Bayer image format, preserving and utilizing the in-
teractions between channels, thereby enhancing the accuracy
of feature extraction. The convolution kernels we introduce
for Bayer images are specifically designed to handle the
unique channel structure directly, without relying on RGB
conversion or channel separation, avoiding the drawbacks
of both. This enables more efficient and precise capture
of geometric features in the image. Therefore, keypoint
detection and descriptor extraction based on Bayer images is
a reasonable and effective research direction, offering a better
solution for robotics tasks on resource-constrained platforms.
The primary contributions of this paper are as follows: 1.
We present the first method for keypoint detection and feature
descriptor extraction tailored specifically for raw images. 2.
We introduce novel convolutional kernels capable of directly
handling the unique channel structure of raw images. 3.
Our experimental results demonstrate superior performance
compared to existing algorithms on raw images. 4. Our
approach exhibits greater stability and accuracy when han-
dling significant rotations and scale variations, outperforming
current state-of-the-art methods. This work highlights the
potential of raw image-based feature extraction, offering
a more efficient and effective solution for robotic vision
systems and paving the way for future advancements in real-
time, resource-efficient visual processing.
II. RELATED WORK
A. Extraction of Keypoint and Descriptor
The extraction of geometrically invariant descriptors is
crucial in robotics and is typically defined by scale and
arXiv:2503.08673v2  [cs.CV]  12 Apr 2025

## Page 2

H
W
H
W
1
16
H
W
16
ResBlock1
ResBlock1
H/2
W/2
32
ResBlock2
H/4
W/4
64
ResBlock2
H/8
W/8
128
ResBlock2
W
H
H
W
256
1
Feature Map
upsample
Aggregation
H
W
1
Keypoint
Dectection 
Block
Encoder
Keypoint
Descriptor 
Block
H
W
256
Dcn3x3
BN
SELU
Dcn3x3
`
ResBlock1
BN
Maxpooling
`
ResBlock2
ResBlock1
conv1x1
conv3x3
SELU
conv3x3
Keypoint Dectection Block
Sigmoid
SELU
x2
convkxk
BN
SELU
conv1x1
Keypoint Descriptor Block (DCN)
BN
4
P
3
A
−
3
P
3
A
−
4
P
3
A
−
3
P
3
A
−
1
P A
2
P A
4
P A
3
P A
2
P
3
A
−
2
P
3
A
−
2
P
3
A
−
1
P
3
A
−
1
P
3
A
−
1
P
3
A
−
4
P
3
A
−
3
P
3
A
−
Bayer kernel A
1
PB
1
PB
1
PB
1
PB
2
PB
2
PB
2
PB
2
PB
4
PB
4
PB
4
PB
4
PB
b
3
P
3
PB
3
PB
3
PB
Bayer kernel B
upsample
upsample
Fig. 1.
Network architecture. A raw image is processed through an Encoder and a Feature Pyramid Aggregation to generate a 256-dimensional feature
map. This feature map is then passed through the Detection Block and Descriptor Block to obtain the Score map and Descriptor map.
orientation invariance [24], [17]. For example, SIFT [9]
constructs descriptors by estimating the scale and orientation
of each keypoint in the scale space and extracting image
patches. Similarly, FAST and ORB [23] features achieve
orientation invariance by rotating image patches. In terms of
learning methods, descriptor extraction can be categorized
into patch-based approaches and joint keypoint and descrip-
tor learning methods. Patch-based methods, such as [18], [5],
[2], typically rely on data augmentation to achieve scale and
orientation invariance. In contrast, joint learning methods
like LIFT [31], AffNet [19], and LF-Net [21] use neural
networks to estimate keypoint orientation and scale and
apply these transformations to extract invariant descriptors.
Some studies focus on jointly estimating the score map and
descriptor map, detecting keypoints from the score map, and
sampling descriptors from the descriptor map. SuperPoint [4]
introduced a lightweight network that generates training data
using homographic adaptation. R2D2 [22] detects keypoints
by computing repeatability and reliability maps and trains
descriptors using average precision loss. [26] introduced a
low-level feature detector into R2D2 to improve keypoint
accuracy. ALIKE [34] proposed a lightweight architecture
with a precise keypoint detection module, enabling its ap-
plication in real-time visual measurement tasks. ASLFeat
[15] improves localization accuracy and descriptor quality
by using multi-level features and deformable convolutions,
while D2D [29] combines absolute and relative saliency
for keypoint detection. ALIKED, leveraging the deformable
nature of DCN [36], introduces the SDDH module to effi-
ciently extract geometrically invariant descriptors.Traditional
keypoint and descriptor extraction methods, which rely on
complete RGB images, perform poorly when applied to
Bayer images. The main issues stem from the sparse pixel
distribution, incomplete color information, and noise intro-
duced during the demosaicing process. To address these
challenges, we propose the Bayer convolution module, which
operates directly on Bayer images, avoiding the information
loss caused by demosaicing. This module captures local
geometric and color features more effectively, enhancing
the accuracy of keypoint detection and descriptor extraction,
and successfully overcoming the limitations of traditional
methods when processing Bayer images.
B. Raw Bayer Image
The Bayer pattern, typically using a Bayer Color Filter
Array (CFA), is designed to support reliable demosaicing,
with the primary goal of reconstructing a complete three-
channel RGB color image by interpolating the missing
red, green, and blue pixel values in the raw Bayer image
[6], [32], [16], [8]. To achieve this, researchers have pro-
posed various handcrafted interpolation algorithms, including
color-difference-based interpolation [3], edge-directed inter-
polation [36], and reconstruction-based methods [25]. With
advances in technology, deep learning approaches have also
been widely applied to improve demosaicing quality [7],
[27], [28], [35]. For instance, [7] introduced a self-guided
network that uses an initially estimated green channel as
guidance, employing edge loss to supervise network training,
thereby restoring all missing pixel values in the raw image
with reference to the ground truth color image. More high-
level tasks, such as detection [11] and segmentation [12],
also have successfully utilized raw Bayer images.
Nonetheless, the directly utilizing raw Bayer images for
keypoint detection and descriptor extraction remains rela-
tively unexplored in the field of robotics. The main challenge
lies in the fact that raw Bayer images lack the complete color
information available in traditional RGB images, making
it more difficult to extract precise local features. Keypoint
detection and descriptor extraction tasks rely on the distinc-
tiveness and saliency of local regions, which require clear
structural and texture information in the image. However, due
to the pixel arrangement in Bayer images, many visual cues
are not immediately apparent in their raw form, complicating
the design of feature extraction algorithms tailored for Bayer
images. These challenges limit the broader application of

## Page 3

homography 
transformation
Raw Bayer Image
Bayer Network
Bayer Network
H
W
1
H
W
256
H
W
1
H
W
256
 Triplet 
Loss
Shared 
Weight
Siamese 
Network
Fig. 2. Siamese Neural Network. Input is a raw image pair with the known
transformation. The network shares weights between the two branches, and
weights are updated after each backpropagation.
Bayer kernel A
Bayer kernel B
4
P
3
A
−
3
P
3
A
−
1
PB
1
PB
1
PB
1
PB
2
PB
2
PB
2
PB
2
PB
4
PB
4
PB
4
PB
4
PB
3
PB
3
PB
3
PB
3
PB
4
P
3
A
−
3
P
3
A
−
1
PA
2
PA
4
PA
3
PA
2
P
3
A
−
2
P
3
A
−
2
P
3
A
−
1
P
3
A
−
1
P
3
A
−
1
P
3
A
−
4
P
3
A
−
3
P
3
A
−
Fig. 3.
Two designed bayer convolution kernels.
Bayer images in robotics tasks. This paper proposes a
dedicated framework based on Bayer patterns, demonstrating
how keypoint detection and descriptor extraction can be
effectively performed on raw Bayer images and explores
potential advantages in precise feature extraction.
III. KEYPOINT DETECTION AND DESCRIPTION
A. Custom Bayer Convolution Kernels
Raw image data cannot be directly processed using tra-
ditional convolution due to the significant scale differences
between the different channels (R, G, B). The sliding of the
convolution kernel results in changes in the computed scale,
as it is difficult to ensure that the number of pixels in each
color channel remains consistent within the convolutional
region. Additionally, during the upsampling or downsam-
pling process, the convolution also struggles to maintain
the structural consistency of the Bayer pattern. Therefore,
directly applying convolutions to raw images often leads to
information loss or unbalanced feature extraction. To address
the challenges posed by raw image data, most existing
approaches split the raw image according to the Bayer pattern
into four channels (R, Gr, Gb, B), reducing the image from
a 1 × H × W format to a 4 × (H/2) × (W/2) format.
This separation allows convolution to be performed on
each channel individually. However, this approach neglects
the spatial correlations between neighboring pixels across
different channels, which is particularly important for color
representation in raw images.
To solve these limitations, we derive formulas based on
the Constant Color Difference Theory, which are adapted
for convolution operations on raw images. Specifically, R
and G represent the intensity of the corresponding pixel in
the red and green channels. The theory can be expressed as:
R(i, j)−G(i, j) = R(i+∆i, j+∆j)−G(i+∆i, j+∆j) (1)
We transform this equation into a form suitable for convo-
lution, applicable to any two channels in an RGB image:
pa[R(i, j)−R(i+∆i, j +∆j)] = pa[G(i, j)−G(i+∆i, j +∆j)] (2)
pb[R(i, j) + G(i + ∆i, j + ∆j)] = pb[R(i + ∆i, j + ∆j) + G(i, j)] (3)
Here, pa and pb are learnable parameters acting as convolu-
tion filters applied to any combination of two RGB channels,
capturing both color differences and intensity variations.
Based on these equations, we design two specific 4×4 Bayer
convolution kernels, as shown in Figure 3. These kernels
contain 16 positions, of which only four are independent
parameters (p1, p2, p3, and p4), while the remaining 12 po-
sitions are constrained by these parameters. Kernel 1, based
on equation(2), primarily captures local color variation, while
Kernel 2, based on equation(3), focuses on learning color
intensity and related information.
After applying our designed convolution kernels, the re-
sulting feature map for each pixel achieves consistent scaling
across all color channels. This consistency enables the feature
map to seamlessly integrate with traditional convolutional
operations, including those designed for RGB images, such
as standard convolutions, upsampling, and other network
operations used in deep learning frameworks.
B. Feature Encoder
The input is a RAW Bayer image, and the network
structure consists of two independent Bayer convolution
layers. The first convolution layer is specifically designed to
extract relevant information from the image, while the second
convolution layer extracts standard convolution features from
the Bayer image. The relevant information is processed
through a residual block using 3 × 3 DCNs (Deformable
Convolutional Networks) [36], generating a 16 × W × H
feature map, C1. Simultaneously, the features extracted from
the standard convolution path of the Bayer image also pass
through a residual block with 3 × 3 DCNs, producing a
16×W×H feature map, F1. To expand the receptive field
and improve computational efficiency, the second module
consists of a residual block made up of a 3×3 DCN followed
by 2 × 2 max pooling, which downsamples F1 to produce
a 32 × (W/2) × (H/2) feature map, F2. The subsequent
third and fourth modules follow the same structure, further
downsampling to generate 64×(W/4)×(H/4) feature map
F3 and 128×(W/8)×(H/8) feature map F4, respectively.
In the feature aggregation part, the network fuses multi-
scale features {C1, F1, F2, F3, F4} to enhance localization
and representation capabilities. By performing a series of
upsampling and feature alignment operations, the aligned
features {C1, F1, Fu2, Fu3, Fu4} are concatenated, result-
ing in a final aggregated feature map, F, with a size of
256 × W × H, which is used for keypoint detection and
descriptor extraction.
C. Keypoint Detection and Descriptor Block
Keypoint Detection Block:
We designed a keypoint
detection block that leverages the aggregated feature F to
estimate the score map. The Keypoint Decoder first reduces
the feature channels to 8 through a 1 × 1 convolution layer,
followed by two 3 × 3 convolution layers for further feature
encoding. Finally, the score map S is generated using a 3 × 3
convolution layer and a Sigmoid activation function, ensuring

## Page 4

that the keypoint detection results exhibit an appropriate
probability distribution.
Keypoint Descriptor Block For the descriptor block, we
use Deformable Convolution (DCN) [36] to extract features
from the aggregated feature map F, generating a descriptor
feature map of size H × W × 256. By introducing learnable
spatial offsets in the deformable convolution to adjust the
sampling locations of the convolution kernel, the descriptor
decoder can better capture non-rigid geometric variations in
the input image. The deformable convolution includes an
offset branch that learns a deformable offset ∆p. This offset
determines the specific sampling locations of the convolution
kernel at each position on the input feature map. Through the
offset estimation network, we obtain an offset matrix of size
K × K, where K is the size of the convolution kernel. In
the deformable convolution operation, the convolution kernel
dynamically adjusts the sampling points at each position
based on the estimated offset ∆p. For each pixel p on the
feature map F, the deformable convolution is computed as:
y(p) =
K2
X
k=1
wk · F(p + pk + ∆pk)
(4)
where wk is the convolution kernel weight, pk is the standard
sampling location of the convolution kernel, and ∆pk is
the learned offset. Through stacking multiple deformable
convolutions and aggregating features, we transform the
input feature map F into a feature map D ∈RH×W ×256,
which is L2-normalized to obtain the descriptor map D of
size H × W × dim.
D. Keypoint Detection Training Process and Loss
KeyPoint training: We use the synthetic dataset provided
by [4] - Synthetic Shapes, which contains simplified 2D
geometric shapes such as quadrilaterals, triangles, line seg-
ments, and ellipses rendered through synthetic data. We pre-
train our keypoint network on the Synthetic Shapes dataset
while freezing the descriptor head during this phase. First,
we apply multiple random homographic transformations Hi
to each image I, generating several images from different
perspectives and scales. This ensures that the model can learn
features under various viewpoints and scales. Specifically, we
sample translation, scaling, rotation, and symmetric perspec-
tive distortion from a truncated normal distribution within
a predetermined range. These transformations are combined
with center cropping to avoid artifacts at the image bound-
aries. For each image Ii after applying the random homog-
raphy Hi, our network generates a keypoint probability map
(score map) Si(x, y), where the value at each pixel indicates
the likelihood of it being a keypoint. Ideally, a good keypoint
detector should exhibit covariance with homographies, mean-
ing the detected keypoints should remain consistent under
different homographic transformations. However, in practice,
the detector does not fully achieve covariance — different
homographies Hi lead to the detection of different keypoints
x. To enhance the robustness of the detector, we compute the
empirical sum over random samples of Hi to obtain a more
robust keypoint detection result. For each original image I,
we apply the inverse transformation H−1
i
to the probability
map Si(x, y) generated from the homography-transformed
image Ii, mapping it back to the original image coordinate
system. The formula is given by:
S′
i(x, y) = Si(H−1
i
(x, y))
(5)
where H−1
i
(x, y) maps the pixel (x, y) from the original
image back to the corresponding location in the transformed
image using the inverse homography. For each original
image, we apply N random homographic transformations
Hi, and then average the probability maps S′
i(x, y) of all
inverse transformed images to generate the final pseudo-
ground truth keypoint probability map Spse(x, y):
Spse(x, y) = 1
N
N
X
i=1
S′
i(x, y) = 1
N
N
X
i=1
Si(H−1
i
(x, y))
(6)
This averaged probability map can be regarded as the super-
vision signal for the pseudo-ground truth keypoints, where
the average probability value at each pixel represents the
probability distribution of whether it is a keypoint. This
probability map is used as the ground truth during the net-
work’s training process, guiding the network for supervised
learning. By applying multiple geometric transformations
and aggregating the probabilities, this method mitigates the
instability caused by noise or transformations in a single im-
age, resulting in more robust pseudo-ground truth keypoints.
keypoint detection: In the keypoint detection network, we
adopt the Binary Cross-Entropy Loss. Each pixel is treated as
a binary classification problem, where the goal is to predict
whether the pixel is a keypoint. This loss function measures
the difference between the predicted keypoint probability
map and the pseudo-label, guiding the network to learn ef-
fective keypoint detection. The network generates a predicted
probability Spred(h, w) for each pixel, which represents the
probability of that pixel being a keypoint. The keypoint
detection loss function can be defined as:
Lk = −
1
HW
H
X
h=1
W
X
w=1
h
Spse(h, w) log Spred(h, w)
+(1 −Spse(h, w)) log(1 −Spred(h, w))
i
(7)
H, W is the height and width of the image. - Spred(h, w)
is the predicted probability that pixel (h, w) is a keypoint.
Dissipation Peak Loss:: It can better handle the spatial
distribution problem in keypoint detection. In the score map
of keypoints, ideally, the true keypoints should have a high
score, while the surrounding pixels should have relatively
lower scores. We need to consider the spatial distribution of
the scores, i.e., the relationship between each pixel’s position
relative to the detected keypoint and its score. The loss
constrains the spatial distribution by calculating the distance
between surrounding pixels and the keypoint. For an N ×N
score block, we first compute the Euclidean distance di,j
between each pixel (i, j) and the keypoint at (xk, yk): di,j =
p
(i −xk)2 + (j −yk)2. Next, we define the relationship
between the distance and the score to construct the loss
function. The Dissipation Peak Loss is defined as:
Lpeak =
N
X
i=1
N
X
j=1
di,j · S(i, j)
(8)

## Page 5

Fig. 4.
Keypoints repeatability results. From left to right: the input Bayer image pairs and the outputs of our model, DISK [30], ALIKED [33],
SuperPoint [4], and SIFT [9]. Blue keypoints indicate those that meet the repeatability criterion (ϵ = 3), while red keypoints represent those that do not.
where di,j is the distance between pixel (i, j) and the
keypoint. S(i, j) is the score of pixel (i, j). This loss function
multiplies the distance by the score to ensure that the
keypoint score is significantly higher than its surroundings,
controlling the spatial distribution of the score map.
E. Keypoint Description Training Process and Loss
We use a siamese network composed of two BayerNet
models with shared parameters shown in Figure 2 to extract
keypoints and descriptors from two images. The relationship
between the images is defined by a known homography trans-
formation, allowing us to map the location of the keypoints
and descriptors. We employ the Triplet Loss to compare
the descriptors, aiming to make the matching descriptors as
similar as possible, while making non-matching descriptors
as distinct as possible. We apply a random homography
transformation H to the original image I1, generating the
transformed image I2. There is a well-defined geometric
relationship between these two images. A Siamese network
composed of two BayerNet models with shared parameters
is used to extract keypoints and descriptors from I1 and
I2 independently The descriptors are denoted as: Di
1: The
descriptor of the i-th keypoint in image I1 and Dj
2: The
descriptor of the j-th keypoint in image I2. Based on the
known homography transformation H, the i-th keypoint in
I1, pi
1, is mapped to the corresponding point pi
2 = H(pi
1) in
I2. Then, we calculate the Euclidean distance (L2 distance)
between the descriptors of these matching keypoints:
dpositive =
Di
1 −DH(i)
2

2
(9)
This distance is minimized as it represents the similarity
between the descriptors of the same keypoint in both images.
For each keypoint pi
1 and its corresponding descriptor Di
1,
we randomly select the descriptor Dj
2 at the position Pj
2 =
H(Pj
1) in image I2, corresponding to another keypoint from
image I1. We then compute the Euclidean distance for this
non-matching descriptor:
dnegative =
Di
1 −Dj
2

2
(10)
This distance is maximized as it represents the dissimilarity
between descriptors of non-matching keypoints. The goal
of the descriptor loss is to minimize the distance between
positive samples dpositive while maximizing the distance be-
tween negative samples dnegative. A margin α is introduced
Our Model
ALIKED
DISK
SuperPoint
SIFT
Illumination (RAW)
68.02%
66.70%
65.73%
58.41%
49.78%
Illumination (RGB)
-
70.23%
69.12%
63.30%
54.02%
Viewpoint (RAW)
54.31%
52.29%
50.15%
43.64%
40.70%
Viewpoint (RGB)
-
56.01%
54.79%
49.65%
44.71%
TABLE I
HPATCHES DETECTOR REPEATABILITY(ϵ = 3). RESULTS IN 57
ILLUMINATION SCENES AND 59 VIEWPOINT SCENES. THE BEST RESULT
IN EACH ROW OF RAW IMAGE IS HIGHLIGHTED IN RED, AND THE
SECOND BEST IN BLUE.
Model
MMA@5
MHA@5
MS@5
SIFT
54.87%
60.01%
32.77%
SuperPoint
60.34%
65.91%
46.77%
DISK
72.46%
66.12%
55.63%
ALIKED
69.33%
72.50%
55.49%
Our Model
70.80%
74.17%
57.11%
TABLE II
HPATCHES HOMOGRAPHY ESTIMATION. RESULTS FOR MMA, MHA,
AND MS ON RAW IMAGES. THE BEST RESULT FOR EACH METRIC IS
HIGHLIGHTED IN RED, AND THE SECOND-BEST RESULT IS IN BLUE.
to enforce a separation between positive and negative pairs.
The triplet loss is defined as:
Ltriplet =
X
i
Di
1 −DH(i)
2

2
2 −
Di
1 −Dk
2
2
2 + α

+
(11)
where [·]+ denotes the positive part, meaning the result is
zero if the value inside the bracket is negative. Di
1 and
DH(i)
2
represent the positive sample pair, meaning they
are descriptors of the same keypoint in both images. Di
1
and Dk
2 represent the negative sample pair, meaning they
are descriptors of different keypoints. α is the margin that
separates positive and negative pairs. The triplet loss helps
the network learn to generate discriminative descriptors,
bringing descriptors of the same keypoint closer together
while pushing descriptors of different keypoints further apart.
IV. EXPERIMENTS
In this section we compare quantitative results of the
methods presented in the paper. The evaluation metric for the
keypoint detection task is repeatability, while the evaluation
tasks for descriptor extraction are homography estimation
and deformable invariance.
A. HPatches Repeatability
The evaluation is performed on the HPatches dataset [1]. It
consists of 116 scenes, where the first 57 scenes exhibit large
changes in illumination and the remaining 59 scenes feature
significant viewpoint changes. Each scene contains 6 images,

## Page 6

Ours
DISK
ALIKED
SuperPoint
SIFT
Fig. 5.
Qualitative Results of Deformable Invariance Evaluation. Green lines represent correct correspondences under RANSAC (ϵ = 5), while red
points indicate incorrect matching after filtering. Row 1 corresponds to exposure changes, Row 2 shows H-perspective transformations, Row 3 demonstrates
large-angle rotations, and Row 4 illustrates scale changes. From left to right, the columns represent the bayer input and the results from our model, DISK [30],
ALIKED [33], SuperPoint [4], and SIFT [9].
providing a diverse testing set for evaluating the repeatability
of keypoint detection and homography estimation of descrip-
tor extraction. For our experiments, we extracted the raw
image input from RGB images following the Bayer pattern.
We tested keypoint repeatability on our model, several state-
of-the-art (SOTA) models (ALIKED [33], DISK [30], Super-
Point [4]), and the classical SIFT [9], all with a maximum
keypoint limit set to 2048 and thereshold ϵ = 3 .
The experimental results shown in table I and figure 4
illustrate that our model outperforms existing SOTA models
when raw images are used as input, achieving the highest
repeatability. Moreover, the gap between our model and the
SOTA models using RGB as input is only about 2%, even
though we only utilize one-third of the channel information.
Additionally, we generate the simulated Bayer pattern raw
image by directly cropping the channels from existing RGB
images. This means that the channel information we use has
already been processed by the ISP (Image Signal Processor)
and is not truly raw. If we were to use genuine raw images
without ISP processing, the performance gap would likely be
even smaller. This experiment demonstrates that our model
performs exceptionally well in keypoint detection tasks on
raw images, highlighting its capability to deliver strong
results even with reduced input data dimensions.
B. Homography Estimation
We evaluated the homography estimation performance of
models on the 116 scenes from the HPatches dataset, where
each scene contains 5 images and their respective homogra-
phy matrices relative to a reference image as ground truth.
The evaluation was conducted using three metrics: Mean
Matching Accuracy (MMA), Mean Homography Accuracy
(MHA), and Matching Score (MS). For all models, up to
2048 keypoints are extracted with a threshold of 0.1 on the
score map and descriptors are matched using BFMatcher.
The homography matrix was computed using RANSAC with
a threshold ϵ = 5. The results in table II show that our model
achieves the highest MHA and MS on raw images. Although
our model’s MMA is slightly behind DISK, DISK’s MHA is
significantly lower than that of our model and ALIKED. In
homography estimation tasks, MHA is more important than
MMA. In the MScore evaluation, our model performed the
best with a slight advantage alongside ALIKED and DISK.
C. Deformable Invariance Evaluation
In this evaluation, we applied four different types of
random transformations to the test images to simulate various
real-world conditions: exposure changes (1.3 to 2 times in-
tensity), homography adaptation (translation and perspective
changes within ±30%), large-angle rotations (45-90 degrees),
and scale transformations (0.6 to 1.4 times). For each test,
the maximum number of keypoints was set to 2048. The
descriptors extracted from the keypoints were matched using
OpenCV’s BFMatcher with L2 distance, and the matches
were evaluated using ‘findHomography‘ with a threshold of
5 pixels. Figure 5 shows an example of the test results on
one raw image. These metrics show that our model achieved
the best performance on the homography estimation task
for raw images. The results demonstrate that our model
exhibits strong stability, particularly in the case of large-
angle rotations on raw images, significantly outperforming all
other models in rotation invariance. Additionally, throughout
the transformations, the proportion of inliers remained the
highest for our model, indicating superior robustness.
V. CONCLUSION
In this work, we present the first method for keypoint
detection and descriptor extraction specifically designed for
raw Bayer images. Our approach introduces novel con-
volution kernels that operate directly on raw image data,
eliminating the need for pre-processing into the RGB format.
Furthermore, we propose the first 256-dimensional pixel-
wise descriptor tailored for raw images. Our method sur-
passes state-of-the-art algorithms across various raw im-
age matching tasks, delivering substantial improvements,
especially in challenging cases involving image pairs with
significant rotational differences. This advancement paves
the way for future applications of raw image processing in
diverse downstream tasks, providing a robust solution for raw
image-based pipelines.
Acknowledgment: This work is supported by NSF Grants
NO. 2340882, 2334624, 2334246, and 2334690.

## Page 7

REFERENCES
[1] Vassileios Balntas, Karel Lenc, Andrea Vedaldi, and Krystian Miko-
lajczyk. Hpatches: A benchmark and evaluation of handcrafted and
learned local descriptors. In Proceedings of the IEEE conference on
computer vision and pattern recognition, pages 5173–5182, 2017.
[2] Vassileios Balntas, Edgar Riba, Daniel Ponsa, and Krystian Mikola-
jczyk.
Learning local feature descriptors with triplets and shallow
convolutional neural networks. In Bmvc, volume 1, page 3, 2016.
[3] K-H Chung and Y-H Chan. Color demosaicing using variance of color
differences.
IEEE transactions on image processing, 15(10):2944–
2955, 2006.
[4] Daniel DeTone, Tomasz Malisiewicz, and Andrew Rabinovich. Su-
perpoint: Self-supervised interest point detection and description. In
Proceedings of the IEEE conference on computer vision and pattern
recognition workshops, pages 224–236, 2018.
[5] Xufeng Han, Thomas Leung, Yangqing Jia, Rahul Sukthankar, and
Alexander C Berg. Matchnet: Unifying feature and metric learning
for patch-based matching. In Proceedings of the IEEE conference on
computer vision and pattern recognition, pages 3279–3286, 2015.
[6] Xin Li, Bahadir Gunturk, and Lei Zhang.
Image demosaicing: A
systematic survey. In Visual Communications and Image Processing
2008, volume 6822, pages 489–503. SPIE, 2008.
[7] Lin Liu, Xu Jia, Jianzhuang Liu, and Qi Tian.
Joint demosaicing
and denoising with self guidance. In Proceedings of the IEEE/CVF
Conference on Computer Vision and Pattern Recognition, pages 2240–
2249, 2020.
[8] Shumin Liu, Jiajia Chen, Yuan Xun, Xiaojin Zhao, and Chip-Hong
Chang. A new polarization image demosaicking algorithm by exploit-
ing inter-channel correlations with guided filtering. IEEE Transactions
on Image Processing, 29:7076–7089, 2020.
[9] David G Lowe.
Distinctive image features from scale-invariant
keypoints. International journal of computer vision, 60:91–110, 2004.
[10] Guoyu Lu. Deep unsupervised visual odometry via bundle adjusted
pose graph optimization.
In IEEE International Conference on
Robotics and Automation (ICRA), pages 6131–6137, 2023.
[11] Guoyu Lu. Object detection based on raw bayer images. In IEEE/RSJ
International Conference on Intelligent Robots and Systems (IROS),
pages 9582–9589, 2023.
[12] Guoyu Lu.
Rawseg: Grid spatial and spectral attended semantic
segmentation based on raw bayer images. In 34th British Machine
Vision Conference (BMVC), 2023.
[13] Guoyu Lu, Vincent Ly, and Chandra Kambhamettu.
Large-scale
structure-from-motion reconstruction with small memory consump-
tion.
In Proceedings of International Conference on Advances in
Mobile Computing & Multimedia, pages 500–508, 2013.
[14] Guoyu Lu, Yan Yan, Li Ren, Jingkuan Song, Nicu Sebe, and Chandra
Kambhamettu. Localize me anywhere, anytime: a multi-task point-
retrieval approach. In IEEE International Conference on Computer
Vision, pages 2434–2442, 2015.
[15] Zixin Luo, Lei Zhou, Xuyang Bai, Hongkai Chen, Jiahui Zhang, Yao
Yao, Shiwei Li, Tian Fang, and Long Quan. Aslfeat: Learning local
features of accurate shape and localization.
In Proceedings of the
IEEE/CVF conference on computer vision and pattern recognition,
pages 6589–6598, 2020.
[16] Daniele Menon and Giancarlo Calvagno. Color image demosaicking:
An overview. Signal Processing: Image Communication, 26(8-9):518–
533, 2011.
[17] Krystian Mikolajczyk and Cordelia Schmid. A performance evaluation
of local descriptors.
IEEE transactions on pattern analysis and
machine intelligence, 27(10):1615–1630, 2005.
[18] Anastasiia Mishchuk, Dmytro Mishkin, Filip Radenovic, and Jiri
Matas.
Working hard to know your neighbor’s margins: Local
descriptor learning loss. Advances in neural information processing
systems, 30, 2017.
[19] Dmytro Mishkin, Filip Radenovic, and Jiri Matas. Repeatability is not
enough: Learning affine regions via discriminability. In Proceedings of
the European conference on computer vision (ECCV), pages 284–300,
2018.
[20] Raul Mur-Artal, Jose Maria Martinez Montiel, and Juan D Tardos.
Orb-slam: A versatile and accurate monocular slam system.
IEEE
transactions on robotics, 31(5):1147–1163, 2015.
[21] Yuki Ono, Eduard Trulls, Pascal Fua, and Kwang Moo Yi. Lf-net:
Learning local features from images. Advances in neural information
processing systems, 31, 2018.
[22] Jerome Revaud, Cesar De Souza, Martin Humenberger, and Philippe
Weinzaepfel. R2d2: Reliable and repeatable detector and descriptor.
Advances in neural information processing systems, 32, 2019.
[23] Ethan Rublee, Vincent Rabaud, Kurt Konolige, and Gary Bradski. Orb:
An efficient alternative to sift or surf. In 2011 International conference
on computer vision, pages 2564–2571. Ieee, 2011.
[24] Cordelia Schmid, Roger Mohr, and Christian Bauckhage. Evaluation
of interest point detectors. International Journal of computer vision,
37(2):151–172, 2000.
[25] Ling Shao and Amin Ur Rehman. Image demosaicing using content
and colour-correlation analysis. Signal processing, 103:84–91, 2014.
[26] Suwichaya Suwanwimolkul, Satoshi Komorita, and Kazuyuki Tasaka.
Learning of low-level feature keypoints for accurate and robust
detection.
In Proceedings of the IEEE/CVF winter conference on
applications of computer vision, pages 2262–2271, 2021.
[27] Daniel Stanley Tan, Wei-Yang Chen, and Kai-Lung Hua.
Deepde-
mosaicking: Adaptive image demosaicking via multiple deep fully
convolutional networks.
IEEE Transactions on Image Processing,
27(5):2408–2419, 2018.
[28] Runjie Tan, Kai Zhang, Wangmeng Zuo, and Lei Zhang. Color image
demosaicking via deep residual learning. In Proc. IEEE Int. Conf.
Multimedia Expo (ICME), volume 2, page 6, 2017.
[29] Yurun Tian, Vassileios Balntas, Tony Ng, Axel Barroso-Laguna, Yian-
nis Demiris, and Krystian Mikolajczyk. D2d: Keypoint extraction with
describe to detect approach. In Proceedings of the Asian conference
on computer vision, 2020.
[30] Michał Tyszkiewicz, Pascal Fua, and Eduard Trulls. Disk: Learning
local features with policy gradient. Advances in Neural Information
Processing Systems, 33:14254–14265, 2020.
[31] Kwang Moo Yi, Eduard Trulls, Vincent Lepetit, and Pascal Fua. Lift:
Learned invariant feature transform. In Computer Vision–ECCV 2016:
14th European Conference, Amsterdam, The Netherlands, October 11-
14, 2016, Proceedings, Part VI 14, pages 467–483. Springer, 2016.
[32] Chao Zhang, Yan Li, Jue Wang, and Pengwei Hao.
Universal
demosaicking of color filter arrays.
IEEE Transactions on Image
Processing, 25(11):5173–5186, 2016.
[33] Xiaoming Zhao, Xingming Wu, Weihai Chen, Peter CY Chen, Qing-
song Xu, and Zhengguo Li. Aliked: A lighter keypoint and descriptor
extraction network via deformable transformation. IEEE Transactions
on Instrumentation and Measurement, 72:1–16, 2023.
[34] Xiaoming Zhao, Xingming Wu, Jinyu Miao, Weihai Chen, Peter CY
Chen, and Zhengguo Li. Alike: Accurate and lightweight keypoint
detection and descriptor extraction. IEEE Transactions on Multimedia,
25:3101–3112, 2022.
[35] Yuqian Zhou, David Ren, Neil Emerton, Sehoon Lim, and Timothy
Large. Image restoration for under-display camera. In Proceedings of
the ieee/cvf conference on computer vision and pattern recognition,
pages 9179–9188, 2021.
[36] Xizhou Zhu, Han Hu, Stephen Lin, and Jifeng Dai.
Deformable
convnets v2: More deformable, better results. In Proceedings of the
IEEE/CVF conference on computer vision and pattern recognition,
pages 9308–9316, 2019.
