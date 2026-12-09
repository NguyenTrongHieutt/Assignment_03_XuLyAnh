"""
Extra analysis for the Section 4 report (Fourier Transform and Hybrid Images). Not part of the starter code.
Run from any folder:  python extras/hybrid_image_extras.py

Spectrum: code_starter/figures/fourier_analysis.png (run code_starter/hybrid_image.py first)
    with frames on the central +-64 cycles/image of its spectra, enlarged views of those
    regions with the two half-gain cutoffs, and the mean spectrum difference of the hybrid
    in rings of radius (extras/figures/fourier_analysis_annotated.png).
Parameter tuning: the chosen sigmas next to two poorly chosen pairs, seen up close and
    from far away (extras/figures/sigma_tuning.png), plus the filter numbers for each pair.

Only reads code_starter/ and data/; writes only inside extras/.
"""
import os
import sys

import cv2
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, ConnectionPatch

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.dont_write_bytecode = True  # keep code_starter/ free of __pycache__
sys.path.insert(0, os.path.join(ROOT, 'code_starter'))
from hybrid_image import load_image, create_hybrid_image

FIG_DIR = os.path.join(HERE, 'figures')
SIGMA_LOW, SIGMA_HIGH = 15, 20          # values used in hybrid_image.py
PAIRS = [(SIGMA_LOW, SIGMA_HIGH, 'chosen'),
         (60, SIGMA_HIGH, 'low-pass too wide'),
         (SIGMA_LOW, 4, 'high-pass too wide')]
HALF = np.sqrt(2 * np.log(2))           # exp(-D^2 / 2 sigma^2) = 1/2 at D = HALF * sigma
ZOOM = 64                               # half width of the spectrum zoom, cycles/image
FAR = 64                                # "far" view: image shrunk to FAR x FAR px
DETAIL = (slice(320, 704), slice(130, 514))  # left eye and nose, 384 x 384 px


def log_spectrum(img):
    """Same quantity as plot_spectrum in hybrid_image.py."""
    return np.log(np.abs(np.fft.fftshift(np.fft.fft2(img))) + 1)


def far_view(img):
    small = cv2.resize(img, (FAR, FAR), interpolation=cv2.INTER_AREA)
    big = cv2.resize(small, img.shape[::-1], interpolation=cv2.INTER_CUBIC)
    return np.clip(big, 0, 1)


def filter_numbers(sl, sh):
    f_low, f_high = HALF * sl, HALF * sh
    lpf_at_high = np.exp(-f_high**2 / (2 * sl**2))
    hpf_at_low = 1 - np.exp(-f_low**2 / (2 * sh**2))
    return f_low, f_high, lpf_at_high, hpf_at_low


if __name__ == "__main__":
    os.makedirs(FIG_DIR, exist_ok=True)
    A = load_image(os.path.join(ROOT, 'data', 'part_3', 'low_freq.png'))
    B = load_image(os.path.join(ROOT, 'data', 'part_3', 'high_freq.png'))
    N = A.shape[0]

    # ---- numbers -------------------------------------------------------------
    print(f"image size {A.shape}, 1 DFT sample = 1 cycle/image")
    print("sigma_low sigma_high | cutoff_low cutoff_high (c/i, gain 1/2) | LPF gain at cutoff_high | HPF gain at cutoff_low")
    for sl, sh, name in PAIRS:
        fl, fh, g1, g2 = filter_numbers(sl, sh)
        print(f"{sl:9d} {sh:10d} | {fl:10.1f} {fh:11.1f} | {g1:23.2f} | {g2:22.2f}   ({name})")
    f = np.linspace(0, 60, 6001)
    total = np.exp(-f**2 / (2 * SIGMA_LOW**2)) + 1 - np.exp(-f**2 / (2 * SIGMA_HIGH**2))
    print(f"chosen pair: LPF + HPF gain has its minimum {total.min():.2f} at {f[total.argmin()]:.1f} c/i")

    # ---- fourier_analysis_annotated.png ----------------------------------------
    # Base: code_starter/figures/fourier_analysis.png exactly as hybrid_image.py saves it.
    # Added: white frames on the central +-ZOOM c/i of its three spectra, enlarged views of
    # those regions (same quantity, colormap and color range as plot_spectrum), the half-gain
    # circles, and the mean spectrum differences of the hybrid in rings of radius.
    fa_path = os.path.join(ROOT, 'code_starter', 'figures', 'fourier_analysis.png')
    fa = cv2.imread(fa_path)
    if fa is None:
        raise FileNotFoundError(f"{fa_path} not found: run code_starter/hybrid_image.py first")
    fa = cv2.cvtColor(fa, cv2.COLOR_BGR2RGB)
    H, W = fa.shape[:2]

    # locate the three spectrum panels (bottom row): dense non-white blocks
    nonwhite = np.abs(fa.astype(int) - 255).sum(axis=2) > 30
    rows = np.where(nonwhite[H // 2:].sum(axis=1) > W // 2)[0] + H // 2
    cols = np.where(nonwhite[rows.min():rows.max() + 1].sum(axis=0) > (rows.max() - rows.min()) // 2)[0]
    runs = np.split(cols, np.where(np.diff(cols) > 1)[0] + 1)
    assert len(runs) == 3, f"expected 3 spectrum panels, found {len(runs)}"
    panels = [(r.min(), rows.min(), r.max() - r.min() + 1, rows.max() - rows.min() + 1) for r in runs]
    print("spectrum panels in fourier_analysis.png (x, y, w, h px):", panels)

    hybrid, _, _ = create_hybrid_image(A, B, SIGMA_LOW, SIGMA_HIGH)   # what fourier_analysis.png plots
    specs = [log_spectrum(A), log_spectrum(B), log_spectrum(hybrid)]
    c = N // 2
    yy, xx = np.mgrid[:N, :N]
    radius = np.hypot(xx - c, yy - c)
    rings = [(0, 5), (5, 10), (10, 20), (20, 40), (40, 60), (60, 100), (100, N // 2)]
    diff = {}
    print("ring (c/i) | mean |log spectrum difference| of the hybrid: vs A, vs B")
    for lo, hi in rings:
        m = (radius >= lo) & (radius < hi)
        diff[lo, hi] = (np.abs(specs[2] - specs[0])[m].mean(), np.abs(specs[2] - specs[1])[m].mean())
        print(f"{lo:4d}-{hi:<4d}   | {diff[lo, hi][0]:.2f}  {diff[lo, hi][1]:.2f}")
    low_rings = [k for k in rings if k[1] <= 10]
    high_rings = [k for k in rings if k[0] >= 40]
    rng = lambda keys, i: f"{min(diff[k][i] for k in keys):.2f} to {max(diff[k][i] for k in keys):.2f}"

    plt.rcParams['font.size'] = 15
    dpi = 100
    zoom_px = 230                                  # side of an enlarged panel, in figure pixels
    gap_top, gap_bot = 60, 165                     # room for the connectors / for labels, legend, table
    fig_h = H + gap_top + zoom_px + gap_bot
    fig = plt.figure(figsize=(W / dpi, fig_h / dpi), dpi=dpi)
    top = fig.add_axes((0, (fig_h - H) / fig_h, 1, H / fig_h))
    top.imshow(fa)
    top.set_axis_off()
    zooms = []
    for j, ((x0, y0, w, h), s) in enumerate(zip(panels, specs)):
        cx, cy = x0 + (c + 0.5) * w / N, y0 + (c + 0.5) * h / N
        half_w, half_h = ZOOM * w / N, ZOOM * h / N
        top.add_patch(plt.Rectangle((cx - half_w, cy - half_h), 2 * half_w, 2 * half_h,
                                    fill=False, ec='white', lw=1.5))
        zx = (cx - zoom_px / 2) / W
        zy = (gap_bot) / fig_h
        ax = fig.add_axes((zx, zy, zoom_px / W, zoom_px / fig_h))
        ax.imshow(s[c - ZOOM:c + ZOOM, c - ZOOM:c + ZOOM], cmap='inferno', vmin=s.min(), vmax=s.max(),
                  extent=(-ZOOM, ZOOM, ZOOM, -ZOOM))
        ax.add_patch(Circle((0, 0), HALF * SIGMA_LOW, fill=False, ec='cyan', ls='--', lw=1.5))
        ax.add_patch(Circle((0, 0), HALF * SIGMA_HIGH, fill=False, ec='lime', ls='--', lw=1.5))
        ax.set_xticks([-50, 0, 50]); ax.set_yticks([-50, 0, 50])
        ax.set_xlabel('u (cycles/image)')
        for (px, py), (qx, qy) in [((cx - half_w, cy + half_h), (-ZOOM, -ZOOM)),
                                   ((cx + half_w, cy + half_h), (ZOOM, -ZOOM))]:
            fig.add_artist(ConnectionPatch((px, py), (qx, qy), coordsA=top.transData, coordsB=ax.transData,
                                           color='gray', lw=1, ls='--'))
        zooms.append(ax)
    zooms[0].set_ylabel('v (cycles/image)')
    zooms[1].plot([], [], c='cyan', ls='--', label=f'low-pass gain 1/2 ({HALF * SIGMA_LOW:.1f} c/i)')
    zooms[1].plot([], [], c='lime', ls='--', label=f'high-pass gain 1/2 ({HALF * SIGMA_HIGH:.1f} c/i)')
    fig.legend(*zooms[1].get_legend_handles_labels(), loc='lower left', bbox_to_anchor=(0.02, 8 / fig_h),
               ncol=1, frameon=False)
    table_ax = fig.add_axes((0.40, 6 / fig_h, 0.58, 95 / fig_h))
    table_ax.set_axis_off()
    tab = table_ax.table(cellText=[['hybrid vs A', rng(low_rings, 0), rng(high_rings, 0)],
                                   ['hybrid vs B', rng(low_rings, 1), rng(high_rings, 1)]],
                         colLabels=['mean |log difference|', 'up to 10 c/i', 'beyond 40 c/i'],
                         colWidths=[0.40, 0.30, 0.30], bbox=(0, 0, 1, 1), cellLoc='center')
    tab.auto_set_font_size(False)
    tab.set_fontsize(15)
    plt.savefig(os.path.join(FIG_DIR, 'fourier_analysis_annotated.png'), dpi=dpi)
    plt.close(fig)

    # ---- sigma_tuning.png ------------------------------------------------------
    fig, axes = plt.subplots(len(PAIRS), 3, figsize=(10.5, 3.6 * len(PAIRS)))
    for row, (sl, sh, name) in zip(axes, PAIRS):
        h, _, _ = create_hybrid_image(A, B, sl, sh)
        h = np.clip(h, 0, 1)                       # as save_image does
        views = [h, h[DETAIL], far_view(h)]
        for ax, v in zip(row, views):
            ax.imshow(v, cmap='gray', vmin=0, vmax=1)
            ax.set_xticks([]); ax.set_yticks([])
        row[0].set_ylabel(f'$\\sigma_{{low}}={sl}$, $\\sigma_{{high}}={sh}$\n({name})', fontsize=16)
    for ax, t in zip(axes[0], ['Near: full image', 'Near: detail', f'Far: shrunk to {FAR} px']):
        ax.set_title(t, fontsize=16)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, 'sigma_tuning.png'), dpi=100)
    plt.close(fig)
    print("saved fourier_analysis_annotated.png and sigma_tuning.png in", FIG_DIR)
