import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.signal import butter, filtfilt, find_peaks, iirnotch

# Uso: python3 graficar_ecg.py reposo          -> toda la grabación
#      python3 graficar_ecg.py reposo 28 55    -> solo de 28 s a 55 s
nombre = sys.argv[1] if len(sys.argv) > 1 else "ecg"
ini_user = float(sys.argv[2]) if len(sys.argv) > 2 else None
fin_user = float(sys.argv[3]) if len(sys.argv) > 3 else None

df = pd.read_csv('ecg_crudo.csv')
t_all = df['tiempo_s'].values
ecg_all = df['ecg'].values
suelto_all = df['suelto'].values if 'suelto' in df.columns else np.zeros_like(ecg_all)

fs = len(t_all) / (t_all[-1] - t_all[0]) if t_all[-1] > t_all[0] else 250
print(f"Frecuencia de muestreo estimada: {fs:.1f} Hz")

# Filtrar toda la señal antes de recortar
b_notch, a_notch = iirnotch(60, 30, fs)
ecg_notch = filtfilt(b_notch, a_notch, ecg_all - np.mean(ecg_all))
nyq = 0.5 * fs
b, a = butter(2, [0.5 / nyq, 40 / nyq], btype='band')
filtrada_all = filtfilt(b, a, ecg_notch)

# Ventana de análisis: por defecto, sin 3 s al inicio ni 1 s al final
inicio = ini_user if ini_user is not None else 3.0
fin = fin_user if fin_user is not None else t_all[-1] - 1.0
mask = (t_all >= inicio) & (t_all <= fin)
if mask.sum() < fs * 5:
    print("La ventana es muy corta. Usa al menos 5 segundos.")
    sys.exit(1)

t = t_all[mask]
ecg = ecg_all[mask]
ecg_filtrado = filtrada_all[mask]
suelto = suelto_all[mask]
print(f"Tramo analizado: {t[0]:.1f} s a {t[-1]:.1f} s ({t[-1] - t[0]:.1f} s)")

# Picos R
rango = np.percentile(ecg_filtrado, 99) - np.percentile(ecg_filtrado, 1)
picos, _ = find_peaks(ecg_filtrado, distance=int(fs * 0.4), prominence=0.3 * rango)
if len(picos) > 3:
    alturas = ecg_filtrado[picos]
    picos = picos[alturas >= 0.5 * np.median(alturas)]

# Intervalos RR
bpm = sdnn = rmssd = 0
rechazados = 1.0
if len(picos) > 3:
    rr = np.diff(t[picos])
    mediana = np.median(rr)
    buenos = (rr > 0.3) & (rr < 2.0) & (np.abs(rr - mediana) < 0.2 * mediana)
    rr_ok = rr[buenos]
    rechazados = 1 - buenos.mean()
    if len(rr_ok) > 3:
        bpm = 60 / rr_ok.mean()
        sdnn = rr_ok.std(ddof=1) * 1000
        pares = buenos[:-1] & buenos[1:]   # latidos consecutivos válidos
        dif = np.diff(rr)[pares]
        rmssd = np.sqrt(np.mean(dif ** 2)) * 1000

# Semáforo de calidad
frac_suelto = np.mean(suelto > 0)
frac_sat = np.mean((ecg >= 1018) | (ecg <= 5))
if frac_suelto > 0.02:
    estado = "ROJO (electrodo suelto)"
elif frac_sat > 0.01:
    estado = "AMARILLO (senal saturada)"
elif bpm == 0 or bpm < 40 or bpm > 150 or rechazados > 0.2:
    estado = "AMARILLO (latidos mal detectados o BPM anomalo)"
else:
    estado = "VERDE (senal confiable)"

print(f"\nSEMAFORO: {estado}")
print(f"Picos detectados: {len(picos)} | RR descartados: {rechazados * 100:.1f} %")
if estado.startswith("ROJO"):
    print("Mediciones NO validas: no hay senal. Revisa los electrodos y repite.")
    titulo_valores = "BPM: N/D | RMSSD: N/D"
else:
    if estado.startswith("AMARILLO"):
        print("Aviso: los valores de abajo son poco confiables. Repite la grabacion.")
    print(f"BPM promedio: {bpm:.1f}")
    print(f"HRV (SDNN): {sdnn:.1f} ms")
    print(f"HRV (RMSSD): {rmssd:.1f} ms")
    titulo_valores = f"BPM: {bpm:.1f} | RMSSD: {rmssd:.1f} ms"

plt.figure(figsize=(12, 6))
plt.plot(t, ecg - np.mean(ecg), label='Cruda (sin offset)', alpha=0.3)
plt.plot(t, ecg_filtrado, label='Filtrada (notch + pasa-banda)', color='blue')
if not estado.startswith("ROJO"):
    plt.plot(t[picos], ecg_filtrado[picos], "ro", label='Picos R')
plt.xlabel('Tiempo (s)')
plt.ylabel('Amplitud (ADC)')
plt.title(f'Señal ECG - {estado} | {titulo_valores}')
plt.legend()
plt.grid()
plt.savefig(f'resultado_{nombre}.png', dpi=150)
plt.show()
