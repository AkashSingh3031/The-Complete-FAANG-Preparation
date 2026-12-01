# Real-time face mask detection (archived)

A 2021 computer-vision project: a MobileNetV2-based classifier trained on images of faces
with and without masks, used with an OpenCV face detector to label faces in a webcam stream.

**Status:** reference only, not maintained. See the [legacy archive notes](../README.md).

## Files

| File | Purpose |
|---|---|
| `train_mask_detector.py` | Trains the classifier on `dataset/with-mask` and `dataset/without-mask`; writes `mask_detector.model` and `plot.png` |
| `detect_mask_video.py` | Loads the face detector from `face-detector/` and the trained model, then classifies faces from the webcam |
| `dataset/` | Training images in two class folders |
| `face-detector/` | Pre-trained Caffe face detector (`deploy.prototxt` and weights) |
| `mask_detector.model` | Trained model produced by the training script |
| `legacy-deps.txt` | The dependency list (renamed from `requirements.txt` so dependency scanners ignore it) |

## Dependencies (as recorded, not maintained)

The versions below are what `legacy-deps.txt` lists. They were last touched by
automated update pull requests, not by anyone re-running the project, so the combination
is **not known to work together**.

| Package | Recorded version |
|---|---|
| tensorflow | >= 1.15.2 |
| keras | 3.13.2 |
| imutils | 0.5.3 |
| numpy | 1.22.0 |
| opencv-python | >= 4.2.0.32 |
| matplotlib | 3.2.1 |
| scipy | 1.10.0 |

## Known issues

- `train_mask_detector.py` contains a hard-coded Windows dataset path (`DIRECTORY = r"C:\Users\..."`) that must be changed to the local `dataset` folder before it can run.
- The scripts were syntax-checked by the repository's verifier but have **not been executed** here.
- `detect_mask_video.py` needs a webcam.
