# System overview

## Functional sequence

1. Camera captures a frame.
2. ONNX detector classifies visible objects.
3. Human detection has priority and commands all motor interfaces to stop.
4. Front ultrasonic readings provide a simple obstacle stop interlock.
5. Waste detection initiates the collection state.
6. Conveyor runs until the bin-level sensor indicates a configured clearance
   reduction, or a timeout occurs.
7. Bin-full threshold requests return-to-start mode.
8. GPS position can be used by a separately validated waypoint controller.

## Current implementation boundary

The repository provides camera inference, a basic detector parser, ultrasonic
readings, GPS NMEA parsing, motor abstraction, a safety-oriented collection state
machine, and waypoint geometry helpers.

It does **not** yet provide a validated autonomous steering solution from GPS
alone. The high-level controller deliberately stops the robot in return mode
rather than guessing heading and steering. Add an IMU/compass or validated
course-over-ground controller, test it in a controlled area, and implement a
hardware emergency stop before enabling autonomous return movement.
