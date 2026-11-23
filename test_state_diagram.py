# -*- coding: utf-8 -*-
import os
import matplotlib.pyplot as plt
import numpy as np

OUTPUT_DIR = r"C:\Users\jr10p\Downloads\Capturas_FluidSIM\Graficas_Estado"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Set style: clean white background, black/colored lines like FluidSIM state diagrams
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['font.size'] = 10

def plot_fluid_sim_state(title, time_arr, tracks, out_path):
    fig, axes = plt.subplots(len(tracks), 1, figsize=(8, 1.8 * len(tracks)), sharex=True, dpi=150)
    if len(tracks) == 1:
        axes = [axes]
    
    fig.patch.set_facecolor('#ffffff')
    fig.suptitle(f"Diagrama de Estado (FluidSIM) - {title}", fontsize=12, fontweight='bold', y=0.98)
    
    for ax, track in zip(axes, tracks):
        label, signal, color, unit, y_limits = track
        ax.set_facecolor('#fdfdfd')
        ax.plot(time_arr, signal, color=color, linewidth=2, label=label)
        ax.set_ylabel(f"{label}\n[{unit}]", fontsize=9, fontweight='bold')
        ax.set_ylim(y_limits)
        ax.grid(True, linestyle='--', alpha=0.6, color='#b0bec5')
        ax.tick_params(labelsize=8)
    
    axes[-1].set_xlabel("Tiempo t [s]", fontsize=10, fontweight='bold')
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    plt.savefig(out_path, bbox_inches='tight', facecolor=fig.get_facecolor(), edgecolor='none')
    plt.close()
    print(f"Generated graph: {os.path.basename(out_path)}")

# Example Reto 1: AND logic, bimanual pushbuttons S1, S2, cylinder 1A
t = np.linspace(0, 5, 500)
s1 = np.where((t >= 1.0) & (t <= 3.5), 1, 0)
s2 = np.where((t >= 1.2) & (t <= 3.5), 1, 0)
# Cylinder advances only when S1 and S2 are both 1 (after 1.2s), advances to 100 mm in 0.8s, holds until 3.5s, then returns
pos = np.zeros_like(t)
for i, time_val in enumerate(t):
    if time_val < 1.2:
        pos[i] = 0
    elif 1.2 <= time_val <= 2.0:
        pos[i] = 100 * (time_val - 1.2) / 0.8
    elif 2.0 < time_val <= 3.5:
        pos[i] = 100
    elif 3.5 < time_val <= 4.0:
        pos[i] = 100 * (1 - (time_val - 3.5) / 0.5)
    else:
        pos[i] = 0

tracks_reto1 = [
    ("Posición 1A", pos, "#0288d1", "mm", (-5, 115)),
    ("Pulsador S1", s1, "#388e3c", "0/1", (-0.1, 1.2)),
    ("Pulsador S2", s2, "#f57c00", "0/1", (-0.1, 1.2))
]
plot_fluid_sim_state("Reto 1: Puesto de Estampado Seguro (Lógica AND)", t, tracks_reto1, os.path.join(OUTPUT_DIR, "reto1_grafica.png"))
