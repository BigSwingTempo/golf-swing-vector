# Golf Swing Vector

**Which professional golfer do you swing like?**

An open-source research project by Big Swing Tempo exploring whether golf swings can be represented as mathematical vectors and compared using computer vision and linear algebra.

## The experiment

1. Build a rights-cleared dataset of professional swings with labeled P1–P10 checkpoints.
2. Extract body landmarks using pretrained pose estimation.
3. Normalize and quantify golf-specific movement features.
4. Represent each swing as a versioned numerical feature vector.
5. Rank comparable professional swings using a similarity algorithm.
6. Evaluate repeatability, camera sensitivity and agreement with human judgments.

If the representation works, it could also support swing consistency measurement, progress tracking, and evidence-grounded AI coaching. A professional match is not a quality score or a diagnosis.

## Current status

Early research / scaffold. This repository contains a proposed dataset contract, mathematical model, experiment plan, and small tested Python primitives for importing checkpoint manifests and comparing standardized vectors. It does **not** yet contain a professional swing dataset, pose-estimation pipeline, validated matching model, or working video-to-match application.

## Existing work

[Golf P-Positions](https://github.com/BigSwingTempo/golf-p-positions) is the upstream project for decoding video, generating numbered contact sheets, selecting P1–P10 with a multimodal agent, and exporting frame/timestamp manifests. We will consume its original frames and manifests rather than copy its implementation or use sharpened presentation JPEGs for measurement. Position selection currently requires agent-assisted inspection; it is not a trained detector.

```mermaid
flowchart TD
    A[Permitted swing footage] --> B[Golf P-Positions]
    B --> C[Original frames and annotations]
    C --> D[Pose estimation]
    D --> E[Normalization and features]
    E --> F[Versioned swing vectors]
    F --> G[Similarity search]
    G --> H[Professional matches and evaluation]
```

## Initial scope

Right-handed, full mid-iron swings recorded from a stationary, approximately down-the-line camera. Start with 10 professionals and 30 distinct authorized swings; increase coverage only after evaluating the baseline. The initial representation uses projected 2D measurements, not claimed ground-truth 3D biomechanics. Face-on comparisons, club tracking and learned embeddings are later experiments.

## Explore the project

- [Roadmap](ROADMAP.md)
- [Mathematical model](docs/mathematical-model.md)
- [Dataset specification](docs/dataset-specification.md)
- [Camera-angle challenges](docs/camera-angle-challenges.md)
- [Experiment protocol](experiments/README.md)

## Development

Requires Python 3.10 or later; the initial primitives have no runtime dependencies.

```sh
python -m pip install -e .
python -m unittest discover -s tests -v
```

Contributions are welcome, especially reproducible experiments, clearly defined features, annotation quality checks and constructive criticism. Please do not submit footage unless its use and redistribution are authorized. Do not commit personal videos or private data.

Code is MIT licensed; third-party footage, datasets, and model assets have separate rights and are not included. The project is experimental, not professional coaching advice.
