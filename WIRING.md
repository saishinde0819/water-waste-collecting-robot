# Wiring guide (verify module labels and exact board revision)

## Power architecture

- Battery positive -> correctly rated fuse -> main switch / emergency stop ->
  motor-driver motor supply input.
- Battery negative -> motor-driver power ground.
- Raspberry Pi powered from a separate regulated 5V supply sized for the Pi.
- Join signal grounds at a suitable common ground point so GPIO and driver logic
  share a reference. Keep high motor current out of Pi ground traces/wires.
- Do not feed 12V into Raspberry Pi 5V, 3V3, or GPIO pins.
- Confirm the exact BTS7960 module's B+/B-, M+/M-, VCC, GND, RPWM, LPWM, R_EN,
  and L_EN labels from its own documentation.

## BTS7960 motor drivers

For each driver, connect its motor supply and motor terminals according to the
module documentation. Connect logic VCC/GND and RPWM/LPWM/R_EN/L_EN to the
configured GPIOs. The software uses one BTS7960 channel for left propulsion,
one for right propulsion, and one for the conveyor. If your physical motor
arrangement differs, update the design and software mapping. If your two conveyor motors share the single conveyor BTS7960 channel as in your prototype description, verify the combined startup/stall current and the driver's thermal limits first. The motors must be wired with correct polarity for the same conveyor direction; do not parallel motors until the driver and power wiring are confirmed suitable.

Do not connect or disconnect motors while the battery is live. Check polarity
and direction with the robot mechanically secured and wheels/propellers removed
or safely lifted.

## JSN-SR04T ultrasonic sensors

Each sensor needs VCC, GND, TRIG, and ECHO. TRIG from a Pi 3.3V GPIO is commonly
accepted by many modules but check the exact module revision. ECHO may be 5V.
Measure it and use a correctly calculated resistor divider or a 3.3V logic
level shifter before the Pi GPIO. Never assume direct Echo-to-GPIO is safe.

Three sensors are configured as:
- Left front: obstacle distance.
- Right front: obstacle distance.
- Bin level: downward-looking clearance measurement.

Avoid triggering all ultrasonic sensors simultaneously; cross-talk can cause
false readings. The current simple loop reads them sequentially.

## NEO-6M GPS

- GPS TX -> Pi UART RX.
- GPS GND -> Pi GND.
- GPS VCC according to the specific breakout board's input requirements.
- GPS RX is optional for receive-only NMEA operation.
- Test outdoors with a clear sky view. A connected serial port does not mean
  the receiver has a valid satellite fix.

## Camera

Connect the camera using the correct CSI connector/orientation for the camera
and Pi board, or use a supported USB camera. Verify with the OS camera tools.
