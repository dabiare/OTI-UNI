import serial
import csv
import time
import sys
import glob

FS = 250  # Hz, igual que el Arduino
baudios = 115200

# Duración en segundos: python3 leer_ecg.py 60
duracion = int(sys.argv[1]) if len(sys.argv) > 1 else 30
total_muestras = FS * duracion

puertos = glob.glob('/dev/ttyACM*') + glob.glob('/dev/ttyUSB*')
if not puertos:
    print("No encuentro el Arduino. Revisa el cable USB.")
    sys.exit(1)
puerto = puertos[0]

try:
    ser = serial.Serial(puerto, baudios, timeout=1)
    time.sleep(2)             # el Arduino se reinicia
    ser.reset_input_buffer()  # descartar datos viejos
    print(f"Conectado a {puerto}. Grabando {duracion} segundos...")

    n = 0
    with open('ecg_crudo.csv', mode='w', newline='') as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(['tiempo_s', 'ecg', 'suelto'])
        limite = time.time() + duracion + 5
        while n < total_muestras and time.time() < limite:
            linea = ser.readline().decode('utf-8', errors='ignore').strip()
            if linea:
                try:
                    partes = linea.replace('ecg:', '').replace('suelto:', '').split(',')
                    if len(partes) == 2:
                        ecg = int(partes[0])
                        suelto = int(partes[1])
                        escritor.writerow([f"{n / FS:.4f}", ecg, suelto])
                        n += 1
                except ValueError:
                    pass
    ser.close()
    print(f"¡Listo! {n} muestras guardadas en ecg_crudo.csv")
    if n < total_muestras * 0.95:
        print("Aviso: faltaron muestras. Revisa el cable USB o repite la grabación.")
except Exception as e:
    print(f"Error: {e}")
