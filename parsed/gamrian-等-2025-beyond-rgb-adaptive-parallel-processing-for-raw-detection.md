<!-- parsed from: Gamrian 等 - 2025 - Beyond RGB Adaptive Parallel Processing for RAW Object Detection.pdf -->
<!-- pages: 15 -->

## Page 1

Beyond RGB: Adaptive Parallel Processing for RAW Object Detection
Shani Gamrian1
Hila Barel1
Feiran Li1
Masakazu Yoshimura2
Daisuke Iso1
1Sony Research
2Sony Group Corporation
{shani.gamrian, hila.barel, feiran.li, masakazu.yoshimura, daisuke.iso}@sony.com
Abstract
Object detection models are typically applied to standard
RGB images processed through Image Signal Processing
(ISP) pipelines, which are designed to enhance sensor-
captured RAW images for human vision. However, these
ISP functions can lead to a loss of critical information that
may be essential in optimizing for computer vision tasks,
such as object detection. In this work, we introduce Raw
Adaptation Module (RAM), a module designed to replace
the traditional ISP, with parameters optimized specifically
for RAW object detection.
Inspired by the parallel pro-
cessing mechanisms of the human visual system, RAM de-
parts from existing learned ISP methods by applying mul-
tiple ISP functions in parallel rather than sequentially, al-
lowing for a more comprehensive capture of image features.
These processed representations are then fused in a special-
ized module, which dynamically integrates and optimizes
the information for the target task. This novel approach
not only leverages the full potential of RAW sensor data
but also enables task-specific pre-processing, resulting in
superior object detection performance. Our approach out-
performs RGB-based methods and achieves state-of-the-art
results across diverse RAW image datasets under varying
lighting conditions and dynamic ranges. Our code is avail-
able at https://github.com/SonyResearch/
RawAdaptationModule.
1. Introduction
Most computer vision tasks today are trained and evaluated
on standard RGB (sRGB) data, largely due to the popularity
of public sRGB datasets like COCO [21] and ImageNet [7].
The Image Signal Processing (ISP) pipeline, which converts
RAW sensor data into an 8-bit sRGB image, was designed
to optimize images for human vision, focusing on visual
quality enhancements. This process involves transforma-
tions including demosaicing, white balance, noise reduc-
tion, color correction, tone mapping, and sharpening, ap-
plied sequentially. While these operations improve aesthet-
ics, they also introduce irreversible information loss. For in-
Sensor
Processor 4
Processor 3
Processor 2
Processor 1
Parallel 
Processing
Fusion Module
Camera 
Lens
Primary 
Visual 
Cortex 
(V1)
Visual Processing 
Pathways
Figure 1. A simplified illustration of the human visual pathways
(left) and our parallel pipeline (right), where multiple ISP opera-
tions process the input simultaneously before fusion, inspired by
the parallel processing in the human visual system.
stance, demosaicing can blur fine patterns, noise reduction
may suppress textures, and tone mapping compresses dy-
namic range, diminishing critical details in highlights and
shadows. Furthermore, compression formats like JPEG fur-
ther increase the loss by discarding data to save space.
To mitigate these issues, recent research has explored the
use of RAW images for low-level vision tasks such as super-
resolution, deblurring, and denoising [16, 17, 20, 49, 58].
More recently, RAW data has been leveraged for high-level
tasks like object detection, classification, and segmentation
[5, 27, 51, 52, 55], as it retains full sensor information and
improves performance in challenging conditions such as
low-light and noisy environments [3, 30]. However, training
deep neural networks directly on RAW data presents chal-
lenges.
RAW pixels, particularly in high-dynamic-range
(HDR) images, are often heavily skewed toward zero, with
a sparse distribution of highlights, making it difficult for
networks to detect essential features such as edges and pat-
terns. Therefore, rather than removing the ISP entirely, we
propose replacing it with an adaptive component that pro-
cesses RAW input into a task-optimized representation.
Existing ISP pipelines, traditional and learned, follow
a sequential design, where each stage modifies the output
of the previous one. This approach can be suboptimal, as
each transformation is influenced by the cumulative effects
of earlier stages. As a result, crucial information may be
lost or altered before reaching the final stages, limiting the
object detection network’s ability to model complex inter-
actions. For example, white balance applies channel-wise
gains early in the ISP, potentially clipping near-saturated
areas and permanently losing highlight details. This limits
1
arXiv:2503.13163v2  [cs.CV]  20 Jul 2025

## Page 2

later stages, affecting final image quality and object detec-
tion. To address this, we draw inspiration from the human
visual system and propose replacing the conventional se-
quential pipeline with a learned, adaptive parallel approach.
As illustrated in Fig. 1 (left), the human retina processes
visual information through parallel pathways that extract
features like color, contrast, and fine details, which are later
integrated and further processed in the primary visual cor-
tex (V1) for higher-level interpretation [32]. Drawing inspi-
ration from this parallel processing behavior, we introduce
the Raw Adaptation Module (RAM), a novel pre-processing
module that operates directly on RAW images. Instead of
applying ISP operations sequentially, RAM processes mul-
tiple attributes in parallel and fuses them into a unified rep-
resentation, similar to the integrative role of V1.
RAM acts as a pre-processing stage, converting RAW
images into a representation fed into the backbone and de-
tector, with the entire pipeline trained end-to-end and op-
timized solely through the object detection loss. Due to
its flexible design, RAM can be integrated with any back-
bone and detector, making it highly adaptable for various
pipelines. Additionally, RAM is efficient in terms of pa-
rameters and latency, making it suitable for high and low-
computation hardware. While prior works have shown im-
provements on individual datasets with similar characteris-
tics [25, 30, 51], our work presents a more comprehensive
approach. To summarize, our main contributions are:
• We present an end-to-end RAW object detection
framework that incorporates a novel parallel ISP ap-
proach. This method integrates outputs from multi-
ple ISP functions, enabling the model to learn a task-
specific representation that optimizes detection perfor-
mance on RAW images by leveraging full sensor data.
• We achieve state-of-the-art results across seven pub-
lic RAW datasets with varying dynamic ranges (12-
bit to 24-bit) and challenging conditions, such as low-
light, diverse exposures, extreme weather, and sensor
noise. Our method outperforms sRGB data and recent
works, highlighting the potential of RAW data for vi-
sion tasks.
• We present a Shapley values analysis [45] to highlight
the modular architecture of RAM, showing the impact
of individual ISP functions on performance and under-
scoring the benefits of a parallel processing structure.
2. Related Work
2.1. Object Detection
Object detection has advanced significantly in recent years,
with approaches generally categorized into two main types:
two-stage and one-stage detectors.
Two-stage detectors,
such as Faster R-CNN [39] and Cascade R-CNN [1], first
propose regions of interest and then classify these regions,
offering high accuracy at the cost of computational com-
plexity.
In contrast, one-stage detectors like SSD [23],
RetinaNet [22], and the YOLO series [8, 37] perform de-
tection and classification simultaneously, prioritizing speed
and efficiency. Transformers, first introduced for natural
language processing [48], have revolutionized computer vi-
sion tasks, including object detection. DETR (DEtection
TRansformer) [2] introduced an encoder-decoder architec-
ture with cross-attention mechanisms, eliminating the need
for hand-designed components like non-maximum suppres-
sion (NMS). Despite the innovative approach of DETR, its
slow convergence made it less practical for common use.
Subsequent works such as DN-DETR [19] and DINO [56]
have addressed these limitations through denoising train-
ing, anchor initialization, and refined query selection. Our
proposed RAM pipeline is designed to be independent of
the object detector architecture and can be integrated with
any detector. For a comprehensive evaluation, we employ
both the convolutional-based Faster R-CNN, YOLOX and
the transformer-based DINO, showcasing the flexibility of
our approach across different detection architectures.
2.2. RAW Object Detection
RAW images have the potential to improve object detection
beyond sRGB. However, recent studies indicate that DNNs
often struggle with RAW data distribution [9, 54], leading
to decreased accuracy [25, 51, 53]. Three approaches have
been adopted to enhance RAW object detection. The first
approach incorporates ISP processing into the RAW detec-
tor via distillation. ISP Distillation [44] aligns the features
of the RAW detector with those of an sRGB detector, while
LOD [13] adds a reconstruction loss to restore clean sRGB
images from low-light RAW inputs. The second approach
tunes the hyper-parameters of ISPs to produce more recog-
nizable images for a pre-trained sRGB object detector, ad-
dressing the domain gaps caused by the difference of image
sensors used in training and inference. Evolutionary algo-
rithms [31] or gradients from a detection loss [47] are used
to tune. Recent improvements focus on controlling ISP pa-
rameters per image rather than tuning them [35, 36, 46].
The third approach trains the ISP and detector end-to-end,
optimizing both with object detection loss [6, 25, 34, 53].
DynamicISP [52] and AdaptiveISP [50] improve accuracy
by dynamically controlling ISP parameters, while GenISP
[30] and ROAD [51] generates them using a CNN.
While these approaches significantly improve accuracy
without being constrained by the sRGB format, they rely
on classical ISP piplines that apply ISP functions in series,
which can be suboptimal. In fact, we found that some ISP
functions may be harmful for certain datasets, which is why
we propose a parallel pipeline where our method receives
outputs from different functions and creates an output that
is optimized for the specific data and task.
2

## Page 3

Figure 2. Overview of our proposed end-to-end RAW object detection pipeline with RAM: The input is first reshaped into an RGGB
representation and then passed through the RPEncoder to generate a shared feature vector for multiple RPDecoders and Processors, each
optimizing and applying a specific ISP function on the input image. These outputs are fused in the Feature Fusion module to create an
optimized representation, fed into the object detector. The entire pipeline is jointly trained using the detection losses.
3. Raw Adaptation Module
3.1. Overview
Existing state-of-the-art object detectors are trained and
evaluated on sRGB images processed with ISP parameters
calibrated for human vision. Unlike traditional ISPs, which
apply fixed functions in sequence, RAM introduces a novel
approach where multiple ISP functions are applied in paral-
lel. Parallelism is a fundamental characteristic of the human
visual system, where multiple visual pathways operate si-
multaneously. This parallel processing mechanism enables
rapid scene analysis and efficient extraction of critical de-
tails. Drawing inspiration from this, RAM applies multiple
ISP functions independently to the RAW image, preserving
more information and enabling richer feature combinations.
It dynamically selects and weighs the most relevant features
for each image, discarding unnecessary or potentially harm-
ful functions. This ensures that only task-optimized trans-
formations contribute to the performance.
Our pipeline begins by converting Bayer pattern RAW
images into an RGGB-stacked format. The input is then
fed into RAM, which produces a processed image tailored
to the input data while maintaining the same spatial dimen-
sions. This processed image is then passed to the backbone
and object detector, which performs detection on the opti-
mized input representation. The following sections provide
an overview of the core components of our architecture.
3.2. Module Design
Our approach is designed to adaptively optimize the input
representation for object detection, refining ISP parameters
and fusing relevant features into a unified output, as illus-
trated in Fig. 2. The module consists of two main compo-
nents: Adaptive ISP Parameterization and Feature Fusion.
3.2.1. Adaptive ISP Parameterization
The Adaptive ISP Parameterization component of RAM is
responsible for predicting and applying the ISP parameters
adaptively. RAM employs a Raw Parameter Encoder (RPE)
and multiple Raw Parameter Decoders (RPD). The RPE is a
convolutional-based encoder that takes the RAW input im-
age and generates a feature vector. The RPD is an MLP
decoder that takes the feature vector and predicts the corre-
sponding ISP function parameters.
In the RAM architecture, a single RPE is applied to the
RAW input image, and the resulting feature vector is shared
among separate RPDs for each ISP function. This approach
is motivated by the observation that many ISP functions can
benefit from similar input features, making it unnecessary
to extract separate feature vectors for each function. Each
processor then applies the corresponding ISP function to
the input image in parallel using the predicted parameters.
This parallel architecture is crucial not only for efficiency
but also for ensuring that all potential features are available
to the subsequent Feature Fusion module.
The ISP functions incorporated into RAM are selected
based on their relevance to our datasets.
These include
gamma correction, brightness adjustment, color correction,
and white balancing.
Gamma correction, used for tone mapping, adjusts the
input image X as follows:
Xgamma = X RPD(RPE(X);θgamma)
(1)
which is particularly important for high-dynamic range
3

## Page 4

datasets. Additionally, brightness adjustment is applied by
adding a predicted offset to the input image:
Xbrightness = X + RPD(RPE(X); θbrightness)
(2)
The color correction matrix (CCM) modifies the input
RGB channels by multiplying a learned 3 × 3 matrix:
Xccm =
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
·


R
G
B


(3)
where
the
matrix
elements
cij
are
generated
by
RPD(RPE(X); θccm).
For white balance (WB), learned gains for the R, G, and
B channels are applied:
Xwb =


αR
αG
αB

⊙


R
G
B


(4)
where
the
gains
α
are
generated
using
RPD(RPE(X); θwb) in a similar way.
3.2.2. Feature Fusion
To fuse the information from the various processed inputs,
the RAM architecture employs a reverse-hourglass design.
Initially, all processed inputs are concatenated into a single
multi-channel input:
Xfused = [Xgamma, Xbrightness, Xccm, Xwb]
(5)
The input is then passed to the Feature Fusion module,
where a reverse-hourglass architecture combines informa-
tion from different inputs to generate a unified, optimized
3-channel representation with the same spatial dimensions
as the original input. The structure features a wider middle
layer that emphasizes feature richness, enabling the model
to capture both detailed and contextual information before
narrowing back down, resulting in an optimized represen-
tation that retains critical features. This module selectively
emphasizes relevant features for object detection, filtering
out less useful or irrelevant ones.
Typical object detection methods use mean-std normal-
ization to standardize data and improve convergence. How-
ever, due to the dynamic nature of RAM, we cannot pre-
compute the mean and standard deviation (std) for the data.
Therefore, we apply batch normalization [14] after the Fea-
ture Fusion step instead, allowing the model to learn appro-
priate normalization parameters during training. The nor-
malized output is then fed as input to the subsequent ob-
ject detection model, agnostic to the specific architecture or
backbone.
Incorporating RAM into object detection enables a
pipeline that utilizes end-to-end optimization of ISP param-
eters and detection algorithms, creating a task-specific in-
put representation. This approach enhances performance
while improving efficiency through shared feature encod-
ings, resulting in a more adaptable system that challenges
traditional RAW-to-RGB pipelines.
Further details on the model architecture are available in
the supplementary material.
4. Experiments
4.1. Datasets
To establish the superiority of RAM over traditional ISP
(sRGB) and other state-of-the-art methods, we conduct ex-
tensive experiments across various RAW object detection
datasets.
ROD: The ROD dataset [51] consists of 24-bit HDR
RAW images captured during both day and night driving
scenes. The dataset provides 4,053 daytime images (ROD-
Day) and 12,036 nighttime images (ROD-Night), with an-
notations for five object classes: tram, car, truck, cyclist,
and pedestrian.
NOD: The NOD dataset [29] includes 14-bit RAW out-
door images taken under low-light conditions. It includes
7,200 images, with 3,200 captured by the Sony RX100 VII
(NOD-Sony) and 4,000 by the Nikon D750 (NOD-Nikon).
The dataset is annotated with bounding boxes for 46,000
instances of people, bicycle, and car classes.
LOD: The LOD dataset [13] contains 2,230 14-bit low-
light RAW images categorized into eight object classes.
This dataset is designed for detecting multiple categories
of objects in low-light indoor and outdoor environments. It
includes long (LOD-Normal) and short (LOD-Dark) expo-
sure images of the same scenes. The object classes are: car,
motorcycle, bicycle, chair, dining table, bottle, TV, and bus.
PASCALRAW: The PASCALRAW dataset [33] con-
sists of 4,259 daylight 12-bit RAW images, all captured us-
ing a Nikon D3200 DSLR camera in daylight conditions
across Palo Alto and San Francisco. The dataset includes
annotations for instances of person, bicycle, and car.
4.2. Implementation Details
Due to resource constraints and the need for faster train-
ing and evaluation, we downsampled all dataset inputs to
a height of 400 pixels. For the state-of-the-art comparison
experiments, we employed the two-stage Faster R-CNN de-
tector [38] with ResNet18 [11] as the backbone, chosen for
its effectiveness on smaller datasets. In contrast, for experi-
ments involving weather conditions and noisy data based on
larger datasets, we used the one-stage DINO detector [57]
with ResNet50 backbone. Our implementation is based on
MMDetection [4], and all models are trained from scratch
and evaluated on NVIDIA H100 GPU. Additional details on
the experimental settings can be found in the supplementary
material.
4

## Page 5

Table 1. Quantitative results and comparisons with state-of-the-art methods across different RAW object detection datasets. Results are
reported using mean Average Precision (mAP) and mAP at 50% IoU (mAP50). The highest result is highlighted in bold, while the second-
highest is marked with an underline.
Method
LOD-Dark
LOD-Normal
ROD-Day
ROD-Night
NOD-Nikon
NOD-Sony
PASCALRAW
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
mAP
mAP50
mAP
mAP50
RAW
28.5
50.8
32.7
53.8
21.4
35.7
30.4
52.1
26.4
50.3
28.7
54.2
61.5
90.0
sRGB
28.7
51.2
34.5
57.0
24.5
40.1
38.9
62.8
27.4
52.1
28.6
53.7
64.3
92.0
Log RGB [27]
32.2
54.7
35.7
57.6
23.8
39.0
39.5
63.8
28.4
52.8
27.5
51.6
64.1
91.5
YOLA [12]
32.3
55.4
38.1
60.9
26.8
42.9
42.1
66.2
28.6
52.9
29.8
55.6
66.2
92.6
FeatEnHancer [10]
32.2
55.1
37.5
59.9
27.0
43.7
42.6
66.8
28.9
53.3
30.2
55.7
66.5
92.7
Gamma [25]
31.5
54.1
36.3
58.7
24.5
39.8
39.6
64.0
28.0
53.0
29.0
54.0
65.0
91.9
DynamicISP [52]
32.0
56.1
37.0
60.4
25.8
42.3
41.4
65.6
30.1
54.2
30.3
55.8
62.7
91.2
IA-ISPNet [24]
32.3
54.9
36.3
58.2
25.7
41.7
40.4
64.3
27.0
52.1
28.1
53.4
64.7
91.5
GenISP [29]
32.6
55.1
38.1
60.1
24.8
39.9
40.2
64.2
29.8
54.6
30.7
55.7
64.8
91.8
RAOD [51]
32.3
54.8
36.5
58.0
26.2
42.9
40.6
64.7
28.9
53.8
29.1
54.2
65.3
90.9
RAM (Ours)
34.9
57.6
40.1
61.6
28.3
45.1
44.5
69.0
31.0
56.3
32.4
59.1
66.8
92.6
Table 2. Comparison of Model Size, Inference Time (measured on
NVIDIA H100 GPU), and mAP on the ROD-Night dataset. ‘Base-
line’ represents the reference model, with values indicating the ad-
ditional time cost and parameters introduced by each method.
Method
Params (M)
Inference Time (ms)
mAP
RAW (ResNet18)
Baseline (12.3)
Baseline (35.8)
30.4
RAW (ResNet50)
+12.47
+2.33
34.7
sRGB (ResNet18)
-
-
38.9
YOLA
+0.03
+1.43
42.1
FeatEnHancer
+0.53
+2.25
42.6
Gamma
-
-
39.6
DynamicISP
+1.46
+1.3
41.4
IA-ISPNet
+0.63
+1.1
40.4
GenISP
+0.57
+0.86
40.2
RAOD
+0.28
+1.22
40.6
RAM (Ours)
+0.54
+1.05
44.5
RAM-T (Ours)
+0.2
+1.01
44.2
4.3. Comparisons with State-of-the-Art Methods
We use RawPy [41], a widely used open-source ISP
pipeline, to convert RAW inputs into sRGB images. Re-
cent methods enhance sRGB for object detection: LogRGB
[27] pre-processes RGB data using logarithmic transforma-
tion, while YOLA [12] and FeatEnHancer [10] improve fea-
ture representation in low light. As shown in Tab. 1, while
FeatEnHancer leads among sRGB-based methods, RAM
surpasses it by +1.9% mAP on ROD-Night and +2.7% on
LOD-Dark, while also achieving highest mAP results on
the other datasets. These results demonstrate the ability of
RAM to replace conventional ISP with a learned alterna-
tive that preserves information while surpassing advanced
sRGB image enhancement methods.
We compare RAM against several methods that optimize
ISP parameters using object detection loss, including ap-
proaches that learn and apply static or dynamic ISP param-
eters across datasets including Gamma [25], which applies
a single parameter transformation across the entire dataset,
and DynamicISP [52], which dynamically adjusts ISP pa-
rameters. RAM outperforming them by +3.8% and +3.1%
mAP on LOD-Normal, and +1.8% and +4.1% on PASCAL-
RAW. To further highlight the advantages of RAM over ex-
isting methods, we focus on its performance on the datasets
where methods like GenISP [29] and RAOD [51] were in-
troduced. These methods, along with IA-ISPNet [24], are
the most similar to RAM, as they are also DNN-based ap-
proaches optimizing pre-processing modules on RAW data
for object detection. While GenISP, optimized for the NOD
dataset, achieves solid results on low-light images, RAM
surpasses it by +1.2% on NOD-Nikon and +1.7% on NOD-
Sony, demonstrating stronger handling of the challenges
posed by low-light conditions. Similarly, RAOD, tailored
for the ROD dataset, performs well on ROD-Night and
ROD-Day, but RAM improves mAP by +3.9% and +2.1%,
respectively, showcasing a stronger ability to manage HDR
RAW data.
These comparisons emphasize RAM’s clear
advantage in both difficult scenarios and on the specific
datasets where these methods were originally developed.
To illustrate these results, we present qualitative detection
examples in Fig. 4.
Evaluating RAM with Frozen Detector.
In many
cases, RAW image datasets are too small to train large
object detectors effectively. A common practice is to uti-
lize a large pre-trained detector trained on a more extensive
dataset. While our method is designed for an end-to-end op-
timization, we acknowledge that this approach is not always
feasible due to the limited size of available RAW datasets.
In Table 3, we evaluate our method using a large YOLOX
detector [8] pre-trained on the COCO dataset [21]. Follow-
ing the practice used in recent methods like AdaptiveISP
[50], which optimize ISP parameters using RL, and GenISP
[30], we freeze both the backbone and the detector, train-
ing only the pre-processing stage. As the results demon-
strate, RAM adapts most effectively to the pre-trained fea-
5

## Page 6

Table 3. Frozen YOLOX-X with training applied only to the pre-
processing stage on LOD-Dark and NOD-Sony.
Method
LOD-Dark
NOD-Sony
Params (M)
Inference
Time (ms)
mAP
mAP50
mAP
mAP50
sRGB
37.9
52.8
24.4
42.4
-
-
AdaptiveISP [50]
47.9
64.8
27.2
48.0
17.35
7.35
GenISP [30]
49.5
66.2
27.8
47.7
0.57
0.86
RAOD [51]
43.1
58.6
27.4
47.2
0.28
1.22
RAM (Ours)
50.8
66.8
29.6
51.5
0.54
1.05
tures compared to other approaches, despite the detector be-
ing originally trained on sRGB data rather than RAW.
4.4. Ablation Studies
Efficiency Analysis. We show in Tab. 2 that the per-
formance improvement of RAM cannot be attributed solely
to the increase in model parameters, as demonstrated by
the comparison between ResNet18 and ResNet50. While
ResNet50 introduces significantly more parameters and
higher latency, the performance gain is marginal compared
to the boost achieved by RAM, underscoring the effec-
tiveness of the selected architecture. Additionally, we in-
troduce RAM-T (Tiny), an even smaller version of RAM
with a reduced number of parameters while maintaining
the same architecture (for more details, see supplementary
material). Despite having less than half the parameters of
RAM, RAM-T achieves performance remarkably close to
the full module. This proximity in performance despite the
smaller model size highlights that the success of the module
comes from its architecture and optimization strategy, mak-
ing RAM-T an excellent choice for resource-constrained
applications where memory and efficiency are critical.
Sequential vs Parallel. To demonstrate the advantages
of our parallel pipeline over a sequential approach, we im-
plement a sequential version that applies the same ISP func-
tions used in RAM. Specifically, we apply separate RPE
and RPD modules to each ISP function, as RPE sharing is
not feasible in a sequential setup. The functions are ap-
plied in the following order—first white balance, followed
by color correction, gamma correction (acting as tone map-
ping), and finally brightness adjustment. This final output
is then passed to the backbone and detector, and the entire
pipeline is trained end-to-end from scratch in an adaptive
manner, similar to RAM. We compare these approaches on
LOD datasets, where the parallel pipeline achieves signifi-
cant mAP improvements over sequential across LOD-Dark
and LOD-Normal, as shown in Tab. 4. This is accomplished
with lower inference time and fewer parameters than the se-
quential approach, which requires multiple RPEs.
4.5. Robust Object Detection in Challenging Con-
ditions
Beyond object detection in normal conditions, RAW im-
ages demonstrate significant advantages in challenging en-
Table 4. Comparison of sequential and parallel pipelines on LOD-
Dark and LOD-Normal datasets.
Method
LOD-Dark
LOD-Normal
Params (M)
Inference
Time (ms)
mAP
mAP50
mAP
mAP50
Sequential
29.9
52.0
35.1
56.8
1.06
1.38
Parallel
35.2
58.4
40.1
61.4
0.54
1.05
(a) Rain
(b) Snow
(c) Fog
(d) Mild
(e) Medium
(f) Strong
Figure 3. Illustration of our synthesized data on the ROD-Night
dataset, demonstrating images with synthesized weather condi-
tions in (a)-(c) and synthesized noise in (d)-(f).
vironments such as low-light, high-noise scenarios, and ad-
verse weather. Their higher bit depth and richer informa-
tion content provide a superior signal-to-noise ratio (SNR)
compared to sRGB, which undergoes aggressive processing
that can discard crucial details. To validate this, we simu-
late degraded images and evaluate detection performance,
showing that while sRGB struggles with limited processed
data, RAW retains crucial information. Combined with the
adaptability nature of RAM, our approach ensures robust
object detection in adverse environments.
4.5.1. Low-light Object Detection in Noisy Environments
We apply the state-of-the-art LED denoising algorithm [15]
to the RAW night images from ROD [51] for low-light noise
synthesis and denoising. For each image, we synthesize
three noise severity levels (Mild, Medium, and Strong) by
setting the ratio parameter defined in LED to 100, 200, and
300, respectively. The resulting images are used for the
noisy experiments. After synthesis, we use LED to denoise
the noisy RAW images. These denoised RAW images are
then given as inputs for the denoised experiments. Illustra-
tive examples of the noisy images can be found in Fig. 3.
The results in Tab. 5 provide a detailed comparison of
object detection performance on noisy and denoised data
across three different noise levels—Mild, Medium, and
Strong—for RAW, sRGB, and RAM pre-processing. RAM
consistently outperforms both RAW and sRGB, demon-
strating its superior ability to handle noise in both noisy and
denoised scenarios. In many cases, RAM even manages to
achieve better detection results on noisy data than sRGB
does on denoised data. This highlights how well RAM can
mitigate the effects of noise without the need for explicit
6

## Page 7

ROD-Night
NOD-Sony
LOD-Normal
PASCALRAW
RAW
sRGB
GenISP
RAOD
RAM (Ours)
GT
Figure 4. Qualitative comparison of object detection results across four datasets (rows) and five approaches (columns) compared against
ground truth (GT). Predictions with confidence scores above 0.5 are shown, illustrating the robustness of our approach in challenging
conditions, such as occluded objects at night, transparent bottles, and small pedestrians in shadows. We display the input images after the
pre-processing stage for each method.
Table 5. Comparison of results across RAW, sRGB, and RAM
under Noisy and Denoised data for various noise levels (Mild,
Medium, Strong). The results are reported using mAP and mAPs
(small).
Mild
Medium
Strong
Method
Data
mAP
mAPs
mAP
mAPs
mAP
mAPs
RAW
Noisy
44.4
29.6
42.2
29.0
40.2
27.4
Denoised
47.5
32.2
44.9
31.0
43.4
30.2
sRGB
Noisy
44.5
29.2
41.0
26.6
38.9
24.8
Denoised
47.6
32.7
44.9
31.0
42.3
28.7
RAM
Noisy
49.1
36.1
45.1
32.6
42.4
30.5
Denoised
52.0
39.1
48.5
35.7
45.7
33.4
denoising, effectively adapting to the noisy inputs and still
maximizing object detection performance.
The best results are, as expected, on denoised data, show-
ing that reducing noise enhances detection accuracy. As
noise levels increase, RAW outperforms sRGB, especially
in the Medium and Strong noise settings. Traditional ISP
operations often lose information or emphasize noise in
noisy images, whereas RAW retains more details, allow-
ing for better noise handling. While RAM demonstrates
enhanced performance in detecting all object sizes, the im-
provement is most notable in the detection of small objects,
as shown by mAPs. This significant performance gap il-
lustrates the effectiveness of RAM in maintaining accuracy
under challenging real-world conditions, where noise and
the details of small objects can critically impact results.
4.5.2. Handling Difficult Weather Conditions
In this section, we highlight the ability of the RAM pre-
processing module to outperform sRGB in handling chal-
lenging weather conditions.
To test its robustness under
such dynamic conditions, we employ the ROD dataset [51]
and synthesize foggy, rainy, and snowy weather conditions
using the ImageCorruption Python library [28], with pa-
rameters adjusted for RAW images. Examples of these im-
ages are presented in Fig. 3. All experiments were con-
ducted using a DINO detector with ResNet50 as the back-
bone, trained from scratch on each specific weather dataset.
As shown in Tab. 6, the results consistently demon-
strate the superior performance of RAM across all weather
conditions.
While the clean dataset provides a base-
line, RAW performance drops by 6.6% to 9.9% in ad-
verse weather, whereas sRGB experiences an even larger
decline—particularly in snow, with a decrease of up to
13.6%. In contrast, RAM remains remarkably stable, with
only a marginal performance drop of 2.5% to 3.5%, un-
derscoring its robustness. This shows that traditional ISP
pipelines are highly sensitive to changes in environmen-
tal conditions, particularly when dealing with snow, where
the model struggles to maintain accuracy. RAM, however,
adapts its parameters based on the input, delivering con-
sistently higher accuracy regardless of the weather. These
findings highlight the need for adaptive pre-processing like
RAM in dynamic conditions where traditional pipelines fail
to generalize effectively.
7

## Page 8

(a) LOD-Dark
(b) LOD-Normal
(c) NOD-Sony
(d) ROD-Day
(e) ROD-Night
Figure 5. Shapley values analysis showing the importance of each component within the parallel RAM mechanism across different datasets.
Blue bars represent ISP functions with reduced performance when a component is removed, while red bars indicate improved performance.
Gray bars represent general RAM components.
Table 6. Comparison of RAW, sRGB, and RAM across different
synthetic weather conditions on ROD-Night dataset.
Data Type
Clean
Rain
Snow
Fog
mAP
mAP50
mAP
mAP50
mAP
mAP50
mAP
mAP50
RAW
49.6
79.3
43.0
72.8
39.7
68.1
42.9
73.3
sRGB
51.0
80.8
45.1
75.4
37.4
64.8
41.0
72.2
RAM
56.6
85.1
53.1
82.8
53.2
82.4
54.1
83.2
4.6. Shapley Values Analysis
Shapley values [45], based on cooperative game theory, pro-
vide a measure of each player contribution by averaging the
marginal impact of removing that player. In this analysis,
we use Shapley values to evaluate the importance of each
element within RAM, with the contribution scores derived
from the mAP of the object detector.
Let:
• mAPbase be the mAP score without RAM.
• mAPfull be the mAP score with all RAM components.
• mAP−i be the mAP score with component i removed.
The Shapley value ϕi for component i is:
ϕi =
 
mAPfull −mAP−i
Pn
j=1(mAPfull −mAP−j)
!
· (mAPfull −mAPbase)
The results, illustrated in Fig. 5, show significant insights
into how different components impact performance across
various datasets. In both LOD datasets, gamma correction
and white balance are important components.
However,
while brightness proves beneficial in the LOD-Dark dataset
with short exposure, it has no effect in the LOD-Normal
long exposure version, where sufficient exposure already
supports visibility. Gamma correction is particularly effec-
tive for the ROD datasets, reflecting its role in tone mapping
for HDR images. Its significance is more pronounced in
ROD-Night compared to ROD-Day, where the low light lev-
els in night images benefit more from gamma adjustment.
In the case of ROD-Day, brightness adjustments help man-
age varying light levels in HDR scenes, improving visibil-
ity in shadowed areas. Finally, For the NOD-Sony dataset,
the overall improvement is due to the combined effect of
all functions along with Feature Fusion module, rather than
any single component.
The Feature Fusion module emerges as the most crucial
component, as evidenced by its performance impact when
replaced with a single-layer convolution. This underscores
its role in integrating information from other components
to optimize detection. Normalization, which typically im-
proves detection by balancing pixel intensity distributions,
has a smaller impact compared to other components.
Overall, the Shapley value analysis demonstrates the
varying importance of each component depending on the
characteristics of each dataset, highlighting how specific
functions are tailored to enhance object detection perfor-
mance under different conditions.
5. Distribution Analysis
In Fig. 6, we present the histograms of three data types:
RAW sensor data, sRGB, and the output of our pre-
processing method on multiple datasets. Observing these
distributions, we note that RAW data tends to cluster near
zero, making it less effective for DNN-based learning and
limiting the ability of the network to extract meaningful fea-
tures [51, 54]. sRGB data provides a distribution that is bet-
ter suited for DNN input, as the ISP processing stretches
the histogram and redistributes pixel intensities across the
available range by enhancing the darker pixels and increas-
ing global contrast. However, this processing often leads to
information loss and reduced dynamic range. An example
of this information loss can be seen in the histograms (col-
umn b of Fig. 6), where pixel values cluster near saturation,
leading to clipping. On the other hand, we observed that
the pixel distribution produced by RAM resembles a nor-
mal distribution, centered around zero—a behavior that has
been discussed and shown experimentally [14, 18, 40, 43]
to better support the ability of the network to learn and con-
verge efficiently during training. This behavior arises as
a byproduct of the complex, learned transformation per-
formed by RAM, which go beyond simple normalization
methods, such as scaling and shifting.
8

## Page 9

ROD-Day
LOD-Normal
NOD-Nikon
(a) RAW
(b) sRGB
(c) RAM (ours)
Figure 6. Example histograms of R, G, and B channels for RAW,
sRGB, and RAM outputs. The top row shows results for ROD-
Day dataset (24-bit), the middle for LOD-Normal (14-bit), and the
bottom row shows results for NOD-Nikon dataset (14-bit). The
RAW and sRGB data are divided by the maximum pixel value for
visualization. The RAM pre-processing method produces a distri-
bution resembling a normal distribution, centered around zero.
6. Conclusions
In this work, we introduced the Raw Adaptation Module
(RAM), a novel RAW image pre-processing module for ob-
ject detection. Inspired by the parallel processing mecha-
nism of the human visual system, our model architecture
employs parallel ISP functions to dynamically select only
the necessary features to enhance detection performance
while maintaining efficiency.
Through extensive evaluations, we demonstrated that
RAM consistently outperforms state-of-the-art methods by
a wide margin. Our findings emphasize that RAW data,
when processed with our approach, offers significant ad-
vantages over sRGB images, especially for edge devices
and applications with access to full sensor data. While our
study focused on object detection, we believe RAM holds
substantial potential to improve a wide range of vision tasks,
surpassing conventional sRGB data in various applications.
Its efficiency and compatibility with different architectures
make it a practical choice for both research and deployment,
particularly in resource-limited environments.
References
[1] Zhaowei Cai and Nuno Vasconcelos. Cascade r-cnn: Delv-
ing into high quality object detection. 2018 IEEE/CVF Con-
ference on Computer Vision and Pattern Recognition, pages
6154–6162, 2017. 2
[2] Nicolas Carion, Francisco Massa, Gabriel Synnaeve, Nicolas
Usunier, Alexander Kirillov, and Sergey Zagoruyko. End-to-
end object detection with transformers. In Computer Vision –
ECCV 2020: 16th European Conference, Glasgow, UK, Au-
gust 23–28, 2020, Proceedings, Part I, page 213–229, Berlin,
Heidelberg, 2020. Springer-Verlag. 2
[3] Hongyang Chen, Hung-Shuo Tai, and Kaisheng Ma. Guid-
ing a harsh-environments robust detector via raw data char-
acteristic mining. Proceedings of the AAAI Conference on
Artificial Intelligence, 38(2):1063–1071, 2024. 1
[4] Kai Chen, Jiaqi Wang, Jiangmiao Pang, Yuhang Cao, Yu
Xiong, Xiaoxiao Li, Shuyang Sun, Wansen Feng, Ziwei
Liu, Jiarui Xu, Zheng Zhang, Dazhi Cheng, Chenchen Zhu,
Tianheng Cheng, Qijie Zhao, Buyu Li, Xin Lu, Rui Zhu,
Yue Wu, Jifeng Dai, Jingdong Wang, Jianping Shi, Wanli
Ouyang, Chen Change Loy, and Dahua Lin.
Mmdetec-
tion: Open mmlab detection toolbox and benchmark. CoRR,
abs/1906.07155, 2019. 4
[5] Linwei Chen, Ying Fu, Kaixuan Wei, Dezhi Zheng, and Fe-
lix Heide. Instance segmentation in the dark. International
Journal of Computer Vision, 131(8):2198–2218, 2023. 1
[6] Ziteng Cui and Tatsuya Harada. Raw-adapter: Adapting pre-
trained visual model to camera raw images. In European
Conference on Computer Vision, pages 37–56. Springer,
2025. 2
[7] Jia Deng, Wei Dong, Richard Socher, Li-Jia Li, Kai Li,
and Li Fei-Fei. Imagenet: A large-scale hierarchical image
database. In 2009 IEEE conference on computer vision and
pattern recognition, pages 248–255. Ieee, 2009. 1
[8] Z Ge. Yolox: Exceeding yolo series in 2021. arXiv preprint
arXiv:2107.08430, 2021. 2, 5
[9] Patrick Hansen, Alexey Vilkin, Yury Krustalev, James Im-
ber, Dumidu Talagala, David Hanwell, Matthew Mattina,
and Paul N Whatmough. Isp4ml: The role of image sig-
nal processing in efficient deep learning vision systems. In
2020 25th International Conference on Pattern Recognition
(ICPR), pages 2438–2445. IEEE, 2021. 2
[10] Khurram Azeem Hashmi, Goutham Kallempudi, Didier
Stricker, and Muhammad Zeshan Afzal. Featenhancer: En-
hancing hierarchical features for object detection and beyond
under low-light vision.
In Proceedings of the IEEE/CVF
International Conference on Computer Vision, pages 6725–
6735, 2023. 5
[11] Kaiming He, Xiangyu Zhang, Shaoqing Ren, and Jian
Sun. Deep residual learning for image recognition. CoRR,
abs/1512.03385, 2015. 4
[12] Mingbo Hong, Shen Cheng, Haibin Huang, Haoqiang Fan,
and Shuaicheng Liu. You only look around: Learning illumi-
nation invariant feature for low-light object detection. arXiv
preprint arXiv:2410.18398, 2024. 5
[13] Yang Hong, Kaixuan Wei, Linwei Chen, and Ying Fu. Craft-
ing object detection in very low light. In BMVC, 2021. 2,
4
[14] Sergey Ioffe. Batch normalization: Accelerating deep net-
work training by reducing internal covariate shift.
arXiv
preprint arXiv:1502.03167, 2015. 4, 8
[15] Xin Jin, Jia-Wen Xiao, Ling-Hao Han, Chunle Guo, Ruixun
Zhang, Xialei Liu, and Chongyi Li. Lighting every darkness
in two pairs: A calibration-free pipeline for raw denoising.
In ICCV, pages 13275–13284, 2023. 6, 3
9

## Page 10

[16] Tom´aˇs Kerepeck`y and Filip ˇSroubek. D3net: Joint demo-
saicking, deblurring and deringing. In 2020 25th Interna-
tional Conference on Pattern Recognition (ICPR), pages 1–
8. IEEE, 2021. 1
[17] Bruno Lecouat, Thomas Eboli, Jean Ponce, and Julien
Mairal. High dynamic range and super-resolution from raw
image bursts. arXiv preprint arXiv:2207.14671, 2022. 1
[18] Jimmy Lei Ba, Jamie Ryan Kiros, and Geoffrey E Hinton.
Layer normalization.
ArXiv e-prints, pages arXiv–1607,
2016. 8
[19] Feng Li, Hao Zhang, Shilong Liu, Jian Guo, Lionel M Ni,
and Lei Zhang. Dn-detr: Accelerate detr training by intro-
ducing query denoising. In Proceedings of the IEEE/CVF
Conference on Computer Vision and Pattern Recognition,
pages 13619–13627, 2022. 2
[20] Chih-Hung Liang, Yu-An Chen, Yueh-Cheng Liu, and Win-
ston H Hsu. Raw image deblurring. IEEE Transactions on
Multimedia, 24:61–72, 2020. 1
[21] Tsung-Yi Lin, Michael Maire, Serge Belongie, James Hays,
Pietro Perona, Deva Ramanan, Piotr Doll´ar, and C Lawrence
Zitnick. Microsoft coco: Common objects in context. In
Computer Vision–ECCV 2014: 13th European Conference,
Zurich, Switzerland, September 6-12, 2014, Proceedings,
Part V 13, pages 740–755. Springer, 2014. 1, 5
[22] Tsung-Yi Lin, Priya Goyal, Ross Girshick, Kaiming He, and
Piotr Doll´ar. Focal loss for dense object detection. In 2017
IEEE International Conference on Computer Vision (ICCV),
pages 2999–3007, 2017. 2
[23] Wei Liu, Dragomir Anguelov, Dumitru Erhan, Christian
Szegedy, Scott Reed, Cheng-Yang Fu, and Alexander C.
Berg.
Ssd: Single shot multibox detector.
In Computer
Vision – ECCV 2016, pages 21–37, Cham, 2016. Springer
International Publishing. 2
[24] Wenyu Liu, Gaofeng Ren, Runsheng Yu, Shi Guo, Jianke
Zhu, and Lei Zhang. Image-adaptive yolo for object detec-
tion in adverse weather conditions. In Proceedings of the
AAAI conference on artificial intelligence, pages 1792–1800,
2022. 5
[25] William Ljungbergh, Joakim Johnander, Christoffer Peters-
son, and Michael Felsberg. Raw or cooked? object detection
on raw images. In Image Analysis: 22nd Scandinavian Con-
ference, SCIA 2023, Sirkka, Finland, April 18–21, 2023, Pro-
ceedings, Part I., page 374–385, Berlin, Heidelberg, 2023.
Springer-Verlag. 2, 5
[26] Ilya Loshchilov and Frank Hutter.
Decoupled weight de-
cay regularization. In International Conference on Learning
Representations, 2017. 1
[27] Bruce A Maxwell, Sumegha Singhania, Avnish Patel, Rahul
Kumar, Heather Fryling, Sihan Li, Haonan Sun, Ping He,
and Zewen Li. Logarithmic lenses: Exploring log rgb data
for image classification. In Proceedings of the IEEE/CVF
Conference on Computer Vision and Pattern Recognition,
pages 17470–17479, 2024. 1, 5
[28] Claudio Michaelis, Benjamin Mitzkus, Robert Geirhos,
Evgenia Rusak, Oliver Bringmann, Alexander S. Ecker,
Matthias Bethge, and Wieland Brendel. Benchmarking ro-
bustness in object detection: Autonomous driving when win-
ter is coming. arXiv preprint arXiv:1907.07484, 2019. 7
[29] Igor Morawski, Yu-An Chen, Yu-Sheng Lin, Shusil Dangi,
Kai He, and Winston H. Hsu. Genisp: Neural isp for low-
light machine cognition. In CVPR Workshops, pages 629–
638. IEEE, 2022. 4, 5
[30] Igor Morawski, Yu-An Chen, Yu-Sheng Lin, Shusil Dangi,
Kai He, and Winston H Hsu. Genisp: Neural isp for low-light
machine cognition. In Proceedings of the IEEE/CVF Con-
ference on Computer Vision and Pattern Recognition, pages
630–639, 2022. 1, 2, 5, 6
[31] Ali Mosleh, Avinash Sharma, Emmanuel Onzon, Fahim
Mannan, Nicolas Robidoux, and Felix Heide. Hardware-in-
the-loop end-to-end optimization of camera image process-
ing pipelines. In Proceedings of the IEEE/CVF Conference
on Computer Vision and Pattern Recognition, pages 7529–
7538, 2020. 2
[32] Jonathan J Nassi and Edward M Callaway. Parallel process-
ing strategies of the primate visual system. Nature reviews
neuroscience, 10(5):360–372, 2009. 2
[33] Alex Omid-Zohoor, David Ta, and Boris Murmann.
Pas-
calraw: raw image database for object detection. Stanford
Digital Repository, 2014. 4
[34] Emmanuel Onzon, Fahim Mannan, and Felix Heide. Neu-
ral auto-exposure for high-dynamic range object detection.
In Proceedings of the IEEE/CVF conference on computer vi-
sion and pattern recognition, pages 7710–7720, 2021. 2
[35] Haina Qin, Longfei Han, Juan Wang, Congxuan Zhang, Yan-
wei Li, Bing Li, and Weiming Hu. Attention-aware learning
for hyperparameter prediction in image processing pipelines.
In European Conference on Computer Vision, pages 271–
287. Springer, 2022. 2
[36] Haina Qin, Longfei Han, Weihua Xiong, Juan Wang, Wen-
tao Ma, Bing Li, and Weiming Hu.
Learning to exploit
the sequence-specific prior knowledge for image processing
pipelines optimization.
In Proceedings of the IEEE/CVF
Conference on Computer Vision and Pattern Recognition,
pages 22314–22323, 2023. 2
[37] Joseph Redmon, Santosh Divvala, Ross Girshick, and Ali
Farhadi. You only look once: Unified, real-time object de-
tection. In 2016 IEEE Conference on Computer Vision and
Pattern Recognition (CVPR), pages 779–788, 2016. 2
[38] Shaoqing Ren, Kaiming He, Ross B. Girshick, and Jian Sun.
Faster R-CNN: towards real-time object detection with re-
gion proposal networks. CoRR, abs/1506.01497, 2015. 4
[39] Shaoqing Ren, Kaiming He, Ross B. Girshick, and Jian Sun.
Faster r-cnn: Towards real-time object detection with region
proposal networks. In NIPS, pages 91–99, 2015. 2
[40] Danilo Rezende and Shakir Mohamed. Variational inference
with normalizing flows. In International conference on ma-
chine learning, pages 1530–1538. PMLR, 2015. 8
[41] Maik Riechert. Raw image processing for python, a wrapper
for libraw. https://github.com/letmaik/rawpy,
2021. 5
[42] Sebastian Ruder. An overview of gradient descent optimiza-
tion algorithms. arXiv preprint arXiv:1609.04747, 2016. 1
[43] Tim Salimans and Durk P Kingma. Weight normalization:
A simple reparameterization to accelerate training of deep
neural networks. Advances in neural information processing
systems, 29, 2016. 8
10

## Page 11

[44] Eli Schwartz, Alex M Bronstein, and Raja Giryes. Isp dis-
tillation. IEEE Open Journal of Signal Processing, 4:12–20,
2023. 2
[45] L. S. Shapley, K. J. ARROW, E. W. BARANKIN, D.
BLACKWELL, R. BOTT, N. DALKEY, M. DRESHER, D.
GALE, D. B. GILLIES, I. GLICKSBERG, O. GROSS, S.
KARLIN, H. W. KUHN, J. P. MAYBERRY, J. W. MIL-
NOR, T. S. MOTZKIN, J. VON NEUMANN, H. RAIFFA,
L. S. SHAPLEY, M. SHIFFMAN, F. M. STEWART, G. L.
THOMPSON, and R. M. THRALL.
A VALUE FOR n-
PERSON GAMES, pages 307–318.
Princeton University
Press, 1953. 2, 8
[46] Xinyu Sun, Zhikun Zhao, Lili Wei, Congyan Lang, Mingx-
uan Cai, Longfei Han, Juan Wang, Bing Li, and Yuxuan
Guo.
Rl-seqisp: Reinforcement learning-based sequential
optimization for image signal processing. In Proceedings of
the AAAI Conference on Artificial Intelligence, pages 5025–
5033, 2024. 2
[47] Ethan Tseng, Felix Yu, Yuting Yang, Fahim Mannan,
Karl ST Arnaud, Derek Nowrouzezahrai, Jean-Franc¸ois
Lalonde, and Felix Heide.
Hyperparameter optimization
in black-box image processing using differentiable proxies.
ACM Trans. Graph., 38(4):27–1, 2019. 2
[48] A Vaswani. Attention is all you need. Advances in Neural
Information Processing Systems, 2017. 2
[49] Yuzhi Wang, Haibin Huang, Qin Xu, Jiaming Liu, Yiqun
Liu, and Jue Wang. Practical deep raw image denoising on
mobile devices. In European Conference on Computer Vi-
sion, pages 1–16. Springer, 2020. 1
[50] Yujin Wang, Tianyi Xu, Fan Zhang, Tianfan Xue, and Jinwei
Gu. Adaptiveisp: Learning an adaptive image signal proces-
sor for object detection. arXiv preprint arXiv:2410.22939,
2024. 2, 5, 6
[51] Ruikang Xu, Chang Chen, Jingyang Peng, Cheng Li, Yibin
Huang, Fenglong Song, Youliang Yan, and Zhiwei Xiong.
Toward raw object detection: A new benchmark and a new
model.
In Proceedings of the IEEE/CVF Conference on
Computer Vision and Pattern Recognition, pages 13384–
13393, 2023. 1, 2, 4, 5, 6, 7, 8
[52] Masakazu Yoshimura, Junji Otsuka, Atsushi Irie, and
Takeshi Ohashi. Dynamicisp: Dynamically controlled im-
age signal processor for image recognition. In Proceedings
of the IEEE/CVF International Conference on Computer Vi-
sion (ICCV), pages 12866–12876, 2023. 1, 2, 5
[53] Masakazu Yoshimura, Junji Otsuka, Atsushi Irie, and
Takeshi Ohashi. Rawgment: Noise-accounted raw augmen-
tation enables recognition in a wide variety of environments.
In Proceedings of the IEEE/CVF Conference on Computer
Vision and Pattern Recognition, pages 14007–14017, 2023.
2
[54] Masakazu Yoshimura, Junji Otsuka, and Takeshi Ohashi. Pq-
dynamicisp: Dynamically controlled image signal processor
for any image sensors pursuing perceptual quality.
arXiv
preprint arXiv:2403.10091, 2024. 2, 8
[55] Ke Yu, Zexian Li, Yue Peng, Chen Change Loy, and Jin-
wei Gu. Reconfigisp: Reconfigurable camera image process-
ing pipeline. In Proceedings of the IEEE/CVF International
Conference on Computer Vision, pages 4248–4257, 2021. 1
[56] Hao Zhang, Feng Li, Shilong Liu, Lei Zhang, Hang Su, Jun
Zhu, Lionel M. Ni, and Heung-Yeung Shum. Dino: Detr
with improved denoising anchor boxes for end-to-end object
detection, 2022. 2
[57] Hao Zhang, Feng Li, Shilong Liu, Lei Zhang, Hang Su, Jun
Zhu, Lionel Ni, and Heung-Yeung Shum. DINO: DETR with
improved denoising anchor boxes for end-to-end object de-
tection. In The Eleventh International Conference on Learn-
ing Representations, 2023. 4
[58] Yi Zhang, Hongwei Qin, Xiaogang Wang, and Hongsheng
Li. Rethinking noise synthesis and modeling in raw denois-
ing. In Proceedings of the IEEE/CVF International Confer-
ence on Computer Vision, pages 4593–4601, 2021. 1
11

## Page 12

Beyond RGB: Adaptive Parallel Processing for RAW Object Detection
Supplementary Material
Table 7. Experimental results comparing RAM applied to RAW
images vs RAM applied to sRGB images.
Method
LOD-Dark
LOD-Normal
mAP
mAP50
mAP
mAP50
RAW
28.5
50.8
32.7
53.8
sRGB
28.7
51.2
34.5
57.0
RAM (sRGB)
32.9
56.0
37.9
60.4
RAM (RAW)
34.9
57.6
40.1
61.4
A. Experimental Setup
We use the following settings for training and evaluation
in our experiments presented in Section 4: Faster R-CNN
is trained with SGD [42] (lr=0.02, momentum=0.9, weight
decay=1e −4), using a multi-step learning rate scheduler
with decay at epochs 29, 49, and 79, for a total of 100
epochs. DINO is trained with AdamW [26] (lr=2e −4,
weight decay=1e −4) and a multi-step learning rate sched-
uler with decay at epochs 27 and 33, for 50 epochs. Data
augmentation included random resizing and horizontal flip-
ping. For RAM, inputs are downsampled to 256 × 256 be-
fore the RPE module, and RPD params outputs are applied
to the original input images. We use mean-std normaliza-
tion, calculated on the dataset, for both RAW and sRGB
experiments. Performance is evaluated using mean average
precision (mAP) across thresholds 0.5:0.95 and 0.5.
B. Additional Evaluations
B.1. RAM: RAW vs RGB
RAM is designed as a RAW-specific pre-processing module
that optimizes ISP functions for object detection by lever-
aging the rich, unprocessed information available in RAW
images. However, one might question whether RAM’s ef-
fectiveness is inherently tied to RAW data or if similar im-
provements could be achieved by applying it to standard
RGB images.
We believe the strength of our approach
lies in its ability to learn and adapt ISP operations directly
from unprocessed sensor data. While sRGB images have
already undergone fixed ISP processing, RAW data pre-
serves the complete sensor information, allowing RAM to
discover optimal processing parameters specifically for de-
tection tasks.
To validate this intuition empirically, we compare the
performance of RAM when applied to RAW images versus
sRGB images. The results on Tab. 7 show that while apply-
ing RAM to sRGB can improve the image for detection, it
does not perform as well as RAM on RAW. This emphasizes
Table 8. Comparison of sRGB and RAM performance across dif-
ferent YOLOX model sizes (Small, Medium, and Large) on the
ROD-Night dataset.
Method
Data Type
mAP
mAP50
YOLOX-S
RAW
46.7
72.3
sRGB
50.3
76.4
RAM
54.8
80.7
YOLOX-M
RAW
50.9
76.4
sRGB
54.8
79.7
RAM
58.0
83.0
YOLOX-L
RAW
53.3
78.0
sRGB
56.9
81.9
RAM
59.8
84.0
Table 9. Comparison of training each dataset separately vs training
one model on all datasets. Results are reported using mAP.
Training Approach
PASCALRAW
NOD-Nikon
NOD-Sony
LOD-Dark
Single dataset
67.7
31.9
32.8
48.0
All datasets
69.6
32.8
35.8
48.2
that RAM is specifically tailored to utilize the full potential
of RAW data, making it an effective pre-processing solution
for RAW-based object detection.
B.2. Scalability Across Different Detector Sizes
To test the scalability of our approach, we evaluate its
performance on different YOLOX detector sizes (Small,
Medium, and Large) trained from scratch on the ROD-
Night dataset. Each model size corresponds to a different
number of parameters, allowing us to examine how RAM
adapts across varying computational capacities.
The results in Tab. 8 show that RAM consistently outper-
forms sRGB across all model sizes, demonstrating its adapt-
ability and effectiveness regardless of the detector’s scale.
Notably, the performance gains achieved by integrating
RAM surpass those obtained by simply increasing the de-
tector size when using sRGB. For instance, YOLOX-S with
RAM achieves higher mAP50 than YOLOX-M with sRGB,
and similarly, YOLOX-M with RAM outperforms YOLOX-
L with sRGB. This highlights the significant impact of op-
timizing RAW pre-processing, confirming that our efficient
approach improves detection performance more effectively
than just increasing the model size.
B.3. Generalization Across Datasets
To demonstrate RAM’s ability to generalize across diverse
data, we compare training a separate model on each dataset
1

## Page 13

Table 10. Comparison between RAM and RAM-T across different RAW object detection datasets. Results are reported using mean Average
Precision (mAP) and mAP at 50% IoU (mAP50).
Method
ROD-Day
ROD-Night
NOD-Nikon
NOD-Sony
LOD-Dark
LOD-Normal
PASCALRAW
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
mAP
mAP50
mAP
mAP50
RAM
28.3
45.1
44.5
69.0
31.0
56.3
32.4
59.1
34.9
57.6
40.1
61.6
66.4
92.3
RAM-T
27.9
44.4
44.2
68.5
30.7
55.8
32.2
58.1
35.8
58.4
40.1
61.4
66.3
92.2
Table 11. Layer configurations for RAM and RAM-T. ConvBlock includes: Conv2d, BatchNorm2d and LeakyReLU layers.
Module
Layer
Type
RAM
RAM-T
RPEncoder
1
ConvBlock
3→16 channels, 7x7 kernel
3→16 channels, 3x3 kernel
2
MaxPool
2x2 kernel
2x2 kernel
3
ConvBlock
16→32 channels, 5x5 kernel
16→32 channels, 3x3 kernel
4
MaxPool
2x2 kernel
2x2 kernel
5
ConvBlock
32→128 channels, 3x3 kernel
32→64 channels, 3x3 kernel
6
MaxPool
2x2 kernel
2x2 kernel
7
AdaptiveAvgPool2d
1x1 kernel
1x1 kernel
RPDecoder
1
Linear
128 units
64 units
2
LeakyReLU
-
-
3
Linear
128 units
64 units
Feature Fusion
1
ConvBlock
12→16 channels, 3x3 kernel
12→16 channels, 3x3 kernel
2
ConvBlock
16→64 channels, 3x3 kernel
16→32 channels, 3x3 kernel
3
ConvBlock
64→16 channels, 3x3 kernel
32→16 channels, 3x3 kernel
4
Conv2D
16→3 channels, 1x1 kernel
16→3 channels, 1x1 kernel
with training a single model jointly on all four datasets,
which vary significantly in dynamic range and lighting con-
ditions.
This setting is especially challenging for RAW
data: unlike RGB datasets that typically share a standard-
ized 8-bit dynamic range, RAW datasets differ widely in
their dynamic ranges and sensor-specific properties. Nev-
ertheless, as shown in Tab. 9, RAM adapts effectively by
generating optimal parameters for each input image, en-
abling it to handle such variability. It not only performs
well across individual datasets, but also benefits from the
additional data, despite distribution differences, achieving
improved performances overall.
C. RAM vs RAM-T
C.1. Model Configuration
Tab. 11 details the layer configurations for both RAM and
RAM-T (Tiny) architectures, with primary differences ly-
ing in the number of channels and kernel sizes, which ulti-
mately affect the overall FLOPs and parameter count. The
RPEncoder performs the main processing by transforming
the input image into a compact feature vector, which is then
fed into each RPDecoder. The RPDecoder is lightweight,
making it efficient to add additional ISP functions to the
pipeline without a significant computational cost. The Fea-
ture Fusion module employs a reverse-hourglass design,
where the input and output channels are the smallest, while
the middle layers are the largest. This structure enables ef-
ficient fusion of all processed inputs, capturing the most es-
sential features needed for high-quality object detection.
C.2. Quantitative Evaluation
The comparison between RAM and RAM-T across multiple
RAW object detection datasets shown in Tab. 10 demon-
strates the effectiveness of RAM-T in achieving near-
identical performance to the full RAM module.
While
RAM shows superior performance on most datasets, RAM-
T remains a highly competitive alternative, providing a
nearly equivalent detection quality with fewer parameters
and reduced memory usage as shown in section 4.4. This
makes RAM-T especially suitable for scenarios where com-
putational resources and memory are more constrained,
without a significant sacrifice in accuracy.
D. Additional Visualizations
In this section, we present additional visualizations com-
paring the detection results of models trained on RAW,
sRGB and our method, RAM. The images in these visu-
alizations represent different conditions synthesized on the
ROD-Night dataset.
The visualizations, shown in Fig. 7, illustrate the ef-
fects of synthesized weather conditions—rain, snow, and
fog—on object detection performance, corresponding to the
experiments discussed in section 4.5.2. The images in the
2

## Page 14

first row demonstrate the impact of rain on detection, where
the RAW and sRGB models struggle to detect small cars in
rainy conditions, while RAM successfully identifies these
objects. In the second row, heavy snow in the night im-
ages hides the cyclists on the left, making them nearly un-
detectable even to the human eye. Remarkably, RAM’s out-
put shows an ability to “remove” most of the snow from the
image, despite not being explicitly trained to do so, allow-
ing it to accurately capture the cyclists features. In the third
row, fog covers the entire scene unevenly, making detec-
tion challenging for the model. Although RAW and sRGB
manage to detect some objects, their performance falls short
of RAM, which generates a more consistent image less im-
pacted by the fog.
Fig. 8 presents detection results on noisy synthetic im-
ages and their denoised versions, as discussed in section
4.5.1. The presence of noise makes it challenging to detect
occluded pedestrians and cyclists, including for RAM, as
its output remains noisy without any specialized denoising
component. The denoised images, produced by the state-of-
the-art LED model [15], do not perfectly restore the origi-
nal images and may introduce artifacts, which in some cases
lead to false positives. In comparison, the best results ap-
pear in the bottom right image, where RAM, trained on de-
noised data, remains unaffected by any potential artifacts
from the denoising process.
In conclusion, these visualizations emphasize the robust-
ness of RAM in extreme conditions. Furthermore, they il-
lustrate how RAM interprets images, often disregarding un-
necessary or distracting features to focus on critical object
features. Notably, we demonstrate these results on driving
scenes, where accurate object identification in challenging
conditions is essential and can be life-saving.
E. Limitations
While our proposed method demonstrates strong perfor-
mance across a variety of datasets, it relies on a specific set
of commonly used ISP functions tailored to these datasets.
We are aware that these functions may not be suitable for all
datasets, and other ISP functions might be necessary for dif-
ferent cases. However, the flexible design of RAM allows
for easy addition or removal of ISP functions as needed.
Another challenge of working with RAW data is its
sensor-specific nature. Unlike sRGB, where the ISP nor-
malizes images to a standard 8-bit range, RAW images vary
significantly in dynamic range, distribution, and character-
istics across different sensors.
This variability makes it
more difficult to generalize a model trained on one sensor’s
data to another compared to sRGB, where cross-dataset
generalization is more straightforward. However, as shown
in Sec. B.3, this limitation can be addressed by training a
robust model on diverse sensor data, enabling better adapt-
ability across different hardware.
3

## Page 15

RAIN
SNOW
FOG
RAW
sRGB
RAM (ours)
GT
Figure 7. Object detection results in challenging weather conditions—rain, snow, and fog—synthesized on the ROD-Night dataset. The
columns, in left-to-right order, show RAW, sRGB, RAM (our method), and the ground truth (GT).
GT
Noisy
Denoised
RAW
sRGB
RAM (ours)
Figure 8. Qualitative comparison of images across RAW, sRGB, and RAM representations. The top row shows the ground truth (GT)
image. The second row presents results on the noisy images, while the third row shows results on the denoised images.
4
