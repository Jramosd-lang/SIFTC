# -*- coding: utf-8 -*-
import os
import matplotlib.pyplot as plt
import numpy as np

OUTPUT_DIR = r"C:\Users\jr10p\Downloads\Capturas_FluidSIM\Graficas_Estado"
os.makedirs(OUTPUT_DIR, exist_ok=True)

plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['font.size'] = 9

def plot_state_diagram(title, time_arr, tracks, filename):
    fig, axes = plt.subplots(len(tracks), 1, figsize=(7.2, 1.4 * len(tracks)), sharex=True, dpi=150)
    if len(tracks) == 1:
        axes = [axes]
    
    fig.patch.set_facecolor('#ffffff')
    fig.suptitle(f"Diagrama de Estado FluidSIM: {title}", fontsize=11, fontweight='bold', color='#111827', y=0.98)
    
    for ax, (label, signal, color, unit, y_limits) in zip(axes, tracks):
        ax.set_facecolor('#ffffff')
        ax.plot(time_arr, signal, color=color, linewidth=2.0, label=label)
        ax.set_ylabel(f"{label}\n[{unit}]", fontsize=8.5, fontweight='bold', color='#1f2937')
        ax.set_ylim(y_limits)
        ax.grid(True, linestyle='--', alpha=0.5, color='#9ca3af')
        ax.tick_params(labelsize=8, colors='#374151')
        for spine in ax.spines.values():
            spine.set_color('#4b5563')
            spine.set_linewidth(0.8)
    
    axes[-1].set_xlabel("Tiempo t [s]", fontsize=9, fontweight='bold', color='#1f2937')
    plt.tight_layout(rect=[0, 0, 1, 0.95])
    out_path = os.path.join(OUTPUT_DIR, filename)
    plt.savefig(out_path, bbox_inches='tight', facecolor='#ffffff', edgecolor='none')
    plt.close()
    print(f"Generated: {filename}")

def generate_all():
    # -------------------------------------------------------------
    # GUIA 1
    # -------------------------------------------------------------
    # Guia 1: Ejercicios Guiados
    t = np.linspace(0, 6, 600)
    pos_guiados = np.piecewise(t, 
        [t < 1.0, (t >= 1.0) & (t < 2.5), (t >= 2.5) & (t < 4.0), (t >= 4.0) & (t < 4.8), t >= 4.8],
        [0, lambda x: 100*(x-1.0)/1.5, 100, lambda x: 100*(1 - (x-4.0)/0.8), 0])
    s_marcha = np.where((t >= 1.0) & (t <= 4.0), 1, 0)
    p_camara = np.piecewise(t, [t < 1.0, (t >= 1.0) & (t < 4.0), t >= 4.0], [0, 6.0, 0])
    plot_state_diagram("Guía 1 - Ejercicios Guiados 1 al 5", t, [
        ("Posición 1A", pos_guiados, "#0284c7", "mm", (-5, 115)),
        ("Pulsador Marcha", s_marcha, "#16a34a", "0/1", (-0.1, 1.2)),
        ("Presión Cámara Avance", p_camara, "#ea580c", "bar", (-0.5, 7.0))
    ], "guia1_ejercicios_guiados_grafica.png")

    # Guia 1: Reto 1 (AND)
    t = np.linspace(0, 5, 500)
    s1 = np.where((t >= 1.0) & (t <= 3.5), 1, 0)
    s2 = np.where((t >= 1.2) & (t <= 3.5), 1, 0)
    pos_r1 = np.piecewise(t,
        [t < 1.2, (t >= 1.2) & (t < 2.0), (t >= 2.0) & (t <= 3.5), (t > 3.5) & (t <= 4.0), t > 4.0],
        [0, lambda x: 100*(x-1.2)/0.8, 100, lambda x: 100*(1 - (x-3.5)/0.5), 0])
    plot_state_diagram("Guía 1 - Reto 1: Estampado Seguro (AND)", t, [
        ("Posición 1A (Prensa)", pos_r1, "#0284c7", "mm", (-5, 115)),
        ("Pulsador S1", s1, "#16a34a", "0/1", (-0.1, 1.2)),
        ("Pulsador S2", s2, "#f59e0b", "0/1", (-0.1, 1.2)),
        ("Solenoide Y1", np.where((s1==1)&(s2==1), 1, 0), "#9333ea", "0/1", (-0.1, 1.2))
    ], "guia1_reto1_grafica.png")

    # Guia 1: Reto 2 (OR)
    t = np.linspace(0, 6, 600)
    s_loc = np.where((t >= 0.8) & (t <= 2.2), 1, 0)
    s_gar = np.where((t >= 3.2) & (t <= 4.8), 1, 0)
    pos_r2 = np.piecewise(t,
        [t < 0.8, (t >= 0.8) & (t < 1.4), (t >= 1.4) & (t <= 2.2), (t > 2.2) & (t <= 2.7),
         (t > 2.7) & (t < 3.2), (t >= 3.2) & (t < 3.8), (t >= 3.8) & (t <= 4.8), (t > 4.8) & (t <= 5.3), t > 5.3],
        [0, lambda x: 100*(x-0.8)/0.6, 100, lambda x: 100*(1 - (x-2.2)/0.5), 0,
         lambda x: 100*(x-3.2)/0.6, 100, lambda x: 100*(1 - (x-4.8)/0.5), 0])
    plot_state_diagram("Guía 1 - Reto 2: Puerta de Emergencia (OR)", t, [
        ("Posición 1A (Compuerta)", pos_r2, "#0284c7", "mm", (-5, 115)),
        ("Pulsador Local", s_loc, "#16a34a", "0/1", (-0.1, 1.2)),
        ("Pulsador Garita", s_gar, "#f59e0b", "0/1", (-0.1, 1.2))
    ], "guia1_reto2_grafica.png")

    # Guia 1: Reto 3 (Enclavamiento)
    t = np.linspace(0, 6, 600)
    p_start = np.where((t >= 0.8) & (t <= 1.2), 1, 0)
    p_stop = np.where((t >= 4.2) & (t <= 4.6), 1, 0)
    k1 = np.where((t >= 0.8) & (t <= 4.2), 1, 0)
    pos_r3 = np.piecewise(t,
        [t < 0.8, (t >= 0.8) & (t < 1.6), (t >= 1.6) & (t <= 4.2), (t > 4.2) & (t <= 4.8), t > 4.8],
        [0, lambda x: 100*(x-0.8)/0.8, 100, lambda x: 100*(1 - (x-4.2)/0.6), 0])
    plot_state_diagram("Guía 1 - Reto 3: Alarma con Memoria", t, [
        ("Posición 1A", pos_r3, "#0284c7", "mm", (-5, 115)),
        ("Pulsador S_Start", p_start, "#16a34a", "0/1", (-0.1, 1.2)),
        ("Pulsador S_Stop", p_stop, "#dc2626", "0/1", (-0.1, 1.2)),
        ("Relé K1 (Memoria)", k1, "#9333ea", "0/1", (-0.1, 1.2))
    ], "guia1_reto3_grafica.png")

    # Guia 1: Reto 4 (Biestable)
    t = np.linspace(0, 6, 600)
    sig_set = np.where((t >= 1.0) & (t <= 1.4), 1, 0)
    sig_reset = np.where((t >= 3.8) & (t <= 4.2), 1, 0)
    pos_r4 = np.piecewise(t,
        [t < 1.0, (t >= 1.0) & (t < 1.8), (t >= 1.8) & (t <= 3.8), (t > 3.8) & (t <= 4.5), t > 4.5],
        [0, lambda x: 100*(x-1.0)/0.8, 100, lambda x: 100*(1 - (x-3.8)/0.7), 0])
    plot_state_diagram("Guía 1 - Reto 4: Compuerta de Descarga (Biestable)", t, [
        ("Posición 1A", pos_r4, "#0284c7", "mm", (-5, 115)),
        ("Señal Set (Abrir)", sig_set, "#16a34a", "0/1", (-0.1, 1.2)),
        ("Señal Reset (Cerrar)", sig_reset, "#dc2626", "0/1", (-0.1, 1.2))
    ], "guia1_reto4_grafica.png")

    # Guia 1: Reto 5 (Prensa Cascada A+ B+ B- A-)
    t = np.linspace(0, 7, 700)
    pos_a = np.piecewise(t,
        [t < 1.0, (t >= 1.0) & (t < 2.0), (t >= 2.0) & (t <= 5.0), (t > 5.0) & (t <= 6.0), t > 6.0],
        [0, lambda x: 100*(x-1.0), 100, lambda x: 100*(1 - (x-5.0)), 0])
    pos_b = np.piecewise(t,
        [t < 2.2, (t >= 2.2) & (t < 3.2), (t >= 3.2) & (t <= 4.0), (t > 4.0) & (t <= 4.8), t > 4.8],
        [0, lambda x: 100*(x-2.2)/1.0, 100, lambda x: 100*(1 - (x-4.0)/0.8), 0])
    plot_state_diagram("Guía 1 - Reto 5: Prensa Progresiva Cascada (A+ B+ B- A-)", t, [
        ("Cilindro A (Sujeción)", pos_a, "#0284c7", "mm", (-5, 115)),
        ("Cilindro B (Troquelado)", pos_b, "#f59e0b", "mm", (-5, 115)),
        ("Sensor a1 (100 mm)", np.where(pos_a>=98, 1, 0), "#16a34a", "0/1", (-0.1, 1.2)),
        ("Sensor b1 (100 mm)", np.where(pos_b>=98, 1, 0), "#9333ea", "0/1", (-0.1, 1.2))
    ], "guia1_reto5_grafica.png")

    # Guia 1: Reto 6 (Oscilante Continuo)
    t = np.linspace(0, 8, 800)
    # Triangular oscillation between 1s and 7s
    pos_osc = np.zeros_like(t)
    for i, tv in enumerate(t):
        if 1.0 <= tv <= 7.0:
            cycle = (tv - 1.0) % 1.5
            if cycle < 0.75:
                pos_osc[i] = 100 * (cycle / 0.75)
            else:
                pos_osc[i] = 100 * (1 - (cycle - 0.75)/0.75)
    plot_state_diagram("Guía 1 - Reto 6: Alimentador de Tolva (Ciclo Continuo)", t, [
        ("Posición 1A (Vaivén)", pos_osc, "#0284c7", "mm", (-5, 115)),
        ("Sensor a0 (Reposo)", np.where((pos_osc <= 3)&(t>=1)&(t<=7), 1, 0), "#16a34a", "0/1", (-0.1, 1.2)),
        ("Sensor a1 (Final)", np.where((pos_osc >= 97)&(t>=1)&(t<=7), 1, 0), "#f59e0b", "0/1", (-0.1, 1.2))
    ], "guia1_reto6_grafica.png")

    # Guia 1: Reto 7 y 8 (Velocidad Diferencial)
    t = np.linspace(0, 6, 600)
    pos_dif = np.piecewise(t,
        [t < 1.0, (t >= 1.0) & (t < 4.0), (t >= 4.0) & (t <= 4.5), (t > 4.5) & (t <= 4.8), t > 4.8],
        [0, lambda x: 100*(x-1.0)/3.0, 100, lambda x: 100*(1 - (x-4.5)/0.3), 0])
    vel = np.gradient(pos_dif, t[1]-t[0]) / 1000.0 # m/s
    plot_state_diagram("Guía 1 - Retos 7 y 8: Regulación Diferencial y Escape Rápido", t, [
        ("Posición 1A (mm)", pos_dif, "#0284c7", "mm", (-5, 115)),
        ("Velocidad de Avance/Retorno", vel, "#dc2626", "m/s", (-0.6, 0.15)),
        ("Caudal Escape Q", np.where((t>=4.5)&(t<=4.8), 280, np.where((t>=1.0)&(t<=4.0), 45, 0)), "#16a34a", "L/min", (-10, 320))
    ], "guia1_reto7_y_8_grafica.png")

    # Guia 1: Reto 9 (Enfriamiento Temporizado Neumático)
    t = np.linspace(0, 8, 800)
    pos_r9 = np.piecewise(t,
        [t < 1.0, (t >= 1.0) & (t < 1.8), (t >= 1.8) & (t <= 6.8), (t > 6.8) & (t <= 7.4), t > 7.4],
        [0, lambda x: 100*(x-1.0)/0.8, 100, lambda x: 100*(1 - (x-6.8)/0.6), 0])
    p_acum = np.piecewise(t,
        [t < 1.8, (t >= 1.8) & (t <= 6.8), t > 6.8],
        [0, lambda x: 6.0*(1 - np.exp(-(x-1.8)/1.5)), 0])
    plot_state_diagram("Guía 1 - Reto 9: Enfriamiento con Temporizador Neumático", t, [
        ("Posición 1A", pos_r9, "#0284c7", "mm", (-5, 115)),
        ("Presión Acumulador Temporizador", p_acum, "#ea580c", "bar", (-0.5, 7.0)),
        ("Válvula Temporizada NC", np.where(p_acum>=4.2, 1, 0), "#9333ea", "0/1", (-0.1, 1.2))
    ], "guia1_reto9_grafica.png")

    # Guia 1: Reto 10 (Paletizado 3 Cilindros)
    t = np.linspace(0, 9, 900)
    pa = np.piecewise(t, [t<1, (t>=1)&(t<2), (t>=2)&(t<=7), (t>7)&(t<=8), t>8], [0, lambda x: 100*(x-1), 100, lambda x: 100*(1-(x-7)), 0])
    pb = np.piecewise(t, [t<2.2, (t>=2.2)&(t<3.2), (t>=3.2)&(t<=5.8), (t>5.8)&(t<=6.8), t>6.8], [0, lambda x: 100*(x-2.2), 100, lambda x: 100*(1-(x-5.8)), 0])
    pc = np.piecewise(t, [t<3.4, (t>=3.4)&(t<4.4), (t>=4.4)&(t<=4.8), (t>4.8)&(t<=5.6), t>5.6], [0, lambda x: 100*(x-3.4), 100, lambda x: 100*(1-(x-4.8)/0.8), 0])
    plot_state_diagram("Guía 1 - Reto 10: Celda de Paletizado Integral (A+ B+ C+ C- B- A-)", t, [
        ("Cilindro A (Alimentador)", pa, "#0284c7", "mm", (-5, 115)),
        ("Cilindro B (Empujador)", pb, "#f59e0b", "mm", (-5, 115)),
        ("Cilindro C (Elevador)", pc, "#16a34a", "mm", (-5, 115))
    ], "guia1_reto10_grafica.png")

    # -------------------------------------------------------------
    # GUIA 2
    # -------------------------------------------------------------
    # Guia 2: Ejercicio 1 & Detencion
    t = np.linspace(0, 6, 600)
    p_g2e1 = np.piecewise(t, [t<1, (t>=1)&(t<2.5), (t>=2.5)&(t<=4), (t>4)&(t<=5), t>5], [0, lambda x: 100*(x-1)/1.5, 100, lambda x: 100*(1-(x-4)), 0])
    plot_state_diagram("Guía 2 - Ejercicio 1: Regla de Marcas y Sensores", t, [
        ("Posición Cilindro 1A", p_g2e1, "#0284c7", "mm", (-5, 115)),
        ("Sensor Reed a0 (0 mm)", np.where(p_g2e1<=5, 1, 0), "#16a34a", "0/1", (-0.1, 1.2)),
        ("Sensor Reed a1 (100 mm)", np.where(p_g2e1>=95, 1, 0), "#f59e0b", "0/1", (-0.1, 1.2))
    ], "guia2_ejercicio1_grafica.png")

    p_det = np.piecewise(t, [t<1, (t>=1)&(t<2.5), (t>=2.5)&(t<=4.5), (t>4.5)&(t<=5.2), t>5.2], [0, lambda x: 60*(x-1)/1.5, 60, lambda x: 60*(1-(x-4.5)/0.7), 0])
    plot_state_diagram("Guía 2 - Detención Segura y Parada Controlada", t, [
        ("Posición 1A (Bloqueo en 60 mm)", p_det, "#0284c7", "mm", (-5, 115)),
        ("Seta Parada de Emergencia", np.where((t>=2.5)&(t<=4.5), 1, 0), "#dc2626", "0/1", (-0.1, 1.2)),
        ("Válvula Antirretorno Desbloqueo", np.where((t<2.5)|(t>4.5), 1, 0), "#16a34a", "0/1", (-0.1, 1.2))
    ], "guia2_detencion_grafica.png")

    # Guia 2: Reto 1 (Prensado TON 4s)
    t = np.linspace(0, 8, 800)
    p_r2_1 = np.piecewise(t,
        [t < 1.0, (t >= 1.0) & (t < 2.0), (t >= 2.0) & (t <= 6.0), (t > 6.0) & (t <= 6.8), t > 6.8],
        [0, lambda x: 100*(x-1.0), 100, lambda x: 100*(1 - (x-6.0)/0.8), 0])
    ton4 = np.where((t >= 6.0) & (t <= 6.8), 1, 0)
    plot_state_diagram("Guía 2 - Reto 1: Prensado con Retardo TON (4 s)", t, [
        ("Posición 1A (Prensa)", p_r2_1, "#0284c7", "mm", (-5, 115)),
        ("Sensor a1 (Final Carrera)", np.where(p_r2_1>=98, 1, 0), "#16a34a", "0/1", (-0.1, 1.2)),
        ("Contacto TON T1 (4 s)", ton4, "#9333ea", "0/1", (-0.1, 1.2))
    ], "guia2_reto1_grafica.png")

    # Guia 2: Reto 2 (Clasificador Inductivo vs Óptico)
    t = np.linspace(0, 6, 600)
    s_opt = np.where(((t>=1.0)&(t<=2.0))|((t>=3.5)&(t<=4.5)), 1, 0)
    s_ind = np.where((t>=1.2)&(t<=1.8), 1, 0) # Solo la primera pieza es metalica
    pos_eyec = np.piecewise(t,
        [t < 1.3, (t >= 1.3) & (t < 1.9), (t >= 1.9) & (t <= 2.5), (t > 2.5) & (t <= 3.0), t > 3.0],
        [0, lambda x: 100*(x-1.3)/0.6, 100, lambda x: 100*(1 - (x-2.5)/0.5), 0])
    plot_state_diagram("Guía 2 - Reto 2: Clasificador de Cajas Metálicas", t, [
        ("Posición Eyector 1A", pos_eyec, "#0284c7", "mm", (-5, 115)),
        ("Barrera Óptica B1", s_opt, "#f59e0b", "0/1", (-0.1, 1.2)),
        ("Sensor Inductivo B2", s_ind, "#16a34a", "0/1", (-0.1, 1.2))
    ], "guia2_reto2_grafica.png")

    # Guia 2: Reto 3 (Puerta de Horno TON 5s)
    t = np.linspace(0, 9, 900)
    p_puerta = np.piecewise(t,
        [t < 1.0, (t >= 1.0) & (t < 2.0), (t >= 2.0) & (t <= 7.0), (t > 7.0) & (t <= 8.0), t > 8.0],
        [0, lambda x: 100*(x-1.0), 100, lambda x: 100*(1 - (x-7.0)), 0])
    extractor = np.where((t >= 2.0) & (t <= 7.0), 1, 0)
    plot_state_diagram("Guía 2 - Reto 3: Puerta de Hornos y Ventilación (5 s)", t, [
        ("Posición Compuerta 1A", p_puerta, "#0284c7", "mm", (-5, 115)),
        ("Motor Extractor Purga", extractor, "#16a34a", "0/1", (-0.1, 1.2)),
        ("Relé TON 5s T1", np.where((t>=7.0)&(t<=8.0), 1, 0), "#9333ea", "0/1", (-0.1, 1.2))
    ], "guia2_reto3_grafica.png")

    # Guia 2: Reto 4 (Taladrado Rompevirutas am=50mm)
    t = np.linspace(0, 7, 700)
    p_tal = np.piecewise(t,
        [t < 1.0, (t >= 1.0) & (t < 2.0), (t >= 2.0) & (t <= 3.0), (t > 3.0) & (t <= 4.5),
         (t > 4.5) & (t <= 5.0), (t > 5.0) & (t <= 5.6), t > 5.6],
        [0, lambda x: 50*(x-1.0), 50, lambda x: 50 + 50*(x-3.0)/1.5, 100, lambda x: 100*(1 - (x-5.0)/0.6), 0])
    plot_state_diagram("Guía 2 - Reto 4: Taladrado Rompevirutas con Parada Intermedia", t, [
        ("Posición Husillo 1A", p_tal, "#0284c7", "mm", (-5, 115)),
        ("Sensor Intermedio am (50 mm)", np.where((p_tal>=48)&(p_tal<=52), 1, 0), "#f59e0b", "0/1", (-0.1, 1.2)),
        ("Temporizador Pausa 1s", np.where((t>=2.0)&(t<=3.0), 1, 0), "#16a34a", "0/1", (-0.1, 1.2))
    ], "guia2_reto4_grafica.png")

    # Guia 2: Reto 5 (Contador Lote 5)
    t = np.linspace(0, 8, 800)
    p_comp = np.zeros_like(t)
    cnt = np.zeros_like(t)
    for i, tv in enumerate(t):
        if tv < 1.0:
            p_comp[i] = 0; cnt[i] = 5
        elif tv < 6.0:
            c_idx = int((tv - 1.0) / 1.0)
            sub_t = (tv - 1.0) % 1.0
            if sub_t < 0.5:
                p_comp[i] = 100 * (sub_t / 0.5)
            else:
                p_comp[i] = 100 * (1 - (sub_t - 0.5)/0.5)
            cnt[i] = max(0, 5 - c_idx)
        else:
            p_comp[i] = 0; cnt[i] = 0
    plot_state_diagram("Guía 2 - Reto 5: Dosificación por Lotes (Contador 5 Eventos)", t, [
        ("Posición Compuerta 1A", p_comp, "#0284c7", "mm", (-5, 115)),
        ("Valor Contador C1", cnt, "#dc2626", "pulsos", (-0.5, 5.5)),
        ("Luz Verde Fin Lote", np.where(t>=6.0, 1, 0), "#16a34a", "0/1", (-0.1, 1.2))
    ], "guia2_reto5_grafica.png")

    # Guia 2: Reto 6 (Doble Barrera Guillotina)
    t = np.linspace(0, 6, 600)
    b1 = np.ones_like(t)
    b2 = np.ones_like(t)
    b1[(t>=2.5)&(t<=3.5)] = 0 # Invasión accidental
    p_guill = np.piecewise(t,
        [t < 1.0, (t >= 1.0) & (t < 2.5), (t >= 2.5) & (t <= 3.0), t > 3.0],
        [0, lambda x: 70*(x-1.0)/1.5, lambda x: 70*(1 - (x-2.5)/0.5), 0])
    plot_state_diagram("Guía 2 - Reto 6: Guillotina con Doble Barrera de Seguridad", t, [
        ("Posición Cuchilla 1A", p_guill, "#0284c7", "mm", (-5, 115)),
        ("Barrera Óptica 1 B1 (NC)", b1, "#16a34a", "0/1", (-0.1, 1.2)),
        ("Barrera Óptica 2 B2 (NC)", b2, "#f59e0b", "0/1", (-0.1, 1.2))
    ], "guia2_reto6_grafica.png")

    # Guia 2: Reto 7 (A+ B+ B- A-)
    t = np.linspace(0, 7, 700)
    p_r7_a = np.piecewise(t, [t<1, (t>=1)&(t<2), (t>=2)&(t<=5), (t>5)&(t<=6), t>6], [0, lambda x: 100*(x-1), 100, lambda x: 100*(1-(x-5)), 0])
    p_r7_b = np.piecewise(t, [t<2.2, (t>=2.2)&(t<3.2), (t>=3.2)&(t<=4), (t>4)&(t<=5), t>5], [0, lambda x: 100*(x-2.2), 100, lambda x: 100*(1-(x-4)), 0])
    plot_state_diagram("Guía 2 - Reto 7: Transferencia Bi-Cilíndrica (A+ B+ B- A-)", t, [
        ("Cilindro A (Transferencia)", p_r7_a, "#0284c7", "mm", (-5, 115)),
        ("Cilindro B (Empuje)", p_r7_b, "#f59e0b", "mm", (-5, 115)),
        ("Relé Fase K2 (B+)", np.where((t>=2)&(t<=3.2), 1, 0), "#16a34a", "0/1", (-0.1, 1.2))
    ], "guia2_reto7_grafica.png")

    # Guia 2: Reto 8 (Watchdog 3s)
    t = np.linspace(0, 6, 600)
    p_wd = np.piecewise(t, [t<1, (t>=1)&(t<=4.2), t>4.2], [0, lambda x: 45*(x-1)/3.2, 45]) # Se atasca en 45 mm
    alarm = np.where(t>=4.0, 1, 0)
    plot_state_diagram("Guía 2 - Reto 8: Supervisión Watchdog por Atasco (3 s)", t, [
        ("Posición 1A (Atascado en 45 mm)", p_wd, "#0284c7", "mm", (-5, 115)),
        ("Timer Watchdog 3s", np.where((t>=1)&(t<=4), 1, 0), "#f59e0b", "0/1", (-0.1, 1.2)),
        ("Relé de Alarma Falla K_Falla", alarm, "#dc2626", "0/1", (-0.1, 1.2))
    ], "guia2_reto8_grafica.png")

    # Guia 2: Reto 9 (Enfriamiento 6s tras retorno)
    t = np.linspace(0, 9, 900)
    p_r9 = np.piecewise(t, [t<1, (t>=1)&(t<2), (t>=2)&(t<=2.8), t>2.8], [0, lambda x: 100*(x-1), lambda x: 100*(1-(x-2)/0.8), 0])
    soplado = np.where((t>=2.8)&(t<=8.8), 1, 0)
    plot_state_diagram("Guía 2 - Reto 9: Enfriamiento de 6 s al Retornar", t, [
        ("Posición 1A (Estampador)", p_r9, "#0284c7", "mm", (-5, 115)),
        ("Sensor Reposo a0", np.where(p_r9<=2, 1, 0), "#16a34a", "0/1", (-0.1, 1.2)),
        ("Electroválvula Tobera Soplado", soplado, "#06b6d4", "0/1", (-0.1, 1.2))
    ], "guia2_reto9_grafica.png")

    # Guia 2: Reto 10 (Pausa 2s Sensor Capacitivo)
    t = np.linspace(0, 7, 700)
    s_cap = np.where((t>=1)&(t<=3), 1, 0) # Detecta plástico
    p_r10 = np.piecewise(t, [t<3.0, (t>=3)&(t<4.2), (t>=4.2)&(t<=5.0), (t>5.0)&(t<=5.8), t>5.8], [0, lambda x: 100*(x-3)/1.2, 100, lambda x: 100*(1-(x-5)/0.8), 0])
    plot_state_diagram("Guía 2 - Reto 10: Pausa Condicional por Sensor Capacitivo (2 s)", t, [
        ("Posición Cilindro 1A", p_r10, "#0284c7", "mm", (-5, 115)),
        ("Sensor Capacitivo B_Cap", s_cap, "#9333ea", "0/1", (-0.1, 1.2)),
        ("Timer Pausa TON 2s", np.where((t>=1)&(t<=3), 1, 0), "#f59e0b", "0/1", (-0.1, 1.2))
    ], "guia2_reto10_grafica.png")

    # -------------------------------------------------------------
    # GUIA 3: PARTE 1, 2 Y 3 (15 EJERCICIOS)
    # -------------------------------------------------------------
    # Guia 3: Ejercicio 1 (Puerta Autobús)
    t = np.linspace(0, 5, 500)
    p_g3_1 = np.piecewise(t, [t<1, (t>=1)&(t<2), (t>=2)&(t<=3.5), (t>3.5)&(t<=4.3), t>4.3], [0, lambda x: 100*(x-1), 100, lambda x: 100*(1-(x-3.5)/0.8), 0])
    plot_state_diagram("Guía 3 - Ejercicio 1: Puerta de Autobús Seguro (AND)", t, [
        ("Posición 1A (Puerta)", p_g3_1, "#0284c7", "mm", (-5, 115)),
        ("Pulsador Conductor S1", np.where((t>=0.8)&(t<=3.5), 1, 0), "#16a34a", "0/1", (-0.1, 1.2)),
        ("Freno de Mano S2", np.where(t>=0.5, 1, 0), "#f59e0b", "0/1", (-0.1, 1.2))
    ], "guia3_ejercicio1_grafica.png")

    # Guia 3: Ejercicio 2 (Marcadora de Piezas Regulada)
    t = np.linspace(0, 6, 600)
    p_g3_2 = np.piecewise(t, [t<1, (t>=1)&(t<4), (t>=4)&(t<=4.4), (t>4.4)&(t<=4.8), t>4.8], [0, lambda x: 100*(x-1)/3.0, 100, lambda x: 100*(1-(x-4.4)/0.4), 0])
    plot_state_diagram("Guía 3 - Ejercicio 2: Marcadora con Regulación en Escape", t, [
        ("Posición 1A (Avance Lento / Retorno Rápido)", p_g3_2, "#0284c7", "mm", (-5, 115)),
        ("Presión Cámara Delantera", np.where((t>=1)&(t<=4), 4.8, 0), "#ea580c", "bar", (-0.5, 6.5))
    ], "guia3_ejercicio2_grafica.png")

    # Guia 3: Ejercicio 3 (Tolva Descarga Rápida)
    t = np.linspace(0, 5, 500)
    p_g3_3 = np.piecewise(t, [t<1, (t>=1)&(t<1.8), (t>=1.8)&(t<=3.0), (t>3.0)&(t<=3.3), t>3.3], [0, lambda x: 100*(x-1)/0.8, 100, lambda x: 100*(1-(x-3.0)/0.3), 0])
    plot_state_diagram("Guía 3 - Ejercicio 3: Tolva con Válvula de Escape Rápido", t, [
        ("Posición 1A (Compuerta Rápida)", p_g3_3, "#0284c7", "mm", (-5, 115)),
        ("Caudal Escape Q_Evac", np.where((t>=3.0)&(t<=3.3), 320, 0), "#16a34a", "L/min", (-10, 350))
    ], "guia3_ejercicio3_grafica.png")

    # Guia 3: Ejercicio 4 (Estampadora Retorno Automático Rodillo)
    t = np.linspace(0, 5, 500)
    p_g3_4 = np.piecewise(t, [t<1, (t>=1)&(t<1.8), (t>=1.8)&(t<=2.0), (t>2.0)&(t<=2.7), t>2.7], [0, lambda x: 100*(x-1)/0.8, 100, lambda x: 100*(1-(x-2.0)/0.7), 0])
    plot_state_diagram("Guía 3 - Ejercicio 4: Retorno Automático por Rodillo Mecánico", t, [
        ("Posición 1A (Estampadora)", p_g3_4, "#0284c7", "mm", (-5, 115)),
        ("Válvula 3/2 Rodillo a1", np.where(p_g3_4>=98, 1, 0), "#f59e0b", "0/1", (-0.1, 1.2))
    ], "guia3_ejercicio4_grafica.png")

    # Guia 3: Ejercicio 5 (Enclavamiento Neumático y Bimanual)
    t = np.linspace(0, 6, 600)
    p_g3_5 = np.piecewise(t, [t<1.2, (t>=1.2)&(t<2.2), (t>=2.2)&(t<=4.0), (t>4.0)&(t<=4.8), t>4.8], [0, lambda x: 100*(x-1.2), 100, lambda x: 100*(1-(x-4.0)/0.8), 0])
    plot_state_diagram("Guía 3 - Ejercicio 5: Enclavamiento y Mando Bimanual Seguro", t, [
        ("Posición 1A (Prensa de Seguridad)", p_g3_5, "#0284c7", "mm", (-5, 115)),
        ("Pulsador Bimanual 1", np.where((t>=1.0)&(t<=4.0), 1, 0), "#16a34a", "0/1", (-0.1, 1.2)),
        ("Pulsador Bimanual 2", np.where((t>=1.2)&(t<=4.0), 1, 0), "#f59e0b", "0/1", (-0.1, 1.2))
    ], "guia3_ejercicio5_el_segundo_peor_ejercicio_grafica.png")

    # Guia 3: Parte 2 (Hidraulica 6 a 10)
    # Ejercicio 6: Prensa Hidráulica (Alivio 180 bar)
    t = np.linspace(0, 6, 600)
    p_hid_6 = np.piecewise(t, [t<1, (t>=1)&(t<2.5), (t>=2.5)&(t<=4.5), (t>4.5)&(t<=5.3), t>5.3], [0, lambda x: 70*(x-1)/1.5, 70, lambda x: 70*(1-(x-4.5)/0.8), 0])
    press_6 = np.piecewise(t, [t<1, (t>=1)&(t<2.5), (t>=2.5)&(t<=4.5), (t>4.5)&(t<=5.3), t>5.3], [10, 80, 180, 60, 10])
    plot_state_diagram("Guía 3 - Ejercicio 6: Prensa Hidráulica con Válvula de Alivio", t, [
        ("Posición Vástago 1A", p_hid_6, "#0284c7", "mm", (-5, 115)),
        ("Presión del Sistema P", press_6, "#dc2626", "bar", (0, 200)),
        ("Alivio a Tanque Q_Alivio", np.where(press_6>=175, 30, 0), "#16a34a", "L/min", (-2, 35))
    ], "guia3_ejercicio6_grafica.png")

    # Ejercicio 7: Elevador Antirretorno Pilotado
    t = np.linspace(0, 7, 700)
    p_hid_7 = np.piecewise(t, [t<1, (t>=1)&(t<3), (t>=3)&(t<=5), (t>5)&(t<=6.5), t>6.5], [0, lambda x: 1500*(x-1)/2.0, 1500, lambda x: 1500*(1-(x-5)/1.5), 0])
    plot_state_diagram("Guía 3 - Ejercicio 7: Elevador con Antirretorno Pilotado", t, [
        ("Elevación Plataforma", p_hid_7, "#0284c7", "mm", (-50, 1700)),
        ("Línea Piloto Desbloqueo X", np.where((t>=5)&(t<=6.5), 1, 0), "#9333ea", "0/1", (-0.1, 1.2)),
        ("Seguridad Retención Estanca", np.where((t>=3)&(t<=5), 1, 0), "#16a34a", "0/1", (-0.1, 1.2))
    ], "guia3_ejercicio7_grafica.png")

    # Ejercicio 8: Dobladora Válvula Compensada
    t = np.linspace(0, 6, 600)
    v_comp = np.piecewise(t, [t<1, (t>=1)&(t<=5), t>5], [0, 25, 0])
    plot_state_diagram("Guía 3 - Ejercicio 8: Dobladora de Tubos con Caudal Compensado", t, [
        ("Velocidad Vástago v(t)", v_comp, "#16a34a", "mm/s", (-2, 35)),
        ("Resistencia Mecánica Carga", np.where((t>=2.5)&(t<=4.0), 120, 40), "#dc2626", "bar", (0, 150))
    ], "guia3_ejercicio8_grafica.png")

    # Ejercicio 9: Prensa Forja Regenerativa
    t = np.linspace(0, 6, 600)
    p_hid_9 = np.piecewise(t, [t<1, (t>=1)&(t<2.2), (t>=2.2)&(t<=3.8), (t>3.8)&(t<=5), (t>5)&(t<=5.6), t>5.6],
        [0, lambda x: 100*(x-1)/1.2, 100, lambda x: 100 + 40*(x-3.8)/1.2, 140, lambda x: 140*(1-(x-5)/0.6), 0])
    plot_state_diagram("Guía 3 - Ejercicio 9: Prensa de Forja con Circuito Regenerativo", t, [
        ("Posición Embolo 1A", p_hid_9, "#0284c7", "mm", (-5, 160)),
        ("Modo Regenerativo Q_Bomba+Q_Ret", np.where((t>=1)&(t<=2.2), 1, 0), "#06b6d4", "0/1", (-0.1, 1.2)),
        ("Modo Fuerza Máxima (Descarga Tanque)", np.where((t>=3.8)&(t<=5), 1, 0), "#ea580c", "0/1", (-0.1, 1.2))
    ], "guia3_ejercicio9_grafica.png")

    # Ejercicio 10: Brazo Excavadora Secuencia
    t = np.linspace(0, 7, 700)
    p_brazo = np.piecewise(t, [t<1, (t>=1)&(t<2.5), t>=2.5], [0, lambda x: 100*(x-1)/1.5, 100])
    p_cuch = np.piecewise(t, [t<3, (t>=3)&(t<4.8), t>=4.8], [0, lambda x: 100*(x-3)/1.8, 100])
    plot_state_diagram("Guía 3 - Ejercicio 10: Brazo de Excavadora y Cuchara (Secuencia)", t, [
        ("Cilindro 1A (Brazo)", p_brazo, "#0284c7", "mm", (-5, 115)),
        ("Presión Circuito Brazo", np.where(t<2.5, 30, 95), "#dc2626", "bar", (0, 120)),
        ("Cilindro 2A (Cuchara)", p_cuch, "#f59e0b", "mm", (-5, 115))
    ], "guia3_ejercicio10_grafica.png")

    # Guia 3: Parte 3 (Electroneumática 11 a 15)
    # Ejercicio 11: Dosificador Embotelladora
    t = np.linspace(0, 5, 500)
    p_g3_11 = np.piecewise(t, [t<1, (t>=1)&(t<1.8), (t>=1.8)&(t<=3), (t>3)&(t<=3.7), t>3.7], [0, lambda x: 100*(x-1)/0.8, 100, lambda x: 100*(1-(x-3)/0.7), 0])
    plot_state_diagram("Guía 3 - Ejercicio 11: Dosificador Embotelladora con Relé 24V", t, [
        ("Posición Tapador 1A", p_g3_11, "#0284c7", "mm", (-5, 115)),
        ("Sensor Óptico Botella B1", np.where((t>=0.8)&(t<=3), 1, 0), "#16a34a", "0/1", (-0.1, 1.2)),
        ("Relé Aislamiento K1", np.where((t>=0.8)&(t<=3), 1, 0), "#9333ea", "0/1", (-0.1, 1.2))
    ], "guia3_ejercicio11_grafica.png")

    # Ejercicio 12: Clasificador Paquetes Inductivo
    t = np.linspace(0, 5, 500)
    p_g3_12 = np.piecewise(t, [t<1.2, (t>=1.2)&(t<2), (t>=2)&(t<=2.8), (t>2.8)&(t<=3.5), t>3.5], [0, lambda x: 100*(x-1.2)/0.8, 100, lambda x: 100*(1-(x-2.8)/0.7), 0])
    plot_state_diagram("Guía 3 - Ejercicio 12: Clasificador con Sensor Inductivo", t, [
        ("Posición Desviador 1A", p_g3_12, "#0284c7", "mm", (-5, 115)),
        ("Sensor Inductivo B1 (Metal)", np.where((t>=1.0)&(t<=2.8), 1, 0), "#f59e0b", "0/1", (-0.1, 1.2))
    ], "guia3_ejercicio12_grafica.png")

    # Ejercicio 13: Prensa con Retención TON
    t = np.linspace(0, 7, 700)
    p_g3_13 = np.piecewise(t, [t<1, (t>=1)&(t<2), (t>=2)&(t<=5.5), (t>5.5)&(t<=6.3), t>6.3], [0, lambda x: 100*(x-1), 100, lambda x: 100*(1-(x-5.5)/0.8), 0])
    plot_state_diagram("Guía 3 - Ejercicio 13: Retención de Presión Temporizada", t, [
        ("Posición Prensa 1A", p_g3_13, "#0284c7", "mm", (-5, 115)),
        ("Temporizador Electrónico K_TON (3.5 s)", np.where((t>=2)&(t<=5.5), 1, 0), "#9333ea", "0/1", (-0.1, 1.2))
    ], "guia3_ejercicio13_grafica.png")

    # Ejercicio 14: Transferencia A+ B+ A- B-
    t = np.linspace(0, 7, 700)
    p14_a = np.piecewise(t, [t<1, (t>=1)&(t<2), (t>=2)&(t<=4), (t>4)&(t<=5), t>5], [0, lambda x: 100*(x-1), 100, lambda x: 100*(1-(x-4)), 0])
    p14_b = np.piecewise(t, [t<2.2, (t>=2.2)&(t<3.2), (t>=3.2)&(t<=5.5), (t>5.5)&(t<=6.5), t>6.5], [0, lambda x: 100*(x-2.2), 100, lambda x: 100*(1-(x-5.5)), 0])
    plot_state_diagram("Guía 3 - Ejercicio 14: Transferencia Coordinada (A+ B+ A- B-)", t, [
        ("Cilindro A (Alimentador)", p14_a, "#0284c7", "mm", (-5, 115)),
        ("Cilindro B (Empujador)", p14_b, "#f59e0b", "mm", (-5, 115))
    ], "guia3_ejercicio14_grafica.png")

    # Ejercicio 15: Marcadora Lote C1=4
    t = np.linspace(0, 7, 700)
    p15 = np.zeros_like(t)
    cnt15 = np.zeros_like(t)
    for i, tv in enumerate(t):
        if tv < 1.0:
            p15[i] = 0; cnt15[i] = 4
        elif tv < 5.0:
            sub = (tv - 1.0) % 1.0
            idx = int((tv - 1.0) / 1.0)
            if sub < 0.5:
                p15[i] = 100 * (sub/0.5)
            else:
                p15[i] = 100 * (1 - (sub-0.5)/0.5)
            cnt15[i] = max(0, 4 - idx)
        else:
            p15[i] = 0; cnt15[i] = 0
    plot_state_diagram("Guía 3 - Ejercicio 15: Marcadora con Lógica de Conteo (Preset=4)", t, [
        ("Posición Marcadora 1A", p15, "#0284c7", "mm", (-5, 115)),
        ("Contador Decreciente C1", cnt15, "#dc2626", "lote", (-0.5, 4.5)),
        ("Luz Indicadora Fin Lote", np.where(t>=5.0, 1, 0), "#16a34a", "0/1", (-0.1, 1.2))
    ], "guia3_ejercicio15_grafica.png")

    print("\nALL STATE GRAPHS GENERATED SUCCESSFULLY!")

if __name__ == "__main__":
    generate_all()
