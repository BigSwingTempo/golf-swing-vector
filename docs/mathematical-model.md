# Mathematical model (proposal v0)

The first representation is an engineered feature vector, not a learned neural embedding.

For each checkpoint, extract landmarks from original video frames. Convert normalized image coordinates to a consistent pixel coordinate system before measuring Euclidean angles so aspect ratio does not distort geometry. Keep a fixed origin at P1, a stable scale derived from reliable body dimensions, and a consistent camera orientation; do not recenter each frame if measuring displacement. Preserve raw coordinates and confidence values. Never infer actual clubface orientation or true joint rotations from a single 2D projection.

Candidate features: projected lead/trail elbow and knee angles, projected torso inclination, shoulder line inclination, normalized wrist displacement, head displacement, hip midpoint displacement, stance width. Add phase durations only when the original capture timing/playback speed is known. Club features need separate tracking. Reject or mask unreliable landmarks; missing is not zero.

Concatenate ordered P1–P10 features into a schema-versioned vector. Some features apply only to specific phases; the exact vector dimensionality will be set after the pose pilot. Store feature names, units, masks, quality measures and schema version. For reference-only fitted mean and standard deviation, compute z=(x-mean)/std; exclude zero-variance features or specify a documented floor. Never fit preprocessing on a held-out test clip.

Baseline distance: d = sqrt(sum(w_i * (u_i - p_i)^2) / sum(w_i)) over shared valid features. The starter implementation requires complete finite vectors and positive total weight; masking/coverage policy is future work. Start with equal weights, then compare phase-balanced weights and coach-informed choices. Do not label arbitrary transformed distances as calibrated percentages. Compare compatible view, club and schema only; aggregate multiple swings per golfer with a documented rule and balanced reference counts. Evaluate whether rankings reflect movement rather than body proportions or filming conditions.

Future experiments: robust feature scaling, covariance-aware distance, temporal alignment, PCA, learned metric embeddings. These are hypotheses, not proven improvements.
