<!-- parsed from: Lin - Direct Perception from Raw Bayer Images for Efficient Robotic Vision.pdf -->
<!-- pages: 51 -->

## Page 1

Direct Perception from Raw Bayer
Images for Efficient Robotic Vision
by
Jiakai Lin
(Under the Direction of Qin Lu)
Abstract
This thesis investigates direct perception from raw Bayer images to enhance
efficiency in robotic vision. First, we develop a novel network for keypoint de-
tection and description, introducing custom Bayer convolution kernels that
process raw sensor data without ISP conversion, preserving inter-channel re-
lationships and improving feature robustness under illumination, scale, and
rotation variations. Building upon this foundation, we propose BayerDepth,
a supervised and self-supervised framework for monocular depth estimation
directly from Bayer inputs. It employs frequency-domain embedding and a
teacher–student alignment strategy to mitigate reprojection errors and reduce
memory usage by over 30%. Together, these studies establish a unified pipeline
for raw-image perception, demonstrating that vision tasks can achieve RGB-
level accuracy while operating directly on sensor data, enabling lightweight and
resource-efficient robotic systems.
Index words:
Raw Bayer Image, Direct Perception, Keypoint
Detection, Feature Description, Monocular Depth
Estimation, Robotic Vision

## Page 2

Direct Perception from Raw Bayer Images for Efficient
Robotic Vision
by
Jiakai Lin
B.E., Zhejiang University, China, June 2023
B.S., University of Illinois at Urbana-Champaign Institute, June 2023
A Thesis Submitted to the Graduate Faculty of the
University of Georgia in Partial Fulfillment of the Requirements for the
Degree.
Master of Science
Athens, Georgia
2025

## Page 3

©2025
Jiakai Lin
All Rights Reserved

## Page 4

Direct Perception from Raw Bayer Images for Efficient
Robotic Vision
by
Jiakai Lin
Major Professor:
Qin Lu
Committee:
Tianming Liu
Guoyu Lu
Electronic Version Approved:
Ron Walcott
Dean of the Graduate School
The University of Georgia
December 2025

## Page 5

Acknowledgments
I would like to express my sincere gratitude to all collaborators who contributed
to the research presented in this thesis. The study described in Chapter 3 on
keypoint detection and description for raw Bayer images was conducted in col-
laborationwithJinchang Zhang andProf. Guoyu Lu, andhasbeenpublished
at the IEEE International Conference on Robotics and Automation (ICRA) 2025.
The research presented in Chapter 4, focusing on the BayerDepth framework
for monocular depth estimation from raw Bayer images, was carried out jointly
with Zongtan Li, Jinchang Zhang, and Prof. Guoyu Lu. Their valuable in-
sights, guidance, and collaboration were instrumental in the success of these
works. I am deeply thankful for their contributions and continued support
throughout this research.
I would also like to extend my heartfelt appreciation to my major professor,
Prof. Qin Lu. My sincere thanks also go to Prof. Tianming Liu, a member of
my thesis committee, for his insightful feedback and constructive suggestions.
Their support and inspiration have greatly contributed to the completion of
this thesis.
iv

## Page 6

Contents
Acknowledgments
iv
List of Figures
vi
List of Tables
viii
1
Introduction
1
1.1
Motivation: Direct Perception from Raw Bayer Images . . . .
1
1.2
Keypoint Detection and Feature Description on Raw Images .
2
1.3
Monocular Depth Estimation from Raw Bayer Images . . . .
3
1.4
Thesis Scope and Organization . . . . . . . . . . . . . . . .
3
2
Related Work
5
2.1
Background on Raw Image and Bayer Patterns . . . . . . . .
5
2.2
Keypoint Detection and Descriptor Extraction . . . . . . . .
6
2.3
Monocular Depth Estimation . . . . . . . . . . . . . . . . .
7
2.4
Perception on Raw Bayer Images . . . . . . . . . . . . . . .
8
3
Keypoint Detection and Description from Raw Bayer Images
9
3.1
Keypoint Detection and Description . . . . . . . . . . . . .
10
3.2
Experiments . . . . . . . . . . . . . . . . . . . . . . . . . .
16
3.3
Summary . . . . . . . . . . . . . . . . . . . . . . . . . . .
19
4
BayerDepth: Monocular Depth Estimation from Raw Bayer Im-
ages
20
4.1
Depth Estimation Framework . . . . . . . . . . . . . . . . .
21
4.2
Experiments . . . . . . . . . . . . . . . . . . . . . . . . . .
26
4.3
Summary . . . . . . . . . . . . . . . . . . . . . . . . . . .
32
5
Conclusion and Future Work
34
5.1
Summary of Contributions . . . . . . . . . . . . . . . . . .
34
5.2
Future Work . . . . . . . . . . . . . . . . . . . . . . . . . .
35
v

## Page 7

5.3
Closing Remarks
. . . . . . . . . . . . . . . . . . . . . . .
35
Bibliography
36
vi

## Page 8

List of Figures
2.1
Common Bayer CFA layouts: RGGB, GBRG, BGGR, and
GRBG. This thesis uses the widely adopted RGGB configu-
ration. . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
6
3.1
Network architecture. A raw image is processed through
an Encoder and a Feature Pyramid Aggregation to generate a
256-dimensional feature map. This feature map is then passed
through the Detection Block and Descriptor Block to obtain
the Score map and Descriptor map. . . . . . . . . . . . . . .
9
3.2
Siamese Neural Network. Input is a raw image pair with
the known transformation. The network shares weights be-
tween the two branches, and weights are updated after each
backpropagation. . . . . . . . . . . . . . . . . . . . . . . .
11
3.3
Two designed bayer convolution kernels.
. . . . . . . . . . .
12
3.4
Keypoints repeatability results. From left to right: the in-
putBayerimagepairsandtheoutputsofourmodel,DISKTyszkiewicz
etal., 2020, ALIKEDX.Zhaoetal., 2023, SuperPointDeTone
et al., 2018, and SIFT Lowe, 2004. Blue keypoints indicate
those that meet the repeatability criterion (ϵ = 3), while red
keypoints represent those that do not. . . . . . . . . . . . . .
13
3.5
Qualitative Results of Deformable Invariance Evaluation.
GreenlinesrepresentcorrectcorrespondencesunderRANSAC
(ϵ = 5), while red points indicate incorrect matching after fil-
tering. Row 1 corresponds to exposure changes, Row 2 shows
H-perspectivetransformations,Row3demonstrateslarge-angle
rotations, and Row 4 illustrates scale changes. From left to
right, the columns represent the bayer input and the results
from our model, DISK Tyszkiewicz et al., 2020, ALIKED X.
Zhaoetal.,2023,SuperPointDeToneetal.,2018,andSIFTLowe,
2004.
. . . . . . . . . . . . . . . . . . . . . . . . . . . . .
18
vii

## Page 9

4.1
Overall architecture for BayerDepth. The framework consists
of supervised and self-supervised approaches to deal with sit-
uations with and without ground truth labels. Left: super-
vised framework. We have designed a Bayer patch block that
can be embedded into the supervised learning framework to
extract Bayer features for better depth estimation. Right: self-
supervised learning framework. Our Teacher accepts raw im-
age input and converts it to demosaic and refined RGB images
for depth estimation. Our student network can be refined by
the teacher network with encoder outputs. . . . . . . . . . .
20
4.2
Diagram of reprojection on Bayer patterns. a) Demonstration
of the projection error on Bayer patterns when operating the
back projection. b) Recovered color image from the reprojec-
tion and target image on KITTI dataset without alignment.
Color images can not be recovered if not aligned correctly.
. .
23
4.3
Depth estimation sample maintaining alignment error during
training, which exhibits the extra texture on edge regions. . . .
24
4.4
The demonstration of Bayer image on KITTI dataset and its
reprojection image and predicted depth.
. . . . . . . . . . .
26
4.5
Keypoint matching result in raw images (ϵ = 5). . . . . . . .
28
4.6
Depth estimation results on real raw images. The second row
shows predictions from our supervised model, while the third
row shows predictions from our self-supervised student model. 28
4.7
Qualitative comparison of depth estimation on the KITTI
Geiger et al., 2012 for self-supervised learning. Our method is
comparedagainstMonodepth2Godardet al., 2019, HRDepth-
Lyu et al., 2021, RAdepthM. He et al., 2022, and DualRe-
fineBangunharcana et al., 2023, showing clearer boundaries
and more accurate scene structures. . . . . . . . . . . . . . .
32
4.8
QualitativecomparisonofdepthestimationontheNYUv2Silberman
et al., 2012 dataset for supervised learning. Our method is com-
paredwithAdaBinsBhatet al., 2021andNeWCRFsYuan et al.,
2022, producing sharper boundaries and more accurate edge
details. . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
33
viii

## Page 10

List of Tables
3.1
HPatches Detector Repeatability(ϵ = 3). Results in 57
illumination scenes and 59 viewpoint scenes. The best result
in each row of raw image is highlighted in red, and the second
best in blue. . . . . . . . . . . . . . . . . . . . . . . . . . .
17
3.2
HPatches Homography Estimation. Results for MMA,
MHA, and MS on raw images. The best result for each metric
is highlighted in red, and the second-best result is in blue. . . .
17
4.1
Thedifferentinputmodalitiesperformancecomparisonunder
self-supervised network (student) with batch size 16. For Bayer
images, Bayer alignment on splitting input is applied. . . . . .
27
4.2
Different Bayer Targeted Alignment (BTA) method compar-
ison on KITTI dataset, training from scratch (Unsupervised
Learning). . . . . . . . . . . . . . . . . . . . . . . . . . . .
29
4.3
The ablation study of Bayer adapter structure in supervised
learning on KITTI dataset. . . . . . . . . . . . . . . . . . .
29
4.4
The ablation study of Bayer adapter structure in supervised
learning on KITTI dataset. . . . . . . . . . . . . . . . . . .
30
4.5
QuantitativeresultsontheKITTIGeigeretal.,2012andNYUv2
Silberman et al., 2012 datasets (Supervised Learning). The
bold indicates the best performance. ‡ denotes results tested
using Bayer inputs. All reported results use input resolution
1024 × 320. . . . . . . . . . . . . . . . . . . . . . . . . . .
30
4.6
Quantitative results on the KITTI dataset (Self-supervised
learning). The best performance is in bold. ‡ denotes results
obtained from Bayer input. All reported results use input res-
olution 1024 × 320.
. . . . . . . . . . . . . . . . . . . . .
31
ix

## Page 11

Chapter 1
Introduction
Robotic vision is a critical component of intelligent systems, enabling robots
to perceive, navigate, and interact with their surroundings. Among the core
tasks in robotic perception are keypoint detection, feature description, and
depthestimation, whichtogetherformthefoundationofspatialunderstanding.
These perception modules allow robots to perform essential functions such as
Simultaneous Localization and Mapping (SLAM) Mur-Artal et al., 2015, local-
ization Lu et al., 2015, motion estimation Lu, 2023a, and 3D reconstruction Lu
et al., 2013; Newcombe et al., 2011. As robotic systems are increasingly deployed
in resource-constrained environments, such as drones or mobile robots, the
efficiency and robustness of visual perception become crucial to overall system
performance.
1.1
Motivation: DirectPerception from Raw Bayer
Images
Traditional robotic vision pipelines rely heavily on the Image Signal Processor
(ISP) to convert raw sensor data into RGB images. This conversion involves sev-
eral low-level operations such as denoising, demosaicing, and color correction,
which are computationally expensive and often redundant for machine per-
ception. In contrast, raw Bayer images provide direct sensor-level information,
preserving original intensity and spectral relationships between pixels. More-
over, Bayer images require only one-third of the memory of RGB data, making
them ideal for real-time applications on embedded robotic platforms.
Despite these advantages, most existing computer vision algorithms are de-
signed forRGB orgrayscale inputs. When applied to raw Bayerdata, they either
convert to RGB—thus reintroducing ISP dependency—or split the Bayer mo-
saic into four separate channels, which breaks inter-channel spatial correlations.
1

## Page 12

This results in degraded performance and inefficient use of sensor information.
Therefore, exploring direct perception from raw Bayer images presents an op-
portunity to develop lightweight, ISP-free vision pipelines that are both com-
putationally and memory efficient.
1.2
Keypoint Detection and Feature Description
on Raw Images
Keypoint detection and local feature description play a fundamental role in
manyvisiontasks,suchasSLAM,visuallocalization,andstructure-from-motion.
Classic algorithms like SIFT and ORB, as well as deep-learning-based methods
such as SuperPoint, DISK, and ALIKED, have demonstrated remarkable per-
formance on RGB images. However, their robustness deteriorates under severe
illumination, rotation, or scale variations—especially when operating on raw
data.
To address this limitation, we develop a novel network that directly per-
forms keypoint detection and descriptor extraction on raw Bayer images. We
introduce specialized convolutional kernels designed specifically for the Bayer
pattern, enabling the model to capture inter-channel dependencies without
demosaicing or channel separation. Operating directly on raw Bayer inputs
preserves sensor-level information and enhances robustness under challenging
visual conditions, while reducing hardware and memory demands. This ap-
proach represents the first framework tailored for keypoint detection and fea-
ture description directly from raw Bayer images, providing a foundation for
efficient feature-based robotic perception.
The main contributions of this work are:
1. The firstmethodforkeypointdetection andfeature descriptorextraction
tailored for raw Bayer images.
2. Novel Bayer convolutional kernels that preserve inter-channel relation-
ships without RGB conversion.
3. Superior accuracy and stability under rotation and scale variations com-
pared with existing methods.
2

## Page 13

1.3
MonocularDepthEstimation from Raw Bayer
Images
Monocular depth estimation aims to infer scene geometry from a single image,
providing crucial spatial cues for tasks such as 3D object detection Chang and
Wetzstein, 2019, novel view synthesis J. Li et al., 2021, and visual odometry Zhan
et al., 2018. Supervised learning approaches J. Huang et al., 2022; Laina et
al., 2016; Meng et al., 2022; Song et al., 2021; Yuan et al., 2022 achieve high
accuracy but require costly ground truth. Self-supervised methods leverage
photometric consistency and structure-from-motion (SfM) Bangunharcana et
al., 2023; P.-H. Huang et al., 2018 to learn depth without labels, though they
demand substantial computational resources.
Existing depth estimation networks rely on RGB images, which necessi-
tate full ISP processing. In contrast, we propose BayerDepth, a unified su-
pervised and self-supervised framework for depth estimation directly from raw
Bayer inputs. The supervised branch incorporates frequency-domain embed-
ding to enhance representation learning from single-channel Bayer data. For
self-supervised training, we introduce a teacher–student framework in which
the teacher performs auxiliary RGB reconstruction to guide Bayer-based depth
prediction, and the student learns via Bayer Channel Alignment (BCA) and
Targeted Alignment (BTA) to ensure photometric consistency across channels.
Our framework eliminates ISP dependency and reduces GPU memory us-
age by over 30% compared to RGB-based models while achieving comparable
accuracy. The main contributions include:
1. A supervised depth estimation network tailored for raw Bayer inputs.
2. Aself-supervisedteacher–studentframeworkforjointRGBrecoveryand
depth estimation.
3. A Bayer Targeted Alignment (BTA) module to mitigate reprojection mis-
alignment in self-supervised learning.
4. Significant efficiency gains in computation and memory while maintain-
ing competitive accuracy.
1.4
Thesis Scope and Organization
This thesis investigates direct perception from raw Bayer images to enhance
efficiency in robotic vision. Chapter 2 reviews related studies on keypoint de-
tection, descriptor learning, and monocular depth estimation, with a focus on
3

## Page 14

methods utilizing raw image data and ISP-free vision processing. Chapter 3
introduces the Bayer keypoint detection and descriptor framework, which per-
forms feature extraction directly on raw sensor inputs using specialized Bayer
convolution kernels. Chapter 4 presents the BayerDepth system for both su-
pervised and self-supervised monocular depth estimation based on raw Bayer
inputs. Finally, Chapter 5 concludes the thesis and discusses future research
directions toward unified raw-image perception pipelines for efficient robotic
vision systems.
4

## Page 15

Chapter 2
Related Work
2.1
Background on Raw Image and Bayer Pat-
terns
Digital image sensors capture only one color component per pixel through a
Color Filter Array (CFA). The most widely used CFA is the Bayer pattern,
first introduced by Bryce Bayerin 1976 Bayer, 1976. A Bayerpattern consists of a
repeated 2×2 cell containing two green pixels, one red pixel, and one blue pixel,
reflecting the human visual system’s higher sensitivity to green light. Figure 2.1
illustrates the four standard Bayer configurations: RGGB, GBRG, BGGR,
and GRBG. These patterns differ in the spatial ordering of their color filters,
although each maintains the same two-green sampling structure. In this thesis,
we adopt the RGGB arrangement, one of the most commonly used mosaics in
modern CMOS sensors.
To reconstruct full RGB images, missing color values must be estimated
through demosaicing. Classical algorithms Gunturk et al., 2002; Hirakawa and
Parks, 2005; X. Li et al., 2008 exploit local homogeneity, directional gradients,
andinter-channelcorrelationstorecovermissingpixels. Morerecently, learning-
based approaches Gharbi et al., 2016; Kokkinos and Lefkimmiatis, 2018 have
significantly improved reconstruction quality by leveraging deep neural net-
works to model complex spatial and spectral dependencies. While demosaicing
improves perceptual image quality for human viewing, it may introduce inter-
polation artifacts and suppress fine sensor-level structures that are important
for machine perception. This motivates directly operating on the raw Bayer
mosaic, as explored in later chapters of this thesis.
5

## Page 16

Figure 2.1: Common Bayer CFA layouts: RGGB, GBRG, BGGR, and GRBG.
This thesis uses the widely adopted RGGB configuration.
2.2
Keypoint Detection and Descriptor Extrac-
tion
The extraction of geometrically invariant features plays a crucial role in robotic
vision, providing fundamental support for tasks such as Simultaneous Local-
ization and Mapping (SLAM), visual odometry, and 3D reconstruction. Clas-
sical algorithms such as SIFT Lowe, 2004, SURF, and ORB Rublee et al., 2011
achieve invariance to scale and rotation through multi-scale representations
and orientation normalization. While these handcrafted methods are efficient,
their robustness is limited under large illumination or viewpoint changes. With
the rise of deep learning, descriptor extraction has evolved into two primary
paradigms: patch-based learning and joint keypoint–descriptor learning.
Patch-based methods Balntas et al., 2016; Han et al., 2015; Mishchuk et al.,
2017 treat descriptor learning as a local metric learning problem using positive
and negative sample pairs to improve discrimination. In contrast, joint learn-
ing approaches such as LIFT Yi et al., 2016, AffNet Mishkin et al., 2018, and
6

## Page 17

LF-Net Ono et al., 2018 integrate detection and description within a unified
framework, learningbothkeypointpositionsandorientation-invariantfeatures.
Subsequent works like SuperPoint DeTone et al., 2018, R2D2 Revaud et al.,
2019, and ASLFeat Luo et al., 2020 improve localization accuracy and feature
repeatability by introducing self-supervised training, deformable convolutions,
and multi-scale feature fusion. Lightweight models such as ALIKE X. Zhao
et al., 2022 and ALIKED leverage the deformable nature of DCN Zhu et al.,
2019 for precise and efficient feature extraction, enabling real-time applications
on embedded devices.
Despite these advances, most methods assume full RGB inputs and per-
form poorly on raw Bayer images. The sparse sampling pattern, incomplete
color information, and noise introduced during demosaicing hinder precise
keypoint extraction. To address these challenges, recent work has begun to ex-
plore Bayer-specific processing modules. By designing custom convolutional
kernels that operate directly on the Bayer mosaic, inter-channel dependencies
can be preserved without RGB conversion. This approach effectively captures
both geometric and spectral cues, enhancing robustness in keypoint detection
and descriptor learning for resource-constrained robotic systems.
2.3
Monocular Depth Estimation
Monocular depth estimation is another essential perception task, transforming
2D imagery into 3D structural understanding. Supervised learning approaches
haveachievedremarkableperformancewiththeavailabilityofhigh-qualitydepth
labels. Pioneering work by Eigen et al. Eigen et al., 2014a introduced a coarse-to-
fine CNN architecture, inspiring many follow-up designs suchas AdaBins Bhat
et al., 2021, BTS J. H. Lee et al., 2019a, and P3Depth Patil et al., 2022, which
incorporateadaptivebinning,multi-scaleplanarguidance,andgeometricpriors.
However,collectingdensegroundtruthdepthisexpensiveandtime-consuming,
especially for outdoor environments.
To overcome this limitation, self-supervisedframeworks Godardet al., 2017,
2019; Watson et al., 2021; T. Zhou et al., 2017 reformulate depth estimation as
a view-synthesis problem. By enforcing photometric consistency across con-
secutive frames, these models jointly predict depth and camera motion. Mon-
odepth2 Godardet al., 2019 introduces explainabilitymasks to handle occlusion
and dynamic regions, while ManyDepth Watson et al., 2021 leverages temporal
consistency and adaptive cost volumes to improve generalization. Although
these approaches reduce dependency on labeled data, their large network com-
7

## Page 18

plexity and reliance on RGB inputs limit deployment on lightweight robotic
platforms.
2.4
Perception on Raw Bayer Images
Most perception pipelines depend on the Image Signal Processor (ISP) to con-
vert raw sensor outputs into RGB images. The ISP applies denoising, demo-
saicing, and tone mapping, operations optimized for human visual quality but
redundant for robotic perception. Consequently, recent research has explored
bypassingtheISPandoperatingdirectlyon rawBayerdatatoimproveefficiency.
Classical works X. Li et al., 2008; S. Liu et al., 2020; Menon and Calvagno, 2011;
C. Zhang et al., 2016 and deep-learning-based demosaicing networks L. Liu et
al., 2020; Tan et al., 2018; Y. Zhou et al., 2021 aim to reconstruct high-quality
RGB images from Bayer mosaics. However, these methods still rely on RGB
reconstruction as the final output, rather than leveraging raw data for high-level
vision tasks.
A few studies have demonstrated that raw images can be directly used for
perception. For instance, X. Zhang et al., 2022; W. Zhou et al., 2020 utilized
Histogram of Oriented Gradients (HOG) on Bayer patterns for pedestrian de-
tection, and Chandra and Lall, 2021 fine-tuned CNNs for hand pose classifi-
cation using Bayer inputs. Raw object detection frameworks Lu, 2023b and
segmentationmodelsLu, 2023cfurtherhighlightthepotentialofISP-freevisual
processing. Nevertheless, applying raw data to complex perception tasks—such
as keypoint detection and depth estimation—remains largely unexplored due
to challenges in channel alignment and representation learning.
In summary, existing studies have established strong foundations for both
geometric feature extraction and depth prediction from RGB inputs. How-
ever, the direct utilization of raw Bayer images for high-level robotic perception
tasks remains underdeveloped. This thesis aims to bridge this gap by proposing
unified frameworks for keypoint detection, descriptor extraction, and depth
estimation directly from raw Bayer inputs, demonstrating that sensor-level per-
ception can achieve RGB-level performance while reducing computational and
memory demands.
8

## Page 19

Chapter 3
Keypoint Detection and
Description from Raw
Bayer Images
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
P B
4
P B
4
P B
4
P B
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
Figure 3.1: Network architecture. A raw image is processed through an En-
coder and a Feature Pyramid Aggregation to generate a 256-dimensional feature
map. This feature map is then passed through the Detection Block and Descrip-
tor Block to obtain the Score map and Descriptor map.
Keypoint detection and local feature description are fundamental compo-
nents of robotic vision, providing geometric information for localization, map-
ping, and reconstruction tasks. While traditional approaches rely on RGB im-
ages processed through an Image Signal Processor (ISP), such processing intro-
duces redundancy and potential information loss. In this chapter, we present a
novel keypoint detection and descriptor extraction framework that operates di-
rectly on raw Bayer images, thereby reducing computational cost and memory
usage while maintaining high feature robustness.
9

## Page 20

3.1
Keypoint Detection and Description
3.1.1
Custom Bayer Convolution Kernels
Raw image data cannot be directly processed using traditional convolution
due to the significant scale differences between the different channels (R, G,
B). The sliding of the convolution kernel results in changes in the computed
scale, as it is difficult to ensure that the number of pixels in each color chan-
nel remains consistent within the convolutional region. Additionally, during
the upsampling or downsampling process, the convolution also struggles to
maintain the structural consistency of the Bayer pattern. Therefore, directly
applying convolutions to raw images often leads to information loss or unbal-
anced feature extraction. To address the challenges posed by raw image data,
mostexisting approaches splitthe raw image according to the Bayerpattern into
four channels (R, Gr, Gb, B), reducing the image from a 1 × H × W format
to a 4 × (H/2) × (W/2) format. This separation allows convolution to be
performed on each channel individually. However, this approach neglects the
spatial correlations between neighboring pixels across different channels, which
is particularly important for color representation in raw images.
To solve these limitations, we derive formulas based on the Constant Color
DifferenceTheory,whichareadaptedforconvolutionoperationsonrawimages.
Specifically, R and G represent the intensity of the corresponding pixel in the
red and green channels. The theory can be expressed as:
R(i, j) −G(i, j) = R(i + ∆i, j + ∆j) −G(i + ∆i, j + ∆j)
(3.1)
We transform this equation into a form suitable for convolution, applicable to
any two channels in an RGB image:
pa[R(i, j) −R(i + ∆i, j + ∆j)] = pa[G(i, j) −G(i + ∆i, j + ∆j)]
(3.2)
pb[R(i, j) + G(i + ∆i, j + ∆j)] = pb[R(i + ∆i, j + ∆j) + G(i, j)]
(3.3)
Here, pa and pb are learnable parameters acting as convolution filters applied to
any combination of two RGB channels, capturing both color differences and
intensityvariations. Basedontheseequations, wedesigntwospecific4×4Bayer
convolution kernels, as shown in Figure 3.3. These kernels contain 16 positions,
of which only four are independent parameters (p1, p2, p3, and p4), while the
remaining 12 positions are constrained by these parameters. Kernel 1, based on
equation(3.2), primarily captures local color variation, while Kernel 2, based on
equation(3.3), focuses on learning color intensity and related information.
After applying our designed convolution kernels, the resulting feature map
for each pixel achieves consistent scaling across all color channels. This consis-
10

## Page 21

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
Figure 3.2: Siamese Neural Network. Input is a raw image pair with the
known transformation. The network shares weights between the two branches,
and weights are updated after each backpropagation.
tency enables the feature map to seamlessly integrate with traditional convolu-
tional operations, including those designed for RGB images, such as standard
convolutions, upsampling, and other network operations used in deep learning
frameworks.
3.1.2
Feature Encoder
TheinputisaRAWBayerimage, andthenetworkstructureconsistsoftwoinde-
pendent Bayer convolution layers. The first convolution layer is specifically de-
signedtoextractrelevantinformationfromtheimage,whilethesecondconvolu-
tion layer extracts standard convolution features from the Bayer image. The rel-
evant information is processed through a residual block using 3×3 DCNs (De-
formable Convolutional Networks) Zhu et al., 2019, generating a 16 × W × H
feature map, C1. Simultaneously, the features extracted from the standard con-
volution path of the Bayer image also pass through a residual block with 3 × 3
DCNs, producing a 16×W×H feature map, F1. To expand the receptive field
11

## Page 22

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
Figure 3.3: Two designed bayer convolution kernels.
and improve computational efficiency, the second module consists of a residual
blockmade upofa 3×3 DCN followedby2×2 maxpooling, whichdownsam-
ples F1 to produce a 32 × (W/2) × (H/2) feature map, F2. The subsequent
third and fourth modules follow the same structure, further downsampling to
generate 64 × (W/4) × (H/4) feature map F3 and 128 × (W/8) × (H/8)
feature map F4, respectively. In the feature aggregation part, the network fuses
multi-scale features {C1, F1, F2, F3, F4} to enhance localization and repre-
sentation capabilities. By performing a series of upsampling and feature align-
ment operations, the aligned features {C1, F1, Fu2, Fu3, Fu4} are concate-
nated, resultingin afinalaggregatedfeaturemap, F, withasizeof256×W ×H,
which is used for keypoint detection and descriptor extraction.
3.1.3
Keypoint Detection and Descriptor Block
Keypoint Detection Block: We designed a keypoint detection block that
leverages the aggregated feature F to estimate the score map. The Keypoint
Decoder first reduces the feature channels to 8 through a 1 × 1 convolution layer,
followed by two 3 × 3 convolution layers for further feature encoding. Finally,
the score map S is generated using a 3 × 3 convolution layer and a Sigmoid
activation function, ensuring that the keypoint detection results exhibit an
appropriate probability distribution.
Keypoint Descriptor Block For the descriptor block, we use Deformable
Convolution (DCN) Zhu et al., 2019 to extract features from the aggregated
feature map F, generating a descriptor feature map of size H × W × 256. By
introducing learnable spatialoffsets in the deformable convolution to adjustthe
sampling locations of the convolution kernel, the descriptor decoder can bet-
12

## Page 23

ter capture non-rigid geometric variations in the input image. The deformable
convolution includes an offset branch that learns a deformable offset ∆p. This
offset determines the specific sampling locations of the convolution kernel at
eachposition on the inputfeature map. Throughthe offsetestimation network,
we obtain an offset matrix of size K × K, where K is the size of the convolu-
tion kernel. In the deformable convolution operation, the convolution kernel
dynamically adjusts the sampling points at each position based on the estimated
offset ∆p. For each pixel p on the feature map F, the deformable convolution
is computed as:
y(p) =
K2
X
k=1
wk · F(p + pk + ∆pk)
(3.4)
where wk is the convolution kernel weight, pk is the standard sampling location
of the convolution kernel, and ∆pk is the learned offset. Through stacking mul-
tiple deformable convolutions and aggregating features, we transform the input
feature map F into a feature map D ∈RH×W×256, which is L2-normalized to
obtain the descriptor map D of size H × W × dim.
Figure 3.4: Keypoints repeatability results. From left to right: the input
Bayer image pairs and the outputs of our model, DISK Tyszkiewicz et al., 2020,
ALIKED X. Zhao et al., 2023, SuperPoint DeTone et al., 2018, and SIFT Lowe,
2004. Blue keypoints indicate those that meet the repeatability criterion (ϵ =
3), while red keypoints represent those that do not.
3.1.4
Keypoint Detection Training Process and Loss
KeyPoint training: We use the synthetic dataset provided by DeTone et al.,
2018 - Synthetic Shapes, which contains simplified 2D geometric shapes such as
quadrilaterals, triangles, line segments, and ellipses rendered through synthetic
data. We pre-train our keypoint network on the Synthetic Shapes dataset while
freezing the descriptor head during this phase. First, we apply multiple random
homographic transformations Hi to each image I, generating several images
from different perspectives and scales. This ensures that the model can learn
13

## Page 24

features under various viewpoints and scales. Specifically, we sample transla-
tion, scaling, rotation, and symmetric perspective distortion from a truncated
normal distribution within a predetermined range. These transformations are
combined with center cropping to avoid artifacts at the image boundaries. For
each image Ii after applying the random homography Hi, our network gener-
ates a keypoint probability map (score map) Si(x, y), where the value at each
pixel indicates the likelihood of it being a keypoint. Ideally, a good keypoint
detector should exhibit covariance with homographies, meaning the detected
keypoints should remain consistent under different homographic transforma-
tions. However, in practice, the detector does not fully achieve covariance —
different homographies Hi lead to the detection of different keypoints x. To
enhance the robustness of the detector, we compute the empirical sum over ran-
dom samples of Hi to obtain a more robust keypoint detection result. For each
original image I, we apply the inverse transformation H−1
i
to the probability
map Si(x, y) generated from the homography-transformed image Ii, mapping
it back to the original image coordinate system. The formula is given by:
S′
i(x, y) = Si(H−1
i (x, y))
(3.5)
where H−1
i (x, y) maps the pixel (x, y) from the original image back to the
corresponding location in the transformedimage using the inverse homography.
For each original image, we apply N random homographic transformations Hi,
andthenaveragetheprobabilitymapsS′
i(x, y)ofallinversetransformedimages
to generate the final pseudo-ground truth keypoint probability map Spse(x, y):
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
i (x, y))
(3.6)
This averaged probability map can be regarded as the supervision signal for the
pseudo-ground truth keypoints, where the average probability value at each
pixel represents the probability distribution of whether it is a keypoint. This
probability map is used as the ground truth during the network’s training pro-
cess, guiding the network for supervised learning. By applying multiple geomet-
ric transformations and aggregating the probabilities, this method mitigates
the instability caused by noise or transformations in a single image, resulting in
more robust pseudo-ground truth keypoints.
keypoint detection: In the keypoint detection network, we adopt the Bi-
naryCross-Entropy Loss. Eachpixelis treatedas a binaryclassification problem,
where the goal is to predict whether the pixel is a keypoint. This loss function
measures the difference between the predicted keypoint probability map and
thepseudo-label, guidingthenetworktolearneffectivekeypointdetection. The
network generates a predicted probability Spred(h, w) for each pixel, which rep-
14

## Page 25

resents the probability of that pixel being a keypoint. The keypoint detection
loss function can be defined as:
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
(3.7)
H, W is the height and width of the image. - Spred(h, w) is the predicted
probability that pixel (h, w) is a keypoint.
Dissipation Peak Loss:: It can better handle the spatial distribution prob-
lem in keypoint detection. In the score map of keypoints, ideally, the true
keypoints should have a high score, while the surrounding pixels should have
relatively lower scores. We need to consider the spatial distribution of the scores,
i.e., the relationship between each pixel’s position relative to the detected key-
point and its score. The loss constrains the spatial distribution by calculating
the distance between surrounding pixels and the keypoint. For an N ×N score
block, wefirstcompute theEuclidean distancedi,j between eachpixel(i, j)and
the keypoint at (xk, yk): di,j =
p
(i −xk)2 + (j −yk)2. Next, we define the
relationship between the distance and the score to construct the loss function.
The Dissipation Peak Loss is defined as:
Lpeak =
N
X
i=1
N
X
j=1
di,j · S(i, j)
(3.8)
where di,j is the distance between pixel (i, j) and the keypoint. S(i, j) is the
score of pixel (i, j). This loss function multiplies the distance by the score
to ensure that the keypoint score is significantly higher than its surroundings,
controlling the spatial distribution of the score map.
3.1.5
Keypoint Description Training Process and Loss
WeuseasiamesenetworkcomposedoftwoBayerNetmodelswithsharedparam-
eters shown in Figure 3.2 to extract keypoints and descriptors from two images.
The relationship between the images is defined by a known homography trans-
formation, allowingustomapthelocationofthekeypointsanddescriptors. We
employ the Triplet Loss to compare the descriptors, aiming to make the match-
ing descriptors as similar as possible, while making non-matching descriptors
as distinct as possible. We apply a random homography transformation H to
the original image I1, generating the transformed image I2. There is a well-
defined geometric relationship between these two images. A Siamese network
composed of two BayerNet models with shared parameters is used to extract
15

## Page 26

keypoints and descriptors from I1 and I2 independently. The descriptors are
denoted as: Di
1: The descriptor of the i-th keypoint in image I1 and Dj
2: The
descriptor of the j-th keypoint in image I2. Based on the known homography
transformation H, the i-th keypoint in I1, pi
1, is mapped to the correspond-
ing point pi
2 = H(pi
1) in I2. Then, we calculate the Euclidean distance (L2
distance) between the descriptors of these matching keypoints:
dpositive =
Di
1 −DH(i)
2

2
(3.9)
This distance is minimized as it represents the similarity between the descrip-
tors of the same keypoint in both images. For each keypoint pi
1 and its corre-
sponding descriptor Di
1, we randomly select the descriptor Dj
2 at the position
Pj
2 = H(Pj
1) in image I2, corresponding to another keypoint from image I1.
We then compute the Euclidean distance for this non-matching descriptor:
dnegative =
Di
1 −Dj
2

2
(3.10)
This distance is maximized as it represents the dissimilarity between descrip-
tors of non-matching keypoints. The goal of the descriptor loss is to minimize
the distance between positive samples dpositive while maximizing the distance
between negative samples dnegative. A margin α is introduced to enforce a sepa-
ration between positive and negative pairs. The triplet loss is defined as:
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
(3.11)
where [·]+ denotes the positive part, meaning the result is zero if the value in-
side the bracket is negative. Di
1 and DH(i)
2
represent the positive sample pair,
meaning they are descriptors of the same keypoint in both images. Di
1 and Dk
2
represent the negative sample pair, meaning they are descriptors of different
keypoints. α is the margin that separates positive and negative pairs. The triplet
loss helps the network learn to generate discriminative descriptors, bringing
descriptors of the same keypoint closer together while pushing descriptors of
different keypoints further apart. The complete network architecture of our
network is illustrated in Figure 3.1.
3.2
Experiments
In this section we compare quantitative results of the methods presented in the
paper. The evaluation metric for the keypoint detection task is repeatability,
16

## Page 27

Table 3.1: HPatches Detector Repeatability(ϵ = 3). Results in 57 illumina-
tion scenes and 59 viewpoint scenes. The best result in each row of raw image
is highlighted in red, and the second best in blue.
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
Table 3.2: HPatches Homography Estimation. Results for MMA, MHA,
and MS on raw images. The best result for each metric is highlighted in red,
and the second-best result is in blue.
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
while the evaluation tasks for descriptor extraction are homography estimation
and deformable invariance.
3.2.1
HPatches Repeatability
The evaluation is performed on the HPatches dataset Balntas et al., 2017. It con-
sists of 116 scenes, where the first 57 scenes exhibit large changes in illumination
and the remaining 59 scenes feature significant viewpoint changes. Each scene
contains 6 images, providing a diverse testing set for evaluating the repeatability
of keypoint detection and homography estimation of descriptor extraction. For
our experiments, we extracted the raw image input from RGB images following
the Bayer pattern. We tested keypoint repeatability on our model, several state-
of-the-art (SOTA) models (ALIKED X. Zhao et al., 2023, DISK Tyszkiewicz
et al., 2020, SuperPoint DeTone et al., 2018), and the classical SIFT Lowe, 2004,
all with a maximum keypoint limit set to 2048 and thereshold ϵ = 3 .
The experimental results shown in table 3.1 and figure 3.4 illustrate that our
model outperforms existing SOTA models when raw images are used as input,
achieving the highest repeatability. Moreover, the gap between our model and
the SOTA models using RGB as input is only about 2%, even though we only
utilize one-third of the channel information. Additionally, we generate the sim-
ulated Bayer pattern raw image by directly cropping the channels from existing
17

## Page 28

Ours
DISK
ALIKED
SuperPoint
SIFT
Figure 3.5: Qualitative Results of Deformable Invariance Evaluation.
Green lines represent correct correspondences under RANSAC (ϵ = 5),
while red points indicate incorrect matching after filtering. Row 1 corresponds
to exposure changes, Row 2 shows H-perspective transformations, Row 3
demonstrates large-angle rotations, and Row 4 illustrates scale changes. From
left to right, the columns represent the bayer input and the results from our
model, DISK Tyszkiewicz et al., 2020, ALIKED X. Zhao et al., 2023, Super-
Point DeTone et al., 2018, and SIFT Lowe, 2004.
RGB images. This means that the channel information we use has already been
processed by the ISP (Image Signal Processor) and is not truly raw. If we were
to use genuine raw images without ISP processing, the performance gap would
likely be even smaller. This experiment demonstrates that our model performs
exceptionally well in keypoint detection tasks on raw images, highlighting its
capability to deliver strong results even with reduced input data dimensions.
3.2.2
Homography Estimation
We evaluated the homography estimation performance of models on the 116
scenes from the HPatches dataset, where each scene contains 5 images and their
respective homography matrices relative to a reference image as ground truth.
The evaluation was conducted using three metrics: Mean Matching Accuracy
(MMA), Mean Homography Accuracy (MHA), and Matching Score (MS).
For all models, up to 2048 keypoints are extracted with a threshold of 0.1 on
the score map and descriptors are matched using BFMatcher. The homography
matrix was computed using RANSAC with a threshold ϵ = 5. The results
in table 3.2 show that our model achieves the highest MHA and MS on raw
images. Although our model’s MMA is slightly behind DISK, DISK’s MHA is
18

## Page 29

significantly lower than that of our model and ALIKED. In homography esti-
mation tasks, MHA is more important than MMA. In the MScore evaluation,
our model performed the best with a slight advantage alongside ALIKED and
DISK.
3.2.3
Deformable Invariance Evaluation
In this evaluation, we applied four different types of random transformations
to the test images to simulate various real-world conditions: exposure changes
(1.3 to 2 times intensity), homography adaptation (translation and perspective
changes within ±30%), large-angle rotations (45-90 degrees), and scale transfor-
mations(0.6to1.4times). Foreachtest, themaximumnumberofkeypointswas
set to 2048. The descriptors extracted from the keypoints were matched using
OpenCV’s BFMatcher with L2 distance, and the matches were evaluated using
‘findHomography‘ with a threshold of 5 pixels. Figure 3.5 shows an example of
the test results on one raw image. These metrics show that our model achieved
the best performance on the homography estimation task for raw images. The
results demonstrate that our model exhibits strong stability, particularly in the
caseoflarge-anglerotationsonrawimages, significantlyoutperformingallother
models in rotation invariance. Additionally, throughout the transformations,
the proportion of inliers remained the highest for our model, indicating supe-
rior robustness.
3.3
Summary
This chapter presented a keypoint detection and descriptor extraction frame-
work designed for raw Bayer images. By introducing custom Bayer convolution
kernels and a deformable descriptor network, the proposed method preserves
inter-channel relationships and avoids the information loss caused by demo-
saicing. Experimental results demonstrated superior robustness under illumi-
nation, rotation, and scale variations compared to state-of-the-art RGB-based
methods. The next chapter builds upon this foundation by extending direct
Bayer image perception to the task of monocular depth estimation.
19

## Page 30

Chapter 4
BayerDepth: Monocular
Depth Estimation from Raw
Bayer Images
Figure 4.1: Overall architecture for BayerDepth. The framework consists of
supervised and self-supervised approaches to deal with situations with and with-
out ground truth labels. Left: supervised framework. We have designed a Bayer
patch block that can be embedded into the supervised learning framework to ex-
tract Bayer features for better depth estimation. Right: self-supervised learning
framework. Our Teacher accepts raw image input and converts it to demosaic
and refined RGB images for depth estimation. Our student network can be
refined by the teacher network with encoder outputs.
Building upon the previous chapter, which focused on geometric feature
extraction from raw Bayer images, this chapter addresses the higher-level per-
ception task of monocular depth estimation. We propose BayerDepth, a uni-
fied supervised and self-supervised framework that predicts scene depth directly
20

## Page 31

from rawBayerinputs, eliminating the needforISP conversion. The methodin-
tegratesfrequency-domainembedding,Bayerchannelalignment,andateacher–student
structure to achieve high efficiency and accuracy in depth estimation.
4.1
Depth Estimation Framework
In our work, we adopt the RGGB Bayer pattern as the raw input. Conventional
ISP pipelines typically perform denoising and demosaicking to convert Bayer
mosaics into RGB images Khadidos et al., 2021, with recent works exploring
deep learning alternatives H. Lee et al., 2023. However, Bayer data inherently
containsufficientspatialandspectralinformation, comparableincontenttothe
three channels of an RGB image. This motivates us to bypass the ISP stage and
designaframeworkthatdirectlyestimatesdepthfromrawBayerinputs, thereby
reducing computational cost. Most existing depth estimation networks are tai-
lored for RGB inputs and cannot directly process single-channel Bayer images.
To overcome this incompatibility, we develop a two-part framework: in the
supervised setting, we introduce a Bayer adapter that incorporates frequency-
domain knowledge to enrich the feature representation of single-channel in-
puts; in the self-supervised setting, we propose a teacher–student framework
in which the teacher learns auxiliary RGB reconstruction to guide Bayer-based
depth estimation, while the student leverages channel-aligned reprojection for
efficient training and inference. Together, these components enable effective
and resource-efficient depth estimation directly on raw Bayer images.
4.1.1
Frequency Domain Knowledge Embedding
Convolutional neural networks (CNNs) are highly effective for RGB images,
where neighboring pixels share consistent spectral semantics. In contrast, raw
images exhibit a mosaic layout in which adjacent pixels correspond to different
spectral channels. When convolutional operations are applied during down-
scaling or upscaling, kernels inevitably mix heterogeneous spectral components
across spatial positions, thereby disrupting the intrinsic spatial–spectral struc-
ture of the Bayer pattern. This mismatch reduces the representational efficiency
of CNNs forBayerdata and may lead to artifacts oramplifiednoise. In compari-
son, Transformercombinedwithpatchembeddingprovidesamoreappropriate
solution. By partitioning a Bayer image into non-overlapping patches, each of
which contains interleaved R/G/B samples, the patch embedding stage enables
the network to learn joint spatial–spectral representations without relying on
an ISP pipeline. The subsequent self-attention mechanism captures long-range
21

## Page 32

dependencies among patches without assuming local spatial homogeneity, mak-
ing transformers inherently better suited for handling raw inputs.
To harness raw images in a practical and effective manner, we introduce
the incorporation of the Discrete Cosine Transform (DCT) from the Bayer
images as supplementary input alongside the original Bayer image channels.
Denoted as F(·), the DCT operation is applied to an image I(u, v) and can be
mathematically expressed as follows:
F(u, v) =
2
√
MN
C(u)C(v)
M−1
X
m=0
N−1
X
n=0
f(m, n)·
cos
(2m + 1)uπ
2M

· cos
(2n + 1)vπ
2N

(4.1)
Here, C(u), C(v) are normalization coefficients as:
C(u) = C(v) =
(
1
√
2,
if u or v = 0
1,
otherwise
(4.2)
Within transformer-based architectures, the patch embedding module con-
verts non-overlapping image patches into fixed-dimensional tokens. Our pro-
posed Bayer Patch Embedding extends this stage by residually fusing pixel-
domain andfrequency-domain cues atequalresolution. Specifically, eachBayer
patch and its corresponding DCT-transformed representation are both sub-
jected to learnable linear projections, and the resulting embeddings are fused
through residual addition followed by normalization. Formally, this module is
expressed as
PatchEmbed(x) = Norm(Proj[x] + Proj(F(x)))
(4.3)
where Proj denotes a learnable linear projection that maps flattened patches
to the transformer embedding dimension. Norm represents a normalization
layer to stabilize training and improve numerical comparability. Through this
design, the Bayer Patch Embedding module effectively leverages both the spa-
tial–spectralstructureofBayermosaicsandthecomplementaryfrequency-domain
features provided by DCT, yielding enriched and resource-efficient token rep-
resentations without reliance on conventional ISP preprocessing.
4.1.2
Joint Depth Estimation with Auxiliary RGB Head
In self-supervised monocular depth estimation, the use of raw Bayer images
introduces a fundamental challenge: the reprojection of a given pixel under
different poses may land on different color channels of the Bayer mosaic. This
22

## Page 33

(a)
(b)
Figure 4.2: Diagram of reprojection on Bayer patterns. a) Demonstration of
the projection error on Bayer patterns when operating the back projection. b)
RecoveredcolorimagefromthereprojectionandtargetimageonKITTIdataset
without alignment. Color images can not be recovered if not aligned correctly.
channel inconsistency leads to misalignments when computing photometric
reprojection loss directly on Bayer inputs.
To address this issue, we propose a teacher network with two decoding
heads. The first head, the disparity (disp) decoder, predicts the inverse depth
map of the input. The second head, the auxiliary RGB decoder, reconstructs
a three-channel RGB image from the same encoded features. The inclusion
of the RGB head provides an additional constraint: losses are computed in
the RGB space, where reprojection can be applied consistently across frames
without channel ambiguity. As illustrated in Fig. 4.1, the encoder extracts fea-
tures from raw Bayer inputs, while the two heads jointly ensure that depth
predictions are guided by RGB reconstruction cues. Although this joint de-
sign introduces additional computational overhead, it effectively mitigates the
reprojection problem inherent in Bayer-based self-supervised learning.
4.1.3
Bayer Channel Alignment
In self-supervised monocular depth estimation, the photometric reprojection
loss is computed by synthesizing the target frame from neighboring views us-
ing predicted depth and relative pose. While this formulation works well for
RGB images, applying it directly to raw Bayer inputs introduces a key problem:
a pixel that corresponds to one channel (e.g., red) in the current frame may
be reprojected onto a different channel (e.g., green or blue) in the next frame
23

## Page 34

Figure 4.3: Depth estimation sample maintaining alignment error during train-
ing, which exhibits the extra texture on edge regions.
due to the mosaic sampling pattern. This channel inconsistency causes severe
misalignments and prevents stable loss computation. As illustrated in Fig. 4.3,
misalignment in Bayer reprojection introduces extra texture and artifacts along
object boundaries in the predicted depth maps, highlighting the necessity of
proper channel alignment.
To address this issue, we propose a Bayer Channel Alignment (BCA)
module that reformulates reprojection in a channel-consistent space. Specifi-
cally, the input Bayer image is first split into four sub-channels (R, G1, G2, B),
each of size H
2 × W
2 . During reprojection, the sampling coordinates are also
partitioned into four groups using channel-specific masks, ensuring that pixels
are always matched within the same spectral channel. The results of the four
sub-channels are then merged to reconstruct the reprojected Bayer image.
Since reprojection often results in non-integercoordinates, bilinearinterpo-
lation is used to obtain continuous values. A small offset correction is further
introduced to handle the half-pixel shifts that occur when downsampling odd
indices, ensuring accurate geometric alignment across channels. As shown in
Fig. 4.2(a) and Fig. 4.2(b), this module substantially reduces color misalign-
ment compared to direct Bayer reprojection. This alignment step is critical for
enabling reliable photometric supervision when training directly on raw Bayer
data. In the next subsection, we extend this idea into a teacher–student train-
ing framework, where the teacher leverages auxiliary RGB reconstruction while
the student benefits from Bayer-aligned reprojection losses for efficient depth
estimation.
4.1.4
Teacher–Student Framework and Training Losses
While the teacher network resolves the reprojection ambiguity of Bayer images,
its joint decoding structure with an auxiliary RGB branch introduces consid-
24

## Page 35

erable training and inference cost. To achieve efficiency while retaining reliable
supervision, we design a teacher–student depicted in Fig. 4.1.
Teacher Network.
The teacher consists of a shared encoder with two heads:
a disparity head that predicts the inverse depth map and an auxiliary RGB head
that reconstructs a three-channel RGB image. The RGB output allows repro-
jection loss to be computed in RGB space, where alignment is unambiguous,
thus providing strong supervision for depth estimation.
Student Network.
The student also has two heads, but replaces RGB re-
construction with a Bayer reprojection head. This head computes reprojection
losses directly in Bayer space by projecting the teacher’s RGB outputs back into
Bayer channels. In this way, the student benefits from RGB supervision during
training without explicitly reconstructing RGB. At inference time, only the
depth predictions of the student are used, making the framework lightweight
and resource-efficient.
Loss Functions.
The training loss combines teacher- and student-specific
components. For the teacher, the photometric reprojection loss LRGB
p
is de-
fined in the RGB space using the standard combination of SSIM and L1:
pe(It, It+n) = α
2 SSIM(It, It+n)
+(1 −α) ∥Ms ⊙(It −It+n)∥1 ,
(4.4)
where It is the target frame, It+n is the neighboring source frame, α is a bal-
ancing weight, and Ms is a scale matrix that emphasizes keypoint regions. For
the student, the reprojection loss LBayer
p
is calculated in Bayer space with the
aid of the BCA module, ensuring channel-consistent alignment. To further
regularize depth predictions, we adopt an edge-aware smoothness loss defined
as:
Lsmooth(Dt) = |∂xDt| e−|∂xIt| + |∂yDt| e−|∂yIt|,
(4.5)
where Dt denotes the predicted depth map of the target frame t, ∂x and ∂y are
horizontal and vertical gradient operators, and It is the input image whose gra-
dients are used to preserve edges. This formulation encourages smooth depth
in homogeneous regions while allowing sharp depth discontinuities at image
boundaries. The overall training objective is expressed as:
L = LRGB
p
(teacher) + λ LBayer
p
(student) + γ Lsmooth(Dt),
(4.6)
25

## Page 36

where λ and γ are weighting parameters that balance the student’s Bayer-space
lossandthesmoothnessregularization, respectively. Thisframeworkunifiesthe
advantages of robust RGB-based supervision during training and lightweight
Bayer-aligned depth estimation at test time. As a result, it resolves reprojection
misalignment while enabling efficient deployment.
4.2
Experiments
4.2.1
Experiment Settings
Implementation Details
We validate our approach through multiple exper-
imental studies, including baseline comparisons, input modality analysis, and
later, an ablation study. For the supervised setting, we adopt GLPDepth Kim
et al., 2022 as the baseline to assess the effect of our Bayer adapter. For the self-
supervisedsetting, weemployMonoViTC.Zhaoetal., 2022withaResNet18K.
He et al., 2016 encoder, implemented in PyTorch. It is important to clarify that
these baselines are originally designed for RGB inputs, while our model directly
consumes raw Bayer images. Even though a Bayer image contains only one-
third of the information of an RGB image, our method achieves comparable
results with the state-of-the-art RGB-based models, especially considering that
our framework is the first to demonstrate monocular depth estimation directly
on raw Bayer data.
Teacher-GuidedRaw Image Reconstruction
Insteadofgeneratingpseudo-
Bayer images solely from RGB datasets, we leverage the teacher network’s aux-
iliary RGB reconstruction to provide supervision for the student. The stu-
dent learns to align its Bayer-space reprojection with the teacher’s RGB out-
puts. Fig. 4.4 shows an example of the teacher’s RGB reconstruction, the stu-
dent’s raw reprojection, and the predicted depth. This highlights the role of
the teacher–student design in mitigating misalignment errors.
Figure 4.4: The demonstration of Bayer image on KITTI dataset and its repro-
jection image and predicted depth.
26

## Page 37

Table 4.1: The different input modalities performance comparison under self-
supervised network (student) with batch size 16. For Bayer images, Bayer align-
ment on splitting input is applied.
Image Size
Input Modalities
Graphics Memory
RMSE
640 × 192
Bayer
9134M
4.670
RGB
13614M
4.372
Grayscale
10780M
4.894
1024 × 320
Bayer
23254M
3.521
RGB
28992M
3.419
Grayscale
26894M
3.751
Study of Input Modalities
We further analyze the effect of different in-
put modalities, comparing Bayer (single-channel with alignment), RGB (three-
channel), and grayscale (single-channel without Bayer alignment). Table 4.1
presents results under the self-supervised student network with a batch size of
16. Bayer input consistently reduces GPU memory usage by 33–40% compared
to RGB, while achieving RMSE close to RGB. This demonstrates that our
raw Bayer framework provides significant hardware efficiency with minimal
performance degradation.
Raw Image Matching
To qualitatively assess the quality of raw image pre-
diction, we evaluate feature correspondence between the input frame and the
novel-view raw image predicted by the student network at test time. Given an
input frame and a target relative pose, the student predicts the corresponding
next-frame raw image. We then apply the SuperPoint DeTone et al., 2018 fea-
ture extractor on both the input frame and the predicted raw image to perform
keypoint matching. As shown in Fig. 4.5, a large number of successful matches
are observed, which indicates that the predicted raw images preserve sufficient
structure and texture to support reliable feature correspondence. This result
highlights that ourteacher–student framework not only enables accurate depth
estimation but also ensures high-quality raw image synthesis.
Real Raw Image Depth Estimation
Since no real dataset for depth esti-
mation on raw images currently exists, we evaluate our approach qualitatively
by applying the trained models to real raw Bayer images from the Burst Raw
Photography Dataset Engineers, 2023. Figure 4.6 shows the visualization re-
27

## Page 38

Figure 4.5: Keypoint matching result in raw images (ϵ = 5).
sults. The supervised model produces sharper boundaries and more accurate
details around vehicles, such as tires and chassis, while the self-supervised model
achieves competitive results overall. These observations demonstrate that our
models are able to produce superb depth estimates even when applied to real
raw-image datasets.
Raw Image 
Input
Our Supervised 
Model
Our Self-
supervised Model
Figure 4.6: Depth estimation results on real raw images. The second row shows
predictions from our supervised model, while the third row shows predictions
from our self-supervised student model.
28

## Page 39

4.2.2
Ablation Study
Benefits of BTA
To investigate the impact of our proposed BTA technique,
we conducted an ablation study, and the results are presented in Table 4.2. Ad-
ditionally, we visually compared the projection image results obtained with
different BTA approaches in Fig. 4.2(b). The recovered color image after re-
projection is shown in Fig. 4.2(b), which illustrates the importance of accurate
color information for loss calculation. Although the absence of BTA does not
significantly affect the loss calculation, it is evident that BTA plays a crucial role
in generating correct color images.
Table 4.2: Different Bayer Targeted Alignment (BTA) method comparison on
KITTI dataset, training from scratch (Unsupervised Learning).
BTA Method
RMSE
δ < 1.25
AbsRel
Sq rel
Split input
5.512
0.781
0.198
1.672
Split channel
5.463
0.830
0.139
0.980
Split channel (sample shift)
4.976
0.857
0.124
0.921
w/o BTA
6.844
0.690
0.214
1.601
Effectiveness ofRefinement
Giventhatthetrainingdataisobtainedthrough
the projection of RGB images, it is consistently observed that the teacher model
achieves higher accuracy when employing Bayer patterns for projection.
Effectiveness of the Bayer Adapter
The effectiveness of frequency embed-
ding is evaluated through an ablation study, as shown in Table 4.4. A close
analysis of the data reveals that partitioning the input, a common approach
for processing Bayer patterns, is highly effective in integrating data within the
frequency domain. This is further supported by the consistent improvement
observed through this method.
Table 4.3: The ablation study of Bayer adapter structure in supervised learning
on KITTI dataset.
Methods
Performance
Norm
DCT
RMSE
δ < 1.25
AbsRel
2.377
0.962
0.123
✓
2.273
0.971
0.117
✓
✓
2.129
0.968
0.071
29

## Page 40

Effectiveness of Frequency Embedding
The effectiveness of frequency em-
bedding is evaluated through an ablation study, as shown in Table 4.4. Data
analysis shows that input partitioning is effective in integrating frequency do-
maindatawhenprocessingBayerpatterns,andthismethodhasledtoconsistent,
modest improvements.
Table 4.4: The ablation study of Bayer adapter structure in supervised learning
on KITTI dataset.
Methods
Performance
Norm
DCT
RMSE
δ < 1.25
AbsRel
2.377
0.962
0.123
✓
2.273
0.971
0.117
✓
✓
2.129
0.968
0.071
Table 4.5: Quantitative results on the KITTI Geiger et al., 2012 and NYUv2
Silberman et al., 2012 datasets (Supervised Learning). The bold indicates the
best performance. ‡ denotes results tested using Bayer inputs. All reported
results use input resolution 1024 × 320.
Method
AbsRel
RMSE
RMSE log
δ1
δ2
δ3
NYUv2
EigenEigen et al., 2014b
0.158
0.641
0.051
0.769
0.950
0.988
Trap AttentionNing and Gan, 2023
0.090
0.329
0.039
0.927
0.991
0.998
AdaBinsBhat et al., 2021
0.103
0.364
0.044
0.903
0.984
0.997
BTSJ. H. Lee et al., 2019b
0.110
0.392
0.047
0.885
0.978
0.994
DORNFu et al., 2018
0.115
0.509
0.051
0.828
0.965
0.992
NeWCRFsYuan et al., 2022
0.095
0.334
0.041
0.922
0.992
0.998
Swin-base MIM (baseline)
0.044
0.304
0.035
0.935
0.991
0.998
Swin-base MIM (baseline) ‡
0.113
0.362
0.135
0.891
0.984
0.997
Ours
0.058
0.316
0.089
0.923
0.989
0.998
KITTI
EigenEigen and Fergus, 2015
0.203
6.307
0.282
0.702
0.898
0.967
DORN Fu et al., 2018
0.071
2.271
0.116
0.936
0.985
0.995
BTS J. H. Lee et al., 2019b
0.061
2.834
0.099
0.954
0.992
0.998
Adabins Bhat et al., 2021
0.058
2.360
0.088
0.964
0.995
0.999
P3Depth Patil et al., 2022
0.071
2.842
0.103
0.953
0.993
0.998
DepthFormer Z. Li et al., 2022
0.052
2.143
0.079
0.975
0.997
0.999
NeWCRFsYuan et al., 2022
0.052
2.129
0.079
0.974
0.997
0.999
iDiscPiccinelli et al., 2023
0.050
2.067
0.077
0.977
0.997
0.999
URCDCShao et al., 2023
0.050
2.032
0.076
0.977
0.997
0.999
Swin-base MIM (baseline)
0.052
2.050
0.078
0.976
0.998
0.999
Swin-base MIM (baseline) ‡
0.090
2.377
0.089
0.962
0.995
0.997
Ours
0.071
2.129
0.084
0.968
0.997
0.998
4.2.3
Comparison Results
Qualitative Results in Supervised Learning
The comparative results on the KITTI Geiger et al., 2012 and NYUv2 Silber-
man et al., 2012 datasets are presented in Table 4.5. The observations from the
30

## Page 41

figures reveala notable performance decline priorto the application ofthe Bayer
adapter. Upon its incorporation, there is a significant reduction in the Root
Mean Square Error (RMSE), demonstrating a decrease of 0.134.
Qualitative Results in Self-supervised Learning
The comparative results on the KITTI Geiger et al., 2012 dataset are displayed
in Table 4.6. While it is evident that using only Bayer input does not achieve
the performance level of RGB input, we observe that different models achieve
optimal results with the same Bayer input. This suggests that our approach
enables self-supervised monocular depth estimation using Raw Bayer images
exclusively, even though it falls short of the performance achieved with RGB
input.
Table 4.6: Quantitative results on the KITTI dataset (Self-supervised learn-
ing). The best performance is in bold. ‡ denotes results obtained from Bayer
input. All reported results use input resolution 1024 × 320.
Method
AbsRel
Sq Rel
RMSE
RMSE log
δ1
δ2
δ3
KITTI
Monodepth2 Godard et al., 2019
0.106
0.806
4.630
0.193
0.876
0.958
0.980
HR-Depth Lyu et al., 2021
0.085
0.471
3.769
0.130
0.919
0.985
0.996
SQLDepth Wang et al., 2023
0.087
0.659
4.096
0.165
0.920
0.970
0.984
DualRefine Bangunharcana et al., 2023
0.096
0.694
4.264
0.173
0.908
0.968
0.984
SD-SSMDE Petrovai and Nedevschi, 2022
0.092
0.700
4.332
0.170
0.902
0.968
0.985
FSRE-Depth Jung et al., 2021
0.102
0.675
4.393
0.178
0.893
0.966
0.984
SGDepth Klingner et al., 2020
0.113
0.835
4.693
0.191
0.879
0.961
0.981
RADepth M. He et al., 2022
0.113
0.608
4.131
0.174
0.901
0.968
0.985
DualRefine Bangunharcana et al., 2023‡
0.207
4.107
8.187
0.296
0.782
0.909
0.954
MonoViT (baseline)
0.075
0.389
3.419
0.115
0.938
0.989
0.997
Ours (Student only)
0.096
0.572
3.981
0.141
0.899
0.982
0.995
Ours (Student Refinement)
0.079
0.393
3.521
0.121
0.921
0.979
0.991
Visualization Results on the KITTI dataset
Since for the general RGB
input model, Bayer image cannot fit the number of channel inputs, we dupli-
cate three Bayer images to output the depth. As we can observe from Fig. 4.7,
our method produces clearer object boundaries and more consistent structural
details compared to existing self-supervised approaches.
Visualization Results on the NYUv2 dataset
As shown in Fig. 4.8, our
method demonstrates sharper edges and finer details, especially around object
boundaries, compared to AdaBinsBhat et al., 2021 and NeWCRFsYuan et al.,
2022.
31

## Page 42

ours
MonoDepth 2
DualRefine
RADepth
HRDepth
Figure 4.7: Qualitative comparison of depth estimation on the KITTI Geiger
et al., 2012 for self-supervised learning. Our method is compared against Mon-
odepth2Godard et al., 2019, HRDepthLyu et al., 2021, RAdepthM. He et al.,
2022, and DualRefineBangunharcana et al., 2023, showing clearer boundaries
and more accurate scene structures.
4.3
Summary
This chapter presented the BayerDepth framework for monocular depth es-
timation directly from raw Bayer images. By integrating frequency-domain
embedding and a teacher–student alignment strategy, the method effectively
bridges the gap between RGB-based depth estimation and raw image percep-
tion. Extensive experiments demonstrated that BayerDepth achieves compara-
ble accuracy to RGB-based models while reducing memory consumption by
over 30%, highlighting the feasibility of efficient, ISP-free depth perception for
robotic vision.
32

## Page 43

Figure
4.8:
Qualitative
comparison
of depth estimation
on
the
NYUv2Silberman et al., 2012 dataset for supervised learning. Our method
is compared with AdaBinsBhat et al., 2021 and NeWCRFsYuan et al., 2022,
producing sharper boundaries and more accurate edge details.
33

## Page 44

Chapter 5
Conclusion and Future
Work
This thesis investigated direct perception from raw Bayer images to enhance
the efficiency and robustness of robotic vision systems. Unlike conventional
computer vision pipelines that rely on Image Signal Processor (ISP) conversion
to RGB, our research demonstrates that raw sensor data can directly support
both low-level and high-level perception tasks without sacrificing performance.
The proposed methods collectively establish a unified raw-image perception
framework that bridges the gap between sensor-level data acquisition and high-
level visual understanding.
5.1
Summary of Contributions
The first part of this thesis introduced a novel approach for keypoint detec-
tion and feature description directly from raw Bayer images. We designed
specializedconvolutionalkernelsbasedoncolor-differenceconstraints, enabling
efficient feature extraction without demosaicing. This design preserves inter-
channel dependencies and eliminates information loss caused by RGB conver-
sion. Our model also includes a deformable descriptor head that generates a
256-dimensional pixel-wise descriptor optimized for the Bayer pattern. Exper-
imental evaluations on keypoint repeatability, homography estimation, and
deformation invariance showed that our method outperforms state-of-the-art
RGB-basedalgorithms, particularlyunderillumination, scale, androtation vari-
ations.
Building upon this foundation, the second part of the thesis presented Bay-
erDepth, the first monocular depth estimation framework tailored for raw
Bayerimages. To address the incompatibilityofconventionalRGB-baseddepth
34

## Page 45

networks,wedevelopedaBayeradapterthatintegratesfrequency-domainknowl-
edge through Discrete Cosine Transform (DCT) embedding. For the self-
supervised learning setting, we proposed a teacher–student framework that
leverages RGB reprojection only in the teacher branch while enabling the stu-
dent network to predict depth directly from Bayer inputs with channel-aligned
constraints. ThisframeworkbridgesrobustRGB-basedsupervisionwithlightweight
Bayer-only inference, achieving comparable depth accuracy to RGB models
while reducing GPU memory usage by over 30%.
Together, these studies demonstrate that Bayer-domain perception can
achieve RGB-level accuracy while operating directly on raw sensor data.
By removing the dependency on ISP processing, the proposed methods reduce
computational cost, memory consumption, and energy demand, paving the
way for real-time and embedded robotic applications.
5.2
Future Work
Although the presented methods establish a strong foundation for raw-image
perception, several open challenges remain. First, future research could explore
extending the proposed Bayer convolution kernels and depth framework to
other Bayer variants or multi-spectral sensors. Second, integrating the keypoint
and depth estimation models into a unified pipeline would enable tasks such as
feature-based SLAM or structure-from-motion directly from raw data. Addi-
tionally, domain adaptation techniques couldbe investigatedto transfermodels
trained on synthetic Bayer data to real camera sensor outputs. Finally, deploy-
ing these models on edge devices or robotic platforms would provide valuable
insights into their real-world performance and efficiency.
5.3
Closing Remarks
This thesis has shown that it is both feasible and advantageous to perform vi-
sual perception directly in the raw Bayer domain. By combining algorithmic
innovation with sensor-level processing, this work contributes to the ongoing
paradigm shift toward ISP-free, resource-efficient robotic vision. The pro-
posedmethods open newpossibilities fortightlycoupling camera hardware and
perception algorithms, ultimately leading to faster, leaner, and more intelligent
robotic systems.
35

## Page 46

Bibliography
Balntas, V., Lenc, K., Vedaldi, A., & Mikolajczyk, K. (2017). Hpatches: A
benchmark and evaluation of handcrafted and learned local descrip-
tors. Proceedings of the IEEE conference on computer vision and pattern
recognition, 5173–5182.
Balntas,V., Riba,E., Ponsa,D., &Mikolajczyk,K. (2016). Learninglocalfeature
descriptors with triplets and shallow convolutional neural networks.
Bmvc, 1(2), 3.
Bangunharcana, A., Aly, A. M., & Kim, K. (2023). Dualrefine: Self-supervised
depth and pose estimation through iterative epipolar sampling and re-
finement toward equilibrium. CVPR.
Bayer, B. (1976). Color imaging array. United States Patent, no. 3971065.
Bhat, S. F., Alhashim, I., & Wonka, P. (2021). AdaBins: Depth estimation using
adaptive bins. CVPR.
Chandra, M., & Lall, B. (2021). A novel method for cnn training using ex-
isting color datasets for classifying hand postures in bayer images. SN
Computer Science, 2(2). https://doi.org/10.1007/s42979-021-00450-w
Chang, J., & Wetzstein, G. (2019). Deep optics formonoculardepth estimation
and 3d object detection. ICCV.
DeTone,D.,Malisiewicz,T.,&Rabinovich,A. (2018). Superpoint: Self-supervised
interest point detection and description. CVPR workshops.
Eigen, D., & Fergus, R. (2015). Predicting depth, surface normals and semantic
labels with a common multi-scale convolutional architecture. ICCV.
Eigen, D., Puhrsch, C., & Fergus, R. (2014a). Depth map prediction from
a single image using a multi-scale deep network. Advances in neural
information processing systems, 27.
Eigen, D., Puhrsch, C., & Fergus, R. (2014b). Depth map prediction from a
single image using a multi-scale deep network. 27.
Engineers, T. (2023). Burst raw photography dataset. https://www.kaggle.
com/datasets/tenxengineers/burst-raw-photography-dataset
Fu, H., Gong, M., Wang, C., Batmanghelich, K., & Tao, D. (2018). Deep
ordinal regression network for monocular depth estimation. CVPR.
36

## Page 47

Geiger, A., Lenz, P., & Urtasun, R. (2012). Are we ready for autonomous
driving? the kitti vision benchmark suite. ICCV, 3354–3361.
Gharbi, M., Chaurasia, G., Paris, S., & Durand, F. (2016). Deep joint demo-
saicking and denoising. ACM Transactions on Graphics (ToG), 35(6),
1–12.
Godard, C., Mac Aodha, O., & Brostow, G. J. (2017). Unsupervisedmonocular
depth estimation with left-right consistency. CVPR, 270–279.
Godard, C., Mac Aodha, O., Firman, M., & Brostow, G. J. (2019). Digging
into self-supervised monocular depth estimation. ICCV, 3828–3838.
Gunturk, B. K., Altunbasak, Y., & Mersereau, R. M. (2002). Color plane
interpolation usingalternatingprojections. IEEEtransactionson image
processing, 11(9), 997–1013.
Han, X., Leung, T., Jia, Y., Sukthankar, R., & Berg, A. C. (2015). Matchnet:
Unifying feature and metric learning for patch-based matching. Pro-
ceedings of the IEEE conference on computer vision and pattern recogni-
tion, 3279–3286.
He, K., Zhang, X., Ren, S., & Sun, J. (2016). Deep residual learning for image
recognition. CVPR, 770–778.
He, M., Hui, L., Bian, Y., Ren, J., Xie, J., & Yang, J. (2022). Ra-depth: Resolu-
tion adaptive self-supervised monocular depth estimation. ECCV.
Hirakawa, K., & Parks, T. W. (2005). Adaptive homogeneity-directed demo-
saicing algorithm. Ieee transactions on image processing, 14(3), 360–369.
Huang, J., Jiang, Z., Gui, W., Yi, Z., Pan, D., Zhou, K., & Xu, C. (2022). Depth
estimation from a single image of blast furnace burden surface based
on edge defocus tracking. IEEE TCSVT, 32(9), 6044–6057.
Huang, P.-H., Matzen, K., Kopf, J., Ahuja, N., & Huang, J.-B. (2018). Deep-
mvs: Learning multi-view stereopsis. CVPR.
Jung, H., Park, E., & Yoo, S. (2021). Fine-grained semantics-aware represen-
tation enhancement for self-supervised monocular depth estimation.
ICCV, 12642–12652.
Khadidos, A. O., Khadidos, A. O., Khan, F. Q., Tsaramirsis, G., & Ahmad, A.
(2021). Bayer image demosaicking and denoising based on specialized
networks using deep learning. Multimedia Systems, 27(4). https://doi.
org/10.1007/s00530-020-00707-z
Kim, D., Ka, W., Ahn, P., Joo, D., Chun, S., & Kim, J. (2022). Global-local
path networks for monocular depth estimation with vertical cutdepth.
Klingner, M., Termöhlen, J.-A., Mikolajczyk, J., & Fingscheidt, T. (2020). Self-
supervised monocular depth estimation: Solving the dynamic object
37

## Page 48

problem by semantic guidance. European Conference on Computer Vi-
sion, 582–600.
Kokkinos, F., & Lefkimmiatis, S. (2018). Deep image demosaicking using a
cascade of convolutional residual denoising networks. Proceedings of
the European conference on computer vision (ECCV), 303–319.
Laina, I., Rupprecht, C., Belagiannis, V., Tombari, F., & Navab, N. (2016).
Deeper depth prediction with fully convolutional residual networks.
3DV.
Lee, H., Park, D., Jeong, W., Kim, K., Je, H., Ryu, D., & Chun, S. Y. (2023).
Efficient unified demosaicing for bayer and non-bayer patterned image
sensors. Proceedings ofthe IEEE/CVF InternationalConference on Com-
puter Vision, 12750–12759.
Lee, J. H., Han, M.-K., Ko, D. W., & Suh, I. H. (2019a). From big to small:
Multi-scale local planar guidance for monocular depth estimation.
Lee, J. H., Han, M.-K., Ko, D. W., & Suh, I. H. (2019b). From big to small:
Multi-scale local planar guidance for monocular depth estimation.
Li, J., Feng, Z., She, Q., Ding, H., Wang, C., & Lee, G. H. (2021). Mine: To-
wards continuous depth mpi with nerf for novel view synthesis. ICCV,
12578–12588.
Li, X., Gunturk, B., & Zhang, L. (2008). Image demosaicing: A systematic
survey. Visual Communications and Image Processing 2008, 6822, 489–
503.
Li, Z., Chen, Z., Liu, X., & Jiang, J. (2022). Depthformer: Exploiting long-
range correlation and local information for accurate monocular depth
estimation. arXiv:2203.14211.
Liu,L., Jia,X., Liu,J., &Tian,Q. (2020). Jointdemosaicinganddenoisingwith
self guidance. Proceedings of the IEEE/CVF Conference on Computer
Vision and Pattern Recognition, 2240–2249.
Liu,S., Chen,J., Xun,Y.,Zhao,X.,&Chang,C.-H. (2020). Anewpolarization
image demosaicking algorithm by exploiting inter-channel correlations
with guided filtering. IEEE Transactions on Image Processing, 29, 7076–
7089.
Lowe, D. G. (2004). Distinctive image features from scale-invariant keypoints.
International journal of computer vision, 60, 91–110.
Lu, G. (2023a). Deep unsupervised visual odometry via bundle adjusted pose
graph optimization. IEEE International Conference on Robotics and
Automation (ICRA), 6131–6137.
Lu, G. (2023b). Object detection based on raw bayer images. 2023 IEEE/RSJ
IROS, 9582–9589.
38

## Page 49

Lu, G. (2023c). Rawseg: Grid spatial and spectral attended semantic segmenta-
tion basedon raw bayerimages. 34thBritishMachine Vision Conference
(BMVC). https://papers.bmvc2023.org/0358.pdf
Lu, G., Ly, V., & Kambhamettu, C. (2013). Large-scale structure-from-motion
reconstruction with small memory consumption. Proceedings of Inter-
national Conference on Advances in Mobile Computing & Multimedia,
500–508.
Lu, G., Yan, Y., Ren, L., Song, J., Sebe, N., & Kambhamettu, C. (2015). Localize
me anywhere, anytime: A multi-task point-retrieval approach. IEEE
International Conference on Computer Vision, 2434–2442.
Luo, Z., Zhou, L., Bai, X., Chen, H., Zhang, J., Yao, Y., Li, S., Fang, T., &
Quan, L. (2020). Aslfeat: Learning local features of accurate shape and
localization. Proceedings of the IEEE/CVF conference on computer vision
and pattern recognition, 6589–6598.
Lyu, X., Liu, L., Wang, M., Kong, X., Liu, L., Liu, Y., Chen, X., & Yuan, Y.
(2021). Hr-depth: High resolution self-supervised monocular depth
estimation. AAAI, 35(3), 2294–2301.
Meng, X., Fan, C., Ming, Y., & Yu, H. (2022). Cornet: Context-based ordinal
regression network for monocular depth estimation. IEEE TCSVT,
32(7), 4841–4853. https://doi.org/10.1109/TCSVT.2021.3128505
Menon, D., & Calvagno, G. (2011). Color image demosaicking: An overview.
Signal Processing: Image Communication, 26(8-9), 518–533.
Mishchuk, A., Mishkin, D., Radenovic, F., & Matas, J. (2017). Working hard to
knowyourneighbor’smargins: Localdescriptorlearningloss. Advances
in neural information processing systems, 30.
Mishkin, D., Radenovic, F., & Matas, J. (2018). Repeatability is not enough:
Learning affine regions via discriminability. Proceedings ofthe European
conference on computer vision (ECCV), 284–300.
Mur-Artal, R., Montiel, J. M. M., & Tardos, J. D. (2015). Orb-slam: A versatile
and accurate monocular slam system. IEEE transactions on robotics,
31(5), 1147–1163.
Newcombe, R. A., Izadi, S., Hilliges, O., Molyneaux, D., Kim, D., Davison,
A. J., Kohi, P., Shotton, J., Hodges, S., & Fitzgibbon, A. (2011). Kinect-
fusion: Real-time dense surface mapping and tracking. IEEE ISMAR,
127–136.
Ning, C., & Gan, H. (2023). Trap attention: Monocular depth estimation with
manual traps. CVPR.
Ono, Y., Trulls, E., Fua, P., & Yi, K. M. (2018). Lf-net: Learning local features
from images. Advances in neural information processing systems, 31.
39

## Page 50

Patil, V., Sakaridis, C., Liniger, A., & Van Gool, L. (2022). P3Depth: Monoc-
ular depth estimation with a piecewise planarity prior. CVPR, 1610–
1621.
Petrovai,A.,&Nedevschi,S. (2022). Exploitingpseudolabelsinaself-supervised
learning framework for improved monocular depth estimation. Pro-
ceedings of the IEEE/CVF conference on computer vision and pattern
recognition, 1578–1588.
Piccinelli, L., Sakaridis, C., & Yu, F. (2023). Idisc: Internal discretization for
monocular depth estimation. CVPR.
Revaud, J., De Souza, C., Humenberger, M., & Weinzaepfel, P. (2019). R2d2:
Reliable and repeatable detector and descriptor. Advances in neural
information processing systems, 32.
Rublee, E., Rabaud, V., Konolige, K., & Bradski, G. (2011). Orb: An efficient al-
ternative to sift or surf. 2011 International conference on computer vision,
2564–2571.
Shao, S., Pei, Z., Chen, W., Li, R., Liu, Z., & Li, Z. (2023). Urcdc-depth: Un-
certainty rectified cross-distillation with cutflip for monocular depth
estimation. arXiv preprint arXiv:2302.08149.
Silberman, N., Hoiem, D., Kohli, P., & Fergus, R. (2012). Indoor segmentation
and support inference from RGBD images. ECCV, 7576, 746–760.
Song, M., Lim, S., & Kim, W. (2021). Monocular depth estimation using lapla-
cian pyramid-based depth residuals. IEEE TCSVT, 31(11), 4381–4393.
Tan, D. S., Chen, W.-Y., & Hua, K.-L. (2018). Deepdemosaicking: Adaptive
image demosaicking via multiple deep fully convolutional networks.
IEEE Transactions on Image Processing, 27(5), 2408–2419.
Tyszkiewicz, M., Fua, P., & Trulls, E. (2020). Disk: Learning local features with
policy gradient. Advances in Neural Information Processing Systems, 33,
14254–14265.
Wang, Y., Liang, Y., Xu, H., Jiao, S., & Yu, H. (2023). Sqldepth: Generaliz-
able self-supervisedfine-structuredmonoculardepthestimation. arXiv
preprint arXiv:2309.00526.
Watson, J., Mac Aodha, O., Prisacariu, V., Brostow, G., & Firman, M. (2021).
Thetemporalopportunist: Self-supervisedmulti-framemonoculardepth.
CVPR, 1164–1174.
Yi,K.M., Trulls,E., Lepetit,V., &Fua,P. (2016). Lift: Learnedinvariantfeature
transform. Computer Vision–ECCV 2016: 14th European Conference,
Amsterdam, The Netherlands, October 11-14, 2016, Proceedings, Part VI
14, 467–483.
40

## Page 51

Yuan, W., Gu, X., Dai, Z., Zhu, S., & Tan, P. (2022). New crfs: Neural window
fully-connected crfs for monocular depth estimation.
Zhan, H., Garg, R., Weerasekera, C. S., Li, K., Agarwal, H., & Reid, I. (2018).
Unsupervisedlearningofmonoculardepthestimationandvisualodom-
etry with deep feature reconstruction. CVPR, 340–349.
Zhang, C., Li, Y., Wang, J., & Hao, P. (2016). Universal demosaicking of color
filter arrays. IEEE Transactions on Image Processing, 25(11), 5173–5186.
Zhang, X., Zhang, L., & Lou, X. (2022). A raw image-based end-to-end object
detection accelerator using hog features. TCS.
Zhao, C., Zhang, Y., Poggi, M., Tosi, F., Guo, X., Zhu, Z., Huang, G., Tang,
Y., & Mattoccia, S. (2022). Monovit: Self-supervised monocular depth
estimation with a vision transformer. 3DV.
Zhao, X., Wu, X., Chen, W., Chen, P. C., Xu, Q., & Li, Z. (2023). Aliked:
A lighter keypoint and descriptor extraction network via deformable
transformation. IEEE Transactions on Instrumentation and Measure-
ment, 72, 1–16.
Zhao, X., Wu, X., Miao, J., Chen, W., Chen, P. C., & Li, Z. (2022). Alike:
Accurate and lightweight keypoint detection and descriptor extraction.
IEEE Transactions on Multimedia, 25, 3101–3112.
Zhou, T., Brown, M., Snavely, N., & Lowe, D. G. (2017). Unsupervised learn-
ing of depth and ego-motion from video. CVPR, 1851–1858.
Zhou, W., Gao, S., Zhang, L., & Lou, X. (2020). Histogram of oriented gradi-
ents feature extraction from raw bayer pattern images. IEEE Transac-
tions on Circuits and Systems II: Express Briefs, 67(5), 946–950.
Zhou, Y., Ren, D., Emerton, N., Lim, S., & Large, T. (2021). Image restora-
tion for under-display camera. Proceedings of the ieee/cvf conference on
computer vision and pattern recognition, 9179–9188.
Zhu, X., Hu, H., Lin, S., & Dai, J. (2019). Deformable convnets v2: More
deformable, better results. Proceedings of the IEEE/CVF conference on
computer vision and pattern recognition, 9308–9316.
41
