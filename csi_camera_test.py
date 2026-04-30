#!/usr/bin/env python3
"""
CSI Camera test for Jetson Orin Nano — sensor IMX219.
Uses GStreamer + nvarguscamerasrc via OpenCV.

Supported sensor modes (IMX219):
    3280x2464 @ 21fps  (full resolution)
    3280x1848 @ 28fps
    1920x1080 @ 30fps  ← default
    1640x1232 @ 30fps
    1280x720  @ 60fps  (highest framerate)

Usage:
    python3 csi_camera_test.py [--mode 720p60] [--flip 0]
    python3 csi_camera_test.py [--width 1920] [--height 1080] [--fps 30]

Controls:
    q / ESC  - quit
    s        - save snapshot to snapshot_<timestamp>.jpg
    i        - print current frame info
"""

import argparse
import time
import cv2

# Named presets matching the IMX219 sensor modes on this Jetson Orin Nano
SENSOR_MODES = {
    "full":   (3280, 2464, 21),
    "wide":   (3280, 1848, 28),
    "1080p":  (1920, 1080, 30),
    "1232p":  (1640, 1232, 30),
    "720p60": (1280,  720, 60),
}


def gstreamer_pipeline(sensor_id=0, width=1920, height=1080, fps=30,
                        display_width=960, display_height=540, flip_method=0):
    return (
        f"nvarguscamerasrc sensor-id={sensor_id} ! "
        f"video/x-raw(memory:NVMM), width={width}, height={height}, "
        f"format=NV12, framerate={fps}/1 ! "
        f"nvvidconv flip-method={flip_method} ! "
        f"video/x-raw, width={display_width}, height={display_height}, format=BGRx ! "
        f"videoconvert ! "
        f"video/x-raw, format=BGR ! "
        f"appsink max-buffers=1 drop=True"
    )


def main():
    parser = argparse.ArgumentParser(
        description="CSI camera test — Jetson Orin Nano (IMX219)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Sensor mode presets: " + ", ".join(
            f"{k} ({w}x{h}@{f})" for k, (w, h, f) in SENSOR_MODES.items()
        ),
    )
    parser.add_argument("--sensor-id", type=int, default=0, help="CSI sensor index (default: 0)")
    parser.add_argument("--mode", choices=SENSOR_MODES.keys(),
                        help="Named sensor mode preset (overrides --width/--height/--fps)")
    parser.add_argument("--width", type=int, default=1920, help="Capture width (default: 1920)")
    parser.add_argument("--height", type=int, default=1080, help="Capture height (default: 1080)")
    parser.add_argument("--fps", type=int, default=30, help="Frames per second (default: 30)")
    parser.add_argument("--flip", type=int, default=0,
                        help="Flip method: 0=none, 1=ccw90, 2=rot180, 3=cw90, 4=horiz, 6=vert")
    parser.add_argument("--no-display", action="store_true",
                        help="Run headless (print FPS only, no window)")
    args = parser.parse_args()

    if args.mode:
        args.width, args.height, args.fps = SENSOR_MODES[args.mode]

    pipeline = gstreamer_pipeline(
        sensor_id=args.sensor_id,
        width=args.width,
        height=args.height,
        fps=args.fps,
        flip_method=args.flip,
    )
    print(f"Pipeline:\n  {pipeline}\n")

    cap = cv2.VideoCapture(pipeline, cv2.CAP_GSTREAMER)
    if not cap.isOpened():
        print("ERROR: Could not open camera. Check:")
        print("  - Camera is physically connected to CSI port")
        print("  - nvargus-daemon is running: sudo systemctl status nvargus-daemon")
        print("  - Camera is detected: ls /dev/video*")
        return 1

    print(f"Camera opened — sensor-id={args.sensor_id} | {args.width}x{args.height} @ {args.fps}fps")
    print("Press  q / ESC  to quit,  s  to save snapshot,  i  for frame info\n")

    frame_count = 0
    fps_start = time.time()
    fps_display = 0.0

    while True:
        ret, frame = cap.read()
        if not ret:
            print("ERROR: Failed to grab frame.")
            break

        frame_count += 1
        elapsed = time.time() - fps_start
        if elapsed >= 1.0:
            fps_display = frame_count / elapsed
            frame_count = 0
            fps_start = time.time()

        if not args.no_display:
            cv2.putText(frame, f"FPS: {fps_display:.1f}", (20, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 2)
            cv2.imshow("CSI Camera — Jetson Orin Nano", frame)
            key = cv2.waitKey(1) & 0xFF
        else:
            print(f"\rFPS: {fps_display:.1f}", end="", flush=True)
            key = 0xFF

        if key in (ord("q"), 27):  # q or ESC
            break
        elif key == ord("s"):
            ts = time.strftime("%Y%m%d_%H%M%S")
            fname = f"snapshot_{ts}.jpg"
            cv2.imwrite(fname, frame)
            print(f"\nSnapshot saved: {fname}")
        elif key == ord("i"):
            h, w, c = frame.shape
            print(f"\nFrame: {w}x{h}, channels={c}, dtype={frame.dtype}, FPS={fps_display:.1f}")

    cap.release()
    cv2.destroyAllWindows()
    print("\nDone.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
