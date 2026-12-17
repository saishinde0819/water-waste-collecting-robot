# Testing

## Unit tests (no robot hardware required)

```bash
pytest -q
```

## Environment checks

```bash
python scripts/check_environment.py
```

## Camera test

```bash
python scripts/test_camera.py
```

## Safe application dry run

```bash
python -m robot.main --dry-run
```

For hardware-in-the-loop testing, first validate sensors individually and then
motor drivers with the robot restrained. Never test propulsion near people.
