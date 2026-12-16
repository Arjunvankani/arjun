---
title: "Real-time object detection with OpenCV and a YOLO model, step by step"
date: 2026-12-16
tags: [opencv, computer-vision, tutorial]
summary: "The minimal loop for running a detector on a webcam, and the details that decide whether it feels real-time."
---

Running an object detector on live video is the "hello world" of applied computer vision. The basic loop is short. Making it feel real-time takes a few details.

## The loop

1. Open the camera with `cv2.VideoCapture(0)`.
2. Read a frame.
3. Preprocess: resize to the model's input size, convert BGR to RGB, normalise, and make a blob with `cv2.dnn.blobFromImage`.
4. Run the model (an exported ONNX detector, loaded with OpenCV's DNN module).
5. Post-process: decode boxes, filter by confidence, apply non-maximum suppression with `cv2.dnn.NMSBoxes`.
6. Draw boxes and labels, show the frame, repeat.

## Details that decide speed

- **Input size.** A smaller input, like 320 instead of 640, can multiply your frame rate. Test what accuracy you actually need.
- **Model size.** Nano and small variants exist for a reason.
- **Skip frames.** Detect every second or third frame and track in between.
- **Don't block the camera.** Read frames in one thread and infer in another, so you always process the latest frame instead of a growing backlog.
- **Measure.** Print frames per second and the time spent in each step. Often post-processing or drawing is slower than you think.

## Details that decide quality

- **Letterbox instead of stretching** when resizing, or boxes come out distorted.
- **Tune the confidence and NMS thresholds** on your own footage, not the defaults.
- **Test in real conditions:** bad lighting, motion blur, crowded scenes.

## Where it leads

Once detection works, the useful systems come next: counting, tracking with IDs, zones and alerts, or sending detected crops to a vision-language model for a description. The loop above is the foundation for all of them.
