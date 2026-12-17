import math

def haversine_m(lat1, lon1, lat2, lon2):
    radius = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2-lat1)
    dl = math.radians(lon2-lon1)
    a = math.sin(dp/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2 * radius * math.atan2(math.sqrt(a), math.sqrt(1-a))

def bearing_deg(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(lon2-lon1)
    y = math.sin(dl) * math.cos(p2)
    x = math.cos(p1)*math.sin(p2) - math.sin(p1)*math.cos(p2)*math.cos(dl)
    return (math.degrees(math.atan2(y, x)) + 360) % 360

def angle_error_deg(target, current):
    return (target - current + 540) % 360 - 180

class WaypointNavigator:
    """Simple GPS waypoint helper; heading must be supplied from course/IMU."""
    def __init__(self, radius_m=3.0):
        self.radius_m = radius_m

    def distance_to(self, current, target):
        return haversine_m(current["latitude"], current["longitude"],
                           target["latitude"], target["longitude"])

    def bearing_to(self, current, target):
        return bearing_deg(current["latitude"], current["longitude"],
                           target["latitude"], target["longitude"])

    def reached(self, current, target):
        return self.distance_to(current, target) <= self.radius_m
