"""YOLOv8-style ONNX detector adapter.

Important: exported YOLO output layouts differ. This parser expects a single
output shaped [1, 4 + classes, candidates] or [1, candidates, 4 + classes],
with xywh box values in input-image pixels and class scores after xywh.
Verify this assumption against your own model before field use.
"""
from pathlib import Path
import cv2
import numpy as np

class WasteDetector:
    def __init__(self, model_path, class_names, input_size=(640, 640),
                 confidence=0.45, iou=0.45, session=None):
        self.model_path = str(model_path)
        self.class_names = list(class_names)
        self.input_size = tuple(input_size)
        self.confidence = float(confidence)
        self.iou = float(iou)
        if session is not None:
            self.session = session
        else:
            if not Path(self.model_path).is_file():
                raise FileNotFoundError(
                    f"ONNX model missing: {self.model_path}. Copy your trained model to models/best.onnx"
                )
            import onnxruntime as ort
            self.session = ort.InferenceSession(
                self.model_path, providers=["CPUExecutionProvider"]
            )
        self.input_name = self.session.get_inputs()[0].name

    def _preprocess(self, frame):
        h, w = frame.shape[:2]
        target_w, target_h = self.input_size
        scale = min(target_w / w, target_h / h)
        new_w, new_h = int(round(w * scale)), int(round(h * scale))
        resized = cv2.resize(frame, (new_w, new_h))
        canvas = np.full((target_h, target_w, 3), 114, dtype=np.uint8)
        pad_x = (target_w - new_w) // 2
        pad_y = (target_h - new_h) // 2
        canvas[pad_y:pad_y+new_h, pad_x:pad_x+new_w] = resized
        blob = canvas[:, :, ::-1].astype(np.float32) / 255.0
        blob = np.transpose(blob, (2, 0, 1))[None, ...]
        return blob, scale, pad_x, pad_y, (w, h)

    def detect(self, frame):
        tensor, scale, pad_x, pad_y, original_size = self._preprocess(frame)
        outputs = self.session.run(None, {self.input_name: tensor})
        if not outputs:
            return []
        pred = np.asarray(outputs[0])
        if pred.ndim == 3:
            pred = pred[0]
        if pred.ndim != 2:
            raise ValueError(f"Unsupported ONNX output rank/shape: {pred.shape}")
        # Normalize to [candidates, attributes].
        if pred.shape[0] < pred.shape[1] and pred.shape[0] <= len(self.class_names) + 8:
            pred = pred.T
        if pred.shape[1] < 5:
            raise ValueError(f"Unexpected detector output shape: {pred.shape}")

        boxes, scores, class_ids = [], [], []
        for row in pred:
            class_scores = row[4:]
            if class_scores.size == 0:
                continue
            class_id = int(np.argmax(class_scores))
            score = float(class_scores[class_id])
            if score < self.confidence:
                continue
            cx, cy, bw, bh = map(float, row[:4])
            x1 = (cx - bw / 2 - pad_x) / scale
            y1 = (cy - bh / 2 - pad_y) / scale
            x2 = (cx + bw / 2 - pad_x) / scale
            y2 = (cy + bh / 2 - pad_y) / scale
            boxes.append([x1, y1, x2-x1, y2-y1])
            scores.append(score)
            class_ids.append(class_id)

        indices = cv2.dnn.NMSBoxes(boxes, scores, self.confidence, self.iou)
        detections = []
        if len(indices):
            for idx in np.array(indices).flatten():
                cid = class_ids[int(idx)]
                if cid >= len(self.class_names):
                    continue
                x, y, w, h = boxes[int(idx)]
                detections.append({
                    "class_id": cid,
                    "label": self.class_names[cid],
                    "confidence": scores[int(idx)],
                    "bbox": [max(0, int(x)), max(0, int(y)),
                             max(0, int(x+w)), max(0, int(y+h))]
                })
        return detections
