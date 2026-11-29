# Reto 2 - Día 2: Termómetro sencillo
# Enciende LEDs en columna en la matriz según la temperatura:
# 10-14 °C = 1 LED, 15-19 °C = 2, 20-24 °C = 3, 25-29 °C = 4

from DFRobot_DHT20 import DFRobot_DHT20
from luma.led_matrix.device import max7219
from luma.core.interface.serial import spi, noop
from luma.core.render import canvas
import time

# Para probar sin calentar el sensor, pon aquí un número (ej. 22).
# Para usar el sensor real, déjalo en None.
TEMPERATURA_PRUEBA = None

COLUMNA = 3   # columna de la matriz donde se dibujan los LEDs (0 a 7)

# Sensor de temperatura
dht20 = DFRobot_DHT20(0x01, 0x38)
if not dht20.begin():
    print("No se pudo iniciar el sensor DHT20")
    raise SystemExit

# Matriz LED
serial = spi(port=0, device=1, gpio=noop())
matriz = max7219(serial, cascaded=1, rotate=3)
matriz.contrast(1)


def leds_segun_temperatura(t):
    if 10 <= t < 15:
        return 1
    elif 15 <= t < 20:
        return 2
    elif 20 <= t < 25:
        return 3
    elif 25 <= t < 30:
        return 4
    else:
        return 0


def dibujar_columna(cantidad):
    with canvas(matriz) as draw:
        for i in range(cantidad):
            draw.point((COLUMNA, 7 - i), fill="white")   # de abajo hacia arriba


try:
    while True:
        if TEMPERATURA_PRUEBA is None:
            temperatura, humedad, error = dht20.get_temperature_and_humidity()
            if error:
                print("Error de lectura, reintentando...")
                time.sleep(1)
                continue
        else:
            temperatura = TEMPERATURA_PRUEBA

        cantidad = leds_segun_temperatura(temperatura)
        dibujar_columna(cantidad)
        print(f"Temperatura: {temperatura:.1f} °C -> {cantidad} LED(s)")
        time.sleep(1)

except KeyboardInterrupt:
    pass
finally:
    matriz.clear()
    print("Programa terminado") 