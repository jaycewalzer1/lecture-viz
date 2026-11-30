"""Writes a deliberately ordinary, bullet-heavy lecture PDF to test the pipeline on."""
import sys

import pymupdf

SLIDES = [
    ("CS 4641: Gradient Descent", ["Lecture 7", "Optimization for machine learning"]),
    ("The Optimization Problem", ["Goal: minimize a differentiable function f(x)", "The gradient ∇f(x) points in the direction of steepest ascent", "Therefore −∇f(x) is the direction of steepest descent", "The gradient is perpendicular to level sets of f"]),
    ("The Update Rule", ["Start from an initial guess x₀", "Repeat: x_{k+1} = x_k − η ∇f(x_k)", "η > 0 is the step size (learning rate)", "Stop when the gradient is near zero"]),
    ("Choosing the Step Size", ["Too small: slow progress", "Too large: overshooting, may diverge", "Example: f(x) = x² gives x_{k+1} = (1 − 2η) x_k", "Converges if and only if 0 < η < 1"]),
    ("Convergence", ["Assume f is convex and L-smooth, with η ≤ 1/L", "Then f(x_k) − f* ≤ ||x₀ − x*||² / (2ηk)", "So the error shrinks at rate O(1/k)", "This is a worst-case guarantee"]),
    ("Logistics", ["Homework 3 is due Friday at 11:59 pm", "Office hours: Tuesday 2-4 pm, Klaus 1116", "Midterm covers lectures 1-8"]),
    ("Summary", ["Step against the gradient", "The step size controls stability and speed", "Convex + smooth gives an O(1/k) rate"]),
]

doc = pymupdf.open()
for title, bullets in SLIDES:
    page = doc.new_page(width=960, height=540)
    page.insert_text((60, 90), title, fontsize=36, fontname="tiro")
    for i, bullet in enumerate(bullets):
        page.insert_htmlbox(pymupdf.Rect(80, 140 + 56 * i, 900, 195 + 56 * i), f"<div style='font-size:24px'>&bull; {bullet}</div>")
doc.save(sys.argv[1])
