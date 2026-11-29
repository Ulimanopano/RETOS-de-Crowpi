# Reto 5 - Día 2: Medidor de distancia minimalista
# Cerca = cuadrado grande, Medio = mediano, Lejos = pequeño

from gpiozero import DistanceSensor
from luma.led_matrix.device import max7219
from luma.core.interface.serial import spi, noop
from luma.core.render import canvas
import time

LIMITE_CERCA = 15    # cm: menos de esto = cerca
LIMITE_MEDIO = 40    # cm: entre 15 y 40 = medio; más de 40 = lejos

sensor = DistanceSensor(echo=12, trigger=16, max_distance=5)

serial = spi(port=0, device=1, gpio=noop())
matriz = max7219(serial, cascaded=1, rotate=3)
matriz.contrast(1)

# Cada cuadrado: (x1, y1, x2, y2) dentro de la matriz de 8x8
GRANDE = (0, 0, 7, 7)
MEDIANO = (2, 2, 5, 5)
PEQUENO = (3, 3, 4, 4)


def dibujar_cuadrado(cuadrado):
    with canvas(matriz) as draw:
        draw.rectangle(cuadrado, outline="white")


try:
    while True:
        distancia = sensor.distance * 100

        if distancia < LIMITE_CERCA:
            estado, cuadrado = "CERCA", GRANDE
        elif distancia < LIMITE_MEDIO:
            estado, cuadrado = "MEDIO", MEDIANO
        else:
            estado, cuadrado = "LEJOS", PEQUENO

        dibujar_cuadrado(cuadrado)
        print(f"Distancia: {distancia:.1f} cm -> {estado}")
        time.sleep(0.2)

except KeyboardInterrupt:
    pass
finally:
    matriz.clear()
    print("Programa terminado")