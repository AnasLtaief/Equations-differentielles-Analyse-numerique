#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Application web Flask interactive — Interface pour les simulations radar.
"""

from flask import Flask, render_template_string, request, jsonify
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.linalg import inv
import os, io, base64, json
from functools import wraps

app = Flask(__name__)

FIGS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figures")
os.makedirs(FIGS_DIR, exist_ok=True)


# =========================================================================
#  PARTIE 1 : RK4
# =========================================================================
def rk4_step(f, t, y, h):
    k1 = f(t, y)
    k2 = f(t + h/2, y + h/2 * k1)
    k3 = f(t + h/2, y + h/2 * k2)
    k4 = f(t + h, y + h * k3)
    return y + (h / 6.0) * (k1 + 2*k2 + 2*k3 + k4)


def sim_rk4_html(v0=100.0, theta_deg=45.0, k_drag=0.01, mass=1.0, h=0.01):
    g = 9.81
    def ode(t, y):
        x, z, vx, vz = y
        v = np.sqrt(vx**2 + vz**2)
        return np.array([vx, vz, -(k_drag/mass)*v*vx, -g - (k_drag/mass)*v*vz])

    x0, z0 = 0.0, 0.0
    theta = np.radians(theta_deg)
    y0 = np.array([x0, z0, v0*np.cos(theta), v0*np.sin(theta)])
    t0, tf = 0.0, 12.0
    N = int((tf - t0) / h) + 1
    t_arr = np.linspace(t0, tf, N)
    y_arr = np.zeros((N, 4))
    y_arr[0] = y0
    for i in range(N - 1):
        y_arr[i+1] = rk4_step(ode, t_arr[i], y_arr[i], h)

    x_traj, z_traj = y_arr[:, 0], y_arr[:, 1]
    portee = x_traj[-1]
    alt_max = np.max(z_traj)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.5))
    ax1.plot(x_traj, z_traj, 'b-', lw=1.5)
    ax1.set_xlabel("Distance (m)"); ax1.set_ylabel("Altitude (m)")
    ax1.set_title(f"Trajectoire 2D (portée={portee:.1f}m)"); ax1.grid(True, alpha=0.3); ax1.axis("equal")
    ax2.plot(t_arr, x_traj, 'r-', label="x(t)")
    ax2.plot(t_arr, z_traj, 'g-', label="z(t)")
    ax2.set_xlabel("Temps (s)"); ax2.set_ylabel("Position (m)")
    ax2.set_title("Position vs temps"); ax2.legend(); ax2.grid(True, alpha=0.3)
    plt.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=120)
    buf.seek(0)
    b64 = base64.b64encode(buf.read()).decode()
    plt.close(fig)
    return b64, f"{portee:.1f}", f"{alt_max:.1f}"


# =========================================================================
#  PARTIE 2 : KALMAN
# =========================================================================
def sim_kalman_html(sigma_mes=3.0, q=0.5, dt=0.1):
    T = 20.0
    N = int(T / dt)
    t = np.arange(N) * dt
    true_pos = np.zeros((N, 2))
    for i in range(N):
        ti = i * dt
        true_pos[i, 0] = 5.0*ti + 2.0*np.sin(0.3*ti)
        true_pos[i, 1] = 3.0*ti + 1.5*np.cos(0.4*ti)

    mesures = true_pos + sigma_mes * np.random.randn(N, 2)

    F = np.array([[1, dt, 0, 0], [0, 1, 0, 0], [0, 0, 1, dt], [0, 0, 0, 1]])
    H = np.array([[1, 0, 0, 0], [0, 0, 1, 0]])
    Q = q * np.array([[dt**3/3, dt**2/2, 0, 0],
                       [dt**2/2, dt, 0, 0],
                       [0, 0, dt**3/3, dt**2/2],
                       [0, 0, dt**2/2, dt]])
    R = sigma_mes**2 * np.eye(2)
    x_est = np.zeros((N, 4))
    x_est[0] = [mesures[0,0], 0, mesures[0,1], 0]
    P = 10.0 * np.eye(4)
    for k in range(1, N):
        x_pred = F @ x_est[k-1]
        P_pred = F @ P @ F.T + Q
        y_innov = mesures[k] - H @ x_pred
        S = H @ P_pred @ H.T + R
        K = P_pred @ H.T @ inv(S)
        x_est[k] = x_pred + K @ y_innov
        P = (np.eye(4) - K @ H) @ P_pred

    pos_est = x_est[:, [0, 2]]
    erreur_mes = np.sqrt(np.sum((mesures - true_pos)**2, axis=1))
    erreur_est = np.sqrt(np.sum((pos_est - true_pos)**2, axis=1))
    rms_mes = np.mean(erreur_mes)
    rms_est = np.mean(erreur_est)
    amelioration = (1 - rms_est / rms_mes) * 100

    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    axes[0,0].plot(true_pos[:,0], true_pos[:,1], 'g-', lw=2, label="Vraie")
    axes[0,0].plot(mesures[::5,0], mesures[::5,1], 'r.', alpha=0.4, label="Mesures")
    axes[0,0].plot(pos_est[:,0], pos_est[:,1], 'b--', lw=1.5, label="Estimee")
    axes[0,0].set_title("Trajectoire 2D"); axes[0,0].legend(); axes[0,0].grid(True, alpha=0.3); axes[0,0].axis("equal")
    axes[0,1].plot(t, true_pos[:,0], 'g-', label="Vraie")
    axes[0,1].plot(t, mesures[:,0], 'r.', ms=1, alpha=0.3, label="Mesures")
    axes[0,1].plot(t, pos_est[:,0], 'b--', label="Estimee")
    axes[0,1].set_title("Position X"); axes[0,1].legend(); axes[0,1].grid(True, alpha=0.3)
    axes[1,0].plot(t, true_pos[:,1], 'g-', label="Vraie")
    axes[1,0].plot(t, mesures[:,1], 'r.', ms=1, alpha=0.3, label="Mesures")
    axes[1,0].plot(t, pos_est[:,1], 'b--', label="Estimee")
    axes[1,0].set_title("Position Y"); axes[1,0].legend(); axes[1,0].grid(True, alpha=0.3)
    axes[1,1].plot(t, erreur_mes, 'r-', alpha=0.6, label="Erreur mesure")
    axes[1,1].plot(t, erreur_est, 'b-', label="Erreur estimation")
    axes[1,1].set_title(f"Erreur RMS : mesures={rms_mes:.2f}m, Kalman={rms_est:.2f}m ({amelioration:.0f}%)")
    axes[1,1].legend(); axes[1,1].grid(True, alpha=0.3)
    plt.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=120)
    buf.seek(0)
    b64 = base64.b64encode(buf.read()).decode()
    plt.close(fig)
    return b64, f"{rms_mes:.2f}", f"{rms_est:.2f}", f"{amelioration:.0f}"


# =========================================================================
#  PARTIE 3 : FFT
# =========================================================================
def sim_fft_html(f1=50.0, f2=120.0, f3=200.0, noise_amp=0.6, fs=1000.0):
    T = 2.0
    N = int(T * fs)
    t = np.linspace(0, T, N, endpoint=False)
    A1, A2, A3 = 1.5, 1.0, 0.7
    signal = A1*np.sin(2*np.pi*f1*t) + A2*np.sin(2*np.pi*f2*t) + A3*np.sin(2*np.pi*f3*t)
    signal_bruite = signal + noise_amp * np.random.randn(N)

    Y = np.fft.fft(signal_bruite)
    freq = np.fft.fftfreq(N, d=1.0/fs)
    moitie = N // 2
    freq_pos, spectre = freq[:moitie], np.abs(Y[:moitie]) / N
    spectre[1:] *= 2

    seuil = 0.2 * np.max(spectre)
    pics = [(freq_pos[i], spectre[i]) for i in np.where(spectre > seuil)[0]]
    freqs_detectees = ", ".join(f"{f:.1f} Hz" for f, _ in pics)

    fig, axes = plt.subplots(2, 1, figsize=(12, 7))
    axes[0].plot(t[:500], signal_bruite[:500], 'b-', lw=0.8, label="Bruite")
    axes[0].plot(t[:500], signal[:500], 'r--', lw=1.5, label="Original")
    axes[0].set_title("Signal temporel"); axes[0].legend(); axes[0].grid(True, alpha=0.3)
    axes[1].stem(freq_pos, spectre, linefmt='b-', markerfmt='bo', basefmt='k-')
    for f in [f1, f2, f3]:
        axes[1].axvline(f, color='r', ls='--', alpha=0.5)
    axes[1].set_xlim(0, max(300, max(f1, f2, f3) + 50))
    axes[1].set_title("Spectre FFT"); axes[1].set_xlabel("Frequence (Hz)"); axes[1].grid(True, alpha=0.3)
    plt.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=120)
    buf.seek(0)
    b64 = base64.b64encode(buf.read()).decode()
    plt.close(fig)
    return b64, freqs_detectees


# =========================================================================
#  HTML TEMPLATE
# =========================================================================
HTML = r"""
<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Radar — Simulations Numeriques Interactives</title>
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body { font-family: 'Segoe UI', Arial, sans-serif; background: #f0f4fa; color: #222; }
header { background: linear-gradient(135deg, #1a3c6e, #2e5e9e); color: #fff; padding: 30px 20px; text-align: center; }
header h1 { font-size: 28px; margin-bottom: 6px; }
header p { font-size: 15px; opacity: 0.85; }
.container { max-width: 1100px; margin: 0 auto; padding: 25px 20px; }
.card { background: #fff; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,.08); margin-bottom: 25px; overflow: hidden; }
.card-header { background: #1a3c6e; color: #fff; padding: 14px 20px; font-size: 18px; font-weight: 600; }
.card-body { padding: 20px; }
.params { display: flex; flex-wrap: wrap; gap: 12px; margin-bottom: 16px; padding: 12px; background: #f8faff; border-radius: 8px; border: 1px solid #e0e8f0; }
.param-group { display: flex; flex-direction: column; min-width: 100px; }
.param-group label { font-size: 12px; color: #666; margin-bottom: 2px; font-weight: 600; text-transform: uppercase; }
.param-group input { padding: 6px 10px; border: 1px solid #ccd8e6; border-radius: 5px; font-size: 14px; width: 100px; transition: border-color .2s; }
.param-group input:focus { border-color: #2e5e9e; outline: none; box-shadow: 0 0 0 2px rgba(46,94,158,.15); }
.result-wrap { text-align: center; }
.result-wrap img { max-width: 100%; height: auto; border-radius: 6px; }
.btn { display: inline-block; padding: 10px 28px; border: none; border-radius: 6px; font-size: 15px; font-weight: 600; cursor: pointer; text-decoration: none; transition: .2s; }
.btn-blue { background: #2e5e9e; color: #fff; }
.btn-blue:hover { background: #1a3c6e; }
.btn-green { background: #27ae60; color: #fff; }
.btn-green:hover { background: #1e8449; }
.btn-orange { background: #e67e22; color: #fff; }
.btn-orange:hover { background: #d35400; }
.stats { display: flex; gap: 15px; justify-content: center; margin: 12px 0; flex-wrap: wrap; }
.stat { background: #eef3f9; border-radius: 8px; padding: 12px 20px; min-width: 140px; text-align: center; }
.stat-label { font-size: 12px; color: #666; text-transform: uppercase; }
.stat-value { font-size: 20px; font-weight: 700; color: #1a3c6e; }
.stat-value.green { color: #27ae60; }
.loader { display: none; border: 3px solid #f3f3f3; border-top: 3px solid #1a3c6e; border-radius: 50%; width: 30px; height: 30px; animation: spin .8s linear infinite; margin: 10px auto; }
@keyframes spin { to { transform: rotate(360deg); } }
footer { text-align: center; padding: 20px; color: #888; font-size: 13px; }
</style>
</head>
<body>

<header>
  <h1>Detection Radar &amp; Interception de Cible</h1>
  <p>Equations differentielles &amp; Analyse numerique — Projet Python interactif</p>
</header>

<div class="container">

  <!-- RK4 -->
  <div class="card">
    <div class="card-header">1. Runge-Kutta (RK4) — Trajectoire d'un projectile</div>
    <div class="card-body">
      <p style="margin-bottom:10px;color:#555;">Projectile avec trainee. Ajustez les parametres puis lancez la simulation.</p>
      <div class="params">
        <div class="param-group"><label>Vitesse (m/s)</label><input type="number" id="rk4-v0" value="100" min="1" max="500" step="5"></div>
        <div class="param-group"><label>Angle (°)</label><input type="number" id="rk4-theta" value="45" min="1" max="89" step="1"></div>
        <div class="param-group"><label>Trainee (k)</label><input type="number" id="rk4-drag" value="0.01" min="0" max="0.5" step="0.001"></div>
        <div class="param-group"><label>Masse (kg)</label><input type="number" id="rk4-mass" value="1.0" min="0.1" max="100" step="0.1"></div>
        <div class="param-group"><label>Pas h (s)</label><input type="number" id="rk4-h" value="0.01" min="0.001" max="0.5" step="0.001"></div>
      </div>
      <div class="result-wrap">
        <div id="rk4-result">
          {% if rk4_img %}
            <img src="data:image/png;base64,{{ rk4_img }}" alt="RK4">
            <div class="stats">
              <div class="stat"><div class="stat-label">Portee</div><div class="stat-value">{{ rk4_portee }} m</div></div>
              <div class="stat"><div class="stat-label">Altitude max</div><div class="stat-value">{{ rk4_alt_max }} m</div></div>
            </div>
          {% else %}
            <p style="color:#999;">Ajustez les parametres et cliquez sur "Lancer RK4"</p>
          {% endif %}
        </div>
        <div class="loader" id="rk4-loader"></div>
        <button class="btn btn-blue" onclick="runRK4()" style="margin-top:8px;">Lancer RK4</button>
      </div>
    </div>
  </div>

  <!-- KALMAN -->
  <div class="card">
    <div class="card-header">2. Filtre de Kalman — Poursuite radar</div>
    <div class="card-body">
      <p style="margin-bottom:10px;color:#555;">Cible en trajectoire S avec bruit de mesure. Ajustez le bruit et la confiance du modele.</p>
      <div class="params">
        <div class="param-group"><label>Bruit mesure σ (m)</label><input type="number" id="kal-sigma" value="3.0" min="0.1" max="20" step="0.5"></div>
        <div class="param-group"><label>Bruit proces q</label><input type="number" id="kal-q" value="0.5" min="0.01" max="10" step="0.1"></div>
        <div class="param-group"><label>Pas dt (s)</label><input type="number" id="kal-dt" value="0.1" min="0.01" max="1.0" step="0.01"></div>
      </div>
      <div class="result-wrap">
        <div id="kalman-result">
          {% if kalman_img %}
            <img src="data:image/png;base64,{{ kalman_img }}" alt="Kalman">
            <div class="stats">
              <div class="stat"><div class="stat-label">Erreur RMS (mesures)</div><div class="stat-value">{{ kalman_err_mes }} m</div></div>
              <div class="stat"><div class="stat-label">Erreur RMS (Kalman)</div><div class="stat-value green">{{ kalman_err_est }} m</div></div>
              <div class="stat"><div class="stat-label">Amelioration</div><div class="stat-value green">{{ kalman_amelio }}%</div></div>
            </div>
          {% else %}
            <p style="color:#999;">Ajustez les parametres et cliquez sur "Lancer Kalman"</p>
          {% endif %}
        </div>
        <div class="loader" id="kalman-loader"></div>
        <button class="btn btn-green" onclick="runKalman()" style="margin-top:8px;">Lancer Kalman</button>
      </div>
    </div>
  </div>

  <!-- FFT -->
  <div class="card">
    <div class="card-header">3. FFT — Analyse spectrale radar</div>
    <div class="card-body">
      <p style="margin-bottom:10px;color:#555;">Signal compose de 3 sinusoides + bruit. Choisissez les frequences et le niveau de bruit.</p>
      <div class="params">
        <div class="param-group"><label>Frequence 1 (Hz)</label><input type="number" id="fft-f1" value="50" min="5" max="500" step="5"></div>
        <div class="param-group"><label>Frequence 2 (Hz)</label><input type="number" id="fft-f2" value="120" min="5" max="500" step="5"></div>
        <div class="param-group"><label>Frequence 3 (Hz)</label><input type="number" id="fft-f3" value="200" min="5" max="500" step="5"></div>
        <div class="param-group"><label>Bruit</label><input type="number" id="fft-noise" value="0.6" min="0" max="5" step="0.1"></div>
        <div class="param-group"><label>Echant. (Hz)</label><input type="number" id="fft-fs" value="1000" min="200" max="10000" step="100"></div>
      </div>
      <div class="result-wrap">
        <div id="fft-result">
          {% if fft_img %}
            <img src="data:image/png;base64,{{ fft_img }}" alt="FFT">
            <div class="stats">
              <div class="stat"><div class="stat-label">Frequences detectees</div><div class="stat-value" style="font-size:16px;">{{ fft_freqs }}</div></div>
            </div>
          {% else %}
            <p style="color:#999;">Ajustez les parametres et cliquez sur "Lancer FFT"</p>
          {% endif %}
        </div>
        <div class="loader" id="fft-loader"></div>
        <button class="btn btn-orange" onclick="runFFT()" style="margin-top:8px;">Lancer FFT</button>
      </div>
    </div>
  </div>

  <div style="text-align:center;margin-top:10px;">
    <button class="btn btn-blue" onclick="runAll()" style="background:#8e44ad;">Lancer les 3 simulations</button>
  </div>

</div>

<footer>Projet radar — Analyse Numerique et EDA — Mai 2026</footer>

<script>
function getVal(id) { return parseFloat(document.getElementById(id).value); }

function showLoader(id) {
  document.getElementById(id + '-loader').style.display = 'block';
  document.getElementById(id + '-result').innerHTML = '';
}

function hideLoader(id) { document.getElementById(id + '-loader').style.display = 'none'; }

function buildStatHTML(data) {
  var html = '<img src="data:image/png;base64,' + data.img + '" alt="simulation">';
  if (data.portee) {
    html += '<div class="stats"><div class="stat"><div class="stat-label">Portee</div><div class="stat-value">' + data.portee + ' m</div></div><div class="stat"><div class="stat-label">Altitude max</div><div class="stat-value">' + data.alt_max + ' m</div></div></div>';
  }
  if (data.err_mes) {
    html += '<div class="stats"><div class="stat"><div class="stat-label">Erreur RMS (mesures)</div><div class="stat-value">' + data.err_mes + ' m</div></div><div class="stat"><div class="stat-label">Erreur RMS (Kalman)</div><div class="stat-value green">' + data.err_est + ' m</div></div><div class="stat"><div class="stat-label">Amelioration</div><div class="stat-value green">' + data.amelio + '%</div></div></div>';
  }
  if (data.freqs) {
    html += '<div class="stats"><div class="stat"><div class="stat-label">Frequences detectees</div><div class="stat-value" style="font-size:16px;">' + data.freqs + '</div></div></div>';
  }
  return html;
}

function runRK4() {
  showLoader('rk4');
  var params = new URLSearchParams();
  params.set('v0', getVal('rk4-v0'));
  params.set('theta', getVal('rk4-theta'));
  params.set('drag', getVal('rk4-drag'));
  params.set('mass', getVal('rk4-mass'));
  params.set('h', getVal('rk4-h'));
  fetch('/run/rk4', { method: 'POST', headers: {'Content-Type':'application/x-www-form-urlencoded'}, body: params })
    .then(function(r) { return r.json(); })
    .then(function(data) {
      hideLoader('rk4');
      if (data.error) { document.getElementById('rk4-result').innerHTML = '<p style="color:red;">Erreur: ' + data.error + '</p>'; return; }
      document.getElementById('rk4-result').innerHTML = buildStatHTML(data);
    })
    .catch(function() { hideLoader('rk4'); document.getElementById('rk4-result').innerHTML = '<p style="color:red;">Erreur de connexion</p>'; });
}

function runKalman() {
  showLoader('kalman');
  var params = new URLSearchParams();
  params.set('sigma', getVal('kal-sigma'));
  params.set('q', getVal('kal-q'));
  params.set('dt', getVal('kal-dt'));
  fetch('/run/kalman', { method: 'POST', headers: {'Content-Type':'application/x-www-form-urlencoded'}, body: params })
    .then(function(r) { return r.json(); })
    .then(function(data) {
      hideLoader('kalman');
      if (data.error) { document.getElementById('kalman-result').innerHTML = '<p style="color:red;">Erreur: ' + data.error + '</p>'; return; }
      document.getElementById('kalman-result').innerHTML = buildStatHTML(data);
    })
    .catch(function() { hideLoader('kalman'); document.getElementById('kalman-result').innerHTML = '<p style="color:red;">Erreur de connexion</p>'; });
}

function runFFT() {
  showLoader('fft');
  var params = new URLSearchParams();
  params.set('f1', getVal('fft-f1'));
  params.set('f2', getVal('fft-f2'));
  params.set('f3', getVal('fft-f3'));
  params.set('noise', getVal('fft-noise'));
  params.set('fs', getVal('fft-fs'));
  fetch('/run/fft', { method: 'POST', headers: {'Content-Type':'application/x-www-form-urlencoded'}, body: params })
    .then(function(r) { return r.json(); })
    .then(function(data) {
      hideLoader('fft');
      if (data.error) { document.getElementById('fft-result').innerHTML = '<p style="color:red;">Erreur: ' + data.error + '</p>'; return; }
      document.getElementById('fft-result').innerHTML = buildStatHTML(data);
    })
    .catch(function() { hideLoader('fft'); document.getElementById('fft-result').innerHTML = '<p style="color:red;">Erreur de connexion</p>'; });
}

function runAll() {
  runRK4();
  runKalman();
  runFFT();
}
</script>
</body>
</html>
"""


# =========================================================================
#  ROUTES FLASK
# =========================================================================
@app.route('/')
def index():
    return render_template_string(HTML,
        rk4_img=None, kalman_img=None, fft_img=None,
        kalman_err_mes=None, kalman_err_est=None, kalman_amelio=None, fft_freqs=None,
        rk4_portee=None, rk4_alt_max=None)


@app.route('/run/rk4', methods=['POST'])
def run_rk4():
    np.random.seed(42)
    try:
        v0 = float(request.form.get('v0', 100))
        theta = float(request.form.get('theta', 45))
        drag = float(request.form.get('drag', 0.01))
        mass = float(request.form.get('mass', 1.0))
        h = float(request.form.get('h', 0.01))
        img, portee, alt_max = sim_rk4_html(v0, theta, drag, mass, h)
        return jsonify({"img": img, "portee": portee, "alt_max": alt_max})
    except Exception as e:
        return jsonify({"error": str(e)})


@app.route('/run/kalman', methods=['POST'])
def run_kalman():
    np.random.seed(42)
    try:
        sigma = float(request.form.get('sigma', 3.0))
        q = float(request.form.get('q', 0.5))
        dt = float(request.form.get('dt', 0.1))
        img, e1, e2, ame = sim_kalman_html(sigma, q, dt)
        return jsonify({"img": img, "err_mes": e1, "err_est": e2, "amelio": ame})
    except Exception as e:
        return jsonify({"error": str(e)})


@app.route('/run/fft', methods=['POST'])
def run_fft():
    np.random.seed(42)
    try:
        f1 = float(request.form.get('f1', 50))
        f2 = float(request.form.get('f2', 120))
        f3 = float(request.form.get('f3', 200))
        noise = float(request.form.get('noise', 0.6))
        fs = float(request.form.get('fs', 1000))
        img, freqs = sim_fft_html(f1, f2, f3, noise, fs)
        return jsonify({"img": img, "freqs": freqs})
    except Exception as e:
        return jsonify({"error": str(e)})


if __name__ == '__main__':
    print("=" * 50)
    print(" Serveur demarre !")
    print(" Ouvre http://127.0.0.1:5000 dans ton navigateur")
    print("=" * 50)
    app.run(debug=True)
