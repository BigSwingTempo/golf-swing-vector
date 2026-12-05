# Dataset specification (draft v0)

Start with 30 distinct authorized recordings across 10 professionals, mid-irons, right-handed and approximately down-the-line. Record unknowns explicitly; do not guess club or source identity from appearance. Verify golfer identity against source metadata. Keep raw video and restricted derivatives in controlled storage, not Git.

## Record contract

```json
{
  "schema_version": "0.1",
  "swing_id": "example-001",
  "golfer": "Example golfer",
  "source_url": null,
  "source_asset_id": null,
  "rights": {"status": "pending", "evidence": null, "allowed_uses": []},
  "recording_session_id": null,
  "club": "mid_iron",
  "handedness": "right",
  "camera_view": "down_the_line",
  "capture_fps": null,
  "playback_speed": null,
  "width": null,
  "height": null,
  "video_sha256": null,
  "annotation_status": "pending",
  "position_manifest": null,
  "feature_schema_version": null
}
```

Illustrative only; pending rights do not permit acquisition or processing. Track permission separately for acquisition, research/analysis, training, redistribution and commercial display. Preserve rights evidence, license terms, source timestamp, retrieval time and derived asset lineage. Public visibility is not permission. Discover candidates using permitted APIs, then acquire only approved assets using authorized mechanisms. Unclear rights go to human review.

## Upstream contract

`golf-p-positions` emits `manifest.json` with one-based decoded frame indices and timestamps, and `selection_manifest.json` with ordered P1–P10 position records. Join selections back to the original frame manifest; retain the actual source frames. Do not use cropped/upscaled JPEGs for the initial measurements. Verify timing and frame count, and keep uncertain labels flagged. Capture source commit/version and annotation method.

## Processing stages

Discovered → rights review → approved → acquired → deduplicated → annotated → quality reviewed → landmarks → features → vectors. Failures are recorded, not silently skipped. Maintain exact file hashes and near-duplicate review (re-encodes and compilations can contain the same swing). Save original frame indices, timestamps, pose model/version, confidence and raw landmarks across all frames when permitted. Split validation by session/clip family to avoid leakage.
