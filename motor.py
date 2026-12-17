"""BTS7960 dual-PWM motor abstraction. Outputs are disabled by default."""
class MockMotor:
    def __init__(self, name="mock"):
        self.name = name
        self.last_speed = 0.0
        self.history = []

    def set_speed(self, speed):
        self.last_speed = max(-1.0, min(1.0, float(speed)))
        self.history.append(self.last_speed)

    def stop(self):
        self.set_speed(0.0)

class BTS7960Motor:
    def __init__(self, name, rpwm, lpwm, ren, len_pin, gpio, pwm_hz=1000):
        self.name = name
        self.gpio = gpio
        self.rpwm_pin, self.lpwm_pin = rpwm, lpwm
        self.ren_pin, self.len_pin = ren, len_pin
        for pin in (rpwm, lpwm, ren, len_pin):
            self.gpio.setup(pin, self.gpio.OUT)
        self.gpio.output(ren, self.gpio.HIGH)
        self.gpio.output(len_pin, self.gpio.HIGH)
        self.r_pwm = self.gpio.PWM(rpwm, pwm_hz)
        self.l_pwm = self.gpio.PWM(lpwm, pwm_hz)
        self.r_pwm.start(0)
        self.l_pwm.start(0)

    def set_speed(self, speed):
        speed = max(-1.0, min(1.0, float(speed)))
        duty = abs(speed) * 100.0
        if speed > 0:
            self.l_pwm.ChangeDutyCycle(0)
            self.r_pwm.ChangeDutyCycle(duty)
        elif speed < 0:
            self.r_pwm.ChangeDutyCycle(0)
            self.l_pwm.ChangeDutyCycle(duty)
        else:
            self.r_pwm.ChangeDutyCycle(0)
            self.l_pwm.ChangeDutyCycle(0)

    def stop(self):
        self.set_speed(0)

    def close(self):
        self.stop()
        self.r_pwm.stop()
        self.l_pwm.stop()
        self.gpio.output(self.ren_pin, self.gpio.LOW)
        self.gpio.output(self.len_pin, self.gpio.LOW)
