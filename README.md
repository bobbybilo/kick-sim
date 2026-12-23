# KickSim

An iOS computer-vision prototype for analyzing football punting motion. KickSim combines a live camera feed with human-pose estimation to visualize motion and explore ankle-velocity-based event detection.

## What the current iOS prototype does

- Captures camera frames using AVFoundation.
- Uses Apple's Vision framework to identify human body landmarks.
- Tracks the right ankle in image coordinates and estimates its velocity between observations.
- Displays a human-pose overlay and records ankle-speed samples for a plot.
- Uses velocity thresholds to flag candidate kicking motions.

These are **image-space** measurements, not calibrated physical speed or ball speed. Candidate events are not proof of ball contact.

## Architecture

```mermaid
flowchart LR
    A[Camera frames] --> B[Vision pose estimation]
    B --> C[Right ankle location]
    C --> D[Image-space velocity]
    D --> E[Threshold detection]
    D --> F[Speed plot]
    B --> G[Pose overlay]
```

The offline reference detector in `validation/` is a separate, AI-assisted educational addition for experimenting with timestamped observations and threshold logic. It is not integrated into or a test of the iOS camera pipeline.

## Getting started

### iOS prototype

1. Clone this repository and open `KickSim/KickSim.xcodeproj` in Xcode on macOS.
2. Select the KickSim scheme and configure signing for your development team if needed.
3. Build and run on a compatible iPhone, then grant camera permission.
4. Record a motion sequence and inspect the ankle trajectory/speed display.

The iOS app requires device testing; this documentation update does not establish that the current source builds on a specific Xcode/device configuration.

### Offline reference experiment

Python 3.10+; no third-party dependencies:

```sh
python3 validation/ankle_analysis.py
python3 -m unittest discover -s validation -v
```

Expected synthetic result:

```csv
t_seconds,speed_px_s
0.100000,1200.000
0.300000,1200.000
```

To use a custom trajectory, prepare a CSV with columns `t,x,y,confidence` (seconds, pixels, pixels, optional 0–1 confidence):

```sh
python3 validation/ankle_analysis.py --csv trajectory.csv --high 1000 --low 400
```

The detector estimates speed using Euclidean displacement divided by elapsed time. It emits one event per high-threshold excursion and rearms when speed falls below the low threshold. It resets tracking on low confidence or long gaps.

## Validation and limitations

- The synthetic tests check known event counts, 2D velocity, tracking gaps, confidence filtering, timestamp order and invalid inputs.
- Actual iPhone pose accuracy, false-positive rates and event timing have not been established by those tests.
- Pixel speed varies with framing, perspective and distance; it must not be presented as mph.
- Frame presentation timestamps, consistent live/offline event thresholds and thread-safe state handling should be evaluated on a device before interpreting timing measurements.
- The repository contains model artifacts; the documented camera implementation uses Vision, and the separate TensorFlow Lite artifacts are not established as part of the active inference path.

## Next engineering milestones

1. Export real, consented timestamped pose observations and hand-label candidate kick events.
2. Measure detection precision, recall and event timing error on held-out recordings.
3. Calibrate the camera geometry before attempting physical velocity estimates.
4. Investigate ball tracking, joint-angle calculations and trajectory estimation separately.
5. Add device-level integration tests and documented benchmark conditions.

This is a collaborative student project, with AI-assisted offline validation and documentation additions.
