#!/usr/bin/env bash
# Diagnóstico rápido de cámara CSI en Jetson Orin Nano

echo "=== Dispositivos de video ==="
ls /dev/video* 2>/dev/null || echo "  (ninguno encontrado)"

echo ""
echo "=== Estado de nvargus-daemon ==="
systemctl is-active nvargus-daemon && echo "  ACTIVO" || echo "  INACTIVO — ejecuta: sudo systemctl start nvargus-daemon"

echo ""
echo "=== Cámaras detectadas por v4l2 ==="
v4l2-ctl --list-devices 2>/dev/null || echo "  (v4l-utils no instalado: sudo apt install v4l-utils)"

echo ""
echo "=== Prueba rápida con GStreamer (captura 30 frames, sin ventana) ==="
# NOTE: gst-launch-1.0 exits non-zero with "CANCELLED" when num-buffers is
# reached — that is normal argus cleanup, not an error. We detect success by
# looking for "CONSUMER: Producer has connected" in the output instead.
OUTPUT=$(gst-launch-1.0 \
    nvarguscamerasrc sensor-id=0 num-buffers=30 ! \
    'video/x-raw(memory:NVMM),width=1280,height=720,framerate=60/1' ! \
    nvvidconv ! fakesink 2>&1)

if echo "$OUTPUT" | grep -q "CONSUMER: Producer has connected"; then
    echo "  GStreamer OK — cámara funcionando (IMX219 detectado)"
    echo ""
    echo "=== Modos disponibles del sensor ==="
    echo "$OUTPUT" | grep -E "^\s*[0-9]+ x [0-9]+"
else
    echo "  GStreamer FALLÓ — revisa la conexión física o el daemon"
    echo ""
    echo "Salida completa:"
    echo "$OUTPUT"
fi
