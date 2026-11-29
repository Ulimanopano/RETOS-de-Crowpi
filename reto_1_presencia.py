# Reto 1 - Día 2: Sensor de presencia
# LED encendido cuando no hay nadie; se apaga si alguien se acerca.

from gpiozero import DistanceSensor, LED
import time

DISTANCIA_LIMITE = 20   # cm: si algo está más cerca que esto, hay presencia

sensor = DistanceSensor(echo=12, trigger=16, max_distance=5)
led = LED(26, active_high=False)
try:
    while True:
        distancia = sensor.distance * 100   # metros a centímetros

        if distancia < DISTANCIA_LIMITE:
            led.off()
            print(f"Presencia detectada  ({distancia:.1f} cm) -> LED apagado")
        else:
            led.on()
            print(f"Sin presencia        ({distancia:.1f} cm) -> LED encendido")

        time.sleep(0.2)

except KeyboardInterrupt:
    led.off()
    print("Programa terminado")