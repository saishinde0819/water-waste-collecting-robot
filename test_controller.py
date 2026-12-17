from robot.controller import RobotController, State
from robot.motor import MockMotor
from robot.config import load_config

def make_controller():
    cfg = load_config("config.yaml")
    left, right, conv = MockMotor("l"), MockMotor("r"), MockMotor("c")
    return RobotController(left, right, conv, cfg), left, right, conv

def test_human_detection_stops_all():
    c, l, r, conv = make_controller()
    state = c.step([{"label":"Human"}], None, None, 100)
    assert state == State.HUMAN_STOP
    assert l.last_speed == r.last_speed == conv.last_speed == 0

def test_obstacle_stops_all():
    c, l, r, conv = make_controller()
    state = c.step([], 20, 100, 100)
    assert state == State.OBSTACLE_STOP
    assert l.last_speed == r.last_speed == conv.last_speed == 0

def test_no_target_stops_and_searches():
    c, l, r, conv = make_controller()
    state = c.step([], 100, 100, 100)
    assert state == State.SEARCH
    assert l.last_speed == r.last_speed == conv.last_speed == 0
