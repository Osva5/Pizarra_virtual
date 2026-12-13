# Pizzaron — pizarra virtual con el dedo índice

Programa en Python que usa la **cámara web** y el seguimiento de manos con
**MediaPipe** para dibujar en una pizarra virtual sin mouse: apuntas con el índice y
dibujas, juntas el índice con el medio para borrar, y sales con `ESC`.

## Contenido

| Archivo | Descripción |
|---|---|
| `pizzarron_virtual.py` | Programa completo (único archivo, ~86 líneas). |
| `.vscode/` | Configuración del editor → **ignorada por `.gitignore`**. |

## Requisitos

- Python 3.9 o 3.10 (recomendado; `mediapipe` no publica versiones muy recientes
  para todas las versiones de Python).
- Una **cámara web** funcionando.
- Dependencias:

```bash
pip install opencv-python mediapipe numpy
```

## Cómo ejecutarlo

```bash
cd Pizzaron
python pizzarron_virtual.py
```

Se abren dos ventanas superpuestas en una sola: la imagen de la cámara con la pizarra
dibujada encima (se combina con `cv2.addWeighted`).

### Controles

| Gesto / tecla | Acción |
|---|---|
| **Índice extendido** (punta 8 por encima de la base 6) | **Dibuja** una línea azul de 5 px siguiendo el dedo. |
| **Índice y medio juntos** (`distancia(8, 12) < 0.07`, ambos extendidos) | **Borra** con un círculo negro de radio 40 px. |
| **Dedo no extendido** | Detiene el trazo (no dibuja). |
| **`ESC`** | Sale del programa y libera la cámara. |

## Cómo funciona

1. `cv2.VideoCapture(0)` captura el fotograma y `cv2.flip(frame, 1)` lo espeja para
   que el movimiento se sienta natural (como un espejo).
2. `hands.process()` devuelve los **21 puntos de referencia** de la mano; se usan:
   - `lm[8]` punta del índice, `lm[6]` su base → ¿está extendido?
   - `lm[12]` punta del medio, `lm[10]` su base → ¿está extendido?
3. La posición del índice se **suaviza** guardando las últimas 10 posiciones en un
   `deque` y promediándolas (`np.mean`), lo que reduce el temblor de la mano.
4. Se dibuja el trazo con `cv2.line()` sobre `pizarra` (un arreglo negro de
   480×640) y se combina con la cámara mediante `cv2.addWeighted(frame, 0.7,
   pizarra, 0.7, 0)`.
5. `cv2.waitKey(1)` detecta la tecla `ESC` (código 27) para salir.

## Qué se demuestra

- **Visión por computadora con MediaPipe**: landmarks de mano y detección/tracking.
- Mapeo de **coordenadas normalizadas (0–1) a píxeles**: `int(lm.x * ancho)`.
- **Suavizado de señal** con ventana deslizante (`deque` + promedio).
- Gestos sencillos basados en **geometría**: comparación de alturas de articulaciones
  y distancia euclidiana entre dos puntos (`math.sqrt`).
- Composición de imágenes con `cv2.addWeighted` y dibujo primitivo
  (`circle`, `line`).
- Ciclo de captura → procesamiento → mostrar → evento de teclado, con liberación
  correcta de recursos al finalizar.

---

## Posibles mejoras

### Interfaz y herramientas de dibujo
- **Selector de colores** (p. ej. gesto de *pinza* pulgar–índice para ciclar entre
  azul, rojo, verde, blanco) en lugar del color fijo azul.
- **Grosor de línea variable** (pinza más cerrada = línea más gruesa) o barra
  deslizante con `cv2.createTrackbar`.
- **Botón/borrador selectivo**: borrar solo la zona donde está la mano, en lugar de
  un círculo fijo de radio 40.
- **Deshacer (undo)** guardando copias de la pizarra con `deque` y un gesto
  (p. ej. puño cerrado) o la tecla `Z`.
- **Borrar todo** con una tecla (`C`) o con un gesto de mano abierta.
- **Guardar la pizarra** en un PNG con la tecla `S` (`cv2.imwrite`).
- **Barra de estado** dibujada en la ventana: modo actual (dibujar/borrar), color,
  grosor y FPS.

### Gestos y reconocimiento
- **Pinza (pulgar + índice)** para activar el trazo: evita dibujar sin querer cuando
  solo señala.
- Reconocimiento de **mano cerrada = borrador** y **mano abierta = detener**, con
  detección de los 4 dedos extendidos.
- **Varias manos a la vez** (`max_num_hands=2`): una dibuja y la otra borra.
- Cambiar umbrales de confianza desde la interfaz y mostrarlos en pantalla.

### Robustez y precisión
- Suavizado **EMA (media móvil exponencial)** o filtro de Kalman, mejor que el
  promedio simple actual.
- **Calibración automática** de los umbrales `0.07` (distancia) según el tamaño de
  la mano, que cambia con la distancia a la cámara.
- Detectar **cuando la cámara no está disponible** y mostrar un mensaje claro en
  lugar de cerrarse silenciosamente (`if not cap.isOpened()`).
- Corregir la relación entre el tamaño de la cámara y el de la pizarra: hoy
  `pizarra` es fija (640×480); si la cámara entrega otra resolución, los trazos se
  desalinean. Debe construirse con `cap.get(cv2.CAP_PROP_FRAME_WIDTH/HEIGHT)`.
- Ajustar los pesos de `addWeighted` (0.7 + 0.7 > 1 recorta los valores): usar, por
  ejemplo, `0.7` y `0.6`, o mezclar solo donde hay trazo.
- **Rendimiento**: procesar MediaPipe con la imagen reducida a la mitad y escalar
  después, para subir los FPS.

### Arquitectura y usabilidad
- Separar el código en **funciones/clases** (`DetectorManos`, `Pizarra`, `bucle_principal`) en lugar de un solo `while` global.
- Parámetros por **línea de comandos** con `argparse` (cámara, resolución, color,
  archivo de salida).
- Guardar/cargar la pizarra desde un archivo.
- Modo **grabación de video** del trazo (`cv2.VideoWriter`).
- Interfaz con `tkinter` o `PyQt` para botones reales (color, deshacer, guardar).
- **Empaquetar el proyecto**: `requirements.txt`, `README` con capturas y una
  estructura de carpetas (`src/`, `assets/`).
