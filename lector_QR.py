import cv2
import pandas as pd
from datetime import datetime

# -------- Configuración y estructuras de datos --------
asistencia = []          # lista de [matricula, hora]
vistos = set()           # conjunto para evitar duplicados rápidamente

# Inicializar cámara
cap = cv2.VideoCapture(0)  # 0 = cámara web por defecto
if not cap.isOpened():
    raise RuntimeError("No se pudo abrir la cámara. Verifica permisos o el índice del dispositivo.")

detector = cv2.QRCodeDetector()

print("Escanea los QR, presiona 'q' para terminar...")

# -------- Bucle de captura --------
while True:
    ret, frame = cap.read()
    if not ret:
        print("No se pudo leer un frame de la cámara. Terminando...")
        break

    # Intentar detectar y decodificar múltiples QR
    decoded_info = []
    points = None
    try:
        # OpenCV >= 4.5.2 suele retornar: retval, decoded_info, points, straight_qrcode
        retval, decoded_info, points, _ = detector.detectAndDecodeMulti(frame)
        if not retval:
            decoded_info = []
    except Exception:
        # Fallback para versiones sin detectAndDecodeMulti
        data, pts, _ = detector.detectAndDecode(frame)
        if data:
            decoded_info = [data]
            points = None  # No dibujamos en fallback

    # Procesar cada QR decodificado
    for data in decoded_info:
        if not data:
            continue
        matricula = data.strip()
        if matricula and matricula not in vistos:
            vistos.add(matricula)
            hora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            asistencia.append([matricula, hora])
            print(f"✔ Asistencia registrada: {matricula} a las {hora}")

    # Dibujar contornos si hay puntos de los QR
    if points is not None:
        # points es una lista/array de polígonos (4 puntos por QR)
        for qr_pts in points:
            # qr_pts: shape (4, 2)
            pts = qr_pts.astype(int).reshape(-1, 1, 2)
            cv2.polylines(frame, [pts], isClosed=True, color=(0, 255, 0), thickness=2)

    cv2.imshow("Escaneo QR", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# -------- Liberar recursos --------
cap.release()
cv2.destroyAllWindows()

# -------- Guardar resultados --------
# Usamos CSV para evitar dependencia de 'openpyxl'
df = pd.DataFrame(asistencia, columns=["Matricula", "Hora"])
df.to_csv("asistencia.csv", index=False, encoding="utf-8")
print("✅ Asistencia guardada en asistencia.csv")