import cv2

def main():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        raise SystemExit("Camera not available at index 0")
    ok, frame = cap.read()
    cap.release()
    if not ok:
        raise SystemExit("Camera opened but frame capture failed")
    print("Camera OK:", frame.shape)

if __name__ == "__main__":
    main()
