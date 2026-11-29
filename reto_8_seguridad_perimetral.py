# Día 3 - Proyecto 3: Sistema de seguridad perimetral inteligente
# Sensores: PIR (movimiento), ultrasónico (distancia), BH1750 (luz)
# Salidas: buzzer y matriz LED

from gpiozero import DigitalInputDevice, DistanceSensor, Buzzer
from luma.led_matrix.device import max7219
from luma.core.interface.serial import spi, noop
from luma.core.render import canvas
import smbus
import time

DISTANCIA_AVISO = 50       # cm
DISTANCIA_INTRUSION = 20   # cm
LUZ_NOCHE = 30             # lux: menos de esto = de noche

# --- Sensores ---
movimiento = DigitalInputDevice(23)
distancia_sensor = DistanceSensor(echo=12, trigger=16, max_distance=5)
bus = smbus.SMBus(1)

def leer_luz():
    datos = bus.read_i2c_block_data(0x5c, 0x20)
    return (datos[1] + 256 * datos[0]) / 1.2

# --- Salidas ---
buzzer = Buzzer(18)
serial = spi(port=0, device=1, gpio=noop())
matriz = max7219(serial, cascaded=1, rotate=3)
matriz.contrast(1)

PALOMITA = [
    [0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,1],
    [0,0,0,0,0,0,1,1],
    [0,0,0,0,0,1,1,0],
    [1,1,0,0,1,1,0,0],
    [0,1,1,1,1,0,0,0],
    [0,0,1,1,0,0,0,0],
    [0,0,0,0,0,0,0,0],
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

def dibujar(patron):
    with canvas(matriz) as draw:
        for y in range(8):
            for x in range(8):
                if patron[y][x]:
                    draw.point((x, y), fill="white")


estado_anterior = None

try:
    while True:
        hay_movimiento = movimiento.value == 1
        distancia = distancia_sensor.distance * 100
        luz = leer_luz()
        de_noche = luz < LUZ_NOCHE

        # --- Decidir el estado ---
        if (hay_movimiento and distancia < DISTANCIA_INTRUSION) or (de_noche and hay_movimiento):
            estado = "INTRUSION"
        elif hay_movimiento or distancia < DISTANCIA_AVISO:
            estado = "AVISO"
        else:
            estado = "SEGURO"

        # --- Actuar ---
        if estado == "INTRUSION":
            dibujar(EQUIS)
            buzzer.on()
            time.sleep(0.15)
            matriz.clear()
            buzzer.off()
            time.sleep(0.15)
        elif estado == "AVISO":
            dibujar(ADMIRACION)
            if estado_anterior != "AVISO":
                buzzer.beep(on_time=0.1, n=1)   # un pitido al entrar en aviso
            time.sleep(0.3)
        else:
            dibujar(PALOMITA)
            buzzer.off()
            time.sleep(0.3)

        modo = "NOCHE" if de_noche else "DIA"
        print(f"[{modo}] luz={luz:.0f} lx  mov={'SI' if hay_movimiento else 'no'}  "
              f"dist={distancia:.0f} cm  ->  {estado}")
        estado_anterior = estado

except KeyboardInterrupt:
    pass
finally:
    buzzer.off()
    matriz.clear()
    print("Sistema desactivado")