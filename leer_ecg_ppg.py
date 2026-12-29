import serial
import csv
import time
import sys
import glob

BAUDIOS = 230400
duracion = int(sys.argv[1]) if len(sys.argv) > 1 else 60

puertos = glob.glob('/dev/ttyACM*') + glob.glob('/dev/ttyUSB*')
if not puertos:
    print("No encuentro el Arduino. Revisa el cable USB.")
    sys.exit(1)

ser = serial.Serial(puertos[0], BAUDIOS, timeout=0.1)
time.sleep(2)
ser.reset_input_buffer()
print(f"Conectado a {puertos[0]}. Grabando {duracion} segundos...")
print("Dedo cubriendo todo el sensor, sin apretar. Mano quieta.")

ecg_filas, ppg_filas = [], []
t0 = None
resto = b''
inicio = time.monotonic()
ultimo_aviso = 0

while time.monotonic() - inicio < duracion:
    datos = ser.read(ser.in_waiting or 1)
    if not datos:
        continue
    resto += datos
    *lineas, resto = resto.split(b'\n')
    for linea in lineas:
        texto = linea.decode('utf-8', errors='ignore').strip()
        if texto.startswith("ERROR"):
            print(texto)
            ser.close()
            sys.exit(1)
        partes = texto.split(',')
        try:
            if partes[0] == 'E' and len(partes) == 4:
                us = int(partes[1])
                if t0 is None:
                    t0 = us
                ecg_filas.append([(us - t0) / 1e6, int(partes[2]), int(partes[3])])
            elif partes[0] == 'P' and len(partes) == 3:
                us = int(partes[1])
                if t0 is None:
                    t0 = us
                ppg_filas.append([(us - t0) / 1e6, int(partes[2])])
        except ValueError:
            continue
    transcurrido = int(time.monotonic() - inicio)
    if transcurrido >= ultimo_aviso + 10:
        ultimo_aviso = transcurrido
        recientes = [fila[1] for fila in ppg_filas[-1000:]]
        ir_medio = sum(recientes) / len(recientes) if recientes else 0
        estado_dedo = "dedo OK" if ir_medio >= 20000 else "SIN DEDO?"
        print(f"  {transcurrido} s | ECG: {len(ecg_filas)} | PPG: {len(ppg_filas)} "
              f"| IR medio: {ir_medio:.0f} ({estado_dedo})")

ser.close()
real = time.monotonic() - inicio

with open('ecg_pat.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['t', 'ecg', 'suelto'])
    w.writerows(ecg_filas)
with open('ppg_pat.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['t', 'ir'])
    w.writerows(ppg_filas)

senal = ecg_filas[-1][0] if ecg_filas else 0
print(f"\nListo en {real:.1f} s reales.")
print(f"ECG: {len(ecg_filas)} muestras | PPG: {len(ppg_filas)} muestras")
print(f"Señal guardada: {senal:.1f} s")
if ppg_filas:
    ir_total = sum(fila[1] for fila in ppg_filas) / len(ppg_filas)
    if ir_total < 20000:
        print("\nATENCION: el sensor casi no detecto dedo (IR medio bajo).")
        print("Repite la grabacion con la yema cubriendo toda la ventana del sensor.")
