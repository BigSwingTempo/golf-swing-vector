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

## Issue tracker and implementation order

The original issues #1–#5 are umbrella workstreams. Their linked implementation tasks are listed below. All remain open until acceptance criteria are met.

| Priority / workstream | Issues |
|---|---|
| P0 — Dataset contracts, source approval and quotas | #1, #6, #8 |
| P0 — Discovery, authorized acquisition, deduplication and classification | #2, #7, #9, #10, #11 |
| P0 — P-position labeling and human verification | #3, #12, #13, #14, #18 |
| P0 — Pipeline orchestration, dataset storage and pilot | #15, #16, #17 |
| P1 — Pose estimation, normalization, features and timing | #19, #20, #21, #22 |
| P1 — Vector generation, ranking and metrics | #4, #23, #24, #25 |
| P1 — Validation, camera sensitivity, quality gates and experiments | #5, #26, #27, #28, #29, #30, #31 |
| P2 — CLI, API and public matching MVP | #32, #33 |
| Future research — Club tracking, learned P-position detector, continuous motion, additional views, learned embeddings and multiview reconstruction | #34, #35, #36, #37, #38, #39 |
| Future research/product — Clustering, progress tracking, community data, LLM feedback, supervised coaching, launch data and mobile/instructor tools | #40, #41, #42, #43, #44, #45, #46 |
| Cross-cutting — Build-in-public documentation and launch branding | #47, #48 |

Start with the dataset contract (#1), quotas (#6), discovery agent (#7) and permission gate (#8). Do not build the entire multi-agent system before testing a small authorized pilot. Priorities are provisional, not release dates or promises.
