from enum import Enum, auto
import time

class State(Enum):
    IDLE = auto()
    SEARCH = auto()
    APPROACH = auto()
    COLLECT = auto()
    RETURN_TO_START = auto()
    HUMAN_STOP = auto()
    OBSTACLE_STOP = auto()
    BIN_FULL = auto()
    GPS_WAIT = auto()

WASTE_LABELS = {
    "cardboard_waste", "electronic_waste", "medical_waste",
    "organic_waste", "plastic_waste", "rubber_waste"
}

class RobotController:
    """High-level safe state machine. All motor interfaces must expose set_speed/stop."""
    def __init__(self, left_motor, right_motor, conveyor_motor, config,
                 clock=time.monotonic):
        self.left = left_motor
        self.right = right_motor
        self.conveyor = conveyor_motor
        self.config = config
        self.clock = clock
        self.state = State.IDLE
        self.collection_started = None
        self.bin_clearance_before = None
        self.start_position = config["control"]["start_waypoint"]
        self.returning = False

    def stop_all(self):
        self.left.stop()
        self.right.stop()
        self.conveyor.stop()

    def _drive(self, left, right):
        max_speed = float(self.config["control"]["max_motor_speed"])
        self.left.set_speed(max(-max_speed, min(max_speed, left)))
        self.right.set_speed(max(-max_speed, min(max_speed, right)))

    def step(self, detections, left_cm, right_cm, bin_cm, current_gps=None):
        if any(d.get("label") == "Human" for d in detections):
            self.stop_all()
            self.state = State.HUMAN_STOP
            return self.state

        if bin_cm is not None and bin_cm <= self.config["sensors"]["bin_full_distance_cm"]:
            self.stop_all()
            self.state = State.BIN_FULL
            if self.config["control"]["return_to_start_when_bin_full"]:
                self.returning = True
                self.state = State.RETURN_TO_START
            return self.state

        obstacle_limit = self.config["sensors"]["obstacle_stop_cm"]
        if ((left_cm is not None and left_cm < obstacle_limit) or
            (right_cm is not None and right_cm < obstacle_limit)):
            self.stop_all()
            self.state = State.OBSTACLE_STOP
            return self.state

        if self.returning:
            self.stop_all()
            # Waypoint motor guidance is intentionally not automatic here:
            # safe GPS heading/steering requires validated heading feedback.
            self.state = State.GPS_WAIT if current_gps is None else State.RETURN_TO_START
            return self.state

        targets = [d for d in detections if d.get("label") in WASTE_LABELS]
        if not targets:
            self.stop_all()
            self.state = State.SEARCH
            return self.state

        target = max(targets, key=lambda d: d.get("confidence", 0))
        x1, _, x2, _ = target["bbox"]
        frame_width = max(1, int(self.config.get("_frame_width", 640)))
        center_error = ((x1 + x2) / 2) / frame_width - 0.5
        tolerance = float(self.config["control"]["target_center_tolerance"])

        if self.state != State.COLLECT:
            self.bin_clearance_before = bin_cm
            self.collection_started = self.clock()
            self.state = State.APPROACH

        if self.state == State.APPROACH:
            if abs(center_error) > tolerance:
                turn = min(0.18, abs(center_error) * 0.5)
                if center_error < 0:
                    self._drive(-turn, turn)
                else:
                    self._drive(turn, -turn)
            else:
                self._drive(0.12, 0.12)
            self.conveyor.stop()
            self.state = State.COLLECT
            self.collection_started = self.clock()
            return self.state

        if self.state == State.COLLECT:
            self.stop_all()
            self.conveyor.set_speed(0.25)
            delta = float(self.config["sensors"]["bin_collection_delta_cm"])
            collected = (
                bin_cm is not None and self.bin_clearance_before is not None and
                self.bin_clearance_before - bin_cm >= delta
            )
            timed_out = self.clock() - self.collection_started > float(
                self.config["control"]["collection_timeout_s"]
            )
            if collected or timed_out:
                self.conveyor.stop()
                self.state = State.SEARCH
                self.collection_started = None
                self.bin_clearance_before = None
            return self.state

        return self.state
