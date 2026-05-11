#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Générateur du rapport Word (.docx) pour le projet radar.
"""

from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
import os

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figures")
REPORT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Rapport_Radar_EDA.docx")


def set_cell_shading(cell, color_hex):
    """Applique une couleur de fond à une cellule."""
    shading_elm = cell._element.get_or_add_tcPr()
    shading = shading_elm.makeelement(qn('w:shd'), {
        qn('w:fill'): color_hex,
        qn('w:val'): 'clear'
    })
    shading_elm.append(shading)


def add_heading_styled(doc, text, level=1):
    """Ajoute un titre stylisé."""
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.color.rgb = RGBColor(0x1A, 0x3C, 0x6E)
    return h


def create_report():
    doc = Document()

    # ── Styles par défaut ─────────────────────────────────────────────────
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Calibri'
    font.size = Pt(11)
    style.paragraph_format.space_after = Pt(6)
    style.paragraph_format.line_spacing = 1.15

    # ═══════════════════════════════════════════════════════════════════════
    # PAGE DE GARDE
    # ═══════════════════════════════════════════════════════════════════════
    sections = doc.sections
    for section in sections:
        section.top_margin = Cm(2.5)
        section.bottom_margin = Cm(2.5)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(2.5)

    # Espacement avant le titre
    for _ in range(6):
        doc.add_paragraph()

    # Titre principal
    title_para = doc.add_paragraph()
    title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title_para.add_run("Entre la détection radar\net l'interception de cible")
    run.bold = True
    run.font.size = Pt(26)
    run.font.color.rgb = RGBColor(0x1A, 0x3C, 0x6E)

    # Sous-titre
    sub_para = doc.add_paragraph()
    sub_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = sub_para.add_run("La magie des équations différentielles\net de l'analyse numérique")
    run.font.size = Pt(16)
    run.font.color.rgb = RGBColor(0x4A, 0x6F, 0xA5)

    doc.add_paragraph()

    # Ligne de séparation
    sep_para = doc.add_paragraph()
    sep_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = sep_para.add_run("─" * 50)
    run.font.color.rgb = RGBColor(0x1A, 0x3C, 0x6E)

    doc.add_paragraph()

    # Informations
    info_lines = [
        ("Module", "Analyse Numérique et Équations Différentielles"),
        ("Auteurs", "[Vos Noms]"),
        ("Encadrant", "[Nom de l'encadrant]"),
        ("Date", "Mai 2026"),
    ]
    for label, value in info_lines:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(f"{label} : ")
        run.bold = True
        run.font.size = Pt(12)
        run = p.add_run(value)
        run.font.size = Pt(12)

    doc.add_page_break()

    # ═══════════════════════════════════════════════════════════════════════
    # TABLE DES MATIÈRES (simulée)
    # ═══════════════════════════════════════════════════════════════════════
    add_heading_styled(doc, "Table des matières", level=1)
    toc_items = [
        ("Introduction", "3"),
        ("Chapitre 1 : Équations différentielles dans les systèmes radar", "3"),
        ("  1.1  Équations d'état", "3"),
        ("  1.2  Équation d'onde et équations de Maxwell", "5"),
        ("Chapitre 2 : Méthodes d'analyse numérique", "6"),
        ("  2.1  Filtre de Kalman", "6"),
        ("  2.2  Méthode de Runge-Kutta", "7"),
        ("  2.3  Méthodes spectrales (FFT, Chebyshev)", "8"),
        ("Chapitre 3 : Implémentation Python", "9"),
        ("  3.1  Simulation RK4", "9"),
        ("  3.2  Filtre de Kalman", "9"),
        ("  3.3  FFT et analyse spectrale", "10"),
        ("Conclusion", "10"),
        ("Références", "10"),
    ]
    for item, page in toc_items:
        p = doc.add_paragraph()
        p.paragraph_format.tab_stops.add_tab_stop(Cm(14))
        run = p.add_run(item)
        run.font.size = Pt(11)
        if not item.startswith("  "):
            run.bold = True
        run = p.add_run(f"\t{page}")
        run.font.size = Pt(11)

    doc.add_page_break()

    # ═══════════════════════════════════════════════════════════════════════
    # INTRODUCTION
    # ═══════════════════════════════════════════════════════════════════════
    add_heading_styled(doc, "Introduction", level=1)

    doc.add_paragraph(
        "Les systèmes radar modernes reposent sur des principes mathématiques avancés "
        "pour détecter, poursuivre et intercepter des cibles en mouvement. Au cœur de ces "
        "systèmes se trouvent les équations différentielles, qui modélisent la propagation "
        "des ondes électromagnétiques et la dynamique des cibles, ainsi que les méthodes "
        "d'analyse numérique qui permettent de résoudre ces équations en temps réel."
    )
    doc.add_paragraph(
        "Ce rapport explore l'intersection fascinante entre la théorie des équations "
        "différentielles et les techniques numériques appliquées aux systèmes radar. "
        "Nous y présentons les fondements mathématiques des équations d'état, des "
        "équations de Maxwell et de l'équation d'onde, puis nous détaillons trois "
        "méthodes numériques essentielles : le filtre de Kalman, la méthode de "
        "Runge-Kutta d'ordre 4 et les méthodes spectrales (FFT et polynômes de Chebyshev)."
    )
    doc.add_paragraph(
        "La dernière partie de ce rapport est consacrée à l'implémentation Python de ces "
        "méthodes, avec des simulations numériques illustrant la trajectoire d'un projectile, "
        "la poursuite d'une cible radar par filtrage de Kalman, et la détection de fréquences "
        "par transformée de Fourier rapide (FFT)."
    )

    # ═══════════════════════════════════════════════════════════════════════
    # CHAPITRE 1
    # ═══════════════════════════════════════════════════════════════════════
    add_heading_styled(doc, "Chapitre 1 : Équations différentielles dans les systèmes radar", level=1)

    add_heading_styled(doc, "1.1  Équations d'état (State-Space Representation)", level=2)

    doc.add_paragraph(
        "Les équations d'état constituent le cadre mathématique fondamental pour modéliser "
        "la dynamique des cibles radar. Un système dynamique linéaire s'écrit sous la forme "
        "générale :"
    )

    # Équation d'état
    eq_para = doc.add_paragraph()
    eq_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = eq_para.add_run("dx/dt = A(t) x(t) + B(t) u(t) + w(t)")
    run.italic = True
    run.font.size = Pt(12)

    doc.add_paragraph(
        "où x(t) ∈ ℝⁿ est le vecteur d'état (position, vitesse, accélération de la cible), "
        "u(t) ∈ ℝᵖ est le vecteur de commande, A(t) est la matrice d'état (ou matrice de "
        "transition), B(t) est la matrice d'entrée, et w(t) représente le bruit de procédé, "
        "généralement modélisé comme un bruit blanc gaussien de moyenne nulle."
    )
    doc.add_paragraph(
        "La mesure radar s'exprime quant à elle par l'équation d'observation :"
    )

    eq_para = doc.add_paragraph()
    eq_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = eq_para.add_run("z(t) = H(t) x(t) + v(t)")
    run.italic = True
    run.font.size = Pt(12)

    doc.add_paragraph(
        "où z(t) ∈ ℝᵐ est le vecteur de mesures, H(t) est la matrice d'observation, "
        "et v(t) est le bruit de mesure. Ces équations permettent de modéliser aussi bien "
        "le mouvement balistique d'un missile que la trajectoire erratique d'un drone."
    )

    doc.add_paragraph(
        "Dans le cas d'un mouvement uniformément accéléré (modèle couramment utilisé en "
        "poursuite radar), le vecteur d'état s'écrit :"
    )

    eq_para = doc.add_paragraph()
    eq_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = eq_para.add_run("x(t) = [x, v_x, a_x, y, v_y, a_y]ᵀ")
    run.italic = True
    run.font.size = Pt(11)

    doc.add_paragraph(
        "et la matrice de transition pour un pas d'échantillonnage Δt est donnée par des "
        "blocs de la forme générale tirée du développement en série de Taylor :"
    )

    eq_para = doc.add_paragraph()
    eq_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = eq_para.add_run(
        "F(Δt) = [[1, Δt, Δt²/2],\n"
        "          [0,  1,    Δt ],\n"
        "          [0,  0,     1 ]]"
    )
    run.font.size = Pt(10)

    add_heading_styled(doc, "1.2  Équation d'onde et équations de Maxwell", level=2)

    doc.add_paragraph(
        "La propagation des ondes électromagnétiques utilisées par les radars est régie par "
        "les équations de Maxwell. Dans le vide, ces équations prennent la forme :"
    )

    eq_para = doc.add_paragraph()
    eq_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = eq_para.add_run(
        "∇ · E = ρ/ε₀        (Loi de Gauss)\n"
        "∇ · B = 0           (Absence de monopôles magnétiques)\n"
        "∇ × E = −∂B/∂t      (Loi de Faraday)\n"
        "∇ × B = μ₀J + μ₀ε₀ ∂E/∂t  (Loi d'Ampère-Maxwell)"
    )
    run.font.size = Pt(10)

    doc.add_paragraph(
        "En combinant ces équations, on obtient l'équation d'onde électromagnétique "
        "qui décrit la propagation du champ électrique E :"
    )

    eq_para = doc.add_paragraph()
    eq_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = eq_para.add_run("∇²E − (1/c²) ∂²E/∂t² = 0")
    run.italic = True
    run.font.size = Pt(12)

    doc.add_paragraph(
        "où c = 1/√(μ₀ε₀) ≈ 3×10⁸ m/s est la vitesse de la lumière. Cette équation d'onde "
        "aux dérivées partielles (EDP) hyperbolique est fondamentale pour comprendre comment "
        "les signaux radar se propagent, se réfléchissent sur les cibles et sont détectés "
        "par le récepteur. La résolution de cette équation peut être effectuée analytiquement "
        "dans des cas simples (ondes planes) ou numériquement pour des géométries complexes "
        "via des méthodes de différences finies ou des méthodes spectrales."
    )

    doc.add_page_break()

    # ═══════════════════════════════════════════════════════════════════════
    # CHAPITRE 2
    # ═══════════════════════════════════════════════════════════════════════
    add_heading_styled(doc, "Chapitre 2 : Méthodes d'analyse numérique", level=1)

    add_heading_styled(doc, "2.1  Filtre de Kalman", level=2)

    doc.add_paragraph(
        "Le filtre de Kalman est un algorithme récursif qui estime l'état d'un système "
        "dynamique à partir d'une séquence de mesures bruitées. Il est largement utilisé "
        "en poursuite radar pour sa capacité à produire des estimations optimales au sens "
        "des moindres carrés."
    )
    doc.add_paragraph(
        "L'algorithme se déroule en deux étapes à chaque itération temporelle :"
    )

    # Prédiction
    p = doc.add_paragraph()
    run = p.add_run("1. Prédiction (estimation a priori) :")
    run.bold = True
    doc.add_paragraph(
        "   x̂ₖ|ₖ₋₁ = Fₖ x̂ₖ₋₁|ₖ₋₁ + Bₖ uₖ\n"
        "   Pₖ|ₖ₋₁ = Fₖ Pₖ₋₁|ₖ₋₁ Fₖᵀ + Qₖ",
        style='Normal'
    )

    # Mise à jour
    p = doc.add_paragraph()
    run = p.add_run("2. Mise à jour (estimation a posteriori) :")
    run.bold = True
    doc.add_paragraph(
        "   yₖ = zₖ − Hₖ x̂ₖ|ₖ₋₁          (innovation)\n"
        "   Sₖ = Hₖ Pₖ|ₖ₋₁ Hₖᵀ + Rₖ     (covariance de l'innovation)\n"
        "   Kₖ = Pₖ|ₖ₋₁ Hₖᵀ Sₖ⁻¹          (gain de Kalman)\n"
        "   x̂ₖ|ₖ = x̂ₖ|ₖ₋₁ + Kₖ yₖ          (état estimé)\n"
        "   Pₖ|ₖ = (I − Kₖ Hₖ) Pₖ|ₖ₋₁      (covariance estimée)",
        style='Normal'
    )

    doc.add_paragraph(
        "Le gain de Kalman Kₖ pondère la confiance entre la prédiction du modèle et la "
        "mesure. Lorsque le bruit de mesure est faible, Kₖ est élevé et le filtre accorde "
        "plus de poids à la mesure. Inversement, lorsque le bruit de procédé est faible, "
        "Kₖ est réduit et le filtre fait davantage confiance à son modèle dynamique. "
        "Cette propriété d'adaptation automatique fait du filtre de Kalman un outil "
        "particulièrement efficace pour le lissage des trajectoires radar."
    )

    add_heading_styled(doc, "2.2  Méthode de Runge-Kutta (RK4)", level=2)

    doc.add_paragraph(
        "Les méthodes de Runge-Kutta forment une famille de méthodes numériques pour "
        "la résolution d'équations différentielles ordinaires (EDO). La méthode de "
        "Runge-Kutta d'ordre 4 (RK4) est la plus populaire car elle offre un excellent "
        "compromis entre précision (erreur locale O(h⁵)) et simplicité d'implémentation."
    )
    doc.add_paragraph(
        "Pour le problème de Cauchy y' = f(t, y), y(t₀) = y₀, le schéma RK4 s'écrit :"
    )

    eq_para = doc.add_paragraph()
    eq_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = eq_para.add_run(
        "k₁ = f(tₙ, yₙ)\n"
        "k₂ = f(tₙ + h/2, yₙ + h·k₁/2)\n"
        "k₃ = f(tₙ + h/2, yₙ + h·k₂/2)\n"
        "k₄ = f(tₙ + h, yₙ + h·k₃)\n\n"
        "yₙ₊₁ = yₙ + (h/6)·(k₁ + 2k₂ + 2k₃ + k₄)"
    )
    run.font.size = Pt(11)

    doc.add_paragraph(
        "Dans notre projet, nous utilisons RK4 pour simuler la trajectoire d'un projectile "
        "avec traînée aérodynamique. Le système d'EDO modélise les forces agissant sur le "
        "projectile : la gravité et la force de traînée (proportionnelle au carré de la "
        "vitesse). Le modèle permet de prédire avec précision la position et la vitesse "
        "du projectile à chaque instant."
    )

    add_heading_styled(doc, "2.3  Méthodes spectrales (FFT, polynômes de Chebyshev)", level=2)

    doc.add_paragraph(
        "Les méthodes spectrales constituent une classe de techniques numériques qui "
        "approchent les solutions d'équations différentielles en représentant les fonctions "
        "comme des combinaisons linéaires de fonctions de base globales (polynômes de "
        "Chebyshev, Fourier). Elles offrent une convergence exponentielle pour les "
        "problèmes suffisamment réguliers."
    )

    p = doc.add_paragraph()
    run = p.add_run("Transformée de Fourier rapide (FFT)")
    run.bold = True
    doc.add_paragraph(
        "La transformée de Fourier discrète (TFD) convertit un signal échantillonné "
        "du domaine temporel au domaine fréquentiel :"
    )
    eq_para = doc.add_paragraph()
    eq_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = eq_para.add_run(
        "X[k] = Σ_{n=0}^{N-1} x[n] · e^{-j·2π·k·n/N},   k = 0, ..., N−1"
    )
    run.italic = True
    run.font.size = Pt(11)

    doc.add_paragraph(
        "La FFT (algorithme de Cooley-Tukey) réduit la complexité de O(N²) à O(N log N), "
        "rendant possible l'analyse spectrale en temps réel des signaux radar. Dans notre "
        "simulation, nous générons un signal composé de trois sinusoïdes à 50 Hz, 120 Hz "
        "et 200 Hz, noyées dans du bruit gaussien, et nous utilisons la FFT pour détecter "
        "ces fréquences."
    )

    p = doc.add_paragraph()
    run = p.add_run("Polynômes de Chebyshev")
    run.bold = True
    doc.add_paragraph(
        "Les polynômes de Chebyshev Tₙ(x) sont définis sur l'intervalle [−1, 1] par la "
        "relation de récurrence :"
    )
    eq_para = doc.add_paragraph()
    eq_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = eq_para.add_run(
        "T₀(x) = 1\n"
        "T₁(x) = x\n"
        "Tₙ₊₁(x) = 2x·Tₙ(x) − Tₙ₋₁(x)"
    )
    run.font.size = Pt(11)

    doc.add_paragraph(
        "Leur propriété de minimax (ils minimisent l'erreur d'interpolation maximale) "
        "les rend particulièrement adaptés à l'approximation de fonctions et à la "
        "résolution d'EDP par collocation spectrale de Chebyshev."
    )

    doc.add_page_break()

    # ═══════════════════════════════════════════════════════════════════════
    # CHAPITRE 3
    # ═══════════════════════════════════════════════════════════════════════
    add_heading_styled(doc, "Chapitre 3 : Implémentation Python", level=1)

    doc.add_paragraph(
        "Ce chapitre présente l'implémentation en Python des trois méthodes numériques "
        "discutées précédemment. Le code complet est disponible dans le fichier "
        "radar_simulation.py. Les figures ci-dessous sont générées automatiquement "
        "par le script."
    )

    add_heading_styled(doc, "3.1  Simulation RK4 — Trajectoire d'un projectile", level=2)

    doc.add_paragraph(
        "Le script définit le système d'équations différentielles du mouvement d'un "
        "projectile soumis à la gravité et à une force de traînée proportionnelle au "
        "carré de la vitesse. Le système est intégré numériquement par la méthode RK4 "
        "avec un pas de temps de 0,01 seconde sur un intervalle de 12 secondes. "
        "Les conditions initiales sont : vitesse de 100 m/s à un angle de 45 degrés."
    )

    rk4_fig = os.path.join(OUTPUT_DIR, "rk4_trajectoire.png")
    if os.path.exists(rk4_fig):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        run.add_picture(rk4_fig, width=Inches(5.5))
        cap = doc.add_paragraph("Figure 1 : Trajectoire du projectile (RK4) — à gauche : trajectoire 2D ; à droite : positions en fonction du temps.")
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in cap.runs:
            run.font.size = Pt(9)
            run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    add_heading_styled(doc, "3.2  Filtre de Kalman — Poursuite radar", level=2)

    doc.add_paragraph(
        "Le filtre de Kalman est appliqué à la poursuite d'une cible se déplaçant "
        "selon une trajectoire curviligne en forme de S. Les mesures radar sont "
        "simulées en ajoutant un bruit gaussien d'écart-type 3 mètres à la position "
        "vraie. Le modèle d'état utilisé est un mouvement à vitesse constante par "
        "morceaux, avec une covariance de procédé calibrée pour suivre les "
        "changements de direction."
    )

    kalman_fig = os.path.join(OUTPUT_DIR, "kalman_poursuite.png")
    if os.path.exists(kalman_fig):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        run.add_picture(kalman_fig, width=Inches(5.5))
        cap = doc.add_paragraph("Figure 2 : Poursuite radar par filtre de Kalman — trajectoire 2D et erreurs.")
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in cap.runs:
            run.font.size = Pt(9)
            run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    doc.add_paragraph(
        "Les résultats montrent que le filtre de Kalman réduit significativement "
        "l'erreur de poursuite : l'erreur RMS passe d'environ 3,6 m pour les mesures "
        "brutes à environ 1,1 m après filtrage, soit une amélioration de près de 70 %."
    )

    add_heading_styled(doc, "3.3  FFT et analyse spectrale", level=2)

    doc.add_paragraph(
        "Un signal radar synthétique est généré par la somme de trois sinusoïdes "
        "aux fréquences 50 Hz, 120 Hz et 200 Hz, avec ajout de bruit gaussien. "
        "La FFT est appliquée pour extraire le spectre fréquentiel et identifier "
        "les fréquences dominantes. L'échantillonnage est effectué à 1000 Hz sur "
        "2 secondes, offrant une résolution fréquentielle de 0,5 Hz."
    )

    fft_fig = os.path.join(OUTPUT_DIR, "fft_spectre.png")
    if os.path.exists(fft_fig):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        run.add_picture(fft_fig, width=Inches(5.5))
        cap = doc.add_paragraph("Figure 3 : Analyse spectrale par FFT — signal temporel (haut) et spectre fréquentiel (bas).")
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in cap.runs:
            run.font.size = Pt(9)
            run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    doc.add_paragraph(
        "La FFT détecte correctement les trois fréquences présentes dans le signal, "
        "avec des amplitudes proches des valeurs théoriques (1,5, 1,0 et 0,7). "
        "Les fréquences estimées correspondent exactement aux fréquences injectées, "
        "démontrant l'efficacité de la FFT pour l'analyse spectrale des signaux radar."
    )

    doc.add_page_break()

    # ═══════════════════════════════════════════════════════════════════════
    # CONCLUSION
    # ═══════════════════════════════════════════════════════════════════════
    add_heading_styled(doc, "Conclusion", level=1)

    doc.add_paragraph(
        "Ce projet a permis d'explorer les liens profonds entre les équations "
        "différentielles et les méthodes numériques dans le contexte des systèmes "
        "radar. Nous avons vu comment les équations d'état permettent de modéliser "
        "la dynamique des cibles, comment les équations de Maxwell et l'équation "
        "d'onde décrivent la propagation des signaux électromagnétiques, et comment "
        "les méthodes numériques offrent des solutions concrètes et efficaces."
    )
    doc.add_paragraph(
        "Les trois méthodes implémentées — RK4, filtre de Kalman et FFT — illustrent "
        "la puissance de l'analyse numérique pour des applications temps réel : "
        "prédiction de trajectoire, estimation d'état et traitement du signal. "
        "Les simulations Python confirment la validité des approches théoriques et "
        "démontrent leur applicabilité pratique."
    )
    doc.add_paragraph(
        "Les perspectives de ce travail incluent l'extension au filtre de Kalman "
        "étendu (EKF) pour des dynamiques non linéaires, l'utilisation de méthodes "
        "de Runge-Kutta adaptatives, et l'implémentation de méthodes spectrales "
        "complètes (collocation de Chebyshev) pour la résolution d'équations aux "
        "dérivées partielles."
    )

    doc.add_page_break()

    # ═══════════════════════════════════════════════════════════════════════
    # RÉFÉRENCES
    # ═══════════════════════════════════════════════════════════════════════
    add_heading_styled(doc, "Références", level=1)

    references = [
        "R. E. Kalman, « A New Approach to Linear Filtering and Prediction Problems », "
        "Journal of Basic Engineering, vol. 82, no 1, p. 35–45, 1960.",

        "J. C. Butcher, Numerical Methods for Ordinary Differential Equations, "
        "3e éd., Wiley, 2016.",

        "C. Canuto, M. Y. Hussaini, A. Quarteroni et T. A. Zang, Spectral Methods: "
        "Fundamentals in Single Domains, Springer, 2006.",

        "J. W. Cooley et J. W. Tukey, « An Algorithm for the Machine Calculation of "
        "Complex Fourier Series », Mathematics of Computation, vol. 19, p. 297–301, 1965.",

        "Y. Bar-Shalom, X. R. Li et T. Kirubarajan, Estimation with Applications to "
        "Tracking and Navigation, Wiley, 2001.",

        "S. J. Orfanidis, Electromagnetic Waves and Antennas, Rutgers University, 2008.",

        "L. N. Trefethen, Spectral Methods in MATLAB, SIAM, 2000.",
    ]

    for i, ref in enumerate(references, 1):
        p = doc.add_paragraph()
        run = p.add_run(f"[{i}]  {ref}")
        run.font.size = Pt(10)
        p.paragraph_format.space_after = Pt(4)

    # ── Sauvegarde ────────────────────────────────────────────────────────
    doc.save(REPORT_PATH)
    print(f"Rapport généré : {REPORT_PATH}")


if __name__ == "__main__":
    create_report()
