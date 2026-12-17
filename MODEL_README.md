# ONNX model

Copy your trained model to `models/best.onnx`.

The model is intentionally not bundled because it is user-trained, may be large,
and may have separate licensing/redistribution restrictions.

Before running:
1. Confirm it loads with ONNX Runtime on the Raspberry Pi.
2. Check input tensor name, shape, type, and preprocessing requirements.
3. Check output tensor shape and box encoding.
4. Confirm class order matches `config.yaml`.
5. Compare several detections against known test images.

The included detector parser is for a common YOLOv8-style detection export. It
may need adaptation for your exact YOLO version/export options.
