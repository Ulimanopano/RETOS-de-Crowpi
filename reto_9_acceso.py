# Día 3 - Proyecto 4: Control de acceso con autenticación multifactor
# Factor 1: tarjeta RFID | Factor 2: PIN en teclado | Factor 3: sensor táctil
# Acceso correcto -> relevador se activa 3 s. 3 fallos -> bloqueo 10 s.

from mfrc522 import SimpleMFRC522
from gpiozero import Button, OutputDevice, DigitalInputDevice, Buzzer
import HD44780MCP
import MCP230XX
import time

# ===== CONFIGURACIÓN =====
# Déjalo en None la primera vez: el programa te mostrará el número de tu tarjeta.
# Luego copia ese número aquí (sin comillas), por ejemplo: 584190912345
TARJETA_AUTORIZADA = None
PIN_CORRECTO = ['1', '2', '3', '4']   # las 4 teclas de tu clave
MAX_INTENTOS = 3
TIEMPO_BLOQUEO = 10                   # segundos
TIEMPO_ABIERTO = 3                    # segundos que el relevador queda activo

# ===== HARDWARE =====
relevador = OutputDevice(21)
buzzer = Buzzer(18)
tactil = DigitalInputDevice(17)

MCP = MCP230XX.MCP230XX('MCP23008', 0x21)
blPin = 7
MCP.set_mode(blPin, 'output')
MCP.output(blPin, True)
LCD = HD44780MCP.HD44780(MCP, 1, -1, 2, [3, 4, 5, 6], 2, 16, 0, 0)
LCD.clear_display()
LCD.display()
LCD.cursor(False)
LCD.blink(False)

ROW_PINS = [27, 22, 5, 6]
COL_PINS = [25, 26, 19, 13]
KEY_MAP = [['1', '2', '3', '4'],
           ['5', '6', '7', '8'],
           ['9', '10', '11', '12'],
           ['13', '14', '15', '16']]


def lcd(linea1, linea2=""):
    LCD.set_cursor(1, 1)
    LCD.display_string(linea1.ljust(16)[:16])
    LCD.set_cursor(2, 1)
    LCD.display_string(linea2.ljust(16)[:16])


def pitido(veces=1, duracion=0.1):
    for _ in range(veces):
        buzzer.on()
        time.sleep(duracion)
        buzzer.off()
        time.sleep(duracion)


# ----- Factor 1: tarjeta RFID -----
def leer_tarjeta():
    lector = SimpleMFRC522()
    try:
        tarjeta = None
        while tarjeta is None:
            tarjeta = lector.read_id_no_block()
            time.sleep(0.1)
        return tarjeta
    finally:
        lector.READER.Close_MFRC522()   # suelta el pin 25 para el teclado


# ----- Factor 2: PIN en el teclado -----
def leer_pin(tiempo_limite=20):
    filas = [Button(p, pull_up=True) for p in ROW_PINS]
    columnas = [OutputDevice(p, initial_value=True) for p in COL_PINS]
    entrada = []
    inicio = time.time()
    try:
        while len(entrada) < 4 and time.time() - inicio < tiempo_limite:
            for c, col in enumerate(columnas):
                col.off()
                time.sleep(0.002)
                for r, fila in enumerate(filas):
                    if fila.is_pressed:
                        fila.wait_for_release()
                        entrada.append(KEY_MAP[r][c])
                        pitido(1, 0.03)
                        lcd("Factor 2: PIN", "*" * len(entrada))
                col.on()
            time.sleep(0.02)
        return entrada
    finally:
        for d in filas + columnas:
            d.close()


# ----- Factor 3: sensor táctil -----
def esperar_toque(tiempo_limite=10):
    inicio = time.time()
    while time.time() - inicio < tiempo_limite:
        if tactil.value:
            return True
        time.sleep(0.05)
    return False


def acceso_denegado(motivo):
    print("ACCESO DENEGADO:", motivo)
    lcd("ACCESO DENEGADO", motivo)
    pitido(1, 0.8)
    time.sleep(1.5)


intentos_fallidos = 0

try:
    while True:
        # --- Bloqueo por demasiados intentos ---
        if intentos_fallidos >= MAX_INTENTOS:
            print(f"Sistema BLOQUEADO {TIEMPO_BLOQUEO} s")
            for s in range(TIEMPO_BLOQUEO, 0, -1):
                lcd("SISTEMA BLOQUEADO", f"Espere {s} s")
                pitido(1, 0.05)
                time.sleep(0.9)
            intentos_fallidos = 0

        # --- Factor 1 ---
        lcd("Factor 1:", "Acerque tarjeta")
        print("\nEsperando tarjeta...")
        tarjeta = leer_tarjeta()
        print("Tarjeta leida:", tarjeta)
        pitido(1, 0.05)

        if TARJETA_AUTORIZADA is None:
            lcd("Tu tarjeta es:", str(tarjeta))
            print(">> Copia este numero en TARJETA_AUTORIZADA:", tarjeta)
            time.sleep(3)
        elif tarjeta != TARJETA_AUTORIZADA:
            intentos_fallidos += 1
            acceso_denegado("Tarjeta invalida")
            continue

        # --- Factor 2 ---
        lcd("Factor 2: PIN", "")
        print("Escriba su PIN de 4 teclas...")
        pin = leer_pin()
        if pin != PIN_CORRECTO:
            intentos_fallidos += 1
            acceso_denegado("PIN incorrecto")
            continue

        # --- Factor 3 ---
        lcd("Factor 3:", "Toque el sensor")
        print("Toque el sensor tactil...")
        if not esperar_toque():
            intentos_fallidos += 1
            acceso_denegado("Sin toque")
            continue

        # --- Acceso concedido ---
        intentos_fallidos = 0
        print("ACCESO CONCEDIDO")
        lcd("ACCESO", "CONCEDIDO")
        pitido(2, 0.1)
        relevador.on()
        time.sleep(TIEMPO_ABIERTO)
        relevador.off()

except KeyboardInterrupt:
    pass
finally:
    relevador.off()
    buzzer.off()
    LCD.clear_display()
    MCP.output(blPin, False)
    print("Sistema apagado")