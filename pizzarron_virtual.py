import cv2
import mediapipe as mp
import numpy as np
import math
from collections import deque

# Configuración de MediaPipe
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.9,
    min_tracking_confidence=0.9
)

# Captura de cámara
cap = cv2.VideoCapture(0)

# Imagen para dibujar (pizarra)
pizarra = np.zeros((480, 640, 3), dtype=np.uint8)

# Historial para suavizado (últimas posiciones del índice)
historial = deque(maxlen=10)

# Función para calcular distancia entre dos puntos
def distancia(p1, p2):
    return math.sqrt((p1.x - p2.x)**2 + (p1.y - p2.y)**2)

# Variables de control
prev_x, prev_y = None, None

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    resultado = hands.process(frame_rgb)

    if resultado.multi_hand_landmarks:
        for hand_landmarks in resultado.multi_hand_landmarks:
            lm = hand_landmarks.landmark

            # Coordenadas del índice y medio
            h, w, _ = frame.shape
            x_indice, y_indice = int(lm[8].x * w), int(lm[8].y * h)
            x_medio, y_medio = int(lm[12].x * w), int(lm[12].y * h)

            # Guardar en historial para suavizado
            historial.append((x_indice, y_indice))
            smooth_x = int(np.mean([p[0] for p in historial]))
            smooth_y = int(np.mean([p[1] for p in historial]))

            # Dibujar solo el punto del índice en la cámara
            cv2.circle(frame, (smooth_x, smooth_y), 10, (0, 255, 0), -1)

            # Condición: índice extendido
            indice_extendido = lm[8].y < lm[6].y
            medio_extendido = lm[12].y < lm[10].y

            # Distancia entre índice y medio
            dist = distancia(lm[8], lm[12])

            if dist < 0.07 and indice_extendido and medio_extendido:
                # Borrador más estable
                cv2.circle(pizarra, (smooth_x, smooth_y), 40, (0, 0, 0), -1)
                prev_x, prev_y = None, None
            elif indice_extendido:
                # Dibujar solo si el índice está extendido
                if prev_x is None and prev_y is None:
                    prev_x, prev_y = smooth_x, smooth_y
                cv2.line(pizarra, (prev_x, prev_y), (smooth_x, smooth_y), (255, 0, 0), 5)
                prev_x, prev_y = smooth_x, smooth_y
            else:
                prev_x, prev_y = None, None

    # Combinar cámara con pizarra
    frame_combinado = cv2.addWeighted(frame, 0.7, pizarra, 0.7, 0)

    cv2.imshow("Pizarra Virtual", frame_combinado)

    if cv2.waitKey(1) & 0xFF == 27:  # ESC para salir
        break

cap.release()
cv2.destroyAllWindows()
