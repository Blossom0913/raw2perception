<!-- parsed from: Guo 等 - 2026 - Dark3R Learning Structure from Motion in the Dark.pdf -->
<!-- pages: 18 -->

## Page 1

Dark3R: Learning Structure from Motion in the Dark
Andrew Y. Guo1,2
Anagh Malik1,2
SaiKiran Tedla3
Yutong Dai4
Yiqian Qin1,2
Zach Salehe5
Benjamin Attal1
Sotiris Nousias1,6
Kiriakos N. Kutulakos1,2
David B. Lindell1,2
1University of Toronto
2Vector Institute
3York University
4Sony Corporation of America
5Harvard University
6Purdue University
andrewguo.com/pub/dark3r
c) novel views
a) noisy raw input images
b) reconstructed poses & geometry
-3.96 dB
-4.30 dB
-4.54 dB
Figure 1. Dark3R enables structure from motion and novel view synthesis from raw images captured in low-light conditions. (a) For this
scene, we capture 500 images from varying viewpoints and show a subset along with their signal-to-noise ratios. Temporal sensor noise
causes pronounced frame-to-frame color variations, visible in the bottom row, which further complicates the problem. (b) We apply Dark3R
to these images to recover camera poses and the 3D scene geometry (we show a subset of the predicted poses). (c) Finally, we introduce
a robust view-synthesis technique that leverages Dark3R’s predicted poses and a coarse-to-fine optimization strategy to reconstruct fine
appearance details that are otherwise completely obscured by noise. Please refer to the project webpage for video results.
Abstract
We introduce Dark3R, a framework for structure from mo-
tion in the dark that operates directly on raw images
with signal-to-noise ratios (SNRs) below −4 dB—a regime
where conventional feature- and learning-based methods
break down. Our key insight is to adapt large-scale 3D
foundation models to extreme low-light conditions through
a teacher–student distillation process, enabling robust fea-
ture matching and camera pose estimation in low light.
Dark3R requires no 3D supervision; it is trained solely on
noisy–clean raw image pairs, which can be either captured
directly or synthesized using a simple Poisson–Gaussian
noise model applied to well-exposed raw images. To train
and evaluate our approach, we introduce a new, exposure-
bracketed dataset that includes ∼42,000 multi-view raw im-
ages with accurate 3D annotations, and we demonstrate
that Dark3R achieves state-of-the-art structure from motion
in the low-SNR regime. Further, we demonstrate state-of-
the-art novel view synthesis in the dark using Dark3R’s pre-
dicted poses and a coarse-to-fine radiance field optimiza-
tion procedure.
1. Introduction
Passive techniques for 3D reconstruction, such as stereo
vision and structure from motion (SfM), have been devel-
1
arXiv:2603.05330v1  [cs.CV]  5 Mar 2026

## Page 2

SuperGlue
SNR: 8.6 dB
SNR: -3.51 dB
MASt3R
Dark3R
Avg. SED: 0.94
Avg. SED: 26.4
Avg. SED: 0.25
Avg. SED: 3.27
Avg. SED: 1.21
Avg. SED: 0.28
Figure 2. Existing hand-crafted and data-driven feature-matching pipelines such as SuperGlue [49] and MASt3R [33] perform reliably
under well-illuminated conditions (top row) but performance significantly worsens when the image signal-to-noise ratio (SNR) drops to
below –3 dB (bottom row). In contrast, Dark3R robustly identifies corresponding points in both imaging regimes. Green and red lines
denote correspondences whose symmetric epipolar distance (SED) is below or above two pixels, respectively, for a randomly selected set
of 20 putative matches. The average SED over all matches is also reported. We compute SED using calibrated camera intrinsics and the
essential matrix predicted from MASt3R correspondences on the high-SNR image pair.
oped over decades [23, 50, 51, 55] and underpin modern
frameworks for reconstructing appearance and geometry
from captured or generated images [41, 66]. However, de-
spite their maturity and widespread success, passive 3D re-
construction methods still fail under low-light conditions,
where noise dominates the captured signal.
We seek to
address this problem by enabling robust SfM in extreme
low-light environments—or with image signal-to-noise ra-
tios (SNR) well below 0 dB (see Fig. 1).
Conventional SfM methods recover camera poses and
scene geometry jointly through a multi-stage pipeline that
involves detecting and matching image features, estimat-
ing epipolar geometry, performing triangulation, and refin-
ing the solution with bundle adjustment [23, 51]. In recent
years this pipeline has been substantially improved—for ex-
ample, learning-based feature detection [15] and matching
[49] now outperforms conventional hand-crafted techniques
[39], and differentiable RANSAC [4, 5] enables more ro-
bust camera pose estimation in the presence of outliers.
However, despite these advances, the SfM pipeline col-
lapses in low-light conditions because noise causes exist-
ing feature detection and matching techniques to fail (see
Fig. 2).
More recent methods seek to replace the SfM pipeline
with foundation models based on vision transformers and
large-scale training datasets [33, 61, 63] or end-to-end opti-
mized neural volumetric scene representations [37, 58, 67].
Although these methods often achieve higher reconstruction
quality than conventional SfM pipelines, they struggle to
generalize to low-light conditions because low-SNR images
create spurious local minima or deviate from their training
distribution (e.g., due to sensor-specific noise statistics).
The fundamental obstacle to applying existing SfM tech-
niques to low light is that their feature extraction mod-
ules, whether hand-designed or learned, fail in the presence
of significant noise. This breakdown propagates to down-
stream components such as camera pose estimation and tri-
angulation. One possible solution to low-light SfM is to in-
crease image exposure time; but without a tripod-mounted
capture setup, hand shake can result in significant motion
blur [13, 53]. Another option is to apply off-the-shelf de-
noisers [6, 70] to the noisy low-light images and feed the
result into an SfM method. However, this naive solution
yields inaccurate results because it does not preserve multi-
view consistent image features (see Supp. Fig. S3).
Here, we introduce Dark3R, an end-to-end framework
for SfM in the dark. Our key insight is to adapt the strong
priors learned by recent 3D foundation models such as
MASt3R [16, 33] to the low-light regime.
Inspired by
teacher–student knowledge distillation [7, 22, 24, 71], we
develop a training strategy that aligns the dense feature
maps predicted by MASt3R on well-exposed raw image
pairs with those produced by a student model on low-light
raw image pairs.
Crucially, Dark3R requires no 3D su-
pervision; it is trained solely on noisy–clean raw image
pairs, which can be either captured directly or synthesized
using a simple Poisson–Gaussian noise model applied to
well-exposed raw images. After training Dark3R, we use
correspondences from the predicted feature maps and fol-
low the global optimization and bundle adjustment stages
of MASt3R-SfM [16] to recover camera poses and sparse
depth maps from multi-view, noisy raw images.
To train and evaluate Dark3R, we introduce a new, first-
of-its kind dataset of roughly 42,000 multi-view, exposure-
bracketed raw images with accurate 3D annotations, and a
further set of roughly 20,000 high-SNR multi-view raw im-
ages across nearly 100 different scenes. For evaluation, we
provide reference 3D annotations derived from the high-
SNR exposures, which serve as a reference for assessing
pose accuracy.
Using this dataset, we demonstrate that
Dark3R enables accurate camera pose and depth estima-
tion where previous methods fail—hence, our work opens
up the low-light regime for new applications of passive 3D
sensing. Moreover, by combining Dark3R’s predicted poses
2

## Page 3

and depths with a coarse-to-fine radiance field optimization
scheme, we enable new capabilities of novel view synthesis
in low-SNR settings.
2. Related Work
Low-light image processing.
A common approach to im-
proving the quality of images captured in low-light condi-
tions is to denoise each frame independently using state-of-
the-art classical or neural denoisers [6, 8, 12, 28, 68, 70, 73].
While this may improve signal-to-noise ratio (SNR) on a
per-image basis, it comes with a key drawback in the con-
text of 3D reconstruction: denoising frames independently
fails to enforce multi-view consistency [42, 45]. This can
result in incorrect correspondences and, consequently, in-
accurate or failed pose estimation. In contrast, our method
learns to find correspondences directly on noisy raw images
and denoise them in a multi-view-consistent manner.
Another line of work explores burst denoising [3, 10,
11, 36, 40, 48, 65], where a sequence of images captured
in rapid succession is jointly processed to improve im-
age quality. However, burst techniques typically assume
small motion between frames—an assumption that breaks
down in 3D reconstruction pipelines with moving cameras,
where frame-to-frame changes involve substantial parallax
and motion blur. In such cases, burst denoising algorithms
fail to align the frames accurately, resulting in artifacts or
poor denoising performance. Instead, our method processes
noisy image sequences with significant motion by directly
estimating camera poses and enforcing multi-view consis-
tency in reconstructed scene appearance.
Neural 3D reconstruction.
Recent works have explored
3D reconstruction in low light by building a multi-view-
consistent representation of the scene using raw images or
noisy input images [26, 42, 45]. These methods demon-
strate improved performance over 2D single-frame and
burst denoising as they integrate inter-view and spatial
information from multiple images with larger baselines.
However, they require camera poses from off-the-shelf SfM
pipelines and, as a result, do not work below a certain light
level. For example, RawNeRF [42] was demonstrated only
down to image SNRs for which COLMAP [51] could still
recover accurate camera poses. Our method also operates
directly on raw images, but recovers poses and 3D geome-
try at image SNRs below the threshold where conventional
SfM methods fail (see Fig. 2).
Direct and learned SfM.
Feature-based pipelines for
SfM [51, 52] detect and match a sparse set of hand-
crafted [2, 39] or learned keypoints [15, 49] across frames
to estimate epipolar geometry and triangulate scene points.
Typically, a final bundle-adjustment step refines camera
poses and points by minimizing a geometric objective, most
commonly the reprojection error [59]. While feature match-
ing excels in well-lit textured scenes, it degrades in low-
light settings, causing epipolar geometry estimation to fail.
Alternatively, direct SfM methods operate on image in-
tensities and optimize a photometric consistency cost with-
out explicit keypoints [19, 20, 43, 54, 76, 77]. When inter-
frame motion is small, direct methods typically outperform
feature-based ones because they leverage all pixel intensi-
ties to estimate a few motion parameters. In low light, how-
ever, read noise dominates, violating brightness constancy
and causing direct methods to break down.
More recent data-driven approaches learn to find cor-
respondences using neural networks [16, 33, 49, 60, 69],
develop end-to-end differentiable SfM pipelines [4], or di-
rectly regress camera poses and 3D structure in a feed-
forward manner [18, 30, 31, 61, 63]. These methods often
depend on large-scale pretrained models such as DINO [44]
or monocular depth estimators [35, 74] to pre-process input
images. However, they usually fail to generalize to low-
SNR raw input images that lie outside the distribution of
their training data. Dark3R overcomes these limitations by
learning to detect and match features directly on noisy raw
images, enabling robust pose and structure estimation, even
for very low SNRs.
2.1. Background: MASt3R
As we build on the MASt3R [33] and MASt3R-SfM [16]
architectures to enable SfM in the dark, we provide a brief
overview of both of these methods.
MASt3R.
Given two input images I(1), I(2) ∈RH×W ×3,
MASt3R [33] predicts pixel-wise correspondences and lo-
cal 3D point maps along with corresponding confidence
maps. These quantities are predicted by first using a vi-
sion transformer (ViT) encoder E to predict features FE =
[F(1)
E , F(2)
E ] ∈R2×H×W ×DE for each image individually as
  \ f _\enc = [\enc (\img {1}), \enc (\img {2})]. 
(1)
Then, a Siamese ViT decoder D produces a further set of
jointly processed feature maps FD ∈R2×H×W ×DD, which
share information between the input viewpoints:
  \ f _\de
c = \d
e c (\fenc {1}, \fenc {2}). 
(2)
Finally, the decoder features are processed by separate
heads H to regress, for both input images, per-pixel 3D
point maps P ∈R2×H×W ×3 and feature maps C ∈
R2×H×W ×DC used for correspondence matching. The en-
tire architecture can be summarized as
  \ p o
i
n
t
map , \c orrmap 
= 
\head \left (\dec \left [\enc (\img {1}), \enc (\img {2})\right ]\right ), 
(3)
where we omit the confidence maps for brevity.
3

## Page 4

noisy raw 
image
training 
view
novel 
view
ISP
rendered 
sRGB
Dark3R 
depth
coarse-to-fine
optimization
Dark3R 
poses
MASt3R
noisy raw image pair
loss function
a) training Dark3R
b) view synthesis in the dark
ViT 
Decoder
ViT 
Encoder
Dark3R
clean raw image pair
ViT 
Decoder
ViT 
Decoder
ViT 
Encoder
Head
Head
LoRA
LoRA
LoRA
❄
❄
❄
Figure 3. Method overview. (a) Dark3R is trained using paired clean and noisy raw images, (I(1)
clean, I(2)
clean) and (I(1)
noisy, I(2)
noisy). The model is
initialized from the weights of a pretrained MASt3R [33] network and adapted to low-light conditions using low-rank adaptation [25]. We
fine-tune the encoder ˜E, decoder ˜D, and output head ˜
H. We supervise training by minimizing the difference between MASt3R’s encoder
features FE, decoder features FD, and correspondence map C from the clean pair and Dark3R ’s predictions ˜FE, ˜FD, and ˜C on the noisy
pair. (b) After training, the predicted poses and depth maps from Dark3R enable view synthesis in the dark via a coarse-to-fine optimization
process. The rendered novel views are passed through an image signal processor (ISP) to produce the final sRGB outputs.
MASt3R-SfM.
Given the features \mat
hbf {F}_{\enc }^{(i)}
extracted from
each image in a set \ifmmode \lbrace \else \textbraceleft \fi \img {i}\}_{i=1}^{I }
, MASt3R-SfM [16] builds a
co-visibility graph by computing pairwise feature similari-
ties, where edges link image pairs that are likely to observe
overlapping regions of the scene. Then, for each edge in
this graph, MASt3R-SfM predicts a per-pixel 3D point map
\mathbf {P} and correspondence map \mathbf {C} from the associated stereo
pair. A subsequent coarse alignment stage transforms the
locally predicted point maps into a common world coordi-
nate frame. This global reconstruction serves as the initial-
ization for a bundle adjustment step that jointly refines the
estimated point maps and camera parameters by minimizing
2D reprojection errors.
3. Structure from Motion in the Dark
Dark3R uses a student–teacher distillation procedure to
adapt MASt3R [33] to the low-SNR regime for extracting
pointmaps and feature correspondences from image pairs.
The estimated poses and correspondences are then used for
global 3D reconstruction and bundle adjustment following
MASt3R-SfM [16]. A method overview is shown in Fig. 3.
Teacher–Student Low-Light Adaptation
Given a low-
SNR image pair (I(1)
noisy, I(2)
noisy), our goal is to predict accu-
rate pixel correspondences C and per-pixel 3D pointmaps
P. In other words, we seek the same output quantities pro-
duced by MASt3R [33] when applied to a high-SNR image
pair (I(1)
clean, I(2)
clean) captured from the same viewpoints.
To this end, we introduce a teacher–student framework
comprising two networks with identical architectures: (1)
a frozen teacher {E, D, H} corresponding to a pre-trained
MASt3R model, and (2) a student { ˜E, ˜D, ˜H} initialized
from the same weights, with a trainable encoder ˜E, decoder
˜D, and output head ˜H. The student is fine-tuned using low-
rank adaptation [25], and we enforce feature consistency be-
tween the teacher and student when processing correspond-
ing high- and low-SNR image pairs.
For both the low- and high-SNR image pairs, we use raw
sensor measurements that have been trivially demosaiced by
subsampling pixels from each color channel in the Bayer
mosaic and averaging the two green channels. Using the
raw measurements preserves information that would other-
wise be lost in conventional image signal processing (ISP)
pipelines, which apply non-invertible operations such as
black-level subtraction and clipping. Empirically, we find
that MASt3R performs equally well on these high-SNR de-
mosaiced raw images as on standard sRGB inputs, so we
process all the inputs in this raw space.
The teacher–student loss is computed by passing the
noisy image pair through the student network as
  
\
no
i
syhead 
\left ( \noisyd
ec \le
ft
 [\noisyenc (\noisyimg {1}), \noisyenc (\noisyimg {2})\right ]\right ), 
(4)
which yields intermediate and final outputs ˜Fnoisy
=
[˜FE, ˜FD, ˜C]. The outputs F of the frozen teacher network
are computed in a similar fashion using the clean images.
Then, we optimize the student to minimize the sum of L2
distances between corresponding encoder, decoder, and cor-
respondence feature maps:
  \mat hca l {L}_{\te
xt {noisy}} = \rVert \f - \noisyf _\text {noisy}\lVert _2^2. 
(5)
To ensure that the student maintains performance across
a broad SNR range, we additionally train on clean image
pairs passed through the student and teacher networks. In
this case we compute the loss function
  \mat hca l {L}_{\te
xt {clean}} = \rVert \f - \noisyf _\text {clean}\lVert _2^2, 
(6)
4

## Page 5

where ˜Fclean denotes intermediate and final output features
from applying the student network to a clean image pair.
The complete training objective is given as
  \mathc a l {L} = \mathcal {L}_\text {noisy} + \lambda _\text {clean} \mathcal {L}_\text {clean}, \label {eq:loss} 
(7)
where λclean controls the regularization strength.
Inference
At inference time, we follow the prediction
and bundle adjustment procedure introduced in MASt3R-
SfM [16].
That is, given a set of noisy raw im-
ages {I(i)
noisy}I
i=1, Dark3R predicts corresponding features
{˜F(i)
E }I
i=1. We then use these features to construct a scene
graph and perform global reconstruction and bundle adjust-
ment as described in Sec. 2.1. Our procedure closely fol-
lows MASt3R-SfM [16], except that we assume the camera
intrinsics are known and so we incorporate an additional
regularization term during bundle adjustment to keep the
optimized intrinsics close to their calibrated values.
Implementation details.
We train our model using the
AdamW optimizer with a learning rate of η0 = 1 × 10−3
and a piecewise exponential decay schedule (γ = 0.99) up-
dated every
1
10 of an epoch. A linear warm-up gradually
increases the learning rate from zero to η0 over the first half
epoch. We set λclean = 0.3, and the model is trained for up
to 15 epochs or until the validation loss plateaus. Training
is distributed across 8 RTX A6000 GPUs and completes in
approximately 15 hours.
4. View Synthesis in the Dark
Using poses predicted by Dark3R enables downstream ap-
plications, including low-light view synthesis based on ra-
diance fields. However, directly optimizing a radiance field
using the predicted poses and noisy input images results in
relatively poor-quality view synthesis. Instead, we propose
a coarse-to-fine optimization procedure that leverages the
point maps from Dark3R in addition to the camera poses.
Please refer to Supp. Sec. S1 for implementation details.
Note that we opt to use a NeRF-based representation [34]
instead of Gaussian splatting [32]; we found optimizing the
discrete placement of Gaussians to be challenging at high
noise levels (see comparisons on the project webpage).
Coarse-to-fine optimization.
We optimize the radiance
field by minimizing the difference between predicted and
rendered raw images from each viewpoint in a training set.
To avoid overfitting to noise in the images, we use stochas-
tic preconditioning [38]—a form of coarse-to-fine optimiza-
tion that adds Gaussian noise to the location of each ray
sample. The noise is annealed from a standard deviation of
1 × 10−3 to zero during the first 30k iterations of optimiza-
tion, and we continue optimization for 90k iterations.
Depth supervision.
We also supervise the NeRF using
pointmaps predicted by Dark3R, following the depth reg-
ularization of DS-NeRF [14] with an exponential decay
weighting. Since the depth maps from Dark3R are dense
but capture the coarse scene geometry, we gradually down-
weight the loss as we move from optimizing coarse to fine
scene details.
Raw input images.
Similar to RawNeRF [42], our
method takes raw images as input; however, we do not
apply black level subtraction and clipping. At low image
SNRs, the mean pixel intensity values are very close to the
black level, and so clipping would destroy useful informa-
tion. Instead, we rely on the aggregation of measurements
from multiple views to improve the SNR sufficiently to ren-
der clean novel views without clipping.
5. Dataset
We capture a dataset of multi-view raw images compris-
ing over 100 scenes and 63,000 images using a Sony Al-
pha I camera.
The dataset is divided into two subsets:
a hand-held-captured dataset without exposure bracketing,
and a tripod-captured dataset with bracketing. Please see
Supp. Section S1.1 for camera capture settings, camera
noise model calibration, and a detailed breakdown of scenes
and images.
Handheld-captured dataset.
We capture 21,688 well-
exposed raw images across 92 distinct indoor scenes with
roughly 100–400 images per scene. We operate the cam-
era in burst mode, which records 10 frames per second. To
use this dataset for training Dark3R, we calibrate a Poisson-
Gaussian model to the camera and then sample noisy im-
ages spanning SNRs from −1 to −7 dB.
Tripod-captured (exposure-bracketed) dataset.
This
dataset contains 41,967 raw images captured across 12
scenes using a tripod-mounted camera. For each scene, we
acquire approximately 400 viewpoints and nine exposures
per viewpoint in a bracketed sequence, spaced by 0.7 EV
per step, yielding a dynamic range that spans from well-
exposed to extremely low-SNR conditions. The lowest two
exposures reach mean SNRs below 0 dB (as low as −5 dB
on average and −10 dB at the pixel level), and the mea-
sured scene illuminance ranges from 1–15 lux. We apply
COLMAP [51] to the longest exposure in each bracketed
sequence and use an image resolution 2048×1408 to pro-
vide a reference for pose estimation.
Training splits.
We train on the handheld-captured
dataset as described above, and we use seven of the 12
tripod-captured scenes for training. We hold out five scenes
for evaluation. For NeRF reconstruction, we train on 90%
of the viewpoints at one exposure level. For NeRF eval-
uation, we uniformly subsample 10% of the views held-
out viewpoints and translate them by 25x the average inter-
camera distance along the camera’s forward direction. To
derive the corresponding ground truth images, we train an
“oracle” NeRF on the clean training images and render
5

## Page 6

−10
−5
0
0.000
0.025
0.050
0.075
0.100
RPE tran.
−10
−5
0
0.0
0.2
0.4
0.6
0.8
RPE rot.
−10
−5
0
0.0
0.2
0.4
AbsRel
−10
−5
0
0.2
0.4
0.6
0.8
1.0
δ < 1.25
Dark3R
MASt3R-SfM
SNR (dB)
Figure 4. Pose prediction assessment. We compare Dark3R (blue) against MASt3R-SfM [16] (gray) across four pose and depth metrics:
relative pose error in translation (RPE tran.), relative pose error in rotation (RPE rot.), absolute relative depth error (AbsRel), and the
accuracy threshold δ < 1.25. Each curve shows mean performance with shaded regions indicating standard deviation across scenes. As
image SNR decreases, Dark3R maintains lower pose and depth errors and higher reconstruction accuracy compared to MASt3R-SfM.
statue
kitchen
statue
x
z
x
y
z
kitchen
x
y
reference
Dark3R
MASt3R-SfM
VGGT
x
y
z
raw input images
reference
Dark3R
MASt3R-SFM
Figure 5. We compare point clouds and camera poses recovered by Dark3R with those estimated by MASt3R-SfM [16] on two low-light
scenes. Dark3R produces more accurate geometry and camera trajectories that better align with a reference solution obtained by running
COLMAP [51] on well-exposed images captured from the same viewpoints as the noisy inputs.
it from the translated held-out viewpoints. For both pose
estimation and radiance field reconstruction, training im-
ages are downsampled and center-cropped to a resolution of
512×352 pixels from the original resolution of 8640×5760
(50 MP). This 16× downsampling also improves SNR by a
factor of 16 and we report all SNRs on these downsampled
images.
6. Results
Metrics.
We evaluate our approach along three dimen-
sions: pose accuracy, depth consistency, and view synthe-
sis photometric quality.
For pose estimation, we report
the absolute translation error (ATE) and the relative pose
error broken out into its translational and rotational com-
ponents (RPE tran. and RPE rot.) [9, 69, 75], where we
treat COLMAP poses estimated from clean images from
our exposure-bracketed dataset as the reference. We evalu-
ate depth consistency using the absolute relative error (Ab-
sRel) [17] and δ < 1.25, which assesses the percentage
of predicted depths within a 1.25 scale factor of the true
depth. Finally, we use peak signal-to-noise ratio (PSNR),
learned perceptual image patch similarity (LPIPS) [72], and
the structural similarity index measure (SSIM) [64] to as-
sess photometric quality.
Baselines.
We compare against conventional and learned
approaches
representative
of
current
state-of-the-art
structure-from-motion and neural rendering pipelines. For
pose estimation, we include COLMAP [51], VGGT [61],
MASt3R [33], and MASt3R-SfM [16]. All baselines use
raw images as input, except for COLMAP and VGGT,
which we found to work better after processing the raw
6

## Page 7

captured (-2.90 dB)
reference
DN + D
DN + M-SfM
RN + D
DN + oracle
Figure 6. We compare novel view synthesis results using two pose estimation methods—Dark3R (D) and MASt3R-SfM (M-SfM) [16]—
and two radiance field reconstruction methods—RawNeRF [42](RN) and our proposed Dark3R-NeRF (DN). An oracle configuration
consisting of Dark3R-NeRF using COLMAP [51] poses from well-exposed images serves as an upper bound. Our method produces more
consistent novel views (insets) and maintains higher quality under increasing noise, as shown in the plots of peak signal-to-noise ratio
(PSNR) and LPIPS versus SNR. Please see the project webpage for video results.
images into sRGB. For radiance field reconstruction, we
compare to LE3D [29], a 3DGS-based [32] method specif-
ically adapted for noisy raw images, and RawNeRF [42],
which we re-implement in the Nerfacto framework [57]
to be consistent with our method.
Please see Supp.
Section S1.4 for implementation details.
6.1. Pose Estimation
Fig. 4 summarizes pose estimation performance and pho-
tometric quality versus SNR level across six exposure-
bracketed captures of the five held-out scenes in our tripod-
captured dataset. We find that the baselines performance
degrades, especially as SNR levels drop below 0 dB. Al-
though performance of Dark3R also degrades with lower
SNR, it does so at a slower rate.
We show additional quantitative results in Table 1, re-
porting average metric values across the four held-out
scenes for a single exposure-bracket setting.
For these
scenes, the average image SNR ranges from -4.76 dB to
-2.99 dB, and the performance trends are consistent with
Fig. 4. The first rows of Table 1 are shown for 120 in-
put images per scene, as scaling beyond this requires large
GPUs with >48 GB VRAM. We find that VGGT [61] and
MASt3R-SfM are the most competitive methods to Dark3R,
with MASt3R-SfM outperforming VGGT. Both MASt3R-
SfM and Dark3R can scale up to 500 input images (“full”)
without a large GPU (required by VGGT). We show results
in this setting (Table 1, bottom rows); we find that average
pose accuracy worsens slightly as we increasingly rely on
bundle adjustment to reconcile the estimated poses rather
than the network’s learned prior.
Qualitative comparisons for the same low-SNR regime
are shown in Fig. 5. Reconstructed scenes using poses es-
timated by Dark3R exhibit better geometric details, and the
poses more closely match the reference.
6.2. Radiance Field Reconstruction
Fig. 6 compares novel view synthesis performance using
two pose estimation methods (Dark3R and MASt3R-SfM)
and three neural reconstruction methods (RawNeRF, LE3D,
Table 1. Camera pose estimation results. using 120 sequen-
tial images (top rows) or the full set (330 to 500 images) from
each scene (bottom rows). The test scenes have an average SNR
of -3.87 dB. We report pose estimation errors after Sim(3) align-
ment with COLMAP poses computed on the longest exposure in
the exposure bracket. We also provide 3D reconstruction metrics
by running depth-supervised Nerfacto [57] with estimated camera
poses paired with clean sRGB images to offer better intuition on
how the pose errors relate to reconstruction quality. We test each
pose estimation method on both sRGB and raw inputs and report
the best result.
Camera pose error
3D reconstruction
Method
Input ATE ↓RPE T ↓RPE R ↓AbsRel ↓δ < 1.25 ↑
COLMAP [51]
sRGB 0.669
0.155
1.644
0.638
54.38
MASt3R [33]
raw
0.787
0.472
2.802
0.318
39.66
VGGT [61]
sRGB 0.252
0.216
1.047
0.232
63.28
MASt3R-SfM [16]
raw
0.088
0.038
0.201
0.196
79.39
Dark3R
raw
0.050
0.020
0.121
0.091
93.14
MASt3R-SfM (Full) raw
0.206
0.039
0.218
0.194
74.95
Dark3R (Full)
raw
0.139
0.019
0.121
0.093
92.33
our proposed Dark3R-NeRF). For each target SNR (0 dB,
−1.5 dB, −3 dB, −5 dB), we select, for each of the five
test scenes, the exposure setting whose average SNR is
closest to the target, and then we average both SNR and
PSNR/LPIPS across all scenes. The oracle configuration,
which combines Dark3R-NeRF with MASt3R-SfM poses
and depth from well-exposed reference images, serves as
an upper bound on achievable quality. Given a noisy input
raw image sequence, Dark3R-NeRF maintains novel views
with more detail than using RawNeRF or LE3D for recon-
struction or using MASt3R-SfM for pose estimation.
We observe misalignment between our reconstructed
images and the reference images due to temporal noise
and sensor-specific per-channel scaling in the low-light
regime.
We compute a per-channel scale and shift us-
ing the median between reconstructed and reference image
pairs—inspired by alignment strategies in monocular depth
estimation [47]—and then evaluate PSNR on the aligned re-
sults. We plot the average PSNR versus image SNR across
all four scenes and exposure-bracketed captures, which
7

## Page 8

Table 2. View synthesis results. We assess photometric quality
resulting from use of different methods for view synthesis on low-
SNR images and camera pose estimation. We also compare to an
“oracle” that takes camera poses estimated from clean image data.
Our approach for view synthesis Dark3R-NeRF outperforms other
techniques when paired with Dark3R for pose estimation.
Method
Camera poses
PSNR ↑SSIM ↑LPIPS ↓
Dark3R-NeRF MASt3R-SfM[16]
34.60
0.835
0.308
RawNeRF [42]
Dark3R
34.24
0.848
0.291
LE3D [29]
Dark3R
35.77
0.878
0.339
Dark3R-NeRF
Dark3R
36.17
0.866
0.257
Dark3R-NeRF
Oracle
37.16
0.882
0.228
shows our approach achieves consistently lower pose and
depth errors and higher reconstruction quality as SNR de-
creases. Additional video comparisons are included in the
project webpage. We see similar trends in the qualitative
results shown in Table 2, where we assess performance on
the held-out dataset for the same exposure-bracket setting
as Table 1.
6.3. Ablation Study
Table 3 reports pose estimation errors under different fine-
tuning configurations. (1) Using LoRA [25] vs. full fine-
tuning consistently improves both absolute and relative pose
accuracy.
(2) Operating directly on raw images (instead
of sRGB) reduces ATE and RPE errors by preserving lin-
ear sensor responses, and (3) supervising with clean sRGB
pairs performs slightly worse than the using clean raw im-
age pairs (Eq. 7).
(4–5) Supervision with only “simu-
lated data” works reasonably well (i.e., using our handheld-
captured dataset and adding simulated noise); however, per-
formance is improved further by using clean–raw capture
pairs (“captured data”) or using both (“proposed”). (6–8)
We also assess the impact of different fine-tuning schemes,
such as only fine-tuning the encoder ˜E (and removing C
and ˜C from the loss function); fine-tuning ˜E and ˜D with the
same loss function as Eq. 7; and removing Lclean from the
loss. We find that these different fine-tuning schemes only
modestly impact the performance.
Table 4 presents an ablation of Dark3R’s radiance field
reconstruction components. We find that each component:
depth supervision, black level clipping, and stochastic pre-
conditioning are all important to performance.
Finally, Supp. Section S2 provides additional results
evaluating Dark3R on clean images (Supp. Table S7) and
with or without using camera intrinsics (Supp. Table S8).
6.4. Applications.
Generalization to other cameras.
We evaluate Dark3R
on an additional dataset captured by an iPhone 16 without
retraining the model. Quantitative results in Supp. Table S6
show that Dark3R generalizes well to the different noise
characteristics of this sensor.
Table 3. Camera pose estimation ablation study. We ablate
a number of design choices, including use of (1) LoRA vs. full
fine-tuning, (2) using sRGB instead of raw images as input, or (3)
supervising only with the former, (4–5) using only simulated or
captured data, and (6–8) using different loss functions.
Condition
ATE ↓
RPE T ↓
RPE R ↓
1. w/o LoRA
0.476
0.074
0.512
2. fine-tune & test w/ sRGB
0.087
0.024
0.140
3. supervise w/ clean sRGB
0.064
0.020
0.122
4. only simulated data
0.078
0.032
0.181
5. only captured data
0.063
0.020
0.128
6. fine-tune ˜E only
0.030
0.024
0.149
7. fine-tune ˜E & ˜D
0.049
0.020
0.124
8. w/o clean loss
0.051
0.020
0.121
9. proposed
0.050
0.020
0.121
Table 4. View synthesis ablation study. We assess the impact of
depth supervision, stochastic preconditioning, and un-normalized
raw inputs on view synthesis. The proposed approach (Dark3R-
NeRF) performs the best in terms of photometric quality.
Condition
PSNR ↑
SSIM ↑
LPIPS ↓
1. w/o depth supervision
34.91
0.858
0.307
2. w/ black level clipping
34.98
0.856
0.267
3. w/o stochastic preconditioning
36.05
0.857
0.262
proposed
36.17
0.866
0.257
High dynamic range rendering.
Finally, we demonstrate
that Dark3R supports high dynamic range (HDR) rendering
directly from raw inputs (see project webpage). By oper-
ating in the linear sensor irradiance domain, our approach
preserves the full dynamic range of the sensor response and
enables tone-mapped reconstructions comparable to those
produced by RawNeRF [41], but in lower SNR conditions
where we enable pose estimation.
7. Concluding Remarks
Dark3R opens up new possibilities for SfM in low-light
regimes where prior methods fail. Our results suggest mul-
tiple promising avenues for future research. One direction
is to extend our framework toward feed-forward prediction
using large-scale architectures such as VGGT, though this
likely requires adapting their auxiliary encoders, such as
DINO [44], to be compatible with raw, low-SNR images.
Another direction is to build on recent work on dynamic 3D
reconstruction [27, 35, 62, 69], potentially enabling SfM
on dynamic scenes captured in the dark. Beyond these ex-
tensions, integrating generative priors [1, 21, 56] could fur-
ther improve robustness to extreme darkness. Overall, we
believe this line of research lays the foundation for robust,
data-driven 3D understanding under conditions traditionally
considered inaccessible to passive vision.
8

## Page 9

Acknowledgments
DBL and KNK acknowledge support from Sony Corpora-
tion and from NSERC under the RGPIN and Alliance pro-
grams. DBL also acknowledges support from the Canada
Foundation for Innovation and the Ontario Research Fund.
References
[1] Sherwin Bahmani, Tianchang Shen, Jiawei Ren, Jiahui
Huang, Yifeng Jiang, Haithem Turki, Andrea Tagliasacchi,
David B. Lindell, Zan Gojcic, Sanja Fidler, Huan Ling, Jun
Gao, and Xuanchi Ren. Lyra: Generative 3D scene recon-
struction via self-distillation with video diffusion models. In
Proc. ICLR, 2026. 8
[2] Herbert Bay, Andreas Ess, Tinne Tuytelaars, and Luc
Van Gool.
Speeded-up robust features (SURF).
In Proc.
ECCV, 2008. 3
[3] Goutam Bhat, Martin Danelljan, Luc Van Gool, and Radu
Timofte. Deep burst super-resolution. In Proc. CVPR, 2021.
3
[4] Eric Brachmann and Carsten Rother. DSAC++: Differen-
tiable RANSAC for camera localization.
In Proc. CVPR,
2019. 2, 3
[5] Eric Brachmann, Alexander Krull, Sebastian Nowozin,
Jamie Shotton, Frank Michel, Stefan Gumhold, and Carsten
Rother. DSAC – differentiable RANSAC for camera local-
ization. In Proc. CVPR, 2017. 2
[6] Tim Brooks, Ben Mildenhall, Tianfan Xue, Jiawen Chen,
Dillon Sharlet, and Jonathan T. Barron. Unprocessing im-
ages for learned RAW denoising. In Proc. CVPR, 2019. 2,
3
[7] Cristian Bucilu˘a, Rich Caruana, and Alexandru Niculescu-
Mizil. Model compression. In Proc. ACM SIGKDD, 2006.
2
[8] Chen Chen, Qifeng Chen, Jia Xu, and Vladlen Koltun.
Learning to see in the dark. In Proc. CVPR, 2018. 3
[9] Weirong Chen, Le Chen, Rui Wang, and Marc Pollefeys.
Leap-VO: Long-term effective any point tracking for visual
odometry. In Proc. CVPR, 2024. 6
[10] Ilya Chugunov, Yuxuan Zhang, and Felix Heide. Shakes on
a plane: Unsupervised depth estimation from unstabilized
photography. In Proc. CVPR, 2023. 3
[11] Ilya Chugunov, David Shustin, Ruyu Yan, Chenyang Lei,
and Felix Heide. Neural spline fields for burst image fusion
and layer separation. In Proc. CVPR, 2024. 3
[12] Kostadin Dabov, Alessandro Foi, Vladimir Katkovnik, and
Karen Egiazarian. Image denoising by sparse 3D transform-
domain collaborative filtering. IEEE Trans. Image Process.,
16(8):2080–2095, 2007. 3
[13] Mauricio Delbracio and Guillermo Sapiro. Burst deblurring:
Removing camera shake through Fourier burst accumulation.
In Proc. CVPR, 2015. 2
[14] Kangle Deng, Andrew Liu, Jun-Yan Zhu, and Deva Ra-
manan.
Depth-supervised NeRF: Fewer views and faster
training for free. In Proc. CVPR, 2022. 5
[15] Daniel DeTone, Tomasz Malisiewicz, and Andrew Rabi-
novich. SuperPoint: Self-supervised interest point detection
and description. In Proc. CVPRW, 2018. 2, 3
[16] Bardienus Pieter Duisterhof, Lojze Zust, Philippe Weinza-
epfel, Vincent Leroy, Yohann Cabon, and Jerome Revaud.
MASt3R-SfM: A fully-integrated solution for unconstrained
structure-from-motion. In Proc. 3DV, 2025. 2, 3, 4, 5, 6, 7,
8
[17] David Eigen, Christian Puhrsch, and Rob Fergus. Depth map
prediction from a single image using a multi-scale deep net-
work. In Proc. NeurIPS, 2014. 6
[18] Sven Elflein, Qunjie Zhou, and Laura Leal-Taix´e. Light3R-
SfM: Towards feed-forward structure-from-motion. In Proc.
CVPR, 2025. 3
[19] Jakob Engel, Thomas Sch¨ops, and Daniel Cremers. LSD-
SLAM: Large-scale direct monocular SLAM.
In Proc.
ECCV, 2014. 3
[20] Jakob Engel, Vladlen Koltun, and Daniel Cremers. Direct
sparse odometry. IEEE Trans. Pattern Anal. Mach. Intell.,
40(3):611–625, 2017. 3
[21] Ruiqi Gao, Aleksander Holynski, Philipp Henzler, Arthur
Brussee,
Ricardo
Martin-Brualla,
Pratul
Srinivasan,
Jonathan T Barron, and Ben Poole. Cat3D: Create anything
in 3D with multi-view diffusion models.
arXiv preprint
arXiv:2405.10314, 2024. 8
[22] Jianping Gou, Baosheng Yu, Stephen J Maybank, and
Dacheng Tao. Knowledge distillation: A survey. Int. J. Com-
put. Vis., 129(6):1789–1819, 2021. 2
[23] Richard Hartley and Andrew Zisserman. Multiple View Ge-
ometry in Computer Vision.
Cambridge University Press,
2003. 2
[24] Geoffrey Hinton, Oriol Vinyals, and Jeff Dean.
Distill-
ing the knowledge in a neural network.
arXiv preprint
arXiv:1503.02531, 2015. 2
[25] Edward J Hu, Yelong Shen, Phillip Wallis, Zeyuan Allen-
Zhu, Yuanzhi Li, Shean Wang, Lu Wang, Weizhu Chen, et al.
LoRA: Low-rank adaptation of large language models. In
Proc. ICLR, 2022. 4, 8
[26] Xin Huang, Qi Zhang, Ying Feng, Hongdong Li, Xuan
Wang, and Qing Wang. HDR-NeRF: High dynamic range
neural radiance fields. In Proc. CVPR, 2022. 3
[27] Linyi Jin, Richard Tucker, Zhengqi Li, David Fouhey, Noah
Snavely, and Aleksander Holynski. Stereo4D: Learning how
things move in 3D from internet stereo videos.
In Proc.
CVPR, 2025. 8
[28] Xin Jin, Jia-Wen Xiao, Ling-Hao Han, Chunle Guo, Ruixun
Zhang, Xialei Liu, and Chongyi Li. Lighting every darkness
in two pairs: A calibration-free pipeline for RAW denoising.
In Proc. ICCV, 2023. 3, 4
[29] Xin Jin, Pengyi Jiao, Zheng-Peng Duan, Xingchao Yang,
Chong-Yi Li, Chun-Le Guo, and Bo Ren. Lighting every
darkness with 3DGS: Fast training and real-time rendering
for HDR view synthesis. In Proc. NeurIPS, 2024. 7, 8, 4
[30] Nikhil Keetha, Norman M¨uller, Johannes Sch¨onberger,
Lorenzo Porzi,
Yuchen Zhang,
Tobias Fischer,
Arno
Knapitsch, Duncan Zauss, Ethan Weber, Nelson Antunes,
et al. MapAnything: Universal feed-forward metric 3D re-
construction. arXiv preprint arXiv:2509.13414, 2025. 3
9

## Page 10

[31] Alex Kendall, Matthew Grimes, and Roberto Cipolla.
PoseNet: A convolutional network for real-time 6-DoF cam-
era relocalization. In Proc. ICCV, 2015. 3
[32] Bernhard Kerbl, Georgios Kopanas, Thomas Leimk¨uhler,
and George Drettakis. 3D Gaussian splatting for real-time
radiance field rendering. In Proc. SIGGRAPH, 2023. 5, 7, 4
[33] Vincent Leroy, Yohann Cabon, and J´erˆome Revaud. Ground-
ing image matching in 3D with MASt3R. In Proc. ECCV,
2024. 2, 3, 4, 6, 7
[34] Ruilong Li, Matthew Tancik, and Angjoo Kanazawa. NeR-
Facc: A general NeRF acceleration toolbox. arXiv preprint
arXiv:2210.04847, 2022. 5
[35] Zhengqi Li, Richard Tucker, Forrester Cole, Qianqian Wang,
Linyi Jin, Vickie Ye, Angjoo Kanazawa, Aleksander Holyn-
ski, and Noah Snavely. MegaSaM: Accurate, fast and robust
structure and motion from casual dynamic videos. In Proc.
CVPR, 2025. 3, 8
[36] Orly Liba, Kartik V. Murthy, Tim Brooks, Yuting Tsai,
Dillon Sharlet,
Ryan Geiss,
Jacques Duparr´e,
Srini-
vasa G. Narasimhan, Jonathan T. Barron, Marc Levoy, and
Samuel W. Hasinoff. Handheld mobile photography in very
low light. In Proc. SIGGRAPH, 2019. 3
[37] Chen-Hsuan Lin, Wei-Chiu Ma, Antonio Torralba, and Si-
mon Lucey. BARF: Bundle-adjusting neural radiance fields.
In Proc. ICCV, 2021. 2
[38] Selena Ling, Merlin Nimier-David, Alec Jacobson, and
Nicholas Sharp. Stochastic preconditioning for neural field
optimization. ACM Trans. Graph., 44(4):1–10, 2025. 5
[39] David G. Lowe.
Distinctive image features from scale-
invariant keypoints. Int. J. Comput. Vis., 60(2):91–110, 2004.
2, 3
[40] Ben Mildenhall, Jonathan T. Barron, Jiawen Chen, Dillon
Sharlet, and Ren Ng. Burst denoising with kernel prediction
networks. In Proc. CVPR, 2018. 3
[41] Ben Mildenhall, Pratul P. Srinivasan, Matthew Tancik,
Jonathan T. Barron, Ravi Ramamoorthi, and Ren Ng. NeRF:
Representing scenes as neural radiance fields for view syn-
thesis. Commun. ACM, 65(1):99–106, 2021. 2, 8
[42] Ben Mildenhall, Peter Hedman, Ricardo Martin-Brualla,
Pratul P. Srinivasan, and Jonathan T. Barron. NeRF in the
dark: High dynamic range view synthesis from noisy RAW
images. In Proc. CVPR, 2022. 3, 5, 7, 8, 1, 4
[43] Richard A. Newcombe, Steven J. Lovegrove, and Andrew J.
Davison. DTAM: Dense tracking and mapping in real-time.
In Proc. ICCV, 2011. 3
[44] Maxime Oquab, Timoth´ee Darcet, Th´eo Moutakanni, Huy
Vo, Marc Szafraniec, Vasil Khalidov, Pierre Fernandez,
Daniel Haziza, Francisco Massa, Alaaeldin El-Nouby, et al.
DINOv2: Learning robust visual features without supervi-
sion. arXiv preprint arXiv:2304.07193, 2023. 3, 8
[45] Naama Pearl, Tali Treibitz, and Simon Korman. NaN: Noise-
aware NeRFs for burst-denoising. In Proc. CVPR, 2022. 3
[46] Tobias Plotz and Stefan Roth. Benchmarking denoising al-
gorithms with real photographs. In Proc. CVPR, 2017. 1
[47] Ren´e Ranftl,
Katrin Lasinger,
David Hafner,
Konrad
Schindler, and Vladlen Koltun.
Towards robust monocu-
lar depth estimation: Mixing datasets for zero-shot cross-
dataset transfer. IEEE Trans. Pattern Anal. Mach. Intell., 44
(3):1623–1637, 2022. 7
[48] Ahalya
Ravendran,
Mitch
Bryson,
and
Donald
G.
Dansereau.
Burst imaging for light-constrained structure-
from-motion. IEEE Robot. Autom. Lett., 7(2):1040–1047,
2021. 3
[49] Paul-Edouard Sarlin, Daniel DeTone, Tomasz Malisiewicz,
and Andrew Rabinovich.
SuperGlue:
Learning feature
matching with graph neural networks. In Proc. CVPR, 2020.
2, 3
[50] Daniel Scharstein and Richard Szeliski. A taxonomy and
evaluation of dense two-frame stereo correspondence algo-
rithms. Int. J. Comput. Vis., 47(1-3):7–42, 2002. 2
[51] Johannes L. Sch¨onberger and Jan-Michael Frahm. Structure-
from-motion revisited. In Proc. CVPR, 2016. 2, 3, 5, 6, 7
[52] Noah Snavely, Steven M. Seitz, and Richard Szeliski. Photo
tourism: Exploring photo collections in 3D. In Proc. SIG-
GRAPH, 2006. 3
[53] Shuochen Su, Mauricio Delbracio, Jue Wang, Guillermo
Sapiro, Wolfgang Heidrich, and Oliver Wang. Deep video
deblurring for hand-held cameras. In Proc. CVPR, 2017. 2
[54] Edgar Sucar, Shikun Liu, Joseph Ortiz, and Andrew J. Davi-
son. iMAP: Implicit mapping and positioning in real-time.
In Proc. ICCV, 2021. 3
[55] Richard Szeliski. Computer Vision: Algorithms and Appli-
cations. Springer, 2010. 2
[56] Stanislaw Szymanowicz, Jason Y Zhang, Pratul Srinivasan,
Ruiqi Gao, Arthur Brussee, Aleksander Holynski, Ricardo
Martin-Brualla, Jonathan T Barron, and Philipp Henzler.
Bolt3D: Generating 3D scenes in seconds. In Proc. ICCV,
2025. 8
[57] Matthew Tancik, Ethan Weber, Evonne Ng, Ruilong Li,
Brent Yi, Terrance Wang, Alexander Kristoffersen, Jake
Austin, Kamyar Salahi, Abhik Ahuja, David Mcallister,
Justin Kerr, and Angjoo Kanazawa. NeRFstudio: A modular
framework for neural radiance field development. In Proc.
SIGGRAPH, 2023. 7, 1, 4
[58] Hengyi Tang, Yifan Yang, Ruoxi Fang, and Ping Tan. Gaus-
sian splatting SLAM. In Proc. CVPR, 2024. 2
[59] Bill Triggs, Philip F. McLauchlan, Richard I. Hartley, and
Andrew W. Fitzgibbon. Bundle adjustment—a modern syn-
thesis. In Proc. Int. Workshop on Vision Algorithms, 2000.
3
[60] Prune Truong, Martin Danelljan, Radu Timofte, and Luc
Van Gool. PDC-Net+: Enhanced probabilistic dense corre-
spondence network. IEEE Trans. Pattern Anal. Mach. Intell.,
45(8):10247–10266, 2023. 3
[61] Jianyuan Wang, Minghao Chen, Nikita Karaev, Andrea
Vedaldi, Christian Rupprecht, and David Novotny. VGGT:
Visual geometry grounded transformer.
In Proc. CVPR,
2025. 2, 3, 6, 7
[62] Qianqian
Wang,
Yifei
Zhang,
Aleksander
Holynski,
Alexei A Efros, and Angjoo Kanazawa. Continuous 3D per-
ception model with persistent state. In Proc. CVPR, 2025.
8
[63] Shuzhe Wang,
Vincent Leroy,
Yohann Cabon,
Boris
Chidlovskii, and Jerome Revaud. DUSt3R: Geometric 3D
vision made easy. In Proc. CVPR, 2024. 2, 3
10

## Page 11

[64] Zhou Wang, Alan C Bovik, Hamid R Sheikh, and Eero P
Simoncelli. Image quality assessment: From error visibility
to structural similarity. IEEE Trans. Image Process., 13(4):
600–612, 2004. 6
[65] Zhongzheng Wang, Tim Brooks, Jonathan T. Barron, Ben
Mildenhall, and Gordon Wetzstein. Burst NeRF: Neural ra-
diance fields from noisy burst images. In Proc. ICCV, 2023.
3
[66] Yinghao Xu, Zifan Shi, Wang Yifan, Hansheng Chen,
Ceyuan Yang, Sida Peng, Yujun Shen, and Gordon Wet-
zstein. GRM: Large Gaussian reconstruction model for ef-
ficient 3D reconstruction and generation. In Proc. ECCV,
2024. 2
[67] Rui Yang, Chen Gao, Xiangyu Lin, Xiaoguang Han, and
Zhaopeng Chen. COLMAP-free 3D Gaussian splatting. In
Proc. ECCV, 2024. 2
[68] Zhongwei Yue, Hongwei Yong, Qian Zhao, Deyu Zhang, and
Deyu Meng. Variational denoising network: Toward blind
noise modeling and removal. In Proc. NeurIPS, 2019. 3
[69] Junyi Zhang, Charles Herrmann, Junhwa Hur, Varun Jam-
pani, Trevor Darrell, Forrester Cole, Deqing Sun, and Ming-
Hsuan Yang. MonST3R: A simple approach for estimating
geometry in the presence of motion. In Proc. ICLR, 2025. 3,
6, 8
[70] Kai Zhang, Wangmeng Zuo, Yunjin Chen, Deyu Meng, and
Lei Zhang. Beyond a Gaussian denoiser: Residual learning
of deep CNN for image denoising. IEEE Trans. Image Pro-
cess., 26(7):3142–3155, 2017. 2, 3
[71] Linfeng Zhang, Jiebo Song, Anni Gao, Jingwei Chen, Chen-
glong Bao, and Kaisheng Ma. Be your own teacher: Im-
prove the performance of convolutional neural networks via
self distillation. In Proc. ICCV, 2019. 2
[72] Richard Zhang, Phillip Isola, Alexei A Efros, Eli Shechtman,
and Oliver Wang. The unreasonable effectiveness of deep
features as a perceptual metric. In Proc. CVPR, 2018. 6
[73] Yulun Zhang, Yapeng Tian, Yu Kong, Bineng Zhong, and
Yun Fu. Residual dense network for image restoration. In
Proc. CVPR, 2019. 3
[74] Zhoutong Zhang, Forrester Cole, Zhengqi Li, Michael Ru-
binstein, Noah Snavely, and William T Freeman. Structure
and motion from casual videos. In Proc. ECCV, 2022. 3
[75] Wang Zhao, Shaohui Liu, Hengkai Guo, Wenping Wang, and
Yong-Jin Liu. ParticleSfM: Exploiting dense point trajec-
tories for localizing moving cameras in the wild. In Proc.
ECCV, 2022. 6
[76] Yuhang Zhou, Yimin Lyu, Zhaoyang Wang, and Yao Yao.
D3VO: Deep depth, deep pose and deep uncertainty for
monocular visual odometry. In Proc. CVPR, 2020. 3
[77] Dong Zou, Yuhua Dai, Peng Zhang, and Hongdong Li. DF-
VO: What should be learnt for visual odometry?
In Proc.
ICRA, 2020. 3
11

## Page 12

Dark3R: Learning Structure from Motion in the Dark
Supplementary Material
We provide supplemental implementation details and re-
sults here, and video results and comparisons to baselines
are provided in the project webpage.
S1. Supplemental Implementation Details
S1.1. Datasets
Handheld-captured dataset.
We fine-tune the model on
a dataset comprising 21,688 well-exposed raw images cap-
tured across 92 distinct scenes, with approximately 100–
400 images per scene (or about 200 on average—see Ta-
ble S1).
All images are captured using a Sony Alpha I
camera in handheld burst mode at 10 frames per second
while moving around each scene to ensure significant view-
point overlap between adjacent frames. The exposure time
is fixed to 1/200 s to avoid motion blur, while the ISO is ad-
justed to achieve an exposure value (EV) of approximately
−0.3 relative to the metered exposure, ensuring that no re-
gions are over-exposed. The aperture is set to an f-number
of at least f/11 to maximize depth of field, and decreased
when necessary to maintain the target exposure time. After
downsampling, our captures are clean and exhibit minimal
noise.
We use a calibrated Poisson–Gaussian noise model for
the camera to synthesize noisy raw images from the clean
captures. For each clean image, we sample a random scal-
ing factor to determine the mean pixel intensity, then com-
pute the corresponding noise variance according to the noise
model. Poisson-Gaussian noise is then added to produce
images spanning a target range of signal-to-noise ratios
(SNRs) between −1 and −7 dB. This noise synthesis is per-
formed on the fly during fine-tuning, enabling continuous
variation in brightness and noise conditions. All images,
together with full capture metadata—including lens model,
ISO, aperture, exposure time, and noise parameters—will
be publicly released.
The noise model is calibrated following the procedure of
Pl¨otz and Roth [46]. For each RGB channel of the Sony
Alpha 1’s color filter array, we capture GretagMacbeth Col-
orChecker images at three exposure values and compute the
mean–variance pairs over all homogeneous patches. Fitting
a linear model to these measurements yields the noise pa-
rameters for each channel.
Tripod-captured
(exposure-bracketed)
dataset.
We
further evaluate our approach on a captured low-light
dataset consisting of 12 scenes (see Fig. S2), each con-
taining 300–500 viewpoints recorded using the same
Sony Alpha I camera (see Table S2).
For each scene,
we acquire nine exposures per viewpoint in a bracketed
sequence, spaced by 0.7 EV per step, yielding a dynamic
range that spans from well-exposed to extremely low-SNR
conditions. The lowest two exposures reach mean SNRs
below 0 dB (as low as −5 dB on average and −10 dB at the
pixel level). All captures are performed on a tripod using
an aperture of f/22 for maximum depth of field and an
ISO of 102,400, with exposure times adjusted according
to the measured scene illuminance (typically 1–15 lux) to
maintain consistent brightness across scenes. The longest
exposure in each bracketed sequence serves as a reference
for pose estimation:
we compute ground-truth camera
poses using COLMAP on these well-exposed images. For
radiance field reconstruction, we train on 90% of the frames
and hold out 10% for evaluation as described in the main
text.
S1.2. Structure From Motion in the Dark
Input preprocessing.
The inputs to the model are 14-bit
raw sensor measurements, either simulated or captured us-
ing a Sony α1 mirrorless camera. Each captured raw im-
age is center-cropped from the native camera resolution of
8640×5760 pixels to 8196×5632, then demosaiced by sub-
sampling pixels from each color channel in the Bayer mo-
saic and averaging the two green channels. The demosaiced
image is subsequently downsampled by a factor of 8 using
OpenCV’s INTER AREA interpolation, resulting in a final
input resolution of 512 × 352 pixels—matching the maxi-
mum resolution supported by MASt3R. Finally, the images
are normalized to the range [0, 1] in float32 using a fixed
scale factor of (214 −1)−1 based on the sensor’s bit depth.
Data loading.
At each iteration, the dataloader provides
a batch consisting of four images: two high-SNR (clean)
and two low-SNR (noisy). A clean image is paired with
a nearby-captured frame that observes an overlapping re-
gion of the scene to form a clean image pair (I(1)
clean, I(2)
clean).
The corresponding noisy pair (I(1)
noisy, I(2)
noisy) is obtained ei-
ther using simulation or by capturing images from the same
viewpoints using a short exposure. This configuration uses
roughly 48 GB of GPU memory.
S1.3. View Synthesis in the Dark
We build Dark3R-NeRF on Nerfacto
[57].
Following
RawNeRF [42], we supervise and render in linear raw
space. To visualize the NeRF renders, we apply an ISP to
recover sRGB images. The ISP performs black level sub-
traction, clipping, scaling, white balance, and gamma cor-
1

## Page 13

Table S1. Dataset Statistics. Summary of the 92 scenes from our handheld-captured dataset used for simulated low-light finetuning. We
break down the number of images along with a description per scene.
Scene
Num. Images
Scene
Num. Images
Scene
Num. Images
Scene
Num. Images
Bookstore 1
249
Furniture Store 9
248
Kitchen 1
172
Old College 5
492
Bookstore 2
196
Furniture Store 10
336
Lab 1
191
Old College 6
212
Bookstore 3
231
Furniture Store 11
225
Lecture Hall 1
270
Old College 7
251
Catering 1
184
Furniture Store 12
173
Library 1
409
Parking Lot 1
216
Classroom 1
242
Furniture Store 13
154
Library 2
230
Parking Lot 2
245
Classroom 2
302
Furniture Store 14
284
Library 3
235
Parking Lot 3
309
Conference Room 1
156
Furniture Store 15
55
Library 4
159
Parking Lot 4
192
Department Store 1
207
Furniture Store 16
278
Library 5
151
Parking Lot 5
511
Department Store 2
166
Furniture Store 17
232
Library 6
201
Parking Lot 6
208
Department Store 3
185
Furniture Store 18
188
Library 7
292
Parking Lot 7
257
Department Store 4
162
Furniture Store 19
223
Library 8
191
Parking Lot 8
227
Department Store 5
307
Furniture Store 20
186
Library 9
258
Storage Room 1
270
Department Store 6
222
Furniture Store 21
196
Lobby 1
175
Storage Room 2
178
Department Store 7
201
Furniture Store 22
205
Mini Golf 1
212
Storage Room 3
175
Department Store 8
153
Furniture Store 23
242
Museum 1
192
Subway Station 1
318
Furniture Store 1
236
Furniture Store 24
137
Museum 2
166
Subway Station 2
105
Furniture Store 2
205
Grocery Store 1
340
Office 1
195
Utilities 1
242
Furniture Store 3
208
Grocery Store 2
195
Office 2
242
Workshop 1
271
Furniture Store 4
337
Grocery Store 3
417
Office 3
311
Workshop 2
295
Furniture Store 5
243
Grocery Store 4
206
Old College 1
191
Workshop 3
333
Furniture Store 6
263
Grocery Store 5
260
Old College 2
222
Workshop 4
337
Furniture Store 7
241
Grocery Store 6
155
Old College 3
229
Workshop 5
152
Furniture Store 8
206
Hardware Space 1
178
Old College 4
400
Workshop 6
383
training set
evaluation set
Lounge
Chapel Table
Traincar
Quad
Fireplace
Bookshelf
Chapel
Kitchen
Table
Statue
Storefront
Arch
Figure S1. Scenes included in the tripod-captured dataset. We capture 12 different scenes and use seven for training and five for evaluation.
2

## Page 14

1/80s
1/125s
1/200s
1/320s
1/1250s
1/500s
1/2000s
1/800s
1/3200s
Figure S2. We visualize the different exposures included per scene in our dataset with shutter speeds indicated above each image. We
capture nine different exposures for each scene across a wide range of SNRs. Images are contrast-stretched to facilitate visualization.
Table S2. Dataset scenes. A summary of the scenes used in our
dataset, detailing the number of images, environment type, and
train/test splits. Each scene contains nine different exposures with
ground truth camera poses.
Scene
Num Images
Environment
Split
Lounge
430
Indoors
Train
Chapel Table
420
Indoors
Train
Traincar
400
Outdoors
Train
Quad
400
Outdoors
Train
Bookshelf
361
Indoors
Train
Table
332
Indoors
Train
Storefront
330
Outdoors
Train
Chapel
500
Indoors
Test
Statue
400
Outdoors
Test
Arch
370
Outdoors
Test
Fireplace
360
Indoors
Test
Kitchen
360
Indoors
Test
rection. The ground truth used to compute quantitative met-
rics is the clean raw images captured at the longest exposure
Table S3. Camera pose estimation using a 2D denoiser. We
first process raw noisy images using the 2D denoiser LED [28]
before using those images as input for MASt3R-SfM [16]. While
using a 2D denoiser improves performance slightly compared to
the baseline of providing raw input images to MASt3R-SfM, it
performs much worse than Dark3R, which is trained to operate
directly on noisy raw images. These results were computed on the
chapel scene using 120 images.
Method
Input
ATE ↓RPE T ↓RPE R ↓
MASt3R-SfM [16]
raw
0.080
0.061
0.289
MASt3R-SfM [16] denoised raw 0.048
0.048
0.238
Dark3R
raw
0.038
0.028
0.146
for the held out viewpoint.
S1.4. Baseline Implementation Details
For COLMAP and VGGT, the sRGB images are processed
through a standard in-camera image signal processor (ISP)
including demosaicing via subsampling, black-level sub-
3

## Page 15

view 1
reference
noisy raw image
denoised image
view 2 
Figure S3. We illustrate the result of applying the 2D denoiser LED [28] to captured images in our dataset. Inspecting the output of the
denoiser shows that the appearance of image features is not multi-view consistent (see insets, arrows), which complicates feature matching
used by conventional structure-from-motion pipelines.
traction and clipping, white balancing, and gamma correc-
tion. The raw images are demosaiced by subsampling.
For radiance field reconstruction, we compare against
two low-light extensions of common methods. We choose
to test LE3D [29] as one of our baseline methods. LE3D
is a state-of-the-art 3D Gaussian-Splatting [32] method de-
signed for noisy raw input images. We run their codebase
directly. Initialization is performed using the refined point
cloud produced by Dark3R during its bundle-adjustment
step.
The second method we test is RawNeRF [42], which we
re-implemented within the Nerfacto framework [57] to en-
sure a consistent backbone with our method. It employs
the exponential loss proposed in the original RawNeRF pa-
per, along with black-level subtraction and clipping. Our
method differs by introducing coarse-to-fine optimization,
depth supervision, and operating directly on unnormalized
raw data. All methods are trained for the same number of
iterations (90,000) for fair comparison.
S2. Supplemental Results
2D denoising baseline.
We show an example of apply-
ing a 2D denoiser (LED [28]) to a noisy captured scene in
Fig. S3. Since the denoiser does not preserve image features
in a multi-view consistent fashion, it is still challenging to
perform pose estimation on the denoised images. Specifi-
cally, in Table S3 we find that while MASt3R-SfM performs
slightly better in terms of pose accuracy on the denoised
images vs. using raw images, Dark3R yields significantly
better performance when given the raw images as input.
Additional pose results.
In Figure S4 we show additional
plots of pose and depth accuracy metrics versus image SNR,
broken out by scene, on all images from the captured eval-
uation dataset. We find that Dark3R outperforms MASt3R-
SfM in most cases, especially as the SNR decreases. We
see similar trends in the corresponding results shown in Ta-
ble S4 across the test scenes. These results are calculated
for a single exposure-bracket setting in each scene, and the
average image SNR per scene ranges from -4.76 dB to -2.99
dB.
Additional view synthesis results.
We show the results
on view synthesis for each scene in the evaluation dataset in
Table S5, and we use the same single exposure-bracket set-
ting for each scene as in Table S4. We see the same trends
as in the main paper—on average using Dark3R for pose es-
timation and Dark3R-NeRF for view synthesis outperforms
the baselines. We note that in some cases the performance
of an oracle (where poses are obtained from the clean im-
ages) performs worse than other approaches; however, we
attribute this to the fact that the oracle is still trained on
noisy images and so there are still artifacts in the recon-
struction that can degrade image quality.
Averaging and motion blur in the captured dataset.
To
illustrate that our dataset has significant disparity between
views, we show the result of naive averaging of sequentially
4

## Page 16

0.0
0.1
0.2
RPE tran.
chapel
doorway
statue
ﬁreplace
kitchen
0.0
0.5
1.0
RPE rot.
0.0
0.5
AbsRel
−10
−5
0
SNR (dB)
0.0
0.5
1.0
δ < 1.25
Dark3R
MASt3R-SfM
−10
−5
0
SNR (dB)
−10
−5
0
SNR (dB)
−10
−5
0
SNR (dB)
−10
−5
0
SNR (dB)
Figure S4. Pose prediction assessment for all evaluated scenes. We compare Dark3R (blue) against MASt3R-SfM [16] (gray) across four
pose and depth metrics: relative pose error in translation (RPE tran.), relative pose error in rotation (RPE rot.), absolute relative depth error
(AbsRel), and the accuracy threshold δ<1.25. Each curve shows mean performance with shaded regions indicating standard deviation
across scenes. As image SNR decreases, Dark3R generally maintains lower pose and depth errors and higher reconstruction accuracy
compared to MASt3R-SfM.
reference image
1-image avg.
2-image avg.
4-image avg.
8-image avg.
16-image avg.
32-image avg.
Figure S5. Visualization of naive averaging on a captured scene. We average an increasing number of sequentially captured images together
to perform denoising, but this comes at the cost of blurring the image. Hence, the dataset contains a non-trivial amount of disparity between
the captured images, and the amount of noise makes it challenging to apply conventional burst denoising techniques that require image
alignment.
5

## Page 17

view 1 of 35
view 2 of 35
reference (1/125 s exposure)
1/4000 s exposure
1/2000 s exposure
1/1000 s exposure
Figure S6. iPhone dataset. We test the generalization capabilities of our model by testing it on a multi-view raw image dataset captured by
an iPhone 16. We capture this scene at four different exposure settings (including a reference, well-exposed capture), resulting in different
signal-to-noise ratios. As shown in Table S6, the Dark3R outperforms the baseline even when applied to this dataset.
captured frames for a particular scene (Fig. S5). We ob-
serve that while the noise is reduced by averaging images
together, this process also introduces significant blur.
Evaluation on the iPhone dataset.
We test the gener-
alization capabilities of Dark3R by capturing a dataset of
315 exposure-bracketed multi-view raw images for a sin-
gle scene using an iPhone 16 (i.e., 9 different exposure
settings with 35 images each). We compare our approach
to MASt3R-SfM [16] in Table S6 and find that our ap-
proach outperforms this baseline, especially at low signal-
to-noise ratios corresponding to image captures with a short
exposure time. We show example images from the iPhone
dataset in Fig. S6, and we will publicly release this dataset.
Evaluation on clean images.
We provide an additional
comparison in Table S7 showing that Dark3R has compara-
ble pose estimation performance to MASt3R-SfM [16] on
clean images, and hence generalizes to a broad SNR range.
Generalization across intrinsics.
Table S8 shows that
performance of running Dark3R without camera intrinsics
is comparable to performance when providing intrinsics as
input.
Table S4. Camera pose estimation results by scene. We report
results for 120 sequential images (top rows) or the full set (bottom
rows) from each scene, grouped by scene name. Metrics include
pose estimation errors after Sim(3) alignment and 3D reconstruc-
tion quality.
Method/Input
Camera pose error
3D reconstruction
Scene
Method
Input ATE ↓RPE T ↓RPE R ↓AbsRel ↓δ < 1.25 ↑
Chapel
COLMAP [51]
sRGB 0.187
0.250
1.229
0.187
84.21
MASt3R [33]
raw
0.832
0.614
2.877
0.234
60.56
VGGT [61]
sRGB 0.405
0.451
2.197
0.212
59.24
MASt3R-SfM [16]
raw
0.080
0.061
0.289
0.210
70.74
Dark3R
raw
0.038
0.027
0.144
0.050
98.22
MASt3R-SfM (Full) raw
0.175
0.054
0.255
0.226
57.73
Dark3R (Full)
raw
0.206
0.025
0.135
0.053
93.99
Statue
COLMAP [51]
sRGB 0.377
0.182
0.482
1.179
54.33
MASt3R [33]
raw
0.790
0.483
2.526
0.361
26.09
VGGT [61]
sRGB 0.325
0.216
0.622
0.266
51.80
MASt3R-SfM [16]
raw
0.081
0.044
0.111
0.381
63.34
Dark3R
raw
0.054
0.020
0.066
0.166
79.10
MASt3R-SfM (Full) raw
0.207
0.046
0.107
0.406
50.72
Dark3R (Full)
raw
0.144
0.021
0.070
0.179
82.17
Arch
COLMAP [51]
sRGB 0.043
0.062
0.453
0.087
94.71
MASt3R [33]
raw
0.239
0.268
1.619
0.257
64.65
VGGT [61]
sRGB 0.080
0.096
0.488
0.101
87.39
MASt3R-SfM [16]
raw
0.024
0.025
0.180
0.088
88.35
Dark3R
raw
0.013
0.013
0.093
0.044
96.50
MASt3R-SfM (Full) raw
0.068
0.045
0.352
0.100
87.93
Dark3R (Full)
raw
0.048
0.017
0.142
0.057
94.74
Fireplace
COLMAP [51]
sRGB 1.443
0.090
3.125
0.418
24.45
MASt3R [33]
raw
0.430
0.268
1.830
0.245
55.98
VGGT [61]
sRGB 0.176
0.112
0.881
0.083
97.57
MASt3R-SfM [16]
raw
0.143
0.023
0.187
0.118
94.58
Dark3R
raw
0.106
0.018
0.146
0.090
98.64
MASt3R-SfM (Full) raw
0.225
0.020
0.179
0.067
96.32
Dark3R (Full)
raw
0.138
0.014
0.127
0.051
97.91
Kitchen
COLMAP [51]
sRGB 1.297
0.191
2.933
1.320
14.20
MASt3R [33]
raw
1.289
0.521
4.186
0.421
7.35
VGGT [61]
sRGB 0.272
0.203
1.048
0.500
20.39
MASt3R-SfM [16]
raw
0.115
0.038
0.236
0.181
79.95
Dark3R
raw
0.041
0.019
0.156
0.108
93.24
MASt3R-SfM (Full) raw
0.355
0.030
0.194
0.169
82.06
Dark3R (Full)
raw
0.158
0.018
0.132
0.124
92.85
6

## Page 18

Table S5. View synthesis results by scene. We assess photo-
metric quality on low-SNR images. We compare to an “oracle”
obtained by performing pose estimation on clean images.
Scene
Method
Camera poses
PSNR ↑SSIM ↑LPIPS ↓
Chapel
LE3D [29]
Dark3R
38.01
0.868
0.398
RawNeRF [42]
Dark3R
35.59
0.871
0.347
Dark3R-NeRF MASt3R-SfM [16]
36.48
0.826
0.356
Dark3R-NeRF
Dark3R
37.44
0.840
0.310
Dark3R-NeRF
Oracle
37.87
0.873
0.270
Statue
LE3D [29]
Dark3R
25.20
0.839
0.283
RawNeRF [42]
Dark3R
24.24
0.829
0.255
Dark3R-NeRF MASt3R-SfM [16]
24.47
0.814
0.277
Dark3R-NeRF
Dark3R
25.68
0.851
0.240
Dark3R-NeRF
Oracle
27.97
0.877
0.201
Arch
LE3D [29]
Dark3R
38.50
0.889
0.292
RawNeRF [42]
Dark3R
37.00
0.845
0.275
Dark3R-NeRF MASt3R-SfM [16]
35.90
0.795
0.344
Dark3R-NeRF
Dark3R
38.13
0.858
0.237
Dark3R-NeRF
Oracle
38.55
0.862
0.213
Fireplace
LE3D [29]
Dark3R
39.35
0.898
0.408
RawNeRF [42]
Dark3R
37.57
0.834
0.306
Dark3R-NeRF MASt3R-SfM [16]
38.65
0.869
0.302
Dark3R-NeRF
Dark3R
41.09
0.896
0.249
Dark3R-NeRF
Oracle
40.24
0.898
0.246
Kitchen
LE3D [29]
Dark3R
37.81
0.897
0.312
RawNeRF [42]
Dark3R
36.81
0.860
0.272
Dark3R-NeRF MASt3R-SfM [16]
37.52
0.872
0.261
Dark3R-NeRF
Dark3R
38.54
0.884
0.249
Dark3R-NeRF
Oracle
41.17
0.900
0.210
Table S6. Generalization to other cameras. We assess the abil-
ity of Dark3R to generalize to other types of cameras using im-
ages captured on an iPhone 16. We captured a series of low-light
multi-view images on an iPhone 16 and tested Dark3R against
MASt3R-SfM [16]. Despite not being finetuned with iPhone im-
ages, Dark3R still outperforms MASt3R-SfM for camera pose es-
timation accuracy.
Method
Input Exposure (s) ATE ↓RPE T ↓RPE R ↓
MASt3R-SfM [16]
raw
1/1000
0.105
0.062
0.238
Dark3R
raw
1/1000
0.043
0.045
0.172
MASt3R-SfM [16]
raw
1/2000
0.124
0.127
0.380
Dark3R
raw
1/2000
0.089
0.068
0.244
MASt3R-SfM [16]
raw
1/4000
2.484
1.174
6.278
Dark3R
raw
1/4000
0.227
0.178
0.575
Table S7. Clean image performance. We compare the camera
pose error of Dark3R to MASt3R-SfM [16]. We evaluate on all
330–500 sRGB images from each scene at the longest exposure
in our captured dataset. We omit the depth metrics shown in Ta-
ble 1 because they used the M-SfM output on clean images as the
reference.
Method
ATE ↓RPE T ↓RPE R ↓
M-SfM [16] 0.088
0.006
0.031
Dark3R
0.104
0.006
0.030
Table S8. Known vs. unknown intrinsics. Average camera pose
error and 3D reconstruction metrics with unknown and known
intrinsics evaluated on the captured dataset with 120 images per
scene.
Camera pose error
3D reconstruction
Method Intrinsics ATE ↓RPE T ↓RPE R ↓AbsRel ↓δ < 1.25 ↑
Dark3R unknown
0.043
0.019
0.121
0.090
93.63
Dark3R known
0.050
0.020
0.121
0.091
93.14
7
