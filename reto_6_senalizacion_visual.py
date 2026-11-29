# Día 3 - Proyecto 1: Sistema de señalización visual
# Muestra mensajes y patrones luminosos en la matriz LED (MAX7219).

from luma.led_matrix.device import max7219
from luma.core.interface.serial import spi, noop
from luma.core.render import canvas
from luma.core.legacy import show_message
from luma.core.legacy.font import proportional, CP437_FONT
import time

serial = spi(port=0, device=1, gpio=noop())
matriz = max7219(serial, cascaded=1, rotate=3)
matriz.contrast(1)

# --- Patrones de 8x8 (1 = LED encendido) ---
FLECHA = [
    [0,0,0,1,1,0,0,0],
    [0,0,1,1,1,1,0,0],
    [0,1,1,1,1,1,1,0],
    [1,1,0,1,1,0,1,1],
    [0,0,0,1,1,0,0,0],
    [0,0,0,1,1,0,0,0],
    [0,0,0,1,1,0,0,0],
    [0,0,0,1,1,0,0,0],
]

ADMIRACION = [
    [0,0,0,1,1,0,0,0],
    [0,0,0,1,1,0,0,0],
    [0,0,0,1,1,0,0,0],
    [0,0,0,1,1,0,0,0],
    [0,0,0,1,1,0,0,0],
    [0,0,0,0,0,0,0,0],
    [0,0,0,1,1,0,0,0],
    [0,0,0,1,1,0,0,0],
]

EQUIS = [
    [1,1,0,0,0,0,1,1],
    [1,1,1,0,0,1,1,1],
    [0,1,1,1,1,1,1,0],
    [0,0,1,1,1,1,0,0],
    [0,0,1,1,1,1,0,0],
    [0,1,1,1,1,1,1,0],
    [1,1,1,0,0,1,1,1],
    [1,1,0,0,0,0,1,1],
]


def mostrar_mensaje(texto):
    show_message(matriz, texto, fill="white",
                 font=proportional(CP437_FONT), scroll_delay=0.08)


def dibujar(patron):
    with canvas(matriz) as draw:
        for y in range(8):
            for x in range(8):
                if patron[y][x]:
                    draw.point((x, y), fill="white")


def parpadear(patron, veces, velocidad=0.3):
    for _ in range(veces):
        dibujar(patron)
        time.sleep(velocidad)
        matriz.clear()
        time.sleep(velocidad)


try:
    while True:
        mostrar_mensaje("  BIENVENIDOS  ")

        print("Señal: SIGA")
        mostrar_mensaje(" SIGA ")
        dibujar(FLECHA)
        time.sleep(3)

        print("Señal: PRECAUCION")
        mostrar_mensaje(" PRECAUCION ")
        parpadear(ADMIRACION, 5)

        print("Señal: ALTO")
        mostrar_mensaje(" ALTO ")
        parpadear(EQUIS, 5, velocidad=0.15)

except KeyboardInterrupt:
    pass
finally:
    matriz.clear()
    print("Programa terminado")