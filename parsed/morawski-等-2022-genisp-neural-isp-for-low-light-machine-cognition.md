<!-- parsed from: Morawski 等 - 2022 - GenISP Neural ISP for Low-Light Machine Cognition.pdf -->
<!-- pages: 10 -->

## Page 1

GenISP: Neural ISP for Low-Light Machine Cognition
Igor Morawski1 Yu-An Chen1 Yu-Sheng Lin1 Shusil Dangi3 Kai He3 Winston H. Hsu1,2
1National Taiwan University
2Mobile Drive Technology
3Qualcomm Inc.
Abstract
Object detection in low-light conditions remains a chal-
lenging but important problem with many practical implica-
tions. Some recent works show that, in low-light conditions,
object detectors using raw image data are more robust than
detectors using image data processed by a traditional ISP
pipeline.
To improve detection performance in low-light
conditions, one can ﬁne-tune the detector to use raw image
data or use a dedicated low-light neural pipeline trained
with paired low- and normal-light data to restore and en-
hance the image. However, different camera sensors have
different spectral sensitivity and learning-based models us-
ing raw images process data in the sensor-speciﬁc color
space. Thus, once trained, they do not guarantee gener-
alization to other camera sensors. We propose to improve
generalization to unseen camera sensors by implementing a
minimal neural ISP pipeline for machine cognition, named
GenISP, that explicitly incorporates Color Space Trans-
formation to a device-independent color space. We also
propose a two-stage color processing implemented by two
image-to-parameter modules that take down-sized image
as input and regress global color correction parameters.
Moreover, we propose to train our proposed GenISP un-
der the guidance of a pre-trained object detector and avoid
making assumptions about perceptual quality of the image,
but rather optimize the image representation for machine
cognition. At the inference stage, GenISP can be paired
with any object detector. We perform extensive experiments
to compare our proposed method to other low-light image
restoration and enhancement methods in an extrinsic task-
based evaluation and validate that GenISP can generalize
to unseen sensors and object detectors. Finally, we con-
tribute a low-light dataset of 7K raw images annotated with
46K bounding boxes for task-based benchmarking of future
low-light image restoration and low-light object detection.
1. Introduction
Recently, low-light object detection received increased
attention from researchers as a non-trivial problem in ma-
Dataset: https://github.com/igor-morawski/RAW-NOD
Restored &
Enhanced Image
Raw Image
Improved Low-Light
Detection
Fixed Weights,
Guidance for
GenISP training
GenISP
Pre-Trained
Detector
Figure 1. The overview of our proposed method and visual results
of low-light object detection with an off-the-shelf object detector
trained on MS COCO [17] using input processed by a traditional
ISP pipeline (left) and our proposed neural ISP pipeline (right).
chine perception. Loh and Chan [19] have ﬁrst shown that
deep low- and normal-light features belong to different clus-
ters, i.e., deep ConvNets do not learn to normalize data w.r.t.
the lighting conditions. This shows that low- and normal-
light data are fundamentally different and that low-light im-
age perception is challenging, hence requires special con-
siderations. Although there are modalities that overcome
this limitation, visible-light cameras are cheaper, ubiqui-
tous and perception using RGB images is relatively well-
researched. Furthermore, enabling effective low-light per-
ception using visible-light cameras can extend the function-
ality of already existing systems employing camera sensors.
Most studies in the computer vision community use im-
age data processed by an in-camera traditional Image Signal
Processor (ISP). However, Hong et al. [7] has shown that,
at least in low-light conditions, object detectors using raw
sensor data perform better than detectors using sRGB data
processed by a traditional ISP pipeline. As noted by Chen
et al. [2], traditional ISP pipelines are typically not tuned
arXiv:2205.03688v1  [cs.CV]  7 May 2022

## Page 2

to process low-light data, and thus they fail in extreme low-
light conditions. This observation might explain the result
of Hong et al. [7]. Although it is easy to leverage the advan-
tages of raw data by training an object detector on a dedi-
cated dataset, this strategy has limited applicability in real
life. Most importantly, there is a lack of dedicated low-light
object detection datasets using raw sensor data. Moreover,
because raw image data is typically in a sensor-speciﬁc raw-
RGB color space, a detector trained for a speciﬁc sensor is
not likely to generalize to other camera sensors.
An alternative approach is to process low-light data by
a dedicated low-light restoration and enhancement method
such as [2, 12, 13].
However, most neural ISP methods
use raw image data in the raw-RGB color space, and thus
implicitly learn Color Space Transformation (CST) that
maps the sensor-speciﬁc raw-RGB color space to a device-
independent color space. Hence, they have limited general-
ization capability to camera sensors other than the one used
during the training. This is a major limitation in practice,
as these models typically need paired well-lit ground-truth
data that is difﬁcult to collect. Moreover, most low-light
restoration and enhancement methods produce images vi-
sually pleasant for the Human Visual System (HVS). As a
consequence, they may not be optimal for machine vision.
In contrast with previous works, we propose to train a
neural ISP pipeline, named GenISP, under the guidance of
a pre-trained object detector. In this way, we make no as-
sumptions about the processed image, and we do not need
paired well-lit ground-truth data. Next, we propose to in-
tegrate CST matrices provided in raw data ﬁles into our
proposed neural ISP pipeline to avoid implicit learning of
a CST and for better generalization to unseen camera sen-
sors. Moreover, we introduce expert knowledge into the
neural ISP pipeline by proposing a two-stage color cor-
rection implemented by image-to-parameter network. We
present extensive task-based experiments that show that our
proposed method can outperform related restoration and en-
hancement methods while maintaining computational efﬁ-
ciency. Furthermore, we validate capability to generalize
to unseen camera sensors, even when CST matrices are not
available, and improving the performance of detectors other
than the one employed in training.
To summarize, our contributions are as follows:
• We propose a framework for training a neural ISP
model for low-light image restoration and enhance-
ment with an object detection dataset.
Our mini-
mal ISP pre-processing pipeline explicitly incorporates
Color Space Transformation (CST) matrices available
with raw ﬁles, instead of encoding CST implicitly.
This helps improving the capability to generalize to
unseen sensors and eliminate the need for re-training
for each camera model.
• We propose a two-stage color correction implemented
by two image-to-parameter modules: ConvWB and
ConvCC. The two modules introduce expert knowl-
edge about ISP and improve the detection results both
when CST matrices are available and unavailable.
• We validate in an extensive experimental study that
once trained, the proposed model, GenISP, general-
izes well to unseen datasets, camera sensors, bright-
ness levels and object detectors.
• We contribute a dataset of 7K raw images collected
using two cameras, Sony RX100 (3.2K images) and
Nikon D750 (4.0K), and bounding box annotations of
people, bicycles and cars. The dataset is publicly avail-
able for task-based benchmarking of future low-light
image restoration and low-light object detection.
2. Related Work
Our work is at an intersection of low-light image restora-
tion and enhancement, neural ISPs and low-light object de-
tection. We ﬁrst give an overview of related work in low-
light object detection and motivation for using raw data.
Next, we give an overview of deep ISPs that can be used
for adapting raw data into a representation suitable for pre-
trained off-the-shelf object detectors.
2.1. Low-Light Detection
Low-light object detection from sRGB data. In recent
years, low-light face and object detection have received the
attention of researchers as a separate problem [14,19,20,32]
rather than a subtask of object detection. Loh and Chan [19]
have shown that ConvNets do not learn to normalize image
data with respect to the lighting conditions, i.e., features ex-
tracted from low- and normal-light data belong to different
data clusters. Morawski et al. [20] have shown that low
light conditions, based on the proportion of visible object
edges, can be regarded as a spectrum of conditions rang-
ing from extreme low-light conditions (difﬁcult for machine
perception) to non-extreme low-light conditions (relatively
easy for machine perception). Further, Morawski et al. [20]
proposed to include an image enhancement module into the
object detection framework to produce image representa-
tion optimal for machine perception. Similar difﬁculties ex-
ist in face detection. Liang et al. [14] proposed a detector
based on generation of multi-exposure images from a sin-
gle image. Wang et al. [30] proposed a joint high-low level
adaptation to address high and low-level domain gaps by
integrating low-level enhancement, darkening and feature
adaptation. Moreover, the results of a comparative study
presented by Wang et al. [30] suggests that enhancement-
based methods improve detection results more than unsu-
pervised domain adaptation methods. However, these prior
works do not study the advantages of raw sensor data, a

## Page 3

Figure 2. Dataset variety. Or dataset consists of over 7K raw im-
ages collected using two cameras, Sony RX100 and Nikon D750,
and bounding box annotations of people, bicycles and cars. It
shows a variety of low-light conditions in an unconstrained envi-
ronment: ranging from extreme photon-limited conditions to less
challenging conditions with artiﬁcial lighting.
more robust image representation in low light conditions.
Low-light object detection from raw data. Recently,
low-light object detection using raw sensor data has been
proposed as a modality more robust against low illumina-
tion changes. As showed by Hong et al. [7], detectors us-
ing raw sensor data perform signiﬁcantly better than de-
tectors using sRGB data processed by a traditional ISP
pipeline.
However, raw sensor datasets are difﬁcult to
collect, store and annotate. To overcome this bottleneck,
some works propose to leverage the abundance of labelled
normal-light data [7] [26]. Hong et al. [7] proposed a frame-
work synthesizing low-light raw sensor data by unprocess-
ing normal-light sRGB data and a low-light recovery mod-
ule. Sasagawa and Nagahara [26] proposed glue layers for
domain adaptation by synthesizing darkened latent features
from normal-light sRGB data processed by traditional ISPs.
In contrast with these methods, we propose a neural ISP that
adapts raw image data into representation optimal for ma-
chine cognition so that a pre-trained object detector can be
used without any need for ﬁne-tuning or re-training.
2.2. Deep ISPs
Deep learning methods have been applied to develop
learning-based ISPs to process raw sensor data into sRGB
images. A relatively simple deep learning model can re-
place traditionally hand-crafted ISP solutions composed of
many separate processing steps, typically demosaicing, de-
noising, white balancing and color correction, contrast en-
hancement, to name a few. Moreover, each ISP pipeline
step is a research topic on its own.
Unlike traditional
ISP pipelines that require expert knowledge and special ef-
forts in tuning to the camera model, a learning-based so-
lution can leverage paired training data to learn an opti-
mal ISP that performs many processing steps in a joint way
[15, 18, 23, 31]. Moreover, deep ISPs have been proposed
for mobile cameras [8, 27] to leverage the computational
power of mobile phone platforms and close the gap between
small mobile camera sensors and large DSLR camera sen-
sors. Deep ISPs also have been proposed to learn joint im-
age restoration and low-light image enhancement [2,12,13].
Deep ISPs for low-light image restoration. Traditional
ISP pipelines are not well-suited for low-light and photon-
limited conditions and often break down in those scenar-
ios. Furthermore, traditional ISPs introduce errors and ir-
reversible loss of information in images. Thus enhance-
ment methods applied on images processed by traditional
ISPs are not suitable for extreme low light conditions. Mo-
tivated by this, Chen et al. [2] proposed to use an end-to-end
network to restore and enhance low-light images and con-
tributed the See-in-the-Dark (SID) dataset of paired low-
light and well-lit data of indoor and outdoor scenes. How-
ever, their proposed method requires a ground-truth ampli-
ﬁcation ratio applied to the input before processing data,
which is not available in most real-life scenarios. Lamba et
al. [12] proposed LLPackNet for lightweight low-light im-
age restoration with a neural ampliﬁer to overcome the lim-
itation of Chen et al. [13] and UnPack operation for up- and
down-sampling data for improved color restoration. How-
ever, this neural ampliﬁcation module is prone to introduc-
ing visually disturbing artifacts. Motivated by this, Lamba
and Mitra [13] introduced an ampliﬁer based on exponen-
tial binning that can be used with any restoration network.
Lamba and Mitra [13] further proposed a light-weight ar-
chitecture for image restoration by leveraging architectural
parallelism. Lamba and Mitra [13] have also proposed im-
proving Residual Dense Block that processes both recti-
ﬁed and non-rectiﬁed feature maps for a better informa-
tion ﬂow in extremely low-light images. However, most
related methods propose to train the restoration model us-
ing data in the sensor-speciﬁc raw-RGB color space. In
this setup, the model implicitly learns Color Space Trans-
formation (CST) to map the sensor-speciﬁc color space to
the device-independent sRGB color space. Thus, the gener-
alizability of models trained in this setup is poor. Further-
more, these works focus on improving perceptual quality
and thus use datasets of paired low- and normal-light im-
ages. In contrast, we focus on improving task performance
by generating images optimal for machine cognition, using
low light raw data annotated with bounding boxes.
3. Our Dataset
We collected a dataset of outdoor images under low-light
conditions using two cameras: Sony RX100 VII and Nikon
D750. The dataset consist of 7K raw images (3.2K using
Sony RX100 VII and 4.0K using Nikon D750) annotated
with bounding boxes for 46K instances of people, bicycles
and cars. As shown in Fig. 2, the dataset presents a va-
riety of low-light scenes in an unconstrained environment.
Throughout the paper, we refer to the Sony subset as our
Sony, and to the Nikon subset as our Nikon. The dataset

## Page 4

GenISP
avg &
CST
ConvWB
ConvCC
Shallow
ConvNet
Restored
&
Enhanced
Image
Detector
(fixed weights)
pack
Conv{WB/CC}
Image-to-
Parameters
resize
apply
Image-to-Parameters
Conv 7x7 #16
Leaky ReLU +
MaxPool
Conv 5x5 #32
Leaky ReLU +
MaxPool
Conv 3x3 #128
Leaky ReLU +
MaxPool
Avg. Adapt. Pool
MLP
Shallow ConvNet
Conv 3x3 #16
Leaky ReLU
Instance Norm
Conv 3x3 #64
Instance Norm
Leaky ReLU
Conv 1x1 #3
Figure 3. GenISP consists of a minimal ISP pipeline, two image-to-parameter modules and a shallow ConvNet. The proposed model,
GenISP, is trained under the guidance of a pre-trained object detector with ﬁxed weights without any paired or unpaired ground-truth
well-lit data. The two proposed image-to-parameters modules ConvWB and ConvCC integrate expert knowledge inspired by traditional
ISP pipeline and take a down-sized image as an input and regress parameters for global white balance (WB) and color correction (CC),
respectively. Color-corrected image is then enhanced by a shallow ConvNet. The architecture makes for a small number of trainable
parameters and a small count of operations that contribute to a short training time and efﬁcient processing.
is publicly available at the project website for benchmark-
ing of future methods targeting object detection in low-light
conditions.
4. Proposed Method
We propose a neural ISP called GenISP for low-light im-
age restoration and enhancement, shown in Fig. 3. Our neu-
ral ISP can be trained under the guidance of a pre-trained
object detector to produce image representation optimal for
machine cognition. It can adapt raw data in a sensor-speciﬁc
color space to image representation optimal for the detector.
By training under the guidance of an object detector with
ﬁxed weights, we eliminate any need for paired or unpaired
low-light and normal-light ground-truth data, which can be
difﬁcult and laborious to collect.
Our motivation is to develop a neural ISP that can adapt
raw sensor data into a representation suitable for any pre-
trained off-the-shelf object detector. Thus, our GenISP is a
minimal ISP that can help leveraging the advantages of raw
data without ﬁne-tuning the detector to a speciﬁc sensor.
The proposed method, shown in Fig. 3, consists of a
minimal pre-processing pipeline (packing and Color Space
Transformation), a two-step color processing stage realized
by image-to-parameter modules: ConvWB and ConvCC;
and a non-linear local image enhancement by a shallow
ConvNet. Different from methods following SID [2], our
method does not require an externally speciﬁed ampliﬁca-
tion ratio or an external ampliﬁer as in [13]. Rather, our
method relies on the two modules ConvWB and ConvCC,
as well as the design of the shallow ConvNet (by using In-
stanceNorm layers) to adjust brightness levels.
4.1. Color Space Transformation (CST)
Most related restoration methods take packed raw data
in the sensor-speciﬁc color space as an input and process
data in an end-to-end fashion into an sRGB representa-
tion. In contrast, we propose to take advantage of Color
Space Transformation (CST) matrices that map the sensor-
speciﬁc color space (raw-RGB) to a device-independent
color space (CIE XYZ). We ﬁrst average green channels
from the packed representation and then apply the avail-
able CST matrix. Hence, our model can better generalize
to unseen camera sensors because it operates on data in a
device-independent color space. CST matrices are avail-
able in most cameras and are included in the metadata of
raw ﬁles. However, some camera manufacturers implement
a minimal ISP pipeline, e.g. in machine vision. The fol-
lowing modules, ConvWB and ConvCC, can help adapt the
colour space in such a case.
Because typical image restoration methods use long-
exposure images processed by a traditional ISP pipeline,
they also implicitly use CST matrices by encoding CST
in the network weights. In contrast with that, we propose
to use CST matrices explicitly. In this way, our GenISP,
trained on data from an arbitrary camera sensor, can be eas-
ily used with any other camera sensor.
4.2. Neural Color Processing
We propose to integrate expert knowledge from tradi-
tional ISP pipeline by introducing a two-stage color pro-
cessing consisting of white balancing and color correction.
Inspired by Spatial Transformer Networks [9], we propose
two modules, ConvWB and ConvCC, that take a down-
sized image as input and regress color transformation pa-
rameters, and apply the transformation to the image.
ConvWB predicts gain for each color channel of the in-
put and controls to adjust global illumination levels and
white balance of the image. Regressed weights wii of a
3 × 3 diagonal WB matrix are applied to the image as in a
traditional ISP pipeline:

## Page 5



R′
G′
B′

=


w11
0
0
0
w22
0
0
0
w33




R
G
B

.
(1)
ConvCC takes the image corrected by ConvWB as an
input and maps its color space to a color space optimal for
a shallow ConvNet at the end of GenISP. Similarly to white
balancing, color correction can be expressed as:


R′
G′
B′

=


c11
c12
c13
c21
c22
c23
c31
c32
c33




R
G
B

.
(2)
Although white balancing and color correction are real-
ized by linear operators and can be combined by multiply-
ing matrices in Eq. 1 and 2, we opt to keep the operations
separate. We hypothesize that keeping the two modules sep-
arate can improve the optimization, as ConvWB matrix has
less degrees of freedom and can perform a rough color cor-
rection. In this way, ConvCC module can be realized by a
module with a smaller capacity.
The architecture of the two modules is shown in Fig. 3
and is identical except for the number of units in the last
layer of the MLP, 3 and 9, respectively.
4.3. Training
Unlike most low-light image enhancement and restora-
tion methods, our neural ISP does not require paired or
unpaired low-light and ground-truth normal-light data for
training. Instead, our neural ISP is trained end-to-end un-
der the guidance of an object detector. We pair a randomly
initialized GenISP and a pre-trained object detector, and ﬁx
the detector’s weights. In our experiments, we use a single-
stage RetinaNet [16]. The total loss is composed of classi-
ﬁcation and regression loss:
Ltotal = Lcls + Lreg.
(3)
As for our experiments, we use RetinaNet as the detector
for guiding GenISP during the training, so the classiﬁcation
loss is implemented by α-balanced focal loss [16] and re-
gression loss by smooth-L1 loss. In contrast to prior works,
we propose a minimal ISP for machine cognition rather than
HVS. Thus, we make no constraints on the intermediate or
processed image representation. In our experimental explo-
ration, we found that intermediate loss terms to supervise
the enhanced image Ienh representation hurt the ﬁnal per-
formance of the ISP in a task-based detection evaluation.
However, we observe than when trained with an object
detection dataset without any constraints, GenISP reduces
color saturation and loses colors not important for discrim-
ination of objects in the dataset. If keeping the colors is
important, an additional loss term can be employed:
Lwb =
X
∀(c1,c2)∈C
|Jc1
enh −Jc2
enh|, C = {(R, G), (R, B), (G, B)},
(4)
where Jc
enh is an average intensity of the enhanced image
Ienh at color channel c. This loss term inspired by gray-
world hypothesis encourages the model to balance the av-
erage intensity between each color channel. Similar losses
were used in [4] and [28]. In this case, the total loss be-
comes:
Ltotal = Lcls + Lreg + λwbLwb.
(5)
We show the quantitative results of adding WB term in Fig.
5.
The small number of trainable parameters and a small
count of operations required to process an image (see Tab.
2 in Sec. 5) contribute to a short training time which makes
ﬁne-tuning for a custom sensor a feasible option.
5. Experimental Results
Since we aim to improve detection results in challeng-
ing low-light conditions, we evaluate our neural ISP in an
extrinsic task-based evaluation using standard object detec-
tion metrics (mean Average Precision, mAP). In our paper,
we focus on developing a neural ISP that produces images
optimal for machine cognition rather than the Human Vi-
sual System (HVS). In contrast with most related work, we
do not impose any constraints on how the adapted image
should look. Thus, we do not assess perceptual quality or
similarity to normal-light reference data, even if available.
We train using Sony RX100 (Bayer sensor, 5496×3672)
from our dataset and report our results on the same sen-
sor as well as other camera sensors for testing cross-sensor
generalization. The other sensors are: Nikon D750 (Bayer
sensor, 3968×2640) in our dataset, Sony α7S II (Bayer sen-
sor, 4256 × 2848) in the SID dataset [2] and Nikon D3200
DSLR camera (Bayer sensor, 6034×4012) in the PASCAL-
RAW [21] dataset.
Bounding box ground truth is available for our Sony, our
Nikon and PASCALRAW [21]. Different to these datasets,
the See-in-the-Dark (SID) dataset [2] is an image restora-
tion benchmark and has no image annotations. Instead, it
consists of short- and long-exposure paired raw image data,
where long-exposure data is used as ground-truth for im-
age restoration. We follow Lamba and Mitra [13] and for
each short-exposure image, we detect objects from its long-
exposure ground-truth image using Faster R-CNN [24], and
retain predictions with a conﬁdence score over 70% for
pseudo ground truth. A similar evaluation methodology was
also used by Sasagawa and Nagahara [26].
5.1. Implementation Details
We implement our method using Open MMLab Detec-
tion Toolbox [3] and PyTorch [22] running on a single

## Page 6

Input
Detection eval. (↑)
Tested on
type
Method
Trained on
AP50
AP75
AP
Our Nikon
JPEG
Baseline (Traditional ISP)
-
41.6%
19.5%
21.2%
Histogram Equalization
-
36.9%
16.1%
18.5%
LIME [5]
-
41.2%
19.1%
20.7%
Zero-DCE [4]
Our Sony
40.7%
18.5%
20.5%
Zero-DCE [4]
SICE [1]
42.4%
19.7%
21.4%
RAW
Lamba and Mitra [13]
SID Sony
did not generalize
Histogram Equalization
-
40.3%
19.0%
20.5%
SID [2]
SID Sony
44.5%
21.8%
22.9%
Lamba and Mitra [12]
SID Sony
45.5%
21.2%
23.0%
Our
Our Sony
47.0%
23.4%
24.5%
Table 1. Cross-sensor (cross-dataset) extrinsic evaluation of enhancement and restoration methods. We use Average Precision (AP) to
evaluate the detection performance at different IoU thresholds, i.e., IoU = .50, .75 and 0.50 : 0.95 denoted by AP50, AP75 and AP,
respectively. We hypothesize that the poor performance of methods using JPEG data is caused by propagation of errors made by the
traditional ISP pipeline. Because there are currently no datasets with ground-truth well-lit images and bounding box annotation at the same
time, we compare all methods in a cross-dataset setup for a fair comparison. Baseline denotes traditional ISP pipeline using RawPy [25].
Input
Tested on
type
Method
Trained on
Parameters (M) (↓)
GMACs (↓)
AP (↑)
Our Nikon
JPEG
Baseline (Traditional ISP)
-
-
-
22.2%
RAW
SID [2]
SID Sony
7.7
562
22.9%
Lamba and Mitra [13]
SID Sony
0.78
60
23.0%
Our
Our Sony
0.12
61
24.5%
Table 2. Comparison to the state-of-the-art neural ISP methods for low-light image restoration. Detection performance is reported in a
cross-sensor (cross-dataset) setup. Traditional ISP pipeline is implemented using RawPy [25].
Tesla-V100 32GB GPU. We train the proposed restoration
model under the guidance of RetinaNet [16] with ResNet-
50 [6] as the backbone. We freeze all parameters of Reti-
naNet and optimize GenISP using Adam [11]. We train for
15 epochs, and set the batch size to 8, learning rate to 1e−2
initially and decrease it to 1e−3 and 1e−4 at the 5th and
10th epoch, respectively. During training and testing, we
resize the images to a maximum size of 1333 × 800 and
keep the image aspect ratio. In ConvWB and ConvCC, we
resize input to 256×256 using bilinear interpolation. In the
case of raw data, we ﬁrst pack raw data into 4 color chan-
nels (RGGB) before resizing. Besides geometric transfor-
mations for object detection, we apply brightness and con-
trast augmentation to the training data. Training using our
Sony RX100 dataset in this setup takes only 1.5 hours. The
short training time as well as low number of epochs is asso-
ciated with a low number of trainable parameters (0.12M)
and a simple architecture. All experiments in the paper use
a model trained on Our Sony in the setup detailed above.
5.2. Quantitative Comparison
First, we evaluate and compare the proposed method and
related low-light enhancement and restoration methods. We
perform an extrinsic, task-based evaluation to study how
the restoration and enhancement modules improve the per-
formance of an off-the-shelf pre-trained object detector. A
similar evaluation methodology was used in [30].
For a fair comparison, we perform the study in a cross-
sensor setup and ﬁne-tune using our Sony if possible. Be-
cause our framework uses object detection annotation rather
than paired short- and long-exposure data, it was not possi-
ble to compare the models directly using the same training
data. For methods using sRGB data, denoted by JPEG, we
process raw data using an open-source ISP pipeline RawPy
[25], showed in Fig. 2. We used RawPy rather than in-
camera ISPs, as in-camera ISPs of our Sony and Nikon im-
plement geometric transformation, and because of that raw
and JPEG images using in-camera ISP would differ. As for
SID [2], it requires an externally set pre-ampliﬁcation ratio,
e.g., based on the proportion of exposure times of short-
exposure low-light image and long-exposure ground-truth
image, not available in our dataset. We experimentally de-
termined the pre-ampliﬁcation ratio to be 100 and apply it
to all images in our dataset. For histogram equalization, we
separately equalized each channel of images processed by a
traditional ISP pipeline (denoted by JPEG) and raw images
(denoted by RAW). As for raw histogram-equalized images,
we averaged green channels so that the resulting image can
be processed by an unaltered object detector.
In Tab. 1 we show the results of the evaluation using a
pre-trained RetinaNet [16] with ResNet-50 [6] as the back-
bone. The performance of the detector using JPEG data de-
teriorates when using low-light enhancement methods. We
hypothesize that this is because enhancement methods fur-

## Page 7

ther propagate errors made by the traditional ISP pipeline,
which is not well-suited to processing low-light images. On
the other hand, learning-based ISP methods (denoted by
RAW) improve the results of the detector.
Further, in Tab. 2 we show comparison to other state-of-
the-art neural ISP methods for low-light imaging in terms
of performance and computational efﬁciency. GenISP im-
proves the detection results while maintaining attractive
computational efﬁciency, comparable to Lamba and Mi-
tra [13] that targeted light-weight real-time restoration.
5.3. Cross-Dataset and -Sensor Generalization
Next, we validate the generalization capabilities of our
proposed method in a cross-dataset and cross-sensor setup.
In Tab. 3 we report the results of the task-based evalua-
tion: we trained on our Sony RX100 dataset and tested on
datasets as reported in the table. Our proposed method im-
proves the detection results across all tested datasets (sen-
sors) in both low-light and normal-light conditions. Thus,
our proposed method, once trained on a low-light dataset,
can be used with different sensors and is not constrained to
low-light conditions.
AP (↑)
Baseline
Ours
Low-light
Our Sony
21.1%
25.7%
Our Nikon
22.2%
24.5%
SID Sony [2]
21.2%
22.6%
Normal-light
PASCALRAW [21]
37.4%
39.6%
Table 3. Generalizability of our proposed method. We pair our
proposed model trained on our Sony RX100 dataset with a pre-
trained off-the-shelf object detector and report object detection re-
sults. Our proposed method improves detection results across all
tested sensors in both low- and normal-light conditions. Baseline
denotes traditional ISP pipeline using RawPy [25].
5.4. Cross-Detector Generalization
To validate that our proposed method, once trained under
the guidance of an object detector, can improve the detec-
tion results of many object detectors, we perform a cross-
detector evaluation. We trained our proposed restoration
method under the guidance of RetinaNet [16] with ResNet-
50 [6] and tested it when paired with other detectors. As
can be seen in Tab. 4, the detection performance is gener-
ally improved across all tested detectors.
Further, in Tab. 5, we study the effect of using a deeper
backbone in the detector. A deeper backbone can extract
higher-quality features and provide more robustness due to
the higher model capacity. In contrast with this strategy, we
propose to use raw image data and restore it using a neu-
ral ISP, so that the backbone can extract features from a
higher-quality input. As witnessed by higher mAP values,
our proposed restoration module improves the detection re-
sults more than using a deeper backbone. Additionally, it
AP (↑)
Baseline
Ours
Two-stage
Faster R-CNN [24]
20.6%
25.1%
Single-stage
FCOS [29]
18.7%
19.2%
RetinaNet [16]
21.1%
25.7%
PAA [10]
21.8%
25.8%
Table 4. Cross-model evaluation of our proposed method. Once
trained under the guidance of an object detector (here RetinaNet
[16]), our proposed module can be paired with a variety of detec-
tors to improve detection results under low-light conditions. Base-
line denotes traditional ISP pipeline using RawPy [25].
Backbone
# Param. (M) (↓)
GFLOPs (↓)
AP (↑)
Baseline
ResNet-50 [6]
37.96
61.22
21.1%
Ours
ResNet-50 [6]
+0.12
+3.3
25.7%
Baseline
ResNet-101 [6]
56.95
80.7
22.5%
Ours
ResNet-101 [6]
+0.12
+3.3
25.9%
Table 5. Effect of using a deeper backbone in the detector on de-
tection results under low-light conditions. Our proposed method is
a more effective strategy for improving detection results than us-
ing a deeper backbone. Baseline denotes traditional ISP pipeline
using RawPy [25].
is a more effective strategy, as it adds less complexity and
fewer additional model parameters.
5.5. Ablation Study
Finally, to validate the need of all proposed modules in
the proposed method, we perform an ablation study in a
cross-sensor setup. We train 4 variations of the proposed
restoration model on our Sony and test on the SID Sony [2].
We report the results of this study in Tab. 6.
Shallow
AP (↑)
ConvNet
ConvWB
ConvCC
w/ CST mtx.
w/o CST mtx.
21.2%
-
✓
21.7%
17.5%
✓
✓
21.2%
19.2%
✓
✓
21.2%
20.7%
✓
✓
✓
22.6%
21.2%
Table 6. Ablation study in two setups: with and without Color
Space Transform (CST) matrix. CST matrices are provided in
metadata of raw ﬁles. However, camera manufacturers sometimes
implement a minimal ISP pipeline without CST. In such case, our
method is also effective at improving detection results.
When Color Space Transform (CST) matrices are avail-
able, our proposed modules ConvWB and ConvCC do not
improve the detection results unless employed together. We
hypothesize that, in this setup, color correction is less obvi-
ous and while ConvWB is not enough for improving the de-
tection results, ConvCC has too many degrees of freedom to
accurately predict color correction parameters. When em-
ployed together, ConvWB and ConvCC improve the detec-
tion results. On the other hand, when CST matrices are not
available, ConvWB and ConvCC improve the detection re-
sults when employed together or separately. Overall, our

## Page 8

Figure 4. Qualitative results. Paired with a pre-trained object detector, our proposed neural ISP improves the detection results in challenging
low-light conditions. Top row: traditional ISP + RetinaNet (pre-trained on MS COCO [17]), bottom row: our proposed neural ISP + the
same RetinaNet checkpoint (MS COCO [17]).
Figure 5. Results of GenISP without (left) and with (right) gray-
world hypothesis loss in Eq. 4.
proposed modules can improve the detection results and are
more important when CST matrices are unavailable, which
is the case when the camera manufacturer implements only
a minimal ISP, e.g., in machine vision.
5.6. Qualitative Results
In Fig. 4, we show qualitative results of our method by
visualizing detection results with conﬁdence score over 0.5.
We pair our GenISP with an object detector, RetinaNet [16]
with ResNet-50 [6] as the backbone trained on MS COCO
[17]. Our GenISP improves the detection performance by
improving conﬁdence scores and object localization quality.
In comparison with the traditional ISP, GenISP reduces
the saturation of the processed images. Strong colors im-
portant for discrimination in our dataset, such as red car
and bike lights, are still clearly present in the produced im-
ages. We hypothesize that color information is not crucial
for discrimination in our dataset which is limited to a small
number of classes. To conﬁrm the hypothesis, we test the
baseline model (pre-trained RetinaNet) on our Sony (JPEG)
and its grayscale version, and obtained the following re-
sults: 21.1% vs 21.8%, respectively. A possible explana-
tion for this improvement is that averaging color channels
reduces noise. However, if retaining color information is
important for an application, GenISP can be trained with an
additional gray-world hypothesis loss term as in Eq. 4, as
shown in Fig. 5.
6. Conclusion
We presented a new neural ISP method GenISP for low-
light image restoration. Our proposed method processes
raw sensor image data into sRGB image representation op-
timal for machine cognition rather than the Human Visual
System (HVS). GenISP is trained under the guidance of
a pre-trained object detector to avoid making any assump-
tions about how the enhanced image should look and elimi-
nate the need for paired low- and normal-light ground-truth
data. Moreover, in contrast to related works, we propose
to take advantage of Color Space Transform (CST) matri-
ces available in raw ﬁles and perform restoration and en-
hancement in a device-independent color space, instead of
implicitly encoding CST in the network weights and de-
grading the generalization capacity of the trained model to
unseen sensors. Additionally, we introduced expert knowl-
edge about color correction into the proposed method by
employing image-to-parameters modules that can also im-
prove the performance in case CST matrices are unavail-
able. We performed extensive experiments to validate that
the proposed method can improve detection results in cross-
sensor and cross-detector setups. Finally, we contributed
a raw image object detection dataset publicly available for
task-based benchmarking of future low-light image restora-
tion and low-light object detection.
Acknowledgements: This work was supported in part by
the Ministry of Science and Technology, Taiwan, under
Grant MOST 110-2634-F-002-051 and Qualcomm Tech-
nologies, Inc. We are grateful to the National Center for
High-performance Computing.

## Page 9

References
[1] Jianrui Cai, Shuhang Gu, and Lei Zhang. Learning a deep
single image contrast enhancer from multi-exposure images.
IEEE Transactions on Image Processing, 27(4):2049–2062,
2018. 6
[2] Chen Chen, Qifeng Chen, Jia Xu, and Vladlen Koltun.
Learning to see in the dark. In 2018 IEEE/CVF Conference
on Computer Vision and Pattern Recognition, pages 3291–
3300, June 2018. 1, 2, 3, 4, 5, 6, 7
[3] Kai Chen, Jiaqi Wang, Jiangmiao Pang, Yuhang Cao, Yu
Xiong, Xiaoxiao Li, Shuyang Sun, Wansen Feng, Ziwei Liu,
Jiarui Xu, Zheng Zhang, Dazhi Cheng, Chenchen Zhu, Tian-
heng Cheng, Qijie Zhao, Buyu Li, Xin Lu, Rui Zhu, Yue Wu,
Jifeng Dai, Jingdong Wang, Jianping Shi, Wanli Ouyang,
Chen Change Loy, and Dahua Lin.
MMDetection: Open
mmlab detection toolbox and benchmark.
arXiv preprint
arXiv:1906.07155, 2019. 5
[4] Chunle Guo, Chongyi Li, Jichang Guo, Chen Change Loy,
Junhui Hou, Sam Kwong, and Cong Runmin. Zero-reference
deep curve estimation for low-light image enhancement.
CVPR, 2020. 5, 6
[5] Xiaojie Guo, Yu Li, and Haibin Ling. Lime: Low-light im-
age enhancement via illumination map estimation.
IEEE
Transactions on Image Processing, 26(2):982–993, 2017. 6
[6] Kaiming He, Xiangyu Zhang, Shaoqing Ren, and Jian Sun.
Deep residual learning for image recognition. In Proceed-
ings of the IEEE conference on computer vision and pattern
recognition, pages 770–778, 2016. 6, 7, 8
[7] Yang Hong, Kaixuan Wei, Linwei Chen, and Fu Ying. Craft-
ing object detection in very low light. In BMVC, 2021. 1, 2,
3
[8] Andrey Ignatov, Luc Van Gool, and Radu Timofte. Replac-
ing mobile camera isp with a single deep learning model.
In Proceedings of the IEEE/CVF Conference on Computer
Vision and Pattern Recognition Workshops, pages 536–537,
2020. 3
[9] Max Jaderberg, Karen Simonyan, Andrew Zisserman, and
koray kavukcuoglu.
Spatial transformer networks.
In C.
Cortes, N. Lawrence, D. Lee, M. Sugiyama, and R. Garnett,
editors, Advances in Neural Information Processing Systems,
volume 28. Curran Associates, Inc., 2015. 4
[10] Kang Kim and Hee Seok Lee. Probabilistic anchor assign-
ment with iou prediction for object detection.
In ECCV,
2020. 7
[11] Diederik P Kingma and Jimmy Ba. Adam: A method for
stochastic optimization.
arXiv preprint arXiv:1412.6980,
2014. 6
[12] Mohit Lamba, Atul Balaji, and Kaushik Mitra. Towards fast
and light-weight restoration of dark images. arXiv preprint
arXiv:2011.14133, 2020. 2, 3, 6
[13] Mohit Lamba and Kaushik Mitra. Restoring extremely dark
images in real time. In Proceedings of the IEEE/CVF Con-
ference on Computer Vision and Pattern Recognition, pages
3487–3497, 2021. 2, 3, 4, 5, 6, 7
[14] Jinxiu Liang, Jingwen Wang, Yuhui Quan, Tianyi Chen, Ji-
aying Liu, Haibin Ling, and Yong Xu. Recurrent exposure
generation for low-light face detection. IEEE Transactions
on Multimedia, pages 1–1, 2021. 2
[15] Zhetong Liang, Jianrui Cai, Zisheng Cao, and Lei Zhang.
Cameranet: A two-stage framework for effective camera isp
learning. IEEE Transactions on Image Processing, 30:2248–
2262, 2021. 3
[16] Tsung-Yi Lin, Priya Goyal, Ross Girshick, Kaiming He, and
Piotr Doll´ar. Focal loss for dense object detection. In Pro-
ceedings of the IEEE international conference on computer
vision, pages 2980–2988, 2017. 5, 6, 7, 8
[17] Tsung-Yi Lin, Michael Maire, Serge Belongie, James Hays,
Pietro Perona, Deva Ramanan, Piotr Doll´ar, and C Lawrence
Zitnick. Microsoft coco: Common objects in context. In
European conference on computer vision, pages 740–755.
Springer, 2014. 1, 8
[18] Lin Liu, Xu Jia, Jianzhuang Liu, and Qi Tian. Joint demo-
saicing and denoising with self guidance. In Proceedings of
the IEEE/CVF Conference on Computer Vision and Pattern
Recognition, pages 2240–2249, 2020. 3
[19] Yuen Peng Loh and Chee Seng Chan. Getting to know low-
light images with the exclusively dark dataset.
Computer
Vision and Image Understanding, 178:30–42, 2019. 1, 2
[20] Igor Morawski, Yu-An Chen, Yu-Sheng Lin, and Win-
ston H Hsu.
Nod: Taking a closer look at detection un-
der extreme low-light conditions with night object detection
dataset. arXiv preprint arXiv:2110.10364, 2021. 2
[21] A Omid-Zohoor, D Ta, and B Murmann. Pascalraw: raw
image database for object detection, 2014. 5, 7
[22] Adam Paszke, Sam Gross, Francisco Massa, Adam Lerer,
James Bradbury, Gregory Chanan, Trevor Killeen, Zeming
Lin, Natalia Gimelshein, Luca Antiga, et al. Pytorch: An im-
perative style, high-performance deep learning library. Ad-
vances in neural information processing systems, 32, 2019.
5
[23] Guocheng Qian, Yuanhao Wang, Chao Dong, Jimmy S Ren,
Wolfgang Heidrich, Bernard Ghanem, and Jinjin Gu. Re-
thinking the pipeline of demosaicing, denoising and super-
resolution. arXiv preprint arXiv:1905.02538, 2019. 3
[24] Shaoqing Ren, Kaiming He, Ross Girshick, and Jian Sun.
Faster r-cnn: Towards real-time object detection with region
proposal networks. IEEE Transactions on Pattern Analysis
and Machine Intelligence, Jun 2017. 5, 7
[25] Maik Riechert. Raw image processing for python, a wrapper
for libraw. https://github.com/letmaik/rawpy,
2021. 6, 7
[26] Yukihiro Sasagawa and Hajime Nagahara. Yolo in the dark-
domain adaptation method for merging multiple models. In
European Conference on Computer Vision, pages 345–359.
Springer, 2020. 3, 5
[27] Eli Schwartz, Raja Giryes, and Alex M Bronstein. Deepisp:
Toward learning an end-to-end image processing pipeline.
IEEE Transactions on Image Processing, 28(2):912–923,
2018. 3
[28] Aashish Sharma and Robby T Tan. Nighttime visibility en-
hancement by increasing the dynamic range and suppression
of light effects. In Proceedings of the IEEE/CVF Conference
on Computer Vision and Pattern Recognition, pages 11977–
11986, 2021. 5

## Page 10

[29] Zhi Tian, Chunhua Shen, Hao Chen, and Tong He. Fcos:
Fully convolutional one-stage object detection.
arXiv
preprint arXiv:1904.01355, 2019. 7
[30] Wenjing Wang, Wenhan Yang, and Jiaying Liu. Hla-face:
Joint high-low adaptation for low light face detection.
In
2021 IEEE/CVF Conference on Computer Vision and Pat-
tern Recognition (CVPR), pages 16190–16199, 2021. 2, 6
[31] Wenzhu Xing and Karen Egiazarian. End-to-end learning
for joint image demosaicing, denoising and super-resolution.
In Proceedings of the IEEE/CVF Conference on Computer
Vision and Pattern Recognition, pages 3507–3516, 2021. 3
[32] Wenhan Yang, Ye Yuan, Wenqi Ren, Jiaying Liu, Wal-
ter J. Scheirer, Zhangyang Wang, Taiheng Zhang, Qiaoyong
Zhong, Di Xie, Shiliang Pu, Yuqiang Zheng, Yanyun Qu,
Yuhong Xie, Liang Chen, Zhonghao Li, Chen Hong, Hao
Jiang, Siyuan Yang, Yan Liu, Xiaochao Qu, Pengfei Wan,
Shuai Zheng, Minhui Zhong, Taiyi Su, Lingzhi He, Yan-
dong Guo, Yao Zhao, Zhenfeng Zhu, Jinxiu Liang, Jing-
wen Wang, Tianyi Chen, Yuhui Quan, Yong Xu, Bo Liu,
Xin Liu, Qi Sun, Tingyu Lin, Xiaochuan Li, Feng Lu, Lin
Gu, Shengdi Zhou, Cong Cao, Shifeng Zhang, Cheng Chi,
Chubing Zhuang, Zhen Lei, Stan Z. Li, Shizheng Wang,
Ruizhe Liu, Dong Yi, Zheming Zuo, Jianning Chi, Huan
Wang, Kai Wang, Yixiu Liu, Xingyu Gao, Zhenyu Chen,
Chang Guo, Yongzhou Li, Huicai Zhong, Jing Huang, Heng
Guo, Jianfei Yang, Wenjuan Liao, Jiangang Yang, Liguo
Zhou, Mingyue Feng, and Likun Qin.
Advancing image
understanding in poor visibility environments: A collective
benchmark study. IEEE Transactions on Image Processing,
29:5737–5752, 2020. 2
