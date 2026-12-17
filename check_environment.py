import importlib.util
import platform
import sys

modules = ["cv2", "numpy", "yaml", "onnxruntime", "serial", "pynmea2"]
print("Python:", sys.version)
print("Platform:", platform.platform())
for name in modules:
    found = importlib.util.find_spec(name) is not None
    print(f"{name}: {'OK' if found else 'MISSING'}")
try:
    from picamera2 import Picamera2
    print("picamera2: OK")
except Exception:
    print("picamera2: unavailable (required only for picamera2 backend)")
