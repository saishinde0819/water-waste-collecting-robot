from robot.navigation import haversine_m, bearing_deg, angle_error_deg

def test_haversine_same_point():
    assert haversine_m(18.0, 73.0, 18.0, 73.0) == 0

def test_bearing_north():
    assert abs(bearing_deg(0, 0, 1, 0) - 0) < 0.01

def test_angle_wrap():
    assert angle_error_deg(10, 350) == 20
