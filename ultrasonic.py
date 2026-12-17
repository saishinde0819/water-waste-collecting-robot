import time
from collections import deque

class UltrasonicSensor:
    def __init__(self, trigger_pin, echo_pin, timeout_s=0.03,
                 gpio=None, clock=time.monotonic, sleep=time.sleep):
        self.trigger_pin = trigger_pin
        self.echo_pin = echo_pin
        self.timeout_s = timeout_s
        self.clock = clock
        self.sleep = sleep
        if gpio is None:
            import RPi.GPIO as GPIO
            gpio = GPIO
        self.gpio = gpio
        self.gpio.setup(self.trigger_pin, self.gpio.OUT)
        self.gpio.setup(self.echo_pin, self.gpio.IN)
        self.gpio.output(self.trigger_pin, False)

    def distance_cm(self):
        self.gpio.output(self.trigger_pin, False)
        self.sleep(0.0002)
        self.gpio.output(self.trigger_pin, True)
        self.sleep(0.00001)
        self.gpio.output(self.trigger_pin, False)

        start_wait = self.clock()
        while self.gpio.input(self.echo_pin) == 0:
            if self.clock() - start_wait > self.timeout_s:
                return None
        pulse_start = self.clock()
        while self.gpio.input(self.echo_pin) == 1:
            if self.clock() - pulse_start > self.timeout_s:
                return None
        pulse_end = self.clock()
        return round((pulse_end - pulse_start) * 17150, 2)

class DistanceFilter:
    def __init__(self, samples=3):
        self.values = deque(maxlen=max(1, int(samples)))

    def update(self, value):
        if value is not None and value > 0:
            self.values.append(float(value))
        if not self.values:
            return None
        return sorted(self.values)[len(self.values)//2]
