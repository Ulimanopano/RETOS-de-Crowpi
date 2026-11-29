# Día 3 - Proyecto 2: Control de procesos con retroalimentación
# Termostato: el relevador enciende un ventilador cuando hace calor.

from DFRobot_DHT20 import DFRobot_DHT20
from gpiozero import OutputDevice, LED, Button
import HD44780MCP
import MCP230XX
import time

objetivo = 26.0     # °C: temperatura deseada (se cambia con los botones)
MARGEN = 0.5        # °C: evita que el relevador prenda y apague muy seguido

# Para probar sin calentar el sensor, pon un número (ej. 30). Si no, None.
TEMPERATURA_PRUEBA = None

# --- Hardware ---
dht20 = DFRobot_DHT20(0x01, 0x38)
if not dht20.begin():
    print("No se pudo iniciar el sensor DHT20")
    raise SystemExit

relevador = OutputDevice(21)
led = LED(26, active_high=False)     # en la CrowPi este LED funciona al revés
boton_subir = Button(19)             # botón derecha
boton_bajar = Button(25)             # botón izquierda

MCP = MCP230XX.MCP230XX('MCP23008', 0x21)
blPin = 7
MCP.set_mode(blPin, 'output')
MCP.output(blPin, True)
LCD = HD44780MCP.HD44780(MCP, 1, -1, 2, [3, 4, 5, 6], 2, 16, 0, 0)
LCD.clear_display()
LCD.display()


def escribir(renglon, texto):
    LCD.set_cursor(renglon, 1)
    LCD.display_string(texto.ljust(16)[:16])


def subir():
    global objetivo
    objetivo += 1
    print(f"Nuevo objetivo: {objetivo:.0f} °C")


def bajar():
    global objetivo
    objetivo -= 1
    print(f"Nuevo objetivo: {objetivo:.0f} °C")


boton_subir.when_pressed = subir
boton_bajar.when_pressed = bajar

ventilador = False

try:
    while True:
        # 1) MEDIR
        temperatura, humedad, error = dht20.get_temperature_and_humidity()
        if error:
            time.sleep(1)
            continue
        if TEMPERATURA_PRUEBA is not None:
            temperatura = TEMPERATURA_PRUEBA

        # 2) DECIDIR (comparar con el objetivo)
        if temperatura > objetivo + MARGEN:
            ventilador = True
        elif temperatura < objetivo - MARGEN:
            ventilador = False

        # 3) ACTUAR
        if ventilador:
            relevador.on()
            led.on()
        else:
            relevador.off()
            led.off()

        # 4) MOSTRAR
        estado = "ON " if ventilador else "OFF"
        escribir(1, f"T:{temperatura:.1f}C Obj:{objetivo:.0f}")
        escribir(2, f"Ventilador: {estado}")
        print(f"T={temperatura:.1f} °C  objetivo={objetivo:.0f} °C  ventilador={estado}")

        time.sleep(1)

except KeyboardInterrupt:
    pass
finally:
    relevador.off()
    led.off()
    LCD.clear_display()
    MCP.output(blPin, False)
    print("Programa terminado")