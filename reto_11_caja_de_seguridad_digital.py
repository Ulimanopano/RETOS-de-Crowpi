# Proyecto adicional 9: Caja de seguridad digital
# RFID + combinación de botones. Si ambas coinciden, el servo abre a 90°.
# Cada intento fallido bloquea 10 s y se registra en intentos_fallidos.txt

from mfrc522 import SimpleMFRC522
from gpiozero import Button, OutputDevice, Servo, Buzzer
import HD44780MCP
import MCP230XX
from datetime import datetime
import os
import time

# ===== CONFIGURACIÓN =====
TARJETA_AUTORIZADA = None             # pon aquí el número de tu tarjeta (sin comillas)
COMBINACION = ['2', '3', '4', '6']    # no uses 1, 5, 9 ni 13 (columna desactivada)
TIEMPO_BLOQUEO = 10                   # segundos
TIEMPO_ABIERTA = 5                    # segundos que la caja queda abierta

CARPETA = os.path.dirname(os.path.abspath(__file__))
ARCHIVO_LOG = os.path.join(CARPETA, "intentos_fallidos.txt")

# ===== HARDWARE =====
buzzer = Buzzer(18)

MCP = MCP230XX.MCP230XX('MCP23008', 0x21)
blPin = 7
MCP.set_mode(blPin, 'output')
MCP.output(blPin, True)
LCD = HD44780MCP.HD44780(MCP, 1, -1, 2, [3, 4, 5, 6], 2, 16, 0, 0)
LCD.clear_display()
LCD.display()
LCD.cursor(False)
LCD.blink(False)

# Teclado SIN la columna del pin 25 (botones 1, 5, 9, 13)
ROW_PINS = [27, 22, 5, 6]
COL_PINS = [26, 19, 13]
KEY_MAP = [['2', '3', '4'],
           ['6', '7', '8'],
           ['10', '11', '12'],
           ['14', '15', '16']]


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


def mover_servo(angulo):
    # El servo usa el pin 25: se crea, se mueve y se suelta
    servo = Servo(25)
    servo.value = max(min((angulo - 90) / 90, 1), -1)
    time.sleep(0.7)
    servo.close()


def leer_tarjeta():
    lector = SimpleMFRC522()
    try:
        tarjeta = None
        while tarjeta is None:
            tarjeta = lector.read_id_no_block()
            time.sleep(0.1)
        return tarjeta
    finally:
        lector.READER.Close_MFRC522()   # suelta el pin 25


def leer_combinacion(tiempo_limite=20):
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
                        lcd("Combinacion:", "*" * len(entrada))
                col.on()
            time.sleep(0.02)
        return entrada
    finally:
        for d in filas + columnas:
            d.close()


def registrar_fallo(motivo):
    ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    linea = f"{ahora} - intento fallido de acceso ({motivo})"
    with open(ARCHIVO_LOG, "a") as f:
        f.write(linea + "\n")
    print("Registrado:", linea)


def fallo(motivo):
    registrar_fallo(motivo)
    lcd("ACCESO DENEGADO", motivo)
    pitido(1, 0.6)
    for s in range(TIEMPO_BLOQUEO, 0, -1):
        lcd("BLOQUEADO", f"Espere {s} s")
        time.sleep(1)


try:
    mover_servo(0)   # caja cerrada al iniciar
    print("Registro de fallos en:", ARCHIVO_LOG)

    while True:
        # --- Paso 1: tarjeta ---
        lcd("Caja seguridad", "Acerque tarjeta")
        print("\nEsperando tarjeta...")
        tarjeta = leer_tarjeta()
        print("Tarjeta leida:", tarjeta)
        pitido(1, 0.05)

        if TARJETA_AUTORIZADA is None:
            lcd("Tu tarjeta es:", str(tarjeta))
            print(">> Copia este numero en TARJETA_AUTORIZADA:", tarjeta)
            time.sleep(3)
            tarjeta_ok = True
        else:
            tarjeta_ok = (tarjeta == TARJETA_AUTORIZADA)

        # --- Paso 2: combinación (se pide siempre, para no dar pistas) ---
        lcd("Combinacion:", "")
        print("Escriba la combinacion de 4 botones...")
        combinacion_ok = (leer_combinacion() == COMBINACION)

        # --- Verificar ambas ---
        if tarjeta_ok and combinacion_ok:
            print("ACCESO CORRECTO: abriendo caja")
            lcd("ACCESO CORRECTO", "Caja abierta")
            pitido(2, 0.1)
            mover_servo(90)
            time.sleep(TIEMPO_ABIERTA)
            lcd("Cerrando caja...", "")
            mover_servo(0)
        else:
            if not tarjeta_ok and not combinacion_ok:
                fallo("tarjeta y clave")
            elif not tarjeta_ok:
                fallo("tarjeta")
            else:
                fallo("clave")

except KeyboardInterrupt:
    pass
finally:
    buzzer.off()
    LCD.clear_display()
    MCP.output(blPin, False)
    print("Sistema apagado")