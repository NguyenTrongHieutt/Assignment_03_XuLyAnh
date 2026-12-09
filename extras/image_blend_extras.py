"""
Extra analysis for the Section 3 report (Image Pyramids). Not part of the starter code.
Run from any folder:  python extras/image_blend_extras.py

Seam analysis: zoomed crops of the direct cut-and-paste and the 6-level pyramid
    blend around the seam (extras/figures/seam_zoom.png).
Pyramid depth: blends with levels = 1, 2 and 6, full view and seam zoom
    (extras/figures/pyramid_depth.png), plus numbers for each depth.

Only reads code_starter/image_blend.py and data/; writes only inside extras/.
"""
import os
import sys

import cv2
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.dont_write_bytecode = True  # keep code_starter/ free of __pycache__
sys.path.insert(0, os.path.join(ROOT, 'code_starter'))
from image_blend import (generate_gaussian_pyramid, generate_laplacian_pyramid,
                         collapse_pyramid, blend_pyramids)

FIG_DIR = os.path.join(HERE, 'figures')
SIZE, SEAM = 512, 256          # same as run_pyramid_blending
ZOOM_X = (SEAM - 64, SEAM + 64)  # 128 px wide window centred on the seam
TOL = 5 / 255                  # a column counts as "mixed" above this mean change


def load(name):
    img = cv2.imread(os.path.join(ROOT, 'data', 'part_2', name))
    return cv2.resize(img, (SIZE, SIZE)).astype(np.float32) / 255.0


def pyramid_blend(A, B, mask, levels):
    """Same pipeline as run_pyramid_blending, for any number of levels."""
    gp_A = generate_gaussian_pyramid(A, levels)
    gp_B = generate_gaussian_pyramid(B, levels)
    gp_M = generate_gaussian_pyramid(mask, levels)
    lp_A = generate_laplacian_pyramid(gp_A)
    lp_B = generate_laplacian_pyramid(gp_B)
    return np.clip(collapse_pyramid(blend_pyramids(lp_A, lp_B, gp_M)), 0, 1)


def fruit_rows(A, B):
    """Rows where both fruits cover the seam (saturated, non-background pixels)."""
    def saturated(img, x):
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        return hsv[:, x, 1] > 0.25
    rows = np.where(saturated(A, SEAM - 1) & saturated(B, SEAM))[0]
    return rows.min(), rows.max()


def seam_numbers(result, A, B, r0, r1):
    """Jump across the seam (8-bit units) and width of the zone that differs from the sources."""
    band = slice(r0, r1 + 1)
    jump = 255 * np.abs(result[band, SEAM] - result[band, SEAM - 1]).mean()
    source = np.concatenate([A[:, :SEAM], B[:, SEAM:]], axis=1)  # = direct cut-and-paste
    per_col = np.abs(result[band] - source[band]).mean(axis=(0, 2))
    mixed = np.where(per_col > TOL)[0]
    width = 0 if mixed.size == 0 else mixed.max() - mixed.min() + 1
    return jump, width


def crop(img, r0, r1):
    y0 = (r0 + r1) // 2 - 64
    return img[y0:y0 + 128, ZOOM_X[0]:ZOOM_X[1]]


def rgb(img):
    return cv2.cvtColor(img.astype(np.float32), cv2.COLOR_BGR2RGB)


if __name__ == "__main__":
    A, B = load('apple.png'), load('orange.png')
    mask = np.zeros_like(A, dtype=np.float32)
    mask[:, :SEAM, :] = 1.0

    # Sanity check: collapsing an unmodified Laplacian pyramid gives the image back
    rec = collapse_pyramid(generate_laplacian_pyramid(generate_gaussian_pyramid(A, 6)))
    print(f"Reconstruction max error (6 levels): {np.abs(rec - A).max():.2e}")

    r0, r1 = fruit_rows(A, B)
    print(f"Fruit rows at the seam: {r0}..{r1}")
    natural = 255 * np.abs(A[r0:r1 + 1, SEAM] - A[r0:r1 + 1, SEAM - 1]).mean()
    print(f"Natural column-to-column change inside the apple at x={SEAM}: {natural:.1f}")

    direct = A * mask + B * (1 - mask)
    results = {'direct': direct}
    for levels in (1, 2, 3, 4, 5, 6, 7, 8):
        results[levels] = pyramid_blend(A, B, mask, levels)
    for key, res in results.items():
        jump, width = seam_numbers(res, A, B, r0, r1)
        name = 'Direct cut-and-paste' if key == 'direct' else f'levels = {key}'
        print(f"{name:22s} seam jump {jump:5.1f}  mixed width {width:3d}px")

    os.makedirs(FIG_DIR, exist_ok=True)

    # Seam analysis: direct vs 6-level pyramid, zoomed
    fig, axes = plt.subplots(1, 2, figsize=(8, 4.2))
    for ax, (title, res) in zip(axes, [('Direct cut-and-paste', direct),
                                       ('Pyramid blending (6 levels)', results[6])]):
        ax.imshow(rgb(crop(res, r0, r1)), interpolation='nearest')
        # Mark the seam with ticks outside the image so nothing is drawn over the pixels
        ax.set_xticks([SEAM - ZOOM_X[0] - 0.5])
        ax.set_xticklabels(['seam'])
        ax.tick_params(axis='x', top=True, bottom=True, direction='out', length=8, width=1.5)
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.set_title(title, pad=16)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, 'seam_zoom.png'), dpi=150, bbox_inches='tight', pad_inches=0.1)
    plt.close(fig)

    # Pyramid depth: levels = 1, 2, 6, full view and seam zoom
    fig, axes = plt.subplots(2, 3, figsize=(10.5, 7.2))
    for col, levels in enumerate((1, 2, 6)):
        axes[0, col].imshow(rgb(results[levels]))
        axes[0, col].set_title(f'levels = {levels}')
        axes[1, col].imshow(rgb(crop(results[levels], r0, r1)), interpolation='nearest')
        axes[1, col].set_title(f'levels = {levels}, seam zoom')
        for ax in axes[:, col]:
            ax.axis('off')
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, 'pyramid_depth.png'), dpi=150)
    plt.close(fig)
    print(f"Saved figures to {FIG_DIR}")
