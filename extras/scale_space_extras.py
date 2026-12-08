"""
Extra analysis for the Section 2 report. Not part of the starter code.
Run from any folder:  python extras/scale_space_extras.py

Q1 (Radius Verification): measures the real size of the dark region under the
    blob center, to compare with the radius drawn by scale_space.py.
Q2 (Normalization Logic): compares the normalized and un-normalized LoG at the
    blob center and saves extras/figures/log_normalization.png.

Only reads code_starter/scale_space.py and data/; writes only inside extras/.
"""
import os
import sys

import cv2
import numpy as np
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.dont_write_bytecode = True  # keep code_starter/ free of __pycache__
sys.path.insert(0, os.path.join(ROOT, 'code_starter'))
from scale_space import (get_blurred_image, compute_derivatives,
                         compute_log_response, compute_doh_response)

IMG_PATH = os.path.join(ROOT, 'data', 'part_1', 'panda.jpg')
FIG_DIR = os.path.join(HERE, 'figures')
SIGMAS = np.arange(2.0, 50.0, 1.0)
# Same coordinates as points_of_interest in scale_space.py
POINTS = {
    'Blob Center': (687, 282),
    'Flat Region': (950, 100),
    'Strong Edge': (620, 193),
}


def sweep(img):
    """Scale sweep that also keeps the LoG without the sigma^2 factor."""
    results = {name: {'LoG': [], 'DoH': [], 'LoG_unnorm': []} for name in POINTS}
    for s in SIGMAS:
        Lxx, Lyy, Lxy = compute_derivatives(get_blurred_image(img, s))
        log_map = compute_log_response(Lxx, Lyy, s)
        doh_map = compute_doh_response(Lxx, Lyy, Lxy, s)
        log_unnorm_map = Lxx + Lyy  # un-normalized LoG
        for name, (x, y) in POINTS.items():
            results[name]['LoG'].append(abs(log_map[y, x]))
            results[name]['DoH'].append(abs(doh_map[y, x]))
            results[name]['LoG_unnorm'].append(abs(log_unnorm_map[y, x]))
    return results


def measure_blob(img, point):
    """Q1: area and center-to-boundary distance of the dark region at point."""
    dark = (img < 0.5).astype(np.uint8)
    _, labels, _, _ = cv2.connectedComponentsWithStats(dark, connectivity=8)
    bx, by = point
    blob_mask = (labels == labels[by, bx]).astype(np.uint8)
    contours, _ = cv2.findContours(blob_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    dist = np.hypot(contours[0][:, 0, 0] - bx, contours[0][:, 0, 1] - by)
    area = int(blob_mask.sum())
    print(f"Blob area: {area}px, equivalent radius: {np.sqrt(area / np.pi):.1f}px, "
          f"center-to-boundary distance: min {dist.min():.1f}, "
          f"mean {dist.mean():.1f}, max {dist.max():.1f}px")


def plot_normalization(results):
    """Q2: normalized vs un-normalized LoG at the blob center, side by side."""
    blob_log = results['Blob Center']['LoG']
    blob_log_unnorm = results['Blob Center']['LoG_unnorm']
    peak_sigma = float(SIGMAS[int(np.argmax(blob_log))])
    unnorm_peak_sigma = float(SIGMAS[int(np.argmax(blob_log_unnorm))])
    print(f"Normalized LoG peak sigma: {peak_sigma} "
          f"(Radius: {int(np.sqrt(2) * peak_sigma)}px)")
    print(f"Un-normalized LoG peak sigma: {unnorm_peak_sigma} "
          f"(Radius: {int(np.sqrt(2) * unnorm_peak_sigma)}px)")

    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    curves = [
        (blob_log, peak_sigma, '#257de0',
         r'Normalized: $\sigma^2 |L_{xx} + L_{yy}|$'),
        (blob_log_unnorm, unnorm_peak_sigma, '#f47230',
         r'Un-normalized: $|L_{xx} + L_{yy}|$'),
    ]
    for ax, (curve, peak, color, title) in zip(axes, curves):
        ax.plot(SIGMAS, curve, color=color, linewidth=2, marker='o', markersize=4)
        ax.axvline(x=peak, color='#666666', linestyle='--', linewidth=1)
        ax.annotate(f'peak at sigma = {peak:g}', xy=(peak, 0.05),
                    xycoords=('data', 'axes fraction'), xytext=(6, 0),
                    textcoords='offset points', color='#191919')
        ax.set_title(f"Blob Center, {title}")
        ax.set_xlabel("Sigma")
        ax.set_ylabel("Response (Abs)")
        ax.grid(True, color='#dddddd')
    plt.tight_layout()
    os.makedirs(FIG_DIR, exist_ok=True)
    out_path = os.path.join(FIG_DIR, 'log_normalization.png')
    plt.savefig(out_path)
    print(f"Saved plots to {out_path}")


if __name__ == "__main__":
    img = cv2.imread(IMG_PATH, cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255.0
    results = sweep(img)
    for name in POINTS:
        print(f"{name}: max |LoG| = {max(results[name]['LoG']):.4g}, "
              f"max |DoH| = {max(results[name]['DoH']):.4g}")
    measure_blob(img, POINTS['Blob Center'])
    plot_normalization(results)
