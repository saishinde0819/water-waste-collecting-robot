class Camera:
    def __init__(self, backend="opencv", camera_index=0):
        self.backend = backend
        self.camera_index = camera_index
        self.capture = None
        self.picam = None

    def open(self):
        if self.backend == "picamera2":
            from picamera2 import Picamera2
            self.picam = Picamera2()
            config = self.picam.create_preview_configuration(
                main={"size": (640, 480), "format": "RGB888"}
            )
            self.picam.configure(config)
            self.picam.start()
        else:
            import cv2
            self.capture = cv2.VideoCapture(self.camera_index)
            if not self.capture.isOpened():
                raise RuntimeError(f"Cannot open camera index {self.camera_index}")

    def read(self):
        if self.backend == "picamera2":
            frame = self.picam.capture_array()
            import cv2
            return True, cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
        if self.capture is None:
            raise RuntimeError("Camera is not open")
        return self.capture.read()

    def close(self):
        if self.capture is not None:
            self.capture.release()
            self.capture = None
        if self.picam is not None:
            self.picam.stop()
            self.picam = None
