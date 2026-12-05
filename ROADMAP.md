# Roadmap

All milestones are proposals, not completed functionality unless checked.

## 0 — Research contracts
- [x] Document initial scope, proposed vector model and evaluation plan.
- [x] Add initial manifest and distance primitives with unit tests.
- [ ] Define P-position annotation conventions and uncertainty reporting.
- [ ] Specify feature names, units, view constraints and schema versioning.

## 1 — Data procurement and annotation
- [ ] Build a provenance-first discovery agent and approval queue for sources.
- [ ] Acquire 30 permitted, distinct swings from 10 professionals.
- [ ] Record source, usage rights, club, handedness, view and playback speed.
- [ ] Integrate upstream P-position workflow; independently verify selections.
- [ ] Deduplicate clips and keep footage out of Git.

## 2 — First numerical prototype
- [ ] Evaluate a pretrained pose estimator on original frames.
- [ ] Implement fixed-P1 coordinate normalization and visibility masks.
- [ ] Compute projected joint angles and relative displacements.
- [ ] Fit feature scaling on reference data only; version the vector schema.
- [ ] Rank professional matches by weighted standardized distance.
- [ ] Report missing-feature coverage and phase-level distances.

## 3 — Validation
- [ ] Hold out different recording sessions and clips of each reference golfer.
- [ ] Test simultaneous camera variations and pose estimator sensitivity.
- [ ] Compare rankings with blinded coach assessments.
- [ ] Evaluate amateur footage and reject unsuitable inputs.
- [ ] Publish results, limitations, failure cases and reproducible configs.

## 4 — Public demo
- [ ] Video upload with consent and retention controls.
- [ ] Ranked matches and interpretable phase comparisons.
- [ ] Shareable results without unauthorized professional footage.
- [ ] Expand to new views, clubs and handedness only after validation.

## Beyond the demo
Continuous motion, club tracking, 3D/multi-view methods, progress tracking, clustering, learned similarity and coach-reviewed feedback. No dates or accuracy claims until measured.
