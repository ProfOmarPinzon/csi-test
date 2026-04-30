# CSI Camera Test — Jetson Orin Nano
*Prof. O. Pinzón - FISI 2026*

Scripts para verificar y usar una cámara CSI (IMX219) en una Jetson Orin Nano con JetPack.

## Hardware probado

| Componente | Detalle |
|---|---|
| Placa | Jetson Orin Nano |
| Sensor | IMX219 (`/dev/video0`) |
| Interfaz | MIPI CSI-2 |

## Requisitos

- JetPack con `nvargus-daemon` activo
- `python3-opencv` instalado vía apt (incluye soporte GStreamer)
- NumPy **< 2** (el `cv2.so` del sistema fue compilado contra NumPy 1.x)

```bash
# Si hay error "numpy.core.multiarray failed to import":
pip3 install "numpy<2" --user
```

## Uso rápido

**1. Verificar que la cámara funciona:**
```bash
./check_camera.sh
```

**2. Preview en vivo (1920×1080 @ 30fps por defecto):**
```bash
python3 csi_camera_test.py
```

**3. Elegir modo del sensor:**
```bash
python3 csi_camera_test.py --mode 720p60   # máximo framerate
python3 csi_camera_test.py --mode full     # máxima resolución
```

**4. Sin pantalla (SSH / headless):**
```bash
python3 csi_camera_test.py --no-display
```

## Modos del sensor IMX219

| Preset | Resolución | FPS |
|---|---|---|
| `full` | 3280×2464 | 21 |
| `wide` | 3280×1848 | 28 |
| `1080p` | 1920×1080 | 30 |
| `1232p` | 1640×1232 | 30 |
| `720p60` | 1280×720 | 60 |

## Opciones de `csi_camera_test.py`

| Opción | Default | Descripción |
|---|---|---|
| `--mode` | — | Preset del sensor (sobreescribe width/height/fps) |
| `--sensor-id` | `0` | Índice CSI |
| `--width` | `1920` | Ancho de captura |
| `--height` | `1080` | Alto de captura |
| `--fps` | `30` | Frames por segundo |
| `--flip` | `0` | 0=normal, 2=180°, 4=horizontal, 6=vertical |
| `--no-display` | — | Modo headless, imprime FPS en consola |

**Teclas durante el preview:**

| Tecla | Acción |
|---|---|
| `q` / `ESC` | Salir |
| `s` | Guardar snapshot (`snapshot_YYYYMMDD_HHMMSS.jpg`) |
| `i` | Imprimir info del frame actual |

## Pipeline GStreamer

```
nvarguscamerasrc  →  NVMM (NV12)  →  nvvidconv  →  BGR  →  OpenCV
```

`nvarguscamerasrc` usa el ISP de NVIDIA (AE/AWB incluidos) y entrega frames en memoria GPU (`NVMM`). `nvvidconv` hace la conversión de formato sin copiar al CPU hasta el último paso.

## Problemas frecuentes

| Síntoma | Causa / Solución |
|---|---|
| `cap.isOpened()` retorna False | `sudo systemctl start nvargus-daemon` |
| `check_camera.sh` muestra "FALLÓ" con mensaje "CANCELLED" | Falso positivo — "CANCELLED" es limpieza normal de argus; si aparece "Producer has connected" antes, la cámara funciona |
| `numpy.core.multiarray failed to import` | NumPy 2.x instalado; bajar con `pip3 install "numpy<2" --user` |
| Imagen verde o corrompida | Verificar `--flip` o resolución no soportada por el sensor |
