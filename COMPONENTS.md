# Hardware bill of materials

| Qty | Component | Purpose / notes |
|---:|---|---|
| 1 | Raspberry Pi 4B, 4GB | Main compute |
| 1 | Raspberry Pi camera / compatible camera | Image capture |
| 1 | microSD card and suitable Pi supply | OS and compute power |
| 3 | BTS7960 H-bridge modules | Left drive, right drive, conveyor drive |
| As required | 12V Johnson geared DC motors, 100 RPM | Propulsion and conveyor |
| 3 | JSN-SR04T ultrasonic modules | Left front, right front, bin level |
| 1 | NEO-6M GPS | Position |
| 1 | 12V battery with protection | Motor power |
| 1 | 5V regulated supply sized for Pi | Logic supply; do not power motors from Pi |
| As required | Fuses, switch, emergency stop, connectors, wiring | Electrical safety |
| As required | Level shifters / resistor dividers | Echo signal level compatibility |

Measure motor operating and stall current before selecting battery, wiring, fuse,
connectors, and motor-driver cooling. Do not assume a BTS7960 board's advertised
current is its continuous safe current in your installation.
