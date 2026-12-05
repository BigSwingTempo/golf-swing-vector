# Camera angle challenges

The same physical swing can produce different 2D projections. Translation, scale and in-plane roll normalization cannot eliminate perspective or out-of-plane rotation. Start with one view and compare only compatible footage. A single-camera estimated 3D pose is not measured ground truth.

Pilot: record the same swing simultaneously from a reference down-the-line camera and controlled deviations (e.g. ±5°, ±10°, ±20°), then vary camera height and distance separately. Document the camera placement relative to hands and target line, lens, zoom, synchronization and frame rate. Repeat across golfers and sessions. Compare raw 2D landmarks, normalized 2D features and optional estimated 3D features. Measure feature errors, rank changes, top-k consistency and rejection coverage. Establish tolerances from observed data, not arbitrary confidence thresholds. Compare same-swing multi-view distances against genuinely different swings.

In the public demo, reject footage outside validated capture conditions or abstain on unreliable results. A nearest neighbor always exists mathematically, even when no meaningful match exists. Future options include separate face-on models, reliability weighting and calibrated multi-camera triangulation.
