# Prototipo de adquisición de ECG con evaluación de calidad de señal sobre Arduino Mega y Raspberry Pi 5

**Autora:** Dayana Abigail Arellano Marquez  
**Coordinador:** Luis Fernando Pujay Mateo  
**Tech Lab 2026-II, Universidad Nacional de Ingeniería (UNI) / OTI**  
**N.° Informe:** 001-2026  

## Descripción

Prototipo académico de ECG de una derivación con módulo AD8232, Arduino Mega 2560 y Raspberry Pi 5. Muestrea a 250 Hz, detecta electrodos sueltos (LO+ y LO−), filtra la señal (notch de 60 Hz y pasa banda Butterworth de 0.5 a 40 Hz), detecta picos R, calcula frecuencia cardíaca, SDNN y RMSSD, y clasifica cada registro con un semáforo (verde, amarillo o rojo).

No es un equipo médico ni permite diagnosticar. El ensayo con MAX30105 fue exploratorio y no produjo un pulso PPG válido.

## Seguridad

**No conectar los electrodos a una persona si algún equipo del montaje está enchufado a la red eléctrica** (Raspberry Pi, monitor, laptop o cargador). Usar solo batería. Las placas regulan el voltaje, pero no aíslan a la persona. En las grabaciones de este proyecto la Raspberry Pi 5 estuvo conectada a la red; ese montaje no debe repetirse.

## Archivos

| Archivo | Descripción |
|---|---|
| `sketch_ecg.ino` | Arduino: ECG a 250 Hz, envío serie a 115200 baudios |
| `leer_ecg.py` | Raspberry Pi: graba la señal en `ecg_crudo.csv` |
| `graficar_ecg.py` | Raspberry Pi: filtra, calcula métricas, semáforo y gráfica |
| `ecg_ppg.ino` | Arduino (exploratorio): ECG y PPG a 230400 baudios |
| `leer_ecg_ppg.py` | Raspberry Pi (exploratorio): graba `ecg_pat.csv` y `ppg_pat.csv` |
| `analizar_pat.py` | Raspberry Pi (exploratorio): calcula el PAT |
| `diagnostico.ino` | Prueba del AD8232 y del MAX30105 por Monitor Serie |
| `prueba_led.ino` | Prueba de la placa y del puerto serie |
| `simulador_pulso.ino` | Envía datos sintéticos, sin sensor |

## Conexiones

| AD8232 | Arduino Mega |
|---|---|
| 3.3V | 3.3V |
| GND | GND |
| OUTPUT | A0 |
| LO+ | 10 |
| LO− | 11 |
| SDN | Sin conexión |

MAX30105 (solo ensayo exploratorio): VIN a 3.3V, GND a GND, SDA a 20, SCL a 21. Requiere la librería SparkFun MAX3010x.

## Requisitos

- Arduino IDE 2.3.11
- Debian 13 y Python 3.13 en la Raspberry Pi 5
- `pyserial`, `numpy`, `pandas`, `scipy`, `matplotlib`

## Uso

1. Cargar `sketch_ecg.ino` en el Arduino Mega y cerrar el Monitor Serie.
2. Conectar el Mega a la Raspberry Pi 5 por USB.
3. Grabar 60 segundos: `python3 leer_ecg.py 60`
4. Analizar: `python3 graficar_ecg.py reposo`

Para el ensayo exploratorio: cargar `ecg_ppg.ino`, ejecutar `python3 leer_ecg_ppg.py 60` y luego `python3 analizar_pat.py reposo_pat`.

## Datos

No se publican los registros de los participantes.
