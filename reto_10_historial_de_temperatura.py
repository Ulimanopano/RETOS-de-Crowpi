# Proyecto adicional 8: Historial de temperatura
# Mide cada 10 s, guarda en CSV y muestra en la LCD el promedio de cada minuto.

from DFRobot_DHT20 import DFRobot_DHT20
import HD44780MCP
import MCP230XX
from datetime import datetime
import csv
import os
import time

INTERVALO = 10                     # segundos entre lecturas
LECTURAS_POR_MINUTO = 60 // INTERVALO

# El CSV se guarda en la misma carpeta que este programa
CARPETA = os.path.dirname(os.path.abspath(__file__))
ARCHIVO_CSV = os.path.join(CARPETA, "historial_temperatura.csv")

# --- Sensor ---
dht20 = DFRobot_DHT20(0x01, 0x38)
if not dht20.begin():
    print("No se pudo iniciar el sensor DHT20")
    raise SystemExit

# --- LCD ---
MCP = MCP230XX.MCP230XX('MCP23008', 0x21)
blPin = 7
MCP.set_mode(blPin, 'output')
MCP.output(blPin, True)
LCD = HD44780MCP.HD44780(MCP, 1, -1, 2, [3, 4, 5, 6], 2, 16, 0, 0)
LCD.clear_display()
LCD.display()
LCD.cursor(False)
LCD.blink(False)


def lcd(linea1, linea2=""):
    LCD.set_cursor(1, 1)
    LCD.display_string(linea1.ljust(16)[:16])
    LCD.set_cursor(2, 1)
    LCD.display_string(linea2.ljust(16)[:16])


# --- Crear el CSV con encabezados si no existe ---
if not os.path.exists(ARCHIVO_CSV):
    with open(ARCHIVO_CSV, "w", newline="") as f:
        csv.writer(f).writerow(["fecha_hora", "temperatura_C", "humedad_%", "promedio_minuto_C"])

print("Guardando en:", ARCHIVO_CSV)
lcd("Historial temp.", "Iniciando...")

lecturas_minuto = []
ultimo_promedio = None

try:
    while True:
        temperatura, humedad, error = dht20.get_temperature_and_humidity()
        if error:
            print("Error de lectura, reintentando...")
            time.sleep(1)
            continue

        ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        lecturas_minuto.append(temperatura)

        # ¿Ya se completó un minuto?
        promedio = ""
        if len(lecturas_minuto) == LECTURAS_POR_MINUTO:
            ultimo_promedio = sum(lecturas_minuto) / len(lecturas_minuto)
            promedio = round(ultimo_promedio, 2)
            lecturas_minuto = []
            print(f"   >>> Promedio del minuto: {ultimo_promedio:.2f} °C")

        # Guardar en el CSV
        with open(ARCHIVO_CSV, "a", newline="") as f:
            csv.writer(f).writerow([ahora, round(temperatura, 2), round(humedad, 1), promedio])

        # Mostrar
        print(f"{ahora}  {temperatura:.2f} °C  {humedad:.1f} %")
        linea1 = f"Prom:{ultimo_promedio:.1f}C" if ultimo_promedio is not None else "Prom: calculando"
        linea2 = f"Act:{temperatura:.1f}C  {len(lecturas_minuto)}/{LECTURAS_POR_MINUTO}"
        lcd(linea1, linea2)

        time.sleep(INTERVALO)

except KeyboardInterrupt:
    pass
finally:
    LCD.clear_display()
    MCP.output(blPin, False)
    print("Programa terminado. Datos en:", ARCHIVO_CSV)
