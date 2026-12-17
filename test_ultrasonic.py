from robot.ultrasonic import DistanceFilter

def test_distance_filter_median():
    f = DistanceFilter(3)
    assert f.update(20) == 20
    f.update(22)
    assert f.update(21) == 21
    assert f.update(None) == 21
