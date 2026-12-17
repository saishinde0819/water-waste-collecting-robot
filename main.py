import argparse
import logging
import signal
import time
from pathlib import Path
from .config import load_config
from .camera import Camera
from .detector import WasteDetector
from .ultrasonic import UltrasonicSensor, DistanceFilter
from .gps import GPSReader
from .motor import MockMotor, BTS7960Motor
from .controller import RobotController

def build_gpio(config):
    if config["hardware"]["gpio_backend"] == "mock":
        return None
    import RPi.GPIO as GPIO
    GPIO.setmode(GPIO.BCM)
    GPIO.setwarnings(False)
    return GPIO

def build_motors(config, gpio, dry_run):
    if dry_run or not config["hardware"]["enable_motors"] or gpio is None:
        return MockMotor("left"), MockMotor("right"), MockMotor("conveyor")
    pins = config["gpio_bcm"]["motor"]
    def make(prefix):
        return BTS7960Motor(
            prefix, pins[f"{prefix}_rpwm"], pins[f"{prefix}_lpwm"],
            pins[f"{prefix}_ren"], pins[f"{prefix}_len"], gpio
        )
    return make("left"), make("right"), make("conveyor")

def main():
    parser = argparse.ArgumentParser(description="Water Waste Collecting Robot")
    parser.add_argument("--config", default="config.yaml")
    parser.add_argument("--dry-run", action="store_true",
                        help="Never energize motors; use mock motor outputs")
    args = parser.parse_args()
    cfg = load_config(args.config)
    logging.basicConfig(
        level=getattr(logging, cfg.get("project", {}).get("log_level", "INFO")),
        format="%(asctime)s %(levelname)s %(message)s"
    )
    log = logging.getLogger("water-robot")
    gpio = build_gpio(cfg)
    motors = build_motors(cfg, gpio, args.dry_run)
    left_motor, right_motor, conveyor_motor = motors
    controller = RobotController(left_motor, right_motor, conveyor_motor, cfg)

    camera = Camera(cfg["hardware"]["camera_backend"], cfg["hardware"]["camera_index"])
    detector = None
    gps = None
    sensors = {}
    filters = {}
    running = True

    def stop_handler(_sig, _frame):
        nonlocal running
        running = False
    signal.signal(signal.SIGINT, stop_handler)
    signal.signal(signal.SIGTERM, stop_handler)

    try:
        if gpio is None and not args.dry_run:
            log.warning("GPIO backend is mock. Motor outputs will remain simulated.")
        if cfg["hardware"]["gpio_backend"] == "rpi":
            pin_cfg = cfg["gpio_bcm"]["ultrasonic"]
            for side in ("left", "right", "bin"):
                sensors[side] = UltrasonicSensor(
                    pin_cfg[f"{side}_trigger"], pin_cfg[f"{side}_echo"],
                    cfg["sensors"]["ultrasonic_timeout_s"], gpio=gpio
                )
                filters[side] = DistanceFilter(cfg["sensors"]["sensor_filter_samples"])
        else:
            log.warning("Ultrasonic sensors are not initialized with mock GPIO backend.")

        camera.open()
        model = cfg["model"]
        detector = WasteDetector(
            model["path"], model["class_names"],
            (model["input_width"], model["input_height"]),
            model["confidence_threshold"], model["iou_threshold"]
        )
        try:
            gps = GPSReader(cfg["hardware"]["gps_port"], cfg["hardware"]["gps_baudrate"])
        except Exception as exc:
            log.warning("GPS unavailable: %s", exc)

        log.info("Robot started. dry_run=%s motors_enabled=%s",
                 args.dry_run, cfg["hardware"]["enable_motors"])
        while running:
            ok, frame = camera.read()
            if not ok:
                log.warning("Camera frame unavailable")
                controller.stop_all()
                time.sleep(0.2)
                continue
            cfg["_frame_width"] = frame.shape[1]
            detections = detector.detect(frame)
            distances = {}
            for side in ("left", "right", "bin"):
                raw = sensors[side].distance_cm() if side in sensors else None
                distances[side] = filters[side].update(raw) if side in filters else None
            gps_fix = gps.read_fix() if gps else None
            state = controller.step(
                detections, distances["left"], distances["right"],
                distances["bin"], gps_fix
            )
            log.info("state=%s detections=%d distances=%s",
                     state.name, len(detections), distances)
            time.sleep(1.0 / max(1, int(cfg["control"]["loop_hz"])))
    except Exception:
        log.exception("Robot stopped due to an error")
        raise
    finally:
        controller.stop_all()
        camera.close()
        if gps:
            gps.close()
        for motor in motors:
            if hasattr(motor, "close"):
                motor.close()
        if gpio is not None:
            gpio.cleanup()
        log.info("All controllable outputs stopped.")

if __name__ == "__main__":
    main()
