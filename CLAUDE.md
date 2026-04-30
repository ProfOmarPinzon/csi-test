# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project purpose

Test and demo CSI camera access on a **Jetson Orin Nano** (JetPack / L4T) using GStreamer and OpenCV.

## Key dependencies

- OpenCV built with GStreamer support (standard in JetPack)
- `nvarguscamerasrc` GStreamer plugin (part of NVIDIA's multimedia stack)
- `nvargus-daemon` system service (must be running)
- `v4l-utils` (optional, for diagnostics)

## Commands

### Diagnose camera first
```bash
./check_camera.sh
```

### Live preview (sensor 0, 1080p30)
```bash
python3 csi_camera_test.py
```

### Headless FPS test (no display)
```bash
python3 csi_camera_test.py --no-display
```

### Modos del sensor IMX219 (presets nombrados)
```bash
python3 csi_camera_test.py --mode 720p60    # 1280x720 @ 60fps
python3 csi_camera_test.py --mode 1080p     # 1920x1080 @ 30fps (default)
python3 csi_camera_test.py --mode wide      # 3280x1848 @ 28fps
python3 csi_camera_test.py --mode full      # 3280x2464 @ 21fps
python3 csi_camera_test.py --mode 1232p     # 1640x1232 @ 30fps
```

`--flip` values: `0`=none, `2`=180°, `4`=horizontal, `6`=vertical

## Architecture

```
nvarguscamerasrc  →  NVMM buffer (NV12)
      ↓
nvvidconv (flip, resize, format convert)
      ↓
videoconvert  →  BGR frame
      ↓
OpenCV (display / snapshot / FPS overlay)
```

`nvarguscamerasrc` is NVIDIA's ISP-backed source — it handles sensor bring-up, AE, AWB, and outputs frames into NVMM (GPU-pinned) memory. `nvvidconv` does the zero-copy format conversion before handing off to the CPU-side OpenCV pipeline.

## Sensor detectado

- **IMX219** en `/dev/video0` (sensor-id=0)
- Modos confirmados: 3280x2464@21, 3280x1848@28, 1920x1080@30, 1640x1232@30, 1280x720@60

## Common failure modes

| Symptom | Fix |
|---|---|
| `cap.isOpened()` returns False | Start daemon: `sudo systemctl start nvargus-daemon` |
| `check_camera.sh` muestra "FALLÓ" | Verificar: el mensaje "CANCELLED" de argus al final es normal; buscar "Producer has connected" para confirmar éxito |
| GStreamer pipeline error real | Verificar cable CSI ribbon y orientación del conector |
| Green/corrupted image | Wrong `format` o `flip-method` en pipeline |
