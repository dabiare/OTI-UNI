# Prototipo de adquisición de ECG con evaluación de calidad de señal sobre Arduino Mega y Raspberry Pi 5

**Autora:** Dayana Abigail Arellano Marquez  
**Coordinador:** Luis Fernando Pujay Mateo  
**Tech Lab 2026-II – Universidad Nacional de Ingeniería (UNI) / OTI**  
**N.° Informe:** 001-2026

---

## Descripción

Prototipo académico de adquisición de ECG de una derivación basado en el módulo AD8232, Arduino Mega 2560 y Raspberry Pi 5. El sistema muestrea el ECG a 250 Hz, detecta electrodos desprendidos mediante los pines LO+ y LO−, filtra la señal (notch de 60 Hz y pasa-banda Butterworth de 0.5–40 Hz), detecta picos R, calcula frecuencia cardíaca (BPM), SDNN y RMSSD, y clasifica la calidad de cada registro mediante un semáforo (verde/amarillo/rojo).

No tiene finalidad diagnóstica. No mide presión arterial ni SpO2. El ensayo con MAX30105 fue exploratorio y no produjo pulso PPG válido.

---

## Contenido del repositorio

| Archivo / carpeta | Descripción |
|---|---|
| `ECG_AD8232_Mega.ino` | Sketch del Arduino Mega 2560: muestreo a 250 Hz por A0, lectura de LO+ (pin 10) y LO− (pin 11), envío serie `ecg:valor,suelto:valor` a 115200 baudios. |
| `leer_ecg.py` | Script de la Raspberry Pi 5: lee `/dev/ttyACM0`, graba 60 s (configurable) y guarda `ecg_crudo.csv` (`tiempo_s, ecg, suelto`). |
| `graficar_ecg.py` | Script de la Raspberry Pi 5: filtra, detecta picos R, valida RR, calcula BPM/SDNN/RMSSD, clasifica semáforo y guarda la gráfica. |
| `ecg_ppg.ino` | Sketch exploratorio del MAX30105 (solo LEDs rojo e IR) para el ensayo del Anexo L. |
| `datos/` | Archivos `ecg_crudo.csv` de ejemplo (Sujetos A, B1, B2, C, D) y gráficas generadas. |
| `documentos/` | Informe final en PDF y figuras del informe. |

---

## Requisitos

- Hardware: Arduino Mega 2560 Rev3, módulo AD8232 (CJMCU-8232), electrodos Ag/AgCl con cable de 3 derivaciones (jack 3.5 mm), Raspberry Pi 5, cable USB.
- Sistema operativo: Debian 13 en la Raspberry Pi 5.
- Python 3.13.
- Librerías Python: `pyserial`, `numpy`, `pandas`, `scipy`, `matplotlib`.
- Arduino IDE 2.3.11 para programar el Mega 2560.

---

## Uso rápido

1. Cargar `ECG_AD8232_Mega.ino` en el Arduino Mega con Arduino IDE.
2. Conectar el Mega a la Raspberry Pi 5 por USB.
3. Verificar el puerto serie:
   ```bash
   ls /dev/ttyACM*
