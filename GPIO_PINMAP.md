# GPIO pin map

The BCM numbers in `config.yaml` are **example placeholders** to make the software
configurable. They are not confirmed to match the physical robot wiring. Verify
each wire with a continuity check and Raspberry Pi pinout before enabling GPIO.

| Function | BCM pin key | Example BCM |
|---|---|---:|
| Left ultrasonic TRIG | left_trigger | 5 |
| Left ultrasonic ECHO | left_echo | 6 |
| Right ultrasonic TRIG | right_trigger | 13 |
| Right ultrasonic ECHO | right_echo | 19 |
| Bin ultrasonic TRIG | bin_trigger | 26 |
| Bin ultrasonic ECHO | bin_echo | 21 |
| Left BTS7960 RPWM / LPWM | left_rpwm / left_lpwm | 12 / 16 |
| Left BTS7960 R_EN / L_EN | left_ren / left_len | 20 / 25 |
| Right BTS7960 RPWM / LPWM | right_rpwm / right_lpwm | 18 / 23 |
| Right BTS7960 R_EN / L_EN | right_ren / right_len | 24 / 27 |
| Conveyor BTS7960 RPWM / LPWM | conveyor_rpwm / conveyor_lpwm | 17 / 22 |
| Conveyor BTS7960 R_EN / L_EN | conveyor_ren / conveyor_len | 10 / 9 |

GPS NEO-6M typically uses UART TX/RX. On Raspberry Pi, the GPS TX connects to
the Pi UART RX, GPS RX to Pi UART TX only if configuration is needed, and grounds
must be common. Confirm module logic voltage and enable the UART in Raspberry Pi
configuration. The example serial device is `/dev/serial0`; verify on your OS.
