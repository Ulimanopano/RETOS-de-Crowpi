# Retos de CrowPi

Once programas en Python para la placa CrowPi (Raspberry Pi), desde un sensor de presencia hasta un control de acceso con tres factores de autenticación.

## Resumen

| # | Archivo | Qué hace |
|---|---------|----------|
| 1 | [`reto_1_presencia.py`](reto_1_presencia.py) | Apaga un LED cuando alguien se acerca |
| 2 | [`reto_2_termometro.py`](reto_2_termometro.py) | Termómetro de LEDs en la matriz |
| 3 | [`reto_3_puerta_automatica.py`](reto_3_puerta_automatica.py) | Puerta automática con servo |
| 4 | [`reto_4_alerta_tactil_ambiental.py`](reto_4_alerta_tactil_ambiental.py) | Alerta con vibración por temperatura o humedad |
| 5 | [`reto_5_medidor_de_distancia.py`](reto_5_medidor_de_distancia.py) | Distancia representada con cuadrados |
| 6 | [`reto_6_senalizacion_visual.py`](reto_6_senalizacion_visual.py) | Mensajes y señales en la matriz LED |
| 7 | [`reto_7_control_con_retroalimentacion.py`](reto_7_control_con_retroalimentacion.py) | Termostato con relevador |
| 8 | [`reto_8_seguridad_perimetral.py`](reto_8_seguridad_perimetral.py) | Alarma con movimiento, distancia y luz |
| 9 | [`reto_9_acceso.py`](reto_9_acceso.py) | Acceso con tarjeta, PIN y sensor táctil |
| 10 | [`reto_10_historial_de_temperatura.py`](reto_10_historial_de_temperatura.py) | Registro de temperatura en CSV |
| 11 | [`reto_11_caja_de_seguridad_digital.py`](reto_11_caja_de_seguridad_digital.py) | Caja fuerte con tarjeta y combinación |

## Descripción de cada código

Los números de pin son GPIO (numeración BCM).

### Reto 1: Sensor de presencia
Mide la distancia con el sensor ultrasónico. Si hay algo a menos de 20 cm, apaga el LED; si no hay nadie, lo mantiene encendido. Muestra la distancia en la terminal.

**Usa:** sensor ultrasónico (echo 12, trigger 16) y LED (26).

### Reto 2: Termómetro sencillo
Lee la temperatura y enciende una columna de LEDs en la matriz: 10 a menos de 15 °C = 1 LED, 15 a menos de 20 °C = 2, 20 a menos de 25 °C = 3 y 25 a menos de 30 °C = 4. Fuera de esos rangos no enciende ninguno. Con `TEMPERATURA_PRUEBA` se puede simular un valor.

**Usa:** sensor DHT20 y matriz LED 8x8 (MAX7219).

### Reto 3: Puerta automática
Cuando alguien está a menos de 20 cm, el servo gira a 90° (puerta abierta). Al pasar 3 segundos sin presencia, regresa a 0° (puerta cerrada).

**Usa:** sensor ultrasónico (12, 16) y servomotor (25).

### Reto 4: Alerta táctil ambiental
La pantalla LCD indica `Frio` (menos de 18 °C), `Templado` (18 a 26 °C) o `Caliente` (más de 26 °C), junto con la temperatura y la humedad. El motor vibra si la temperatura pasa de 26 °C o la humedad pasa de 70 %.

**Usa:** sensor DHT20, motor de vibración (27) y LCD.

### Reto 5: Medidor de distancia minimalista
Dibuja un cuadrado en la matriz según la distancia: grande si está cerca (menos de 15 cm), mediano a distancia media (15 a menos de 40 cm) y pequeño si está lejos (40 cm o más).

**Usa:** sensor ultrasónico (12, 16) y matriz LED.

### Reto 6: Sistema de señalización visual
Repite en ciclo un mensaje de bienvenida y tres señales con texto deslizante: **SIGA** (flecha fija), **PRECAUCIÓN** (signo de admiración parpadeando) y **ALTO** (una X con parpadeo rápido).

**Usa:** matriz LED.

### Reto 7: Control con retroalimentación
Funciona como termostato: enciende el ventilador (relevador) y un LED cuando la temperatura supera el objetivo, y los apaga cuando baja. El objetivo inicia en 26 °C, se cambia de 1 en 1 con dos botones y tiene un margen de 0.5 °C para evitar encendidos y apagados continuos.

**Usa:** sensor DHT20, relevador (21), LED (26), botones para subir (19) y bajar (25), y LCD.

### Reto 8: Seguridad perimetral inteligente
Combina tres sensores y clasifica la situación en tres estados:

| Estado | Condición | Respuesta |
|--------|-----------|-----------|
| `INTRUSION` | Movimiento a menos de 20 cm, o movimiento de noche (menos de 30 lux) | X parpadeando y buzzer intermitente |
| `AVISO` | Hay movimiento o algo a menos de 50 cm | Signo de admiración y un pitido al entrar al estado |
| `SEGURO` | Ninguna de las anteriores | Palomita |

**Usa:** sensor PIR (23), ultrasónico (12, 16), sensor de luz BH1750 (I2C 0x5C), buzzer (18) y matriz LED.

### Reto 9: Control de acceso multifactor
Pide tres factores en orden: tarjeta RFID, PIN de 4 teclas y un toque en el sensor táctil. Si todo es correcto, activa el relevador durante 3 segundos. Después de 3 intentos fallidos, el sistema se bloquea 10 segundos.

**Configuración:** ejecutar una vez para leer el número de la tarjeta y copiarlo en `TARJETA_AUTORIZADA`. Cambiar `PIN_CORRECTO` según se necesite. **Mientras `TARJETA_AUTORIZADA` sea `None`, se acepta cualquier tarjeta.**

**Usa:** lector RFID, teclado de botones 4x4, sensor táctil (17), relevador (21), buzzer (18) y LCD.

### Reto 10: Historial de temperatura
Toma una lectura cada 10 segundos y la guarda en `historial_temperatura.csv` (fecha, temperatura, humedad y promedio). Cada 6 lecturas (aproximadamente un minuto) calcula el promedio y lo muestra en la LCD junto con la lectura actual.

**Usa:** sensor DHT20 y LCD.

### Reto 11: Caja de seguridad digital
Pide una tarjeta RFID y una combinación de 4 botones. Si ambas coinciden, el servo abre la caja a 90° durante 5 segundos y la cierra. Cada intento fallido bloquea el sistema 10 segundos y se anota en `intentos_fallidos.txt`.

**Configuración:** copiar el número de la tarjeta en `TARJETA_AUTORIZADA` y ajustar `COMBINACION` (sin los botones 1, 5, 9 y 13, porque esa columna comparte pin con el servo). **Mientras `TARJETA_AUTORIZADA` sea `None`, se acepta cualquier tarjeta.**

**Usa:** lector RFID, botones, servomotor (25), buzzer (18) y LCD.

## Cómo ejecutarlos

En la Raspberry Pi de la CrowPi:

```bash
python3 reto_1_presencia.py
```

Para detener cualquier programa, presiona `Ctrl+C`.

### Librerías necesarias

Según el reto: `gpiozero`, `luma.led_matrix`, `mfrc522`, `smbus`, `DFRobot_DHT20`, `HD44780MCP` y `MCP230XX`. Las librerías no están incluidas en este repositorio.
