#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simulations numériques pour le projet :
"Between Radar Detection and Target Interception:
The Magic of Differential Equations and Numerical Analysis"

Auteurs  : [Vos Noms]
Module   : Analyse Numérique et Équations Différentielles
Date     : 2026

Ce script implémente trois méthodes numériques appliquées aux systèmes radar :
  1) Runge-Kutta d'ordre 4 (RK4)   → Trajectoire d'un projectile avec traînée
  2) Filtre de Kalman               → Poursuite de cible radar (bruit → estimé)
  3) FFT (méthode spectrale)        → Détection de fréquences dans un signal radar

Chaque partie sauvegarde ses figures au format PNG.
"""

import numpy as np
import matplotlib.pyplot as plt
from scipy.linalg import inv
import os

# ─── Répertoire de sortie pour les figures ──────────────────────────────────
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figures")
os.makedirs(OUTPUT_DIR, exist_ok=True)


# =============================================================================
#  PARTIE 1 : RUNGE-KUTTA D'ORDRE 4  — Trajectoire missile/projectile
# =============================================================================
def rk4_step(f, t, y, h):
    """
    Intègre y' = f(t, y) sur un pas h par la méthode de Runge-Kutta d'ordre 4.
    """
    k1 = f(t, y)
    k2 = f(t + h/2, y + h/2 * k1)
    k3 = f(t + h/2, y + h/2 * k2)
    k4 = f(t + h, y + h * k3)
    return y + (h / 6.0) * (k1 + 2*k2 + 2*k3 + k4)


def projectile_ode(t, y, g=9.81, m=1.0, k_drag=0.01):
    """
    Système d'équations différentielles pour un projectile avec traînée.
    Variables d'état : y = [x, z, vx, vz]
      - x  : position horizontale (m)
      - z  : altitude (m)
      - vx : vitesse horizontale (m/s)
      - vz : vitesse verticale (m/s)

    Équations :
      dx/dt = vx
      dz/dt = vz
      dvx/dt = - (k_drag / m) * v * vx
      dvz/dt = -g - (k_drag / m) * v * vz
    où v = sqrt(vx^2 + vz^2) est la vitesse instantanée.
    """
    x, z, vx, vz = y
    v = np.sqrt(vx**2 + vz**2)
    dxdt = vx
    dzdt = vz
    dvxdt = -(k_drag / m) * v * vx
    dvzdt = -g - (k_drag / m) * v * vz
    return np.array([dxdt, dzdt, dvxdt, dvzdt])


def simulate_rk4():
    """
    Simule la trajectoire d'un projectile avec traînée en utilisant RK4.
    Retourne les tableaux de temps et de position.
    """
    print("=" * 60)
    print("PARTIE 1 : Simulation RK4 — Trajectoire d'un projectile")
    print("=" * 60)

    # Conditions initiales
    x0, z0 = 0.0, 0.0               # position initiale (m)
    v0 = 100.0                        # vitesse initiale (m/s)
    theta = np.radians(45.0)          # angle de tir (degrés → radians)
    vx0 = v0 * np.cos(theta)
    vz0 = v0 * np.sin(theta)
    y0 = np.array([x0, z0, vx0, vz0])

    # Paramètres de simulation
    t0, tf = 0.0, 12.0                # intervalle de temps (s)
    h = 0.01                           # pas de temps (s)
    N = int((tf - t0) / h) + 1
    t_arr = np.linspace(t0, tf, N)

    # Intégration RK4
    y_arr = np.zeros((N, 4))
    y_arr[0] = y0
    for i in range(N - 1):
        y_arr[i + 1] = rk4_step(lambda t, y: projectile_ode(t, y), t_arr[i], y_arr[i], h)

    x_traj, z_traj = y_arr[:, 0], y_arr[:, 1]

    # ── Tracé de la trajectoire ──────────────────────────────────────────
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

    ax1.plot(x_traj, z_traj, 'b-', linewidth=1.5)
    ax1.set_xlabel("Distance horizontale (m)")
    ax1.set_ylabel("Altitude (m)")
    ax1.set_title("Trajectoire du projectile (RK4)")
    ax1.grid(True, alpha=0.3)
    ax1.axis("equal")

    ax2.plot(t_arr, x_traj, 'r-', label="Position x(t)")
    ax2.plot(t_arr, z_traj, 'g-', label="Altitude z(t)")
    ax2.set_xlabel("Temps (s)")
    ax2.set_ylabel("Position (m)")
    ax2.set_title("Évolution temporelle des positions")
    ax2.legend()
    ax2.grid(True, alpha=0.3)

    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, "rk4_trajectoire.png")
    fig.savefig(path, dpi=150)
    print(f"  => Figure sauvegardee : {path}")
    plt.close(fig)

    return t_arr, x_traj, z_traj


# =============================================================================
#  PARTIE 2 : FILTRE DE KALMAN  — Poursuite de cible radar
# =============================================================================
def simulate_kalman():
    """
    Simule le suivi d'une cible radar avec un filtre de Kalman linéaire.
    Le modèle d'état est un mouvement uniformément accéléré :
      état = [position_x, vitesse_x, position_y, vitesse_y]
    Les mesures sont brutées.
    """
    print("\n" + "=" * 60)
    print("PARTIE 2 : Filtre de Kalman — Poursuite radar")
    print("=" * 60)

    dt = 0.1                     # pas de temps (s)
    T = 20.0                     # durée totale (s)
    N = int(T / dt)              # nombre d'échantillons
    t = np.arange(N) * dt

    # ── Trajectoire vraie (mouvement curviligne) ─────────────────────────
    true_pos = np.zeros((N, 2))
    true_vel = np.zeros((N, 2))
    for i in range(N):
        ti = i * dt
        # trajectoire en forme de S
        true_pos[i, 0] = 5.0 * ti + 2.0 * np.sin(0.3 * ti)
        true_pos[i, 1] = 3.0 * ti + 1.5 * np.cos(0.4 * ti)
        true_vel[i, 0] = 5.0 + 0.6 * np.cos(0.3 * ti)
        true_vel[i, 1] = 3.0 - 0.6 * np.sin(0.4 * ti)

    # ── Mesures brutées ──────────────────────────────────────────────────
    sigma_mes = 3.0              # écart-type du bruit de mesure (m)
    mesures = true_pos + sigma_mes * np.random.randn(N, 2)

    # ── Paramètres du filtre de Kalman ───────────────────────────────────
    # Matrice d'état : [x, vx, y, vy]
    F = np.array([
        [1, dt, 0,  0],
        [0,  1, 0,  0],
        [0,  0, 1, dt],
        [0,  0, 0,  1]
    ])
    # Matrice de commande (aucune)
    B = np.zeros((4, 1))
    # Matrice d'observation : on mesure x et y
    H = np.array([
        [1, 0, 0, 0],
        [0, 0, 1, 0]
    ])
    # Covariance du bruit de processus
    q = 0.5
    Q = q * np.array([
        [dt**3/3, dt**2/2,       0,       0],
        [dt**2/2,      dt,       0,       0],
        [      0,       0, dt**3/3, dt**2/2],
        [      0,       0, dt**2/2,      dt]
    ])
    # Covariance du bruit de mesure
    R = sigma_mes**2 * np.eye(2)

    # Initialisation
    x_est = np.zeros((N, 4))
    x_est[0] = [mesures[0, 0], 0, mesures[0, 1], 0]
    P = 10.0 * np.eye(4)

    # ── Boucle de filtrage ───────────────────────────────────────────────
    for k in range(1, N):
        # Prédiction
        x_pred = F @ x_est[k - 1]
        P_pred = F @ P @ F.T + Q

        # Mise à jour (innovation)
        z = mesures[k]                  # mesure
        y_innov = z - H @ x_pred        # innovation
        S = H @ P_pred @ H.T + R        # covariance de l'innovation
        K = P_pred @ H.T @ inv(S)       # gain de Kalman

        x_est[k] = x_pred + K @ y_innov
        P = (np.eye(4) - K @ H) @ P_pred

    pos_est = x_est[:, [0, 2]]

    # ── Tracé des résultats ──────────────────────────────────────────────
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))

    # Trajectoire 2D
    ax = axes[0, 0]
    ax.plot(true_pos[:, 0], true_pos[:, 1], 'g-', linewidth=2, label="Trajectoire vraie")
    ax.scatter(mesures[::5, 0], mesures[::5, 1], s=10, c='r', alpha=0.5, label="Mesures bruitées")
    ax.plot(pos_est[:, 0], pos_est[:, 1], 'b--', linewidth=1.5, label="Estimation Kalman")
    ax.set_xlabel("Position X (m)")
    ax.set_ylabel("Position Y (m)")
    ax.set_title("Poursuite radar : trajectoire 2D")
    ax.legend()
    ax.grid(True, alpha=0.3)
    ax.axis("equal")

    # Position X
    ax = axes[0, 1]
    ax.plot(t, true_pos[:, 0], 'g-', label="Vraie")
    ax.plot(t, mesures[:, 0], 'r.', markersize=1, alpha=0.4, label="Mesures")
    ax.plot(t, pos_est[:, 0], 'b--', label="Estimée")
    ax.set_xlabel("Temps (s)")
    ax.set_ylabel("Position X (m)")
    ax.set_title("Coordonnée X en fonction du temps")
    ax.legend()
    ax.grid(True, alpha=0.3)

    # Position Y
    ax = axes[1, 0]
    ax.plot(t, true_pos[:, 1], 'g-', label="Vraie")
    ax.plot(t, mesures[:, 1], 'r.', markersize=1, alpha=0.4, label="Mesures")
    ax.plot(t, pos_est[:, 1], 'b--', label="Estimée")
    ax.set_xlabel("Temps (s)")
    ax.set_ylabel("Position Y (m)")
    ax.set_title("Coordonnée Y en fonction du temps")
    ax.legend()
    ax.grid(True, alpha=0.3)

    # Erreur quadratique
    ax = axes[1, 1]
    erreur_mes = np.sqrt((mesures[:, 0] - true_pos[:, 0])**2 +
                         (mesures[:, 1] - true_pos[:, 1])**2)
    erreur_est = np.sqrt((pos_est[:, 0] - true_pos[:, 0])**2 +
                         (pos_est[:, 1] - true_pos[:, 1])**2)
    ax.plot(t, erreur_mes, 'r-', alpha=0.6, label="Erreur de mesure")
    ax.plot(t, erreur_est, 'b-', label="Erreur d'estimation")
    ax.set_xlabel("Temps (s)")
    ax.set_ylabel("Erreur RMSE (m)")
    ax.set_title("Erreur quadratique : mesures vs estimation")
    ax.legend()
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, "kalman_poursuite.png")
    fig.savefig(path, dpi=150)
    print(f"  => Figure sauvegardee : {path}")
    plt.close(fig)

    print(f"  Erreur RMS des mesures : {np.mean(erreur_mes):.3f} m")
    print(f"  Erreur RMS de l'estimation Kalman : {np.mean(erreur_est):.3f} m")

    return t, true_pos, mesures, pos_est


# =============================================================================
#  PARTIE 3 : FFT (MÉTHODE SPECTRALE)  — Traitement du signal radar
# =============================================================================
def simulate_fft():
    """
    Génère un signal radar synthétique composé de plusieurs sinusoïdes
    et de bruit, puis applique la FFT pour identifier les fréquences
    dominantes (méthode spectrale).
    """
    print("\n" + "=" * 60)
    print("PARTIE 3 : FFT — Détection de fréquences dans un signal radar")
    print("=" * 60)

    # Paramètres du signal
    fs = 1000.0                   # fréquence d'échantillonnage (Hz)
    T = 2.0                       # durée (s)
    N = int(T * fs)               # nombre d'échantillons
    t = np.linspace(0, T, N, endpoint=False)

    # Fréquences des cibles radar (Hz)
    f1, f2, f3 = 50.0, 120.0, 200.0
    A1, A2, A3 = 1.5, 1.0, 0.7   # amplitudes

    # Signal propre (somme de sinusoïdes)
    signal_propre = (A1 * np.sin(2 * np.pi * f1 * t) +
                     A2 * np.sin(2 * np.pi * f2 * t) +
                     A3 * np.sin(2 * np.pi * f3 * t))

    # Ajout de bruit gaussien
    bruit_amplitude = 0.6
    signal_bruite = signal_propre + bruit_amplitude * np.random.randn(N)

    # ── FFT ──────────────────────────────────────────────────────────────
    Y = np.fft.fft(signal_bruite)
    freq = np.fft.fftfreq(N, d=1.0/fs)

    # Spectre unilatéral (fréquences positives seulement)
    moitie = N // 2
    freq_pos = freq[:moitie]
    spectre = np.abs(Y[:moitie]) / N
    spectre[1:] *= 2  # compensation de l'énergie pour le spectre unilatéral

    # Détection des pics (seuil à 20 % du maximum)
    seuil = 0.2 * np.max(spectre)
    indices_pics = np.where(spectre > seuil)[0]
    freq_detectees = freq_pos[indices_pics]
    ampl_detectees = spectre[indices_pics]

    print(f"  Fréquences théoriques : {f1}, {f2}, {f3} Hz")
    print(f"  Fréquences détectées par FFT :")
    for f_det, a_det in zip(freq_detectees, ampl_detectees):
        print(f"    {f_det:7.2f} Hz  (amplitude = {a_det:.3f})")

    # ── Tracé des résultats ──────────────────────────────────────────────
    fig, axes = plt.subplots(2, 1, figsize=(14, 8))

    # Signal temporel
    ax = axes[0]
    ax.plot(t[:500], signal_bruite[:500], 'b-', linewidth=0.8, label="Signal bruité")
    ax.plot(t[:500], signal_propre[:500], 'r--', linewidth=1.5,
            label="Signal original (sans bruit)")
    ax.set_xlabel("Temps (s)")
    ax.set_ylabel("Amplitude")
    ax.set_title("Signal radar dans le domaine temporel")
    ax.legend()
    ax.grid(True, alpha=0.3)

    # Spectre fréquentiel
    ax = axes[1]
    ax.stem(freq_pos, spectre, linefmt='b-', markerfmt='bo', basefmt='k-', 
            label="Spectre FFT")
    # Marquer les fréquences théoriques
    for f_theo in [f1, f2, f3]:
        ax.axvline(f_theo, color='r', linestyle='--', alpha=0.5)
    ax.set_xlabel("Fréquence (Hz)")
    ax.set_ylabel("Amplitude")
    ax.set_title("Spectre de fréquences (FFT) — Méthode spectrale")
    ax.set_xlim(0, 300)
    ax.legend(["Spectre FFT", "Fréquences théoriques"])
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, "fft_spectre.png")
    fig.savefig(path, dpi=150)
    print(f"  => Figure sauvegardee : {path}")
    plt.close(fig)

    return t, signal_bruite, freq_pos, spectre


# =============================================================================
#  PARTIE PRINCIPALE
# =============================================================================
if __name__ == "__main__":
    print("\n" + "#" * 60)
    print("#  PROJET RADAR : SIMULATIONS NUMÉRIQUES")
    print("#  Entre la détection radar et l'interception de cible")
    print("#  La magie des équations différentielles et de l'analyse numérique")
    print("#" * 60 + "\n")

    np.random.seed(42)   # reproductibilité

    t_rk4, x_rk4, z_rk4 = simulate_rk4()
    t_kal, true_pos, mesures, pos_est = simulate_kalman()
    t_fft, signal, freq, spectre = simulate_fft()

    print("\n" + "#" * 60)
    print("#  SIMULATIONS TERMINÉES AVEC SUCCÈS")
    print(f"#  Figures sauvegardées dans : {OUTPUT_DIR}")
    print("#" * 60)
