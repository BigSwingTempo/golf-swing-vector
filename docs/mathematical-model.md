# Mathematical model (revised research proposal v0.1)

The central hypothesis of Golf Swing Vector is that we can represent a golf swing as a numerical feature vector and use a distance function to find mechanically similar swings.

The first representation is an **engineered feature vector**, not a learned neural embedding. All equations below describe the proposed model unless explicitly identified as implemented. No accuracy or camera-invariance claims have been validated on real swing data yet.

## Design review and scope

The mathematical audit found that the coordinate transforms, projected joint angles, vector construction and weighted Euclidean baseline are algebraically sound under their stated assumptions. The central research problem is not computing distance: it is constructing a representation whose distances reflect meaningful golf swing similarity rather than camera placement, body proportions, annotation errors or redundant features.

Three separate claims must be evaluated:

| Claim | Status |
| --- | --- |
| Mathematical correctness | Baseline equations are sound under their assumptions |
| Representational validity | Checkpoint-only body geometry is incomplete |
| Empirical validity | Not yet established on real professional and amateur swings |

**Initial prototype:** restrict comparisons to compatible stationary down-the-line, right-handed mid-iron footage. Target approximately 20–40 well-defined features and 30 authorized swings from 10 professionals as a feasibility pilot, not a statistically sufficient production dataset. Start with a fixed, complete feature profile and simple standardized distance. Record intermediate landmarks so that motion and club features can be added later.

**Implementation status:** only the manifest adapter and complete-vector weighted distance primitive exist today. The normalization, feature extraction, scaling, ranking, uncertainty analysis and extensions described below remain proposals.

## 1. Representing a swing as landmarks

Let $k \in \{1,\ldots,10\}$ denote a P-position and let $j$ identify a body landmark. For a single camera, the pose estimator supplies normalized image coordinates $(x_{k,j},y_{k,j})$ and a visibility estimate. Convert the coordinates into pixels before applying Euclidean geometry:

```math
\mathbf{p}_{k,j} =
\begin{bmatrix}
W x_{k,j}\\
H y_{k,j}
\end{bmatrix}
```

Here $W$ and $H$ are the original frame width and height. This avoids distorting angles when the image is not square. Use original decoded frames rather than cropped, sharpened or upscaled presentation images. Preserve the raw coordinates, frame indices, timestamps and confidence values.

Estimated 3D landmarks can be investigated separately; monocular depth predictions are not measured 3D biomechanics.

## 2. Normalize position, scale and orientation

Comparing raw pixel coordinates would make the result sensitive to framing, distance and camera roll. Define a fixed coordinate system using the address position (P1):

```math
\widetilde{\mathbf{p}}_{k,j}
=
\frac{R^{\mathsf T}
\left(\mathbf{p}_{k,j}-\mathbf{o}\right)}{s}
```

where:

- $\mathbf{o}$ is a fixed origin, such as the hip midpoint at P1.
- $s>0$ is a stable body-scale estimate, computed from reliable landmarks.
- $R$ is an orthonormal rotation matrix mapping the chosen reference axes into image coordinates.
- $\widetilde{\mathbf{p}}_{k,j}$ is the normalized landmark.

Keep the same origin, scale and reference axes for every frame of the swing. Recomputing them at each checkpoint could erase the movement we want to measure. Any roll correction should be based on a reliable reference; do not assume that the golfer's alignment is the actual target line.

This transformation can remove global translation, uniform scale and in-plane rotation in the idealized 2D case. It **cannot** undo perspective distortion or out-of-plane camera rotation. The initial engine will compare compatible down-the-line views only.

A pinhole camera illustrates the limitation: for a point $(X,Y,Z)$ in camera coordinates with $Z>0$,

```math
\begin{aligned}
x &= f_x X/Z+c_x\\
y &= f_y Y/Z+c_y
\end{aligned}
```

where the focal lengths and principal point are camera intrinsics. Many different 3D points can produce the same pixel coordinates. A 2D similarity transform cannot recover lost depth.

Maintain two complementary representations: a fixed address-relative frame for global projected displacement and body-relative joint geometry for posture. Do not rotate each frame into a new body frame for global movement measurements. Specify image-axis directions, roll reference, and the body-scale estimator in the feature contract; test sensitivity to the selected scale and body proportions. Camera motion, zoom, foreshortening and lens distortion require quality checks or separate correction. See [Camera-angle challenges](camera-angle-challenges.md).

## 3. Extract golf-specific features

### Joint angles

For three landmarks $A$, $B$ and $C$ (for example, shoulder, elbow and wrist), define vectors originating at the joint $B$:

```math
\mathbf{a}=\widetilde{\mathbf{p}}_A-\widetilde{\mathbf{p}}_B,
\qquad
\mathbf{b}=\widetilde{\mathbf{p}}_C-\widetilde{\mathbf{p}}_B
```

The angle at the joint follows from the dot product:

```math
\theta_B =
\cos^{-1}\left(
\frac{\mathbf{a}\cdot\mathbf{b}}
{\lVert\mathbf{a}\rVert_2\,\lVert\mathbf{b}\rVert_2}
\right)
```

The output is in radians; multiply by $180/\pi$ for degrees. In code, clamp the cosine to the interval $[-1,1]$ to handle floating-point rounding, and reject degenerate or unreliable vectors.

For a single 2D view, this is a **projected joint angle**, not necessarily the actual anatomical joint angle.

### Displacement relative to address

To quantify how a landmark moves from its starting position:

```math
\Delta\mathbf{p}_{k,j}
=
\widetilde{\mathbf{p}}_{k,j}
-
\widetilde{\mathbf{p}}_{1,j}
```

The magnitude of its displacement is:

```math
m_{k,j}=\lVert\Delta\mathbf{p}_{k,j}\rVert_2
```

Retain signed components when direction matters, rather than relying only on displacement magnitude. This can describe projected head movement, hip movement or hand travel.

### Swing tempo

Given verified original capture timestamps $t_k$ in seconds at each checkpoint, define a possible timing convention:

```math
T_{\mathrm{back}}=t_4-t_1,\qquad
T_{\mathrm{down}}=t_7-t_4
```

```math
\tau=\frac{T_{\mathrm{back}}}{T_{\mathrm{down}}}
```

This P1-to-P4 duration is a checkpoint-based proxy for backswing time. If P1 precedes takeaway by a measurable pause, use a separately annotated takeaway-onset event for a true backswing duration. Only calculate timing features when capture timing and playback speed are known and durations are positive.

### Initial feature candidates

| Feature | Input | Interpretation |
| --- | --- | --- |
| Lead / trail elbow angle | Shoulder, elbow, wrist | Projected arm structure |
| Lead / trail knee angle | Hip, knee, ankle | Projected leg flexion |
| Torso inclination | Shoulder and hip midpoints | Projected posture |
| Shoulder inclination | Shoulder pair | Projected shoulder-line orientation |
| Wrist, head and hip displacement | P1-relative landmarks | Normalized movement |
| Stance width | Ankle pair | Normalized setup width |
| Phase durations / tempo | Verified timestamps | Temporal characteristics |
| Shaft angle (early extension) | Club tracking | Projected shaft orientation |

Not all features apply to every P-position. P1 features should be assigned to the setup group rather than counted again in pose features. Define each feature's units, sign convention, landmark requirements and view sensitivity. A projected knee interior angle and a flexion angle (180 degrees minus that angle) are different conventions; choose one consistently. Clubface orientation and true 3D rotations cannot be reliably inferred from the initial 2D representation.

**Prioritize a club-tracking pilot early.** Similar body postures do not uniquely determine club position, shaft pitch, wrist orientation or release pattern. The checkpoint labels encode some club information but are not a substitute for club geometry. Start with reliable projected shaft endpoints and clubhead landmarks; compare against manually verified annotations before including them in a matching profile. See [#34](https://github.com/BigSwingTempo/golf-swing-vector/issues/34).

## 4. Construct the swing vector

Let $\mathbf{f}_k\in\mathbb{R}^{d_k}$ be the selected features at checkpoint $k$, and let $\mathbf{t}\in\mathbb{R}^{q}$ contain optional temporal features. Concatenate these in a fixed, versioned order:

```math
\mathbf{s}=
\begin{bmatrix}
\mathbf{f}_1\\
\mathbf{f}_2\\
\vdots\\
\mathbf{f}_{10}\\
\mathbf{t}
\end{bmatrix}
\in \mathbb{R}^{D},
\qquad
D=\sum_{k=1}^{10}d_k+q
```

Twenty features at each of ten checkpoints would yield 200 dimensions before temporal features, but that is an illustration, not a design target. A smaller initial representation reduces redundant measurements and simplifies validation.

| Stage | Illustrative feature count | Reference swing target |
| --- | ---: | ---: |
| Feasibility pilot | 20–40 | 30 |
| Initial prototype | 40–80 | 150+ |
| Expanded model | 100–300 | 1,000+ |

These are planning targets, not sample-size guarantees. Swings from the same golfer or recording session are correlated; the effective independent sample size may be smaller than the raw count.

For a centered data matrix of $N$ swings and $D$ features, the sample covariance satisfies

```math
\mathrm{rank}(\Sigma)\leq\min(N-1,D)
```

Thus 30 swings in 200 dimensions yield a covariance matrix of rank at most 29. Euclidean matching remains possible, but conventional inverse-covariance Mahalanobis distance is not directly available. Investigate shrinkage, regularization or dimensionality reduction only after establishing the baseline.

Each reference swing and user swing must use the same schema version, feature ordering, units, view conventions and preprocessing. Store a validity mask alongside the vector. Missing features are not zero-valued features.

### Checkpoints versus continuous motion

P1–P10 provide useful temporal anchors, but identical checkpoint values do not imply identical trajectories between them. Preserve per-frame body and club landmarks where permitted. For a phase between successive checkpoints, define normalized phase time:

```math
\tau_k(t)=\frac{t-t_k}{t_{k+1}-t_k},\qquad t_k\leq t\leq t_{k+1}
```

Resample corresponding phases at a fixed set of relative times, using only supported observations and rejecting large gaps. Let $\mathbf{q}$ contain selected normalized trajectory channels, with comparable feature scales. An illustrative phase-motion distance is

```math
d_{\mathrm{motion},k}=
\sqrt{\frac{1}{M}\sum_{m=1}^{M}
\lVert\mathbf{q}_{u,k}(\tau_m)-\mathbf{q}_{p,k}(\tau_m)\rVert_2^2}
```

Here $M$ is the number of sample times and the channel set is fixed; normalize channel contributions if comparing different groups. Retain original phase durations separately so that alignment does not erase tempo differences. Interpolation cannot recover movement that was never captured. Evaluate trajectory sampling and temporal alignment against the checkpoint-only baseline ([#36](https://github.com/BigSwingTempo/golf-swing-vector/issues/36)).

## 5. Standardize the features

Angles, displacements and timing have different units and numerical ranges. Without standardization, a large numerical scale could dominate the distance calculation.

For feature $i$, fit the mean $\mu_i$ and standard deviation $\sigma_i$ using eligible reference/training data only, and transform each swing using the same fitted values:

```math
z_i=\frac{s_i-\mu_i}{\sigma_i}
```

The ordinary z-score is a useful baseline, but it can amplify noise when professional swings vary little in a feature. For example, a 3-degree measurement difference becomes three standardized units if the reference standard deviation is only 1 degree. Prefer a measurement-aware scale floor after estimating repeatability:

```math
a_i=\max(\sigma_i,\epsilon_i),\qquad
z_i=\frac{s_i-\mu_i}{a_i},\qquad \epsilon_i>0
```

Estimate the feature-specific floor from repeat annotations, pose repeatability and controlled camera experiments, using training/development data only. It is a regularization heuristic, not a full probabilistic error model. Exclude constant or uninformative features rather than automatically treating them as useful. Robust scaling is another experiment. Never fit preprocessing or choose floors on held-out evaluation swings.

For genuinely periodic orientation features (not bounded interior joint angles), handle angular wraparound. For a directed angle of period $2\pi$, use a circular difference or a sine/cosine representation; the latter preserves a fixed Euclidean embedding when both channels share an appropriate group weight:

```math
\Delta\theta=\mathrm{atan2}\bigl(\sin(\theta_u-\theta_p),\cos(\theta_u-\theta_p)\bigr)
```

An undirected shaft line instead has period $\pi$; use doubled-angle encoding or track ordered endpoints to define a directed vector. Standardization and weighting must respect the chosen representation.

## 6. Calculate similarity between swings

### Baseline: weighted standardized distance

Let $\mathbf{u}$ be the standardized user vector, $\mathbf{p}$ the standardized professional vector, and $w_i\geq0$ the importance of feature $i$. The proposed baseline is a weighted root-mean-square distance:

```math
d(\mathbf{u},\mathbf{p})
=
\sqrt{
\frac{\displaystyle\sum_{i=1}^{D}w_i(u_i-p_i)^2}
{\displaystyle\sum_{i=1}^{D}w_i}
}
```

Smaller distances mean closer numerical representations, not better swings. Equal weights are the initial baseline; phase-balanced and coach-informed weights are experimental alternatives. Weight normalization keeps the distance unchanged if all weights are multiplied by the same positive constant.

The starter implementation in [similarity.py](../src/golf_swing_vector/similarity.py) implements this complete-vector distance for finite, already-standardized inputs with positive total weight. It does not yet implement standardization, landmark extraction or missing-feature handling.

### Metric properties and hierarchical weighting

With fixed weights, the baseline is ordinary Euclidean distance after diagonal rescaling:

```math
A=\mathrm{diag}\left(
\sqrt{\frac{w_1}{\sum_jw_j}},\ldots,
\sqrt{\frac{w_D}{\sum_jw_j}}
\right),\qquad
d(\mathbf{u},\mathbf{p})=\lVert A(\mathbf{u}-\mathbf{p})\rVert_2
```

It is a metric on complete standardized vectors for strictly positive fixed weights (non-negativity, symmetry, identity and triangle inequality). Zero weights yield a pseudometric on the full vector. The implementation allows zero weights; validate realistic feature ranges and finite results to avoid overflow in extreme numerical inputs.

Equal feature weights do not imply equal mechanical importance: repeating an upper-body measurement can change the ranking without introducing any information. Partition features into nonoverlapping mechanical groups (e.g. arms, lower body, posture, hand movement), optionally nested within swing phases. For a fixed group $F_k$ with positive total internal weight, use

```math
d_k^2=\frac{\sum_{i\in F_k}w_i(u_i-p_i)^2}{\sum_{i\in F_k}w_i}
```

and combine groups using nonnegative fixed weights $\alpha_k$:

```math
d_{\mathrm{grouped}}=
\sqrt{\frac{\sum_k\alpha_k d_k^2}{\sum_k\alpha_k}},
\qquad \sum_k\alpha_k>0
```

This prevents a group from dominating solely because it contains more features, but does not eliminate redundancy within groups. Use a flat equal-weight distance as a control, then evaluate grouped weights, feature correlation and ablations on development data. Do not assert that the downswing or any specific phase deserves an optimal percentage before testing.

### Missing features: fixed comparison profiles

An initially proposed approach was to compute distance on the intersection $I$ of valid features in each pair:

```math
d_I(\mathbf{u},\mathbf{p})
=
\sqrt{
\frac{\displaystyle\sum_{i\in I}w_i(u_i-p_i)^2}
{\displaystyle\sum_{i\in I}w_i}
}
```

Report weighted coverage alongside the distance:

```math
c_I=
\frac{\displaystyle\sum_{i\in I}w_i}
{\displaystyle\sum_{i=1}^{D}w_i}
```

Although this calculation is defined when the denominator is positive, pair-dependent masks make distances incomparable and can violate the triangle inequality. Coverage alone cannot repair this.

| Standardized feature | User | Reference A | Reference B |
| --- | ---: | ---: | ---: |
| Elbow angle | 0 | 0 | 0.4 |
| Wrist position | 0 | 0 | 0.4 |
| Hip movement | 0 | 3 | 0.4 |

With equal weights and complete data, A has distance $\sqrt{3}$ and B has distance 0.4. If A's hip feature is missing, the pairwise formula reports zero distance for A, incorrectly reversing the ranking solely because information disappeared.

**Revised baseline:** select a versioned core feature profile before ranking; require the same valid feature set, scales and weights for the query and every eligible reference. Exclude references that fail required features and abstain if the query or reference coverage is inadequate. Later reduced-feature profiles must be validated separately; choose a single profile for the whole query rather than switching profiles per candidate. Report coverage and exclusions. No arbitrary zero imputation or pairwise-mask ranking in v0.1. Missing-feature handling is not yet implemented.

### Worked example

Consider three illustrative standardized features. These are synthetic numbers, not measurements from professional golfers.

| Standardized feature | User | Reference A | Reference B | Weight |
| --- | ---: | ---: | ---: | ---: |
| P4 trail elbow angle | 0.5 | 0.3 | -0.5 | 2 |
| P6 wrist displacement | 1.0 | 0.7 | 0.0 | 2 |
| Swing tempo | -0.5 | -0.4 | 0.5 | 1 |

For reference A:

```math
d_A=
\sqrt{\frac{2(0.2)^2+2(0.3)^2+1(0.1)^2}{5}}
=\sqrt{0.054}
\approx 0.232
```

For reference B:

```math
d_B=
\sqrt{\frac{2(1)^2+2(1)^2+1(1)^2}{5}}
=1
```

Reference A is the closer match under this particular feature set and weighting. Neither distance is a match percentage or a measure of swing quality.

## 7. Rank professional golfers

A professional golfer may have multiple eligible reference swings. Let $\mathbf{p}_{g,r}$ represent reference swing $r$ for golfer $g$. One proposed baseline aggregates a balanced number of eligible recordings per golfer using mean distance:

```math
D_g=\frac{1}{n_g}\sum_{r=1}^{n_g}
d(\mathbf{u},\mathbf{p}_{g,r})
```

The closest professional is any golfer $g^\star$ whose aggregate distance is minimal (ties may occur):

```math
D_{g^\star}=\min_g D_g
```

Compare only compatible view, club, handedness, schema and feature profile. Mean distance is a defensible baseline but penalizes a golfer with more variable swings. Several definitions of a match are legitimate:

| Aggregation | Interpretation / concern |
| --- | --- |
| Nearest individual swing | Closest exemplar; more reference clips give more chances to win |
| Centroid distance | Closest average vector; may not correspond to any real swing |
| Mean distance | Overall closeness; sensitive to within-golfer variation |
| Median distance | Typical closeness, less sensitive to outliers |
| Top-k mean distance | Closeness to several exemplars; requires adequate balanced coverage |

Benchmark these on development data using balanced reference counts and independent recording sessions; compare against blinded coach judgments. Return the golfer-level ranking and closest individual reference clip separately, with the aggregation method disclosed.

A nearest neighbor can exist even when no reference is sufficiently similar. Validate an abstention policy before displaying confident matches. Do not convert distances into similarity percentages without an empirically justified calibration method.

## 8. Proposed modular swing representation

The audit recommends retaining the checkpoint model as a baseline while evolving toward a five-component representation:

```math
\mathbf{S}=
\begin{bmatrix}
\mathbf{S}_{\mathrm{pose}}\\
\mathbf{S}_{\mathrm{motion}}\\
\mathbf{S}_{\mathrm{club}}\\
\mathbf{S}_{\mathrm{tempo}}\\
\mathbf{S}_{\mathrm{setup}}
\end{bmatrix}
```

| Component | Intended information |
| --- | --- |
| Pose | Body geometry at P2–P10 |
| Motion | Phase-aligned body trajectories between checkpoints |
| Club | Projected shaft and clubhead characteristics |
| Tempo | Verified phase durations and rhythm |
| Setup | P1 posture, stance and observable alignment |

For comparably scaled component distances, define the proposed composite:

```math
d_{\mathrm{swing}}=
\sqrt{\alpha d_{\mathrm{pose}}^2+
\beta d_{\mathrm{motion}}^2+
\gamma d_{\mathrm{club}}^2+
\delta d_{\mathrm{tempo}}^2+
\eta d_{\mathrm{setup}}^2}
```

```math
\alpha,\beta,\gamma,\delta,\eta\geq0,\qquad
\alpha+\beta+\gamma+\delta+\eta=1
```

Choose weights and component availability per fixed, validated comparison profile, not per reference pair. For a checkpoint-only prototype, motion and club weights are zero; timing is included only in a profile with verified capture timing. Avoid double-counting shared information between components (e.g. setup repeated in pose, checkpoint geometry repeated in trajectory channels, or tempo-derived features counted multiple times). Compare component ablations and publish the rationale for weights. The five-component model is a research direction, not an implemented or validated product.

## 9. Validate the representation

The mathematical model is useful only if its distances reflect meaningful movement differences rather than body proportions, camera placement or measurement errors.

The initial experiments will evaluate:

- **Repeatability:** held-out recordings from the same professional across different sessions.
- **Camera sensitivity:** simultaneous recordings of the same physical swing from different viewpoints.
- **Mechanical relevance:** agreement with blinded coach judgments of swing similarity.
- **Generalization:** amateur footage and recordings from golfers not used to tune the model.
- **Reliability:** pose failures, feature coverage, rejection rates and sensitivity to annotation errors.

Additional audit-driven tests:

| Experiment | Question / metric |
| --- | --- |
| Synthetic geometry | Are normalization, angle and distance equations invariant to their intended transformations? |
| Annotation sensitivity | How much do plausible checkpoint shifts change features and rankings? |
| Pose sensitivity | Do landmark errors dominate meaningful mechanical differences? |
| Body proportion controls | Does a body-shape-only baseline explain retrieval results? |
| Feature ablation | Does adding a group improve expert agreement or merely duplicate information? |
| Missingness and eligibility | Does the system reject unsuitable queries without rewarding incomplete references? |
| Ranking stability | Do plausible correlated measurement perturbations change top matches? |
| Club and motion extensions | Do the additional channels improve held-out rankings over the checkpoint baseline? |

For ranking stability, sample plausible joint landmark and timestamp perturbations from empirical measurement-error estimates (preserving relevant correlations and valid checkpoint ordering). Recompute feature vectors and rankings for each replicate. For golfer $g$, if $B$ valid replicates produce $b_g$ first-place results under a documented tie rule, report

```math
\widehat{\pi}_g=\frac{b_g}{B}
```

This estimates first-place stability conditional on the perturbation model, **not a mechanical similarity percentage or probability that the golfer is the true match**. Report rejected replicates and near ties as well. A stable ranking can still be wrong; coach agreement and out-of-distribution validation are separate requirements.

Keep related clips and sessions together in dataset splits to avoid leakage. For same-professional retrieval, hold out sessions while retaining distinct reference recordings of that professional. For generalization or learned-weight evaluation, also hold out golfers from model fitting as appropriate. Keep final evaluation data separate from feature selection, threshold setting and weight tuning. Report limitations as well as successful examples. See the [experiment protocol](../experiments/README.md).

## 10. Future mathematical approaches

| Approach | Research question |
| --- | --- |
| Cosine similarity | Does vector orientation capture relevant swing similarities? |
| Mahalanobis distance | Can we account for correlated features with adequate reference data? |
| Principal component analysis (PCA) | Can a smaller representation preserve useful mechanical distinctions? |
| Dynamic time warping | Can we align continuous motion without discarding meaningful timing information? |
| Estimated 3D features | Do they reduce viewpoint sensitivity in practice? |
| Contrastive / Siamese learning | Can a learned embedding agree with mechanical similarity judgments across cameras? |

These are research hypotheses, not proven improvements. The first milestone is a transparent, reproducible 2D baseline.

## 11. Relevant research and implementation priorities

Related work includes [GolfMate (2023)](https://www.mdpi.com/2076-3417/13/20/11227), [Evaluating current state of monocular 3D pose models for golf](https://septentrio.uit.no/index.php/nldl/article/view/6793), and the [Dynamic Golf Swing Analysis Framework](https://pmc.ncbi.nlm.nih.gov/articles/PMC12656346/). These are starting points for investigating pose refinement, temporal alignment and the limitations of monocular estimation; they do not establish the validity or novelty of our implementation.

1. Define the compact, view-specific feature contract and synthetic geometry tests ([#20](https://github.com/BigSwingTempo/golf-swing-vector/issues/20), [#21](https://github.com/BigSwingTempo/golf-swing-vector/issues/21)).
2. Run the authorized pose and data pilot; quantify repeatability and set measurement-aware scales ([#17](https://github.com/BigSwingTempo/golf-swing-vector/issues/17), [#19](https://github.com/BigSwingTempo/golf-swing-vector/issues/19), [#23](https://github.com/BigSwingTempo/golf-swing-vector/issues/23)).
3. Implement fixed-profile matching and compare flat versus hierarchical weighting and golfer aggregation ([#24](https://github.com/BigSwingTempo/golf-swing-vector/issues/24), [#25](https://github.com/BigSwingTempo/golf-swing-vector/issues/25)).
4. Validate camera, annotation, missingness and body-proportion sensitivity; obtain blinded expert assessments ([#26](https://github.com/BigSwingTempo/golf-swing-vector/issues/26)–[#31](https://github.com/BigSwingTempo/golf-swing-vector/issues/31)).
5. Pilot club tracking early and evaluate continuous trajectories as extensions, before claiming comprehensive mechanical similarity ([#34](https://github.com/BigSwingTempo/golf-swing-vector/issues/34), [#36](https://github.com/BigSwingTempo/golf-swing-vector/issues/36)).

The model should evolve only when an extension demonstrates useful, repeatable improvement. A professional swing match is not a swing quality score, a diagnosis or a coaching recommendation.
