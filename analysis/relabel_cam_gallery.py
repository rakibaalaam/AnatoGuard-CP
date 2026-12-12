"""Revised Figure 3: the class-evidence gallery of the original notebook figure (Figure4_cam_gallery.png), with
column titles corrected (RSNA positives are lung opacity, not pneumonia) and the plain input row dropped, because the
overlays already show the image, the lung contour and the radiologist boxes. Only labels and layout change.
usage: python -I -X utf8 relabel_cam_gallery.py [source_png] [out_dir]
  defaults: ../figures/Figure4_cam_gallery.png and ../figures/rev (manuscript layout); in the repository use
  results/figures/Fig11_CAM_gallery.png, the same image.
"""
import sys
from pathlib import Path
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

FIG = Path(__file__).resolve().parent.parent / "figures"
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else FIG / "Figure4_cam_gallery.png"
OUTDIR = Path(sys.argv[2]) if len(sys.argv) > 2 else FIG / "rev"
im = np.asarray(Image.open(SRC).convert("RGB")); H, W, _ = im.shape
gray = im.mean(2)
xs = int(W * 0.05)                                     # skip the row-label strip on the left
content = (gray[:, xs:] < 245).mean(1) > 0.5            # rows that belong to an image band
edges = np.flatnonzero(np.diff(content.astype(int)))
bands = [(edges[i] + 1, edges[i + 1] + 1) for i in range(0, len(edges) - 1, 2)]
bands = [b for b in bands if b[1] - b[0] > 200]
assert len(bands) == 3, bands
band = (gray[bands[0][0] + 20: bands[0][0] + 120] < 200).mean(0)
cols = np.where(band > 0.5)[0]; segs = np.split(cols, np.where(np.diff(cols) > 5)[0] + 1)
cents = [int(s.mean()) for s in segs if len(s) > 100]; assert len(cents) == 6
x0 = int(min(s[0] for s in segs if len(s) > 100)) - 4
rows = [im[a - 3:b + 3, x0:] for a, b in bands[1:]]     # ERM row and AnatoGuard row
gap = np.full((14, W - x0, 3), 255, np.uint8)
body = np.concatenate([rows[0], gap, rows[1]], 0); h0 = rows[0].shape[0]
lab_w, pad = 120, 185
w_in = 6.5; h_in = w_in * (body.shape[0] + pad) / (body.shape[1] + lab_w)
fig = plt.figure(figsize=(w_in, h_in)); ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off")
ax.imshow(body, extent=(0, body.shape[1], body.shape[0], 0))
ax.set_xlim(-lab_w, body.shape[1]); ax.set_ylim(body.shape[0], -pad)
for c, t in zip(cents, ["Internal" + chr(10) + "pneumonia"] * 3 + ["External" + chr(10) + "opacity"] * 3):
    ax.text(c - x0, -18, t, ha="center", va="bottom", fontsize=7.6, linespacing=1.1)
for y, t in [(h0 / 2, "ERM"), (h0 + 14 + rows[1].shape[0] / 2, "AnatoGuard")]:
    ax.text(-30, y, t, ha="center", va="center", rotation=90, fontsize=7.6, fontweight="bold")
OUTDIR.mkdir(parents=True, exist_ok=True); out = OUTDIR / "Figure3_cam_gallery_rev"
fig.savefig(f"{out}.png", dpi=300); fig.savefig(f"{out}.pdf", dpi=300); print("saved", round(h_in, 2), "in tall at 6.5 in")
