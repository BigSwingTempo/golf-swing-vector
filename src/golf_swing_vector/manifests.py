"""Adapter for the upstream golf-p-positions manifest formats."""
from pathlib import Path
import json


def original_checkpoints(work_dir: Path, selection_manifest: Path) -> list[dict]:
    """Resolve P1–P10 to original decoded frames, preserving one-based indices."""
    work_dir = Path(work_dir).resolve()
    source = json.loads((work_dir / "manifest.json").read_text())
    selection = json.loads(Path(selection_manifest).read_text())
    if source["source"] != selection["source"]:
        raise ValueError("Source paths do not match")
    frames = source["frames"]
    rows = selection["positions"]
    if len(frames) != source["frame_count"] or len(rows) != 10:
        raise ValueError("Unexpected frame count or checkpoint count")
    output = []
    previous = 0
    for number, row in enumerate(rows, 1):
        idx = row["frame"]
        if row["position"] != f"P{number}" or type(idx) is not int or not previous < idx <= len(frames):
            raise ValueError("Checkpoints must be ordered P1–P10 with increasing valid indices")
        frame = frames[idx - 1]
        if frame["index"] != idx or frame["timestamp_seconds"] != row["timestamp_seconds"]:
            raise ValueError("Frame manifest and selection disagree")
        path = (work_dir / frame["file"]).resolve()
        if not path.is_relative_to(work_dir) or not path.is_file():
            raise ValueError("Original frame missing or outside working directory")
        output.append({"position": row["position"], "frame": idx,
                       "timestamp_seconds": frame["timestamp_seconds"], "path": path})
        previous = idx
    return output
