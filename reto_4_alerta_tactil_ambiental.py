# Reto 4 - Día 2: Alerta táctil ambiental
# LCD muestra Frio / Templado / Caliente.
# El motor vibra si la temperatura o la humedad superan su límite.

from DFRobot_DHT20 import DFRobot_DHT20
from gpiozero import OutputDevice
import HD44780MCP
import MCP230XX
import time

# --- Límites (cámbialos a tu gusto) ---
LIMITE_FRIO = 18        # menos de 18 °C = Frio
LIMITE_CALIENTE = 26    # más de 26 °C = Caliente
LIMITE_HUMEDAD = 70     # más de 70 % = alerta

# Para probar sin el sensor real, pon un número (ej. 30). Si no, None.
TEMPERATURA_PRUEBA = None

# --- Sensor de temperatura y humedad ---
dht20 = DFRobot_DHT20(0x01, 0x38)
if not dht20.begin():
    print("No se pudo iniciar el sensor DHT20")
    raise SystemExit

# --- Motor de vibración ---
vibrador = OutputDevice(27)

# --- Pantalla LCD ---
MCP = MCP230XX.MCP230XX('MCP23008', 0x21)
blPin = 7
MCP.set_mode(blPin, 'output')
MCP.output(blPin, True)
LCD = HD44780MCP.HD44780(MCP, 1, -1, 2, [3, 4, 5, 6], 2, 16, 0, 0)
LCD.clear_display()
LCD.display()


def escribir(renglon, texto):
    LCD.set_cursor(renglon, 1)
    LCD.display_string(texto.ljust(16)[:16])   # rellena para borrar lo anterior


try:
    while True:
        temperatura, humedad, error = dht20.get_temperature_and_humidity()
        if error:
            print("Error de lectura, reintentando...")
            time.sleep(1)
            continue
        if TEMPERATURA_PRUEBA is not None:
            temperatura = TEMPERATURA_PRUEBA

        if temperatura < LIMITE_FRIO:
            clima = "Frio"
        elif temperatura <= LIMITE_CALIENTE:
            clima = "Templado"
        else:
            clima = "Caliente"

        alerta = temperatura > LIMITE_CALIENTE or humedad > LIMITE_HUMEDAD

        escribir(1, f"Clima: {clima}")
        escribir(2, f"{temperatura:.1f}C  {humedad:.0f}%")
        print(f"{temperatura:.1f} °C, {humedad:.0f} % -> {clima}"
              + ("  ¡ALERTA! vibrando" if alerta else ""))

        if alerta:
            vibrador.on()
            time.sleep(0.5)
            vibrador.off()
            time.sleep(0.5)
        else:
            time.sleep(1)

except KeyboardInterrupt:
    pass
finally:
    vibrador.off()
    LCD.clear_display()
    MCP.output(blPin, False)
    print("Programa terminado")