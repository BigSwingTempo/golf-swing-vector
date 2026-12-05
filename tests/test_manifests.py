import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from golf_swing_vector.manifests import original_checkpoints


class ManifestTests(unittest.TestCase):
    def test_resolve_original_frames_and_reject_invalid_selection(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            frames, positions = [], []
            for i in range(1, 11):
                file = f'frame_{i:06}.png'
                (root / file).touch()
                frames.append(dict(index=i, file=file, timestamp_seconds=i / 30))
                positions.append(dict(position=f'P{i}', frame=i, timestamp_seconds=i / 30))
            (root / 'manifest.json').write_text(json.dumps(dict(source='swing.mp4', frame_count=10, frames=frames)))
            selection = root / 'selection_manifest.json'
            selection.write_text(json.dumps(dict(source='swing.mp4', positions=positions)))
            result = original_checkpoints(root, selection)
            self.assertEqual(result[0]['path'], root / frames[0]['file'])
            self.assertEqual(result[-1]['frame'], 10)
            positions[1]['frame'] = 1
            selection.write_text(json.dumps(dict(source='swing.mp4', positions=positions)))
            with self.assertRaises(ValueError):
                original_checkpoints(root, selection)
