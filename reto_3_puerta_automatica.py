# Reto 3 - Día 2: Puerta automática
# Si alguien se acerca, el servo "abre la puerta" (90°).
# Cuando la persona se va, espera unos segundos y la cierra (0°).

from gpiozero import DistanceSensor, Servo
import time

DISTANCIA_LIMITE = 20     # cm: más cerca que esto = hay alguien
TIEMPO_ABIERTA = 3        # segundos que espera antes de cerrar

sensor = DistanceSensor(echo=12, trigger=16, max_distance=5)
servo = Servo(25)


def mover_grados(angulo):
    # Convierte 0-180° al rango del servo (-1 a 1)
    servo.value = max(min((angulo - 90) / 90, 1), -1)
    time.sleep(0.5)
    servo.detach()        # suelta el servo para que no tiemble


abierta = False
ultima_presencia = 0
mover_grados(0)
print("Puerta cerrada")

try:
    while True:
        distancia = sensor.distance * 100

        if distancia < DISTANCIA_LIMITE:
            ultima_presencia = time.time()
            if not abierta:
                mover_grados(90)
                abierta = True
                print(f"Presencia ({distancia:.1f} cm) -> PUERTA ABIERTA")

        elif abierta and time.time() - ultima_presencia > TIEMPO_ABIERTA:
            mover_grados(0)
            abierta = False
            print("Sin presencia -> PUERTA CERRADA")

        time.sleep(0.2)

except KeyboardInterrupt:
    mover_grados(0)
    print("Programa terminado")
    
    

