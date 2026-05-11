#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Générateur de la présentation PowerPoint (.pptx) pour le projet radar.
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Cm, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
import os

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figures")
PPTX_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Presentation_Radar_EDA.pptx")

# Couleurs du thème
BLEU_FONCE = RGBColor(0x1A, 0x3C, 0x6E)
BLEU_MOYEN = RGBColor(0x2E, 0x5E, 0x9E)
BLEU_CLAIR = RGBColor(0x4A, 0x6F, 0xA5)
BLANC = RGBColor(0xFF, 0xFF, 0xFF)
GRIS_FONCE = RGBColor(0x33, 0x33, 0x33)
GRIS_CLAIR = RGBColor(0x66, 0x66, 0x66)


def add_bg(slide, color):
    """Applique une couleur de fond unie à un slide."""
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_text_box(slide, left, top, width, height, text, font_size=18,
                 bold=False, color=GRIS_FONCE, alignment=PP_ALIGN.LEFT):
    """Ajoute une zone de texte à un slide."""
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.bold = bold
    p.font.color.rgb = color
    p.alignment = alignment
    return txBox


def add_bullet_slide(slide, left, top, width, height, items, font_size=16):
    """Ajoute une liste à puces."""
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = item
        p.font.size = Pt(font_size)
        p.font.color.rgb = GRIS_FONCE
        p.space_after = Pt(8)
        p.level = 0
    return txBox


def add_section_header_slide(prs, number, title):
    """Ajoute un slide de section avec fond bleu."""
    slide_layout = prs.slide_layouts[6]  # blank
    slide = prs.slides.add_slide(slide_layout)
    add_bg(slide, BLEU_FONCE)

    add_text_box(slide, Inches(1), Inches(2.5), Inches(8.5), Inches(0.6),
                 f"PARTIE {number}", font_size=16, color=RGBColor(0x8A, 0xBA, 0xE0),
                 alignment=PP_ALIGN.LEFT)

    add_text_box(slide, Inches(1), Inches(3.1), Inches(8.5), Inches(1.5),
                 title, font_size=32, bold=True, color=BLANC,
                 alignment=PP_ALIGN.LEFT)
    return slide


def create_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # ═══════════════════════════════════════════════════════════════════════
    # SLIDE 1 : TITLE
    # ═══════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank
    add_bg(slide, BLEU_FONCE)

    add_text_box(slide, Inches(1), Inches(1.8), Inches(11.3), Inches(1.2),
                 "Entre la détection radar\net l'interception de cible",
                 font_size=40, bold=True, color=BLANC, alignment=PP_ALIGN.LEFT)

    add_text_box(slide, Inches(1), Inches(3.3), Inches(11.3), Inches(0.8),
                 "La magie des équations différentielles et de l'analyse numérique",
                 font_size=22, color=RGBColor(0x8A, 0xBA, 0xE0), alignment=PP_ALIGN.LEFT)

    # Ligne décorative
    from pptx.util import Emu
    line = slide.shapes.add_shape(
        1,  # rectangle
        Inches(1), Inches(4.3), Inches(4), Inches(0.04)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = RGBColor(0x8A, 0xBA, 0xE0)
    line.line.fill.background()

    add_text_box(slide, Inches(1), Inches(4.8), Inches(11.3), Inches(0.5),
                 "Module : Analyse Numérique et Équations Différentielles",
                 font_size=16, color=BLANC, alignment=PP_ALIGN.LEFT)

    add_text_box(slide, Inches(1), Inches(5.3), Inches(11.3), Inches(0.5),
                 "Auteurs : [Vos Noms]  |  Date : Mai 2026",
                 font_size=14, color=RGBColor(0x8A, 0xBA, 0xE0), alignment=PP_ALIGN.LEFT)

    # ═══════════════════════════════════════════════════════════════════════
    # SLIDE 2 : TABLE OF CONTENTS
    # ═══════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide, BLANC)

    add_text_box(slide, Inches(0.8), Inches(0.5), Inches(11.7), Inches(0.8),
                 "Plan de la présentation", font_size=32, bold=True, color=BLEU_FONCE,
                 alignment=PP_ALIGN.LEFT)

    # Ligne décorative
    line = slide.shapes.add_shape(1, Inches(0.8), Inches(1.3), Inches(3), Inches(0.04))
    line.fill.solid()
    line.fill.fore_color.rgb = BLEU_FONCE
    line.line.fill.background()

    toc_items = [
        ("1", "Équations différentielles dans les systèmes radar"),
        ("", "  • Équations d'état (State-Space)"),
        ("", "  • Équation d'onde et Maxwell"),
        ("2", "Méthodes d'analyse numérique"),
        ("", "  • Filtre de Kalman"),
        ("", "  • Runge-Kutta d'ordre 4 (RK4)"),
        ("", "  • Méthodes spectrales (FFT, Chebyshev)"),
        ("3", "Implémentation Python et résultats"),
        ("", "  • Simulation RK4 — Trajectoire"),
        ("", "  • Filtre de Kalman — Poursuite radar"),
        ("", "  • FFT — Analyse spectrale"),
        ("", "Conclusion"),
    ]

    y_pos = 1.8
    for num, text in toc_items:
        if num:
            txBox = slide.shapes.add_textbox(Inches(0.8), Inches(y_pos), Inches(11.7), Inches(0.45))
            tf = txBox.text_frame
            p = tf.paragraphs[0]
            run = p.add_run()
            run.text = f"Partie {num} : {text}"
            run.font.size = Pt(18)
            run.font.bold = True
            run.font.color.rgb = BLEU_MOYEN
            y_pos += 0.45
        else:
            txBox = slide.shapes.add_textbox(Inches(1.5), Inches(y_pos), Inches(11.7), Inches(0.35))
            tf = txBox.text_frame
            p = tf.paragraphs[0]
            run = p.add_run()
            run.text = text
            run.font.size = Pt(15)
            run.font.color.rgb = GRIS_FONCE
            y_pos += 0.35

    # ═══════════════════════════════════════════════════════════════════════
    # SLIDE 3 : SECTION — CHAPITRE 1
    # ═══════════════════════════════════════════════════════════════════════
    add_section_header_slide(prs, "1", "Équations différentielles\ndans les systèmes radar")

    # ═══════════════════════════════════════════════════════════════════════
    # SLIDE 4 : Équations d'état
    # ═══════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide, BLANC)

    add_text_box(slide, Inches(0.8), Inches(0.4), Inches(11.7), Inches(0.7),
                 "1.1 Équations d'état (State-Space)", font_size=28, bold=True,
                 color=BLEU_FONCE)

    line = slide.shapes.add_shape(1, Inches(0.8), Inches(1.1), Inches(3), Inches(0.04))
    line.fill.solid()
    line.fill.fore_color.rgb = BLEU_FONCE
    line.line.fill.background()

    add_bullet_slide(slide, Inches(0.8), Inches(1.5), Inches(5.5), Inches(5.5), [
        "Modélisation dynamique d'une cible radar :",
        "",
        "dx/dt = A(t) x(t) + B(t) u(t) + w(t)",
        "z(t) = H(t) x(t) + v(t)",
        "",
        "• x(t) : état (position, vitesse, accélération)",
        "• u(t) : commande",
        "• w(t), v(t) : bruits (gaussien blanc)",
        "• z(t) : mesures radar",
        "",
        "→ Cas du mouvement uniformément accéléré :",
        "  x = [x, vx, ax, y, vy, ay]ᵀ",
    ], font_size=15)

    # Bloc d'équation à droite
    eq_box = slide.shapes.add_shape(1, Inches(7), Inches(2.0), Inches(5.5), Inches(4.5))
    eq_box.fill.solid()
    eq_box.fill.fore_color.rgb = RGBColor(0xF0, 0xF4, 0xFA)
    eq_box.line.fill.background()

    add_text_box(slide, Inches(7.3), Inches(2.2), Inches(5.0), Inches(4.0),
                 "Matrice de transition F :\n\n"
                 "┌                ┐\n"
                 "│ 1  Δt  Δt²/2  │\n"
                 "│ 0   1    Δt   │\n"
                 "│ 0   0    1    │\n"
                 "└                ┘\n\n"
                 "Modèle utilisé pour le\nfiltre de Kalman en poursuite\nradar (vitesse constante\npar morceaux).",
                 font_size=14, color=GRIS_FONCE)

    # ═══════════════════════════════════════════════════════════════════════
    # SLIDE 5 : Équation d'onde et Maxwell
    # ═══════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide, BLANC)

    add_text_box(slide, Inches(0.8), Inches(0.4), Inches(11.7), Inches(0.7),
                 "1.2 Équation d'onde et équations de Maxwell", font_size=28,
                 bold=True, color=BLEU_FONCE)

    line = slide.shapes.add_shape(1, Inches(0.8), Inches(1.1), Inches(3), Inches(0.04))
    line.fill.solid()
    line.fill.fore_color.rgb = BLEU_FONCE
    line.line.fill.background()

    # Gauche : Maxwell
    add_text_box(slide, Inches(0.8), Inches(1.5), Inches(5.5), Inches(0.5),
                 "Équations de Maxwell", font_size=20, bold=True, color=BLEU_MOYEN)

    add_text_box(slide, Inches(0.8), Inches(2.1), Inches(5.5), Inches(4.5),
                 "∇ · E = ρ/ε₀\n"
                 "∇ · B = 0\n"
                 "∇ × E = −∂B/∂t\n"
                 "∇ × B = μ₀J + μ₀ε₀ ∂E/∂t\n\n"
                 "→ Propagation des ondes\n  électromagnétiques radar",
                 font_size=15, color=GRIS_FONCE)

    # Droite : équation d'onde
    add_text_box(slide, Inches(7), Inches(1.5), Inches(5.5), Inches(0.5),
                 "Équation d'onde", font_size=20, bold=True, color=BLEU_MOYEN)

    add_text_box(slide, Inches(7), Inches(2.1), Inches(5.5), Inches(4.5),
                 "∇²E − (1/c²) ∂²E/∂t² = 0\n\n"
                 "où c = 1/√(μ₀ε₀) ≈ 3×10⁸ m/s\n\n"
                 "→ Onde plane solution :\n"
                 "  E(x,t) = E₀ cos(ωt − kx)\n\n"
                 "→ Résolution numérique par\n"
                 "  différences finies ou\n"
                 "  méthodes spectrales",
                 font_size=15, color=GRIS_FONCE)

    # ═══════════════════════════════════════════════════════════════════════
    # SLIDE 6 : SECTION — CHAPITRE 2
    # ═══════════════════════════════════════════════════════════════════════
    add_section_header_slide(prs, "2", "Méthodes d'analyse numérique")

    # ═══════════════════════════════════════════════════════════════════════
    # SLIDE 7 : Kalman
    # ═══════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide, BLANC)

    add_text_box(slide, Inches(0.8), Inches(0.4), Inches(11.7), Inches(0.7),
                 "2.1 Filtre de Kalman", font_size=28, bold=True, color=BLEU_FONCE)

    line = slide.shapes.add_shape(1, Inches(0.8), Inches(1.1), Inches(3), Inches(0.04))
    line.fill.solid()
    line.fill.fore_color.rgb = BLEU_FONCE
    line.line.fill.background()

    add_bullet_slide(slide, Inches(0.8), Inches(1.5), Inches(5.5), Inches(5.5), [
        "Algorithme récursif d'estimation d'état",
        "Deux phases à chaque itération :",
        "",
        "① Prédiction (a priori) :",
        "  x̂ₖ|ₖ₋₁ = F x̂ₖ₋₁|ₖ₋₁",
        "  Pₖ|ₖ₋₁ = F Pₖ₋₁|ₖ₋₁ Fᵀ + Q",
        "",
        "② Mise à jour (a posteriori) :",
        "  Kₖ = Pₖ|ₖ₋₁ Hᵀ (H Pₖ|ₖ₋₁ Hᵀ + R)⁻¹",
        "  x̂ₖ|ₖ = x̂ₖ|ₖ₋₁ + Kₖ (zₖ − H x̂ₖ|ₖ₋₁)",
        "  Pₖ|ₖ = (I − Kₖ H) Pₖ|ₖ₋₁",
    ], font_size=15)

    eq_box = slide.shapes.add_shape(1, Inches(7), Inches(1.8), Inches(5.5), Inches(4.5))
    eq_box.fill.solid()
    eq_box.fill.fore_color.rgb = RGBColor(0xF0, 0xF4, 0xFA)
    eq_box.line.fill.background()

    add_text_box(slide, Inches(7.3), Inches(2.0), Inches(5.0), Inches(4.0),
                 "Propriétés clés :\n\n"
                 "✓ Estimateur optimal au sens des\n"
                 "  moindres carrés (si bruits Gaussiens)\n\n"
                 "✓ Adaptatif : le gain Kₖ s'ajuste\n"
                 "  automatiquement\n\n"
                 "✓ Temps réel : complexité O(n³)\n"
                 "  par itération\n\n"
                 "✓ Largement utilisé en radar :\n"
                 "  poursuite, navigation, guidage",
                 font_size=15, color=GRIS_FONCE)

    # ═══════════════════════════════════════════════════════════════════════
    # SLIDE 8 : Runge-Kutta
    # ═══════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide, BLANC)

    add_text_box(slide, Inches(0.8), Inches(0.4), Inches(11.7), Inches(0.7),
                 "2.2 Méthode de Runge-Kutta (RK4)", font_size=28, bold=True,
                 color=BLEU_FONCE)

    line = slide.shapes.add_shape(1, Inches(0.8), Inches(1.1), Inches(3), Inches(0.04))
    line.fill.solid()
    line.fill.fore_color.rgb = BLEU_FONCE
    line.line.fill.background()

    add_text_box(slide, Inches(0.8), Inches(1.5), Inches(5.5), Inches(5.0),
                 "Problème : y' = f(t, y),  y(t₀) = y₀\n\n"
                 "k₁ = f(tₙ, yₙ)\n\n"
                 "k₂ = f(tₙ + h/2, yₙ + h·k₁/2)\n\n"
                 "k₃ = f(tₙ + h/2, yₙ + h·k₂/2)\n\n"
                 "k₄ = f(tₙ + h, yₙ + h·k₃)\n\n"
                 "yₙ₊₁ = yₙ + (h/6)·(k₁+2k₂+2k₃+k₄)",
                 font_size=15, color=GRIS_FONCE)

    eq_box = slide.shapes.add_shape(1, Inches(7), Inches(1.8), Inches(5.5), Inches(4.5))
    eq_box.fill.solid()
    eq_box.fill.fore_color.rgb = RGBColor(0xF0, 0xF4, 0xFA)
    eq_box.line.fill.background()

    add_text_box(slide, Inches(7.3), Inches(2.0), Inches(5.0), Inches(4.0),
                 "Avantages :\n\n"
                 "✓ Ordre 4 : erreur locale O(h⁵)\n\n"
                 "✓ Simple à implémenter\n\n"
                 "✓ Stable pour la plupart des\n"
                 "  problèmes physiques\n\n"
                 "Dans notre projet :\n"
                 "→ Simulation balistique avec\n"
                 "  traînée aérodynamique\n"
                 "  (force ~ v²)",
                 font_size=15, color=GRIS_FONCE)

    # ═══════════════════════════════════════════════════════════════════════
    # SLIDE 9 : Méthodes spectrales
    # ═══════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide, BLANC)

    add_text_box(slide, Inches(0.8), Inches(0.4), Inches(11.7), Inches(0.7),
                 "2.3 Méthodes spectrales (FFT, Chebyshev)", font_size=28,
                 bold=True, color=BLEU_FONCE)

    line = slide.shapes.add_shape(1, Inches(0.8), Inches(1.1), Inches(3), Inches(0.04))
    line.fill.solid()
    line.fill.fore_color.rgb = BLEU_FONCE
    line.line.fill.background()

    add_text_box(slide, Inches(0.8), Inches(1.5), Inches(5.5), Inches(0.5),
                 "Transformée de Fourier Rapide (FFT)", font_size=20,
                 bold=True, color=BLEU_MOYEN)

    add_text_box(slide, Inches(0.8), Inches(2.1), Inches(5.5), Inches(2.0),
                 "X[k] = Σ x[n] · e^{-j·2π·k·n/N}\n\n"
                 "Complexité : O(N²) → O(N log N)\n"
                 "(algorithme de Cooley-Tukey)",
                 font_size=15, color=GRIS_FONCE)

    add_text_box(slide, Inches(0.8), Inches(4.3), Inches(5.5), Inches(0.5),
                 "Polynômes de Chebyshev", font_size=20, bold=True, color=BLEU_MOYEN)

    add_text_box(slide, Inches(0.8), Inches(4.9), Inches(5.5), Inches(2.0),
                 "T₀(x) = 1  |  T₁(x) = x\n"
                 "Tₙ₊₁(x) = 2x·Tₙ(x) − Tₙ₋₁(x)\n\n"
                 "→ Convergence exponentielle\n"
                 "→ Propriété de minimax",
                 font_size=15, color=GRIS_FONCE)

    eq_box = slide.shapes.add_shape(1, Inches(7), Inches(1.8), Inches(5.5), Inches(4.5))
    eq_box.fill.solid()
    eq_box.fill.fore_color.rgb = RGBColor(0xF0, 0xF4, 0xFA)
    eq_box.line.fill.background()

    add_text_box(slide, Inches(7.3), Inches(2.0), Inches(5.0), Inches(4.0),
                 "Applications radar :\n\n"
                 "📡 FFT → Analyse spectrale du\n"
                 "  signal radar reçu\n"
                 "  (détection de fréquences\n"
                 "   Doppler, filtrage)\n\n"
                 "📡 Chebyshev → Résolution\n"
                 "  d'EDP pour la modélisation\n"
                 "  de la propagation d'ondes\n\n"
                 "📡 Collocation spectrale →\n"
                 "  Simulation haute précision\n"
                 "  du champ électromagnétique",
                 font_size=14, color=GRIS_FONCE)

    # ═══════════════════════════════════════════════════════════════════════
    # SLIDE 10 : SECTION — CHAPITRE 3
    # ═══════════════════════════════════════════════════════════════════════
    add_section_header_slide(prs, "3", "Implémentation Python\net résultats numériques")

    # ═══════════════════════════════════════════════════════════════════════
    # SLIDE 11 : Résultats Python — plots
    # ═══════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide, BLANC)

    add_text_box(slide, Inches(0.5), Inches(0.3), Inches(12.3), Inches(0.6),
                 "Résultats des simulations Python", font_size=26, bold=True,
                 color=BLEU_FONCE)

    # Trois images côte à côte
    fig_w = Inches(3.8)
    fig_h = Inches(2.8)
    y_fig = Inches(1.2)
    spacing = Inches(0.4)
    x_start = Inches(0.5)

    images = [
        ("rk4_trajectoire.png", "RK4 : Trajectoire du projectile"),
        ("kalman_poursuite.png", "Kalman : Poursuite radar"),
        ("fft_spectre.png", "FFT : Analyse spectrale"),
    ]

    for i, (fname, caption) in enumerate(images):
        fpath = os.path.join(OUTPUT_DIR, fname)
        x_pos = x_start + i * (fig_w + spacing)
        if os.path.exists(fpath):
            slide.shapes.add_picture(fpath, x_pos, y_fig, fig_w, fig_h)
            add_text_box(slide, x_pos, y_fig + fig_h + Inches(0.05), fig_w, Inches(0.5),
                         caption, font_size=12, color=GRIS_CLAIR, alignment=PP_ALIGN.CENTER)

    # Résultats numériques
    add_text_box(slide, Inches(0.5), Inches(4.5), Inches(12.3), Inches(0.5),
                 "Résultats clés", font_size=20, bold=True, color=BLEU_MOYEN)

    add_bullet_slide(slide, Inches(0.5), Inches(5.0), Inches(12.3), Inches(2.0), [
        "• RK4 : Trajectoire balistique simulée avec traînée (v₀ = 100 m/s, angle = 45°)",
        "• Kalman : Erreur RMS réduite de 3.60 m (mesures) à 1.06 m (estimé) → amélioration de ~70 %",
        "• FFT : 3 fréquences détectées avec précision (50 Hz, 120 Hz, 200 Hz)",
    ], font_size=14)

    # ═══════════════════════════════════════════════════════════════════════
    # SLIDE 12 : CONCLUSION
    # ═══════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide, BLEU_FONCE)

    add_text_box(slide, Inches(1), Inches(1.2), Inches(11.3), Inches(1.0),
                 "Conclusion", font_size=36, bold=True, color=BLANC,
                 alignment=PP_ALIGN.LEFT)

    line = slide.shapes.add_shape(1, Inches(1), Inches(2.2), Inches(4), Inches(0.04))
    line.fill.solid()
    line.fill.fore_color.rgb = RGBColor(0x8A, 0xBA, 0xE0)
    line.line.fill.background()

    add_bullet_slide(slide, Inches(1), Inches(2.7), Inches(11.3), Inches(4.0), [
        "✓ Les équations différentielles (état, Maxwell, onde) sont le langage"
        " mathématique fondamental des systèmes radar.",
        "",
        "✓ Les méthodes numériques (Kalman, RK4, FFT) permettent leur résolution"
        " en temps réel avec une grande précision.",
        "",
        "✓ L'implémentation Python valide la théorie et fournit des résultats"
        " concrets exploitables.",
        "",
        "Perspectives :",
        "• Filtre de Kalman étendu (EKF) pour dynamiques non linéaires",
        "• Méthodes de Runge-Kutta adaptatives (pas de temps variable)",
        "• Collocation spectrale de Chebyshev pour la résolution d'EDP",
    ], font_size=16)

    add_text_box(slide, Inches(1), Inches(6.5), Inches(11.3), Inches(0.5),
                 "Merci de votre attention  |  [Vos Noms]  |  Mai 2026",
                 font_size=14, color=RGBColor(0x8A, 0xBA, 0xE0),
                 alignment=PP_ALIGN.CENTER)

    # ── Sauvegarde ────────────────────────────────────────────────────────
    prs.save(PPTX_PATH)
    print(f"Présentation générée : {PPTX_PATH}")


if __name__ == "__main__":
    create_presentation()
