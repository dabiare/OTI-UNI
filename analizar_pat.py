import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.signal import butter, filtfilt, find_peaks, iirnotch

# Uso: python3 analizar_pat.py reposo_pat
nombre = sys.argv[1] if len(sys.argv) > 1 else "pat"

try:
    ecg_df = pd.read_csv('ecg_pat.csv')
    ppg_df = pd.read_csv('ppg_pat.csv')
except FileNotFoundError as e:
    print(f"No encuentro el archivo: {e.filename}")
    print("Corre primero: python3 leer_ecg_ppg.py 60 (en esta misma carpeta)")
    sys.exit(1)

if len(ecg_df) < 500 or len(ppg_df) < 500:
    print(f"Muy pocas muestras: ECG={len(ecg_df)}, PPG={len(ppg_df)}.")
    print("La grabacion no sirve. Sube el sketch 'ecg_ppg' al Mega,")
    print("cierra el Serial Monitor y vuelve a grabar.")
    sys.exit(1)

t_e = ecg_df['t'].values
ecg_all = ecg_df['ecg'].values
suelto_all = ecg_df['suelto'].values
t_p = ppg_df['t'].values
ir_all = ppg_df['ir'].values

fs_e = len(t_e) / (t_e[-1] - t_e[0])
FS_P = 200.0
print(f"Muestreo ECG estimado: {fs_e:.1f} Hz")
print(f"Duracion ECG: {t_e[-1] - t_e[0]:.1f} s | Duracion PPG: {t_p[-1] - t_p[0]:.1f} s")

# ECG
b_n, a_n = iirnotch(60, 30, fs_e)
ecg_f = filtfilt(b_n, a_n, ecg_all - np.mean(ecg_all))
b, a = butter(2, [0.5 / (fs_e / 2), 40 / (fs_e / 2)], btype='band')
ecg_f = filtfilt(b, a, ecg_f)

# PPG: rejilla uniforme y filtrado
t_u = np.arange(t_p[0], t_p[-1], 1 / FS_P)
ppg_u = np.interp(t_u, t_p, ir_all)
b, a = butter(2, [0.5 / (FS_P / 2), 8 / (FS_P / 2)], btype='band')
ppg_f = filtfilt(b, a, ppg_u - np.mean(ppg_u))

d = np.gradient(ppg_f, 1 / FS_P)
if abs(np.percentile(d, 1)) > abs(np.percentile(d, 99)):
    ppg_f = -ppg_f
    d = -d
    print("PPG invertido automaticamente")

# Recorte de bordes
t_fin = min(t_e[-1], t_u[-1]) - 1.0
mask = (t_e >= 3.0) & (t_e <= t_fin)
t = t_e[mask]
ecg = ecg_all[mask]
ecg_filtrado = ecg_f[mask]
suelto = suelto_all[mask]

# Picos R
rango = np.percentile(ecg_filtrado, 99) - np.percentile(ecg_filtrado, 1)
picos, _ = find_peaks(ecg_filtrado, distance=int(fs_e * 0.4), prominence=0.3 * rango)
if len(picos) > 3:
    alturas = ecg_filtrado[picos]
    picos = picos[alturas >= 0.5 * np.median(alturas)]

# PAT: del pico R a la máxima pendiente del PPG
pats, t_pie, t_r = [], [], []
for i, ip in enumerate(picos):
    tr = t[ip]
    lim_sup = tr + 0.50
    if i + 1 < len(picos):
        lim_sup = min(lim_sup, t[picos[i + 1]])
    idx = np.where((t_u >= tr + 0.10) & (t_u <= lim_sup))[0]
    if len(idx) < 5:
        continue
    k = idx[np.argmax(d[idx])]
    pats.append(t_u[k] - tr)
    t_pie.append(t_u[k])
    t_r.append(tr)

pats = np.array(pats)
t_pie = np.array(t_pie)
t_r = np.array(t_r)
validos = np.zeros(len(pats), dtype=bool)
if len(pats) > 3:
    validos = np.abs(pats - np.median(pats)) < 0.05
pat_ok = pats[validos]
frac_validos = validos.mean() if len(pats) else 0

# Semáforo
if np.mean(suelto > 0) > 0.02:
    estado = "ROJO (electrodo suelto)"
elif np.mean(ir_all) < 20000:
    estado = "ROJO (sin dedo en el sensor PPG)"
elif len(pat_ok) < 10 or frac_validos < 0.6:
    estado = "AMARILLO (pocos latidos con PAT valido)"
else:
    estado = "VERDE (senales confiables)"
mostrar_pat = not estado.startswith("ROJO")

print(f"\nSEMAFORO: {estado}")
print(f"Latidos detectados: {len(picos)}")
if len(picos) > 3:
    print(f"Frecuencia cardiaca aproximada: {60 / np.median(np.diff(t[picos])):.0f} lpm")
if mostrar_pat:
    print(f"Latidos con PAT valido: {len(pat_ok)}")
    if len(pat_ok) > 0:
        print(f"PAT medio: {np.mean(pat_ok) * 1000:.0f} ms")
        print(f"PAT desviacion: {np.std(pat_ok, ddof=1) * 1000:.0f} ms")
    if estado.startswith("AMARILLO"):
        print("Aviso: los valores son poco confiables. Repite la grabacion.")
else:
    print("PAT NO valido: el semaforo esta en rojo. Revisa electrodos y dedo y repite.")

fig, ax = plt.subplots(3, 1, figsize=(12, 9))
ax[0].plot(t, ecg_filtrado, color='blue', label='ECG filtrado')
ax[0].plot(t[picos], ecg_filtrado[picos], 'ro', label='Picos R')
ax[0].set_title(f'ECG - {estado}')
ax[0].legend()
m = (t_u >= t[0]) & (t_u <= t[-1])
ax[1].plot(t_u[m], ppg_f[m], color='green', label='PPG filtrado')
if mostrar_pat and len(t_pie):
    ax[1].plot(t_pie[validos], np.interp(t_pie[validos], t_u, ppg_f), 'ko',
               label='Subida del pulso')
ax[1].legend()
if mostrar_pat and len(pat_ok):
    ax[2].plot(t_r[validos], pat_ok * 1000, marker='o')
    ax[2].set_ylabel('PAT (ms)')
    ax[2].set_title(f'PAT latido a latido | medio {np.mean(pat_ok) * 1000:.0f} ms')
else:
    ax[2].text(0.5, 0.5, 'PAT no valido: revisa el dedo en el sensor y repite',
               ha='center', va='center', transform=ax[2].transAxes)
    ax[2].set_xticks([])
    ax[2].set_yticks([])
ax[2].set_xlabel('Tiempo (s)')
plt.tight_layout()
plt.savefig(f'resultado_{nombre}.png', dpi=150)
plt.show()
