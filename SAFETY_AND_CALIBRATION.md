# Safety and calibration checklist

## Before connecting power
- [ ] Verify all GPIO BCM pins against physical wiring.
- [ ] Verify 3.3V GPIO levels; level-shift any 5V Echo output.
- [ ] Confirm common signal ground and separate motor power distribution.
- [ ] Confirm battery polarity, fuse rating, wire gauge, connectors, and switch.
- [ ] Confirm driver current/thermal suitability against motor stall current.
- [ ] Install an independent, accessible emergency stop that removes motor power.
- [ ] Secure robot and remove/disable propellers during bench testing.

## Software checks
- [ ] `hardware.enable_motors` remains false for software tests.
- [ ] `gpio_backend` remains mock until Raspberry Pi wiring is verified.
- [ ] Model input/output format and class ordering are confirmed.
- [ ] Camera and GPS work independently.
- [ ] Ultrasonic readings are stable and plausible.
- [ ] Human detection stops every motor output.
- [ ] Obstacle readings stop drive and conveyor outputs.
- [ ] Bin-full condition stops collection.
- [ ] SIGINT/SIGTERM causes all software-controlled outputs to stop.

## Calibration
1. Measure each ultrasonic sensor against known distances.
2. Check sensor blind zone, waterproof probe orientation, and water-surface
   reflections.
3. Determine bin empty clearance and bin-full clearance.
4. Tune `bin_collection_delta_cm` with actual collected objects.
5. Verify motor forward/reverse polarity at low duty cycle with the robot lifted.
6. Tune speed limits gradually; never begin with full duty.
7. Test GPS outdoors. Record stable coordinates for the actual start and
   destination locations.
8. Test GPS drift and waypoint radius while stationary and moving.
9. Test loss of camera, GPS, and sensor readings. The safe response should be stop.
10. Test the physical emergency stop independently of software.

## Important limitation
Software stopping is not a substitute for a physical emergency stop. A Pi crash,
GPIO failure, driver fault, or short circuit can defeat software-only safeguards.
