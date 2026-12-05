# Mathematical model (proposal v0)

The central hypothesis of Golf Swing Vector is that we can represent a golf swing as a numerical feature vector and use a distance function to find mechanically similar swings.

The first representation is an **engineered feature vector**, not a learned neural embedding. All equations below describe the proposed model unless explicitly identified as implemented. No accuracy or camera-invariance claims have been validated on real swing data yet.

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

This transformation can remove global translation, uniform scale and in-plane rotation in the idealized 2D case. It **cannot** undo perspective distortion or out-of-plane camera rotation. The initial engine will compare compatible down-the-line views only. See [Camera-angle challenges](camera-angle-challenges.md).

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
| Shaft angle (future) | Club tracking | Projected shaft orientation |

Not all features apply to every P-position. Clubface orientation and true 3D rotations cannot be reliably inferred from the initial 2D representation.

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

For example, 20 features at each of ten checkpoints would yield a 200-dimensional vector before adding temporal features. This is illustrative; actual dimensions and feature definitions will be chosen after the pose-estimation pilot.

Each reference swing and user swing must use the same schema version, feature ordering, units, view conventions and preprocessing. Store a validity mask alongside the vector. Missing features are not zero-valued features.

## 5. Standardize the features

Angles, displacements and timing have different units and numerical ranges. Without standardization, a large numerical scale could dominate the distance calculation.

For feature $i$, fit the mean $\mu_i$ and standard deviation $\sigma_i$ using eligible reference/training data only, and transform each swing using the same fitted values:

```math
z_i=\frac{s_i-\mu_i}{\sigma_i}
```

Exclude zero-variance features or document a justified variance floor. Robust scaling using medians and interquartile ranges is a future experiment. Never fit preprocessing on a held-out evaluation swing.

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

### Proposed extension: incomplete observations

When landmarks are unreliable, use only the features valid in both swings. Let $I$ be the set of shared valid feature indices:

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

Reject comparisons with zero valid weight or insufficient coverage. Different missing-feature sets can make distances less comparable; enforce required features and validate coverage thresholds before ranking incomplete observations. Missing-feature handling is proposed, not implemented.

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

Compare only compatible view, club, handedness and schema. Evaluate alternative aggregation rules (for example, median or nearest exemplar) and their sensitivity to sample counts. Return the closest reference clip separately from the golfer-level ranking; the mean distance is not necessarily the distance to that clip.

A nearest neighbor can exist even when no reference is sufficiently similar. Validate an abstention policy before displaying confident matches. Do not convert distances into similarity percentages without an empirically justified calibration method.

## 8. Validate the representation

The mathematical model is useful only if its distances reflect meaningful movement differences rather than body proportions, camera placement or measurement errors.

The initial experiments will evaluate:

- **Repeatability:** held-out recordings from the same professional across different sessions.
- **Camera sensitivity:** simultaneous recordings of the same physical swing from different viewpoints.
- **Mechanical relevance:** agreement with blinded coach judgments of swing similarity.
- **Generalization:** amateur footage and recordings from golfers not used to tune the model.
- **Reliability:** pose failures, feature coverage, rejection rates and sensitivity to annotation errors.

Keep related clips and sessions together in dataset splits to avoid leakage. Report limitations as well as successful examples. See the [experiment protocol](../experiments/README.md).

## 9. Future mathematical approaches

| Approach | Research question |
| --- | --- |
| Cosine similarity | Does vector orientation capture relevant swing similarities? |
| Mahalanobis distance | Can we account for correlated features with adequate reference data? |
| Principal component analysis (PCA) | Can a smaller representation preserve useful mechanical distinctions? |
| Dynamic time warping | Can we align continuous motion without discarding meaningful timing information? |
| Estimated 3D features | Do they reduce viewpoint sensitivity in practice? |
| Contrastive / Siamese learning | Can a learned embedding agree with mechanical similarity judgments across cameras? |

These are research hypotheses, not proven improvements. The first milestone is a transparent, reproducible 2D baseline.
