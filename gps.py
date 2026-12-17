class GPSReader:
    def __init__(self, port="/dev/serial0", baudrate=9600, serial_obj=None):
        if serial_obj is not None:
            self.serial = serial_obj
        else:
            import serial
            self.serial = serial.Serial(port, baudrate=baudrate, timeout=1)

    def read_fix(self):
        import pynmea2
        line = self.serial.readline().decode("ascii", errors="ignore").strip()
        if not line.startswith("$"):
            return None
        try:
            msg = pynmea2.parse(line)
        except pynmea2.ParseError:
            return None
        if not hasattr(msg, "latitude") or not hasattr(msg, "longitude"):
            return None
        lat, lon = float(msg.latitude), float(msg.longitude)
        if lat == 0.0 and lon == 0.0:
            return None
        return {"latitude": lat, "longitude": lon}

    def close(self):
        if self.serial:
            self.serial.close()
