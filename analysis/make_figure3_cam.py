"""Figure 3 (class-evidence maps), recomputed from the saved checkpoints and redrawn (version 7).

Cases. RandomState(7) draws three Kermany test positives (internal; the notebook's draw) and then three RSNA test
opacities detected by both models at their operating threshold (external). External case 3 is then replaced by a case
selected by hand (HAND_PICKED below); see the selection block. Version 7 drops the asterisk: the caption no longer
claims the external cases are random, calls them cases detected by both models and gives the pointing-game rate over
the whole external test set (Table 4).

Maps. CAMNet's logit difference is the mean over the 7 x 7 grid of the class-evidence map e = z_positive - z_normal, so
the map is an exact decomposition of the decision. The script checks this (grid mean = logit difference) and checks that
the recomputed logits equal the logits stored in preds.npz (fp16 on the GPU against fp32 on the CPU).

Display (version 6) restores the look of the notebook's Fig11: the positive part of e, upsampled bilinearly and scaled
to its own maximum (the notebook's _cam), drawn with the jet colormap at alpha 0.42, white lung contour, red RSNA boxes.
Positive-only, per-image scaling shows nothing useful for a case the model calls normal (versions 3-4 history in the
revision response), so this look is only used now that every case shown is detected by both models.

usage: python -I -X utf8 make_figure3_cam.py <results_root> <out_dir>
"""
import json, sys
from pathlib import Path

import numpy as np
import pandas as pd
import timm
import torch
import torch.nn as nn
import torch.nn.functional as F
from scipy.optimize import minimize_scalar
from sklearn.metrics import roc_curve

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT, OUT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
RUN = {m: ROOT / "runs" / f"K2R__resnet50__{m}__s42" for m in ("erm", "anatoguard")}
MEAN = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1)
STD = torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1)


class CAMNet(nn.Module):                      # same layers and names as the notebook's CAMNet
    def __init__(self):
        super().__init__()
        self.backbone = timm.create_model("resnet50.a1_in1k", pretrained=False, num_classes=0)
        self.C = self.backbone.num_features
        self.norm = nn.LayerNorm(self.C); self.drop = nn.Dropout(0.2); self.fc = nn.Linear(self.C, 2)

    def forward(self, x):
        f = self.norm(self.backbone.forward_features(x).permute(0, 2, 3, 1))
        z = self.fc(self.drop(f))
        return z.mean(dim=(1, 2)), z.permute(0, 3, 1, 2)


def load(path):
    m = CAMNet()
    sd = torch.load(path, map_location="cpu", weights_only=True)
    m.load_state_dict({k: v.float() if torch.is_floating_point(v) else v for k, v in sd.items()})
    return m.eval()


def to_input(img_u8):
    x = torch.from_numpy(img_u8[None, None]).float() / 255
    x = F.interpolate(x, size=(224, 224), mode="bilinear", align_corners=False, antialias=True).expand(-1, 3, -1, -1)
    return (x - MEAN) / STD


def temperature(z, y):
    nll = lambda lt: float(F.cross_entropy(torch.tensor(z) / np.exp(lt), torch.tensor(y)))
    return float(np.exp(minimize_scalar(nll, bounds=(-3, 3), method="bounded").x))


km, rm = pd.read_csv(ROOT / "cache" / "kermany_meta.csv"), pd.read_csv(ROOT / "cache" / "rsna_meta.csv")
KER = np.load(ROOT / "cache" / "kermany_data.npz", allow_pickle=False)
RSN = np.load(ROOT / "cache" / "rsna_data.npz", allow_pickle=False)
kimg, kmask = KER["img"], KER["mask"]; rimg, rmask, rbox = RSN["img"], RSN["mask"], RSN["box"]

preds = {m: np.load(RUN[m] / "preds.npz", allow_pickle=False) for m in RUN}
T = {m: temperature(preds[m]["val_logits"], preds[m]["val_y"]) for m in RUN}
k_test = np.where(km.split.values == "test")[0]; r_test = np.where(rm.split.values == "test")[0]


def youden(y, p):                              # operating point of Supplementary Table S17 (patient_level_stats.py)
    fpr, tpr, thr = roc_curve(y, p); return float(np.clip(thr[np.argmax(tpr - fpr)], 1e-6, 1 - 1e-6))


def p_scaled(m, key):
    z = torch.tensor(preds[m][f"{key}_logits"], dtype=torch.float64) / T[m]
    return torch.softmax(z, 1)[:, 1].numpy()


# Case selection (version 5). Internal: the notebook's draw from all Kermany test positives (RandomState(7), kept, so the
# internal cases and their visible mask error are unchanged). External: three cases drawn at random, with the same
# generator, from the RSNA test opacities that BOTH models detect at their operating threshold (Youden point of the
# temperature-scaled source-validation probabilities). The seed was fixed before the draw; cases are not chosen by the
# look of their maps. Version 4 drew the external cases from all opacities, and two of the three were missed.
thr = {m: youden(preds[m]["val_y"].astype(int), p_scaled(m, "val")) for m in RUN}
y_ext = preds["erm"]["ext_test_y"].astype(int)
assert (y_ext == rm.label.values[r_test]).all() and (y_ext == preds["anatoguard"]["ext_test_y"]).all()
detected = np.logical_and.reduce([p_scaled(m, "ext_test") >= thr[m] for m in RUN]) & (y_ext == 1)
print(f"RSNA test opacities: {int((y_ext == 1).sum())}; detected by both models: {int(detected.sum())}; "
      + ", ".join(f"{m} missed {int(((p_scaled(m, 'ext_test') < thr[m]) & (y_ext == 1)).sum())}" for m in RUN)
      + f"; thresholds {', '.join(f'{m} {t:.3f}' for m, t in thr.items())}")
rng = np.random.RandomState(7)
ki = rng.choice(np.where((km.split == "test") & (km.label == 1))[0], 3, replace=False)
ri = rng.choice(r_test[detected], 3, replace=False)
# Hand selection (version 6, at the authors' request): external case 3 is replaced by an illustrative case. Among the
# detected opacities whose AnatoGuard map peak lies in a radiologist box (the notebook's per-image pointing game,
# ext_test_pg), the cases were ranked by energy in the box divided by the box's share of the image, and this one was
# chosen by eye from the top eight (single focal AnatoGuard map in the box, both models confident). It is NOT a random
# case, so the caption must not call the external cases random.
HAND_PICKED = 4817                                 # row index in rsna_meta.csv
kpos = int(np.where(r_test == HAND_PICKED)[0][0])
assert detected[kpos] and preds["anatoguard"]["ext_test_pg"][kpos] == 1
ri = np.r_[ri[:2], HAND_PICKED]
cases = [("int", i) for i in ki] + [("ext", i) for i in ri]

models = {m: load(RUN[m] / "best.pt") for m in RUN}

rows, maps = [], {}
with torch.no_grad():
    for m, model in models.items():
        for j, (where, i) in enumerate(cases):
            img, msk = (kimg[i], kmask[i]) if where == "int" else (rimg[i], rmask[i])
            logit, z = model(to_input(img))
            grid = (z[0, 1] - z[0, 0]).numpy()                                   # 7 x 7 class evidence
            lg = logit[0].numpy(); dl = float(lg[1] - lg[0])
            assert abs(grid.mean() - dl) < 1e-3, "evidence map does not average to the logit difference"
            up = F.interpolate(torch.from_numpy(grid)[None, None], size=img.shape, mode="bilinear",
                               align_corners=False)[0, 0].numpy()
            pos_map = np.clip(up, 0, None); maps[(m, j)] = pos_map / (pos_map.max() + 1e-8)   # the notebook's _cam
            stored = preds[m]["test_logits" if where == "int" else "ext_test_logits"]
            pos = int(np.where((k_test if where == "int" else r_test) == i)[0][0])
            p = float(torch.softmax(torch.tensor(lg) / T[m], 0)[1])
            ep, en = np.clip(up, 0, None), np.clip(-up, 0, None)
            rows.append(dict(method=m, col=j + 1, set=where, row_index=int(i),
                             image_id=(km.file[i] if where == "int" else rm.patientId[i]),
                             view=("" if where == "int" else rm.view[i]),
                             logit_max_abs_diff_vs_preds=float(np.abs(lg - stored[pos]).max()),
                             logit_max_abs_stored=float(np.abs(stored[pos]).max()),
                             logit_difference=round(dl, 3), prob_temperature_scaled=round(p, 3),
                             positive_evidence_share=round(float(ep.sum() / (ep.sum() + en.sum())), 3),
                             share_of_positive_evidence_inside_lung=round(float((ep * msk).sum() / (ep.sum() + 1e-8)), 3),
                             share_of_negative_evidence_inside_lung=round(float((en * msk).sum() / (en.sum() + 1e-8)), 3),
                             max_abs_evidence=round(float(np.abs(grid).max()), 2)))
R = pd.DataFrame(rows); R.to_csv(OUT / "figure3_cases.csv", index=False)
print(R.drop(columns=["image_id", "row_index"]).to_string(index=False)); print("temperatures:", {k: round(v, 3) for k, v in T.items()})
# Colab stored fp16-autocast GPU logits; this CPU pass is fp32. Rounding grows with the logit size, so the tolerance is
# 0.1 + 1% of |logit| (on 60 random RSNA test images the largest difference was 0.087).
tol = 0.1 + 0.01 * R.logit_max_abs_stored
assert (R.logit_max_abs_diff_vs_preds < tol).all(), "recomputed logits do not match preds.npz"
R = R.drop(columns="logit_max_abs_stored"); R.to_csv(OUT / "figure3_cases.csv", index=False)

# ------------------------------------------------------------------ drawing (the notebook's Fig11 look)
W = 6.2                                        # placed width in the manuscript (inches), so font sizes print as set
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7.5})
L, Rt, WS, HS = 0.05, 0.995, 0.04, 0.04
pw = (Rt - L) * W / (6 + 5 * WS)                # panel side (inches); figure height makes the panels square
top_in, bot_in = 0.34, 0.01                     # room for the two-line column titles
H = top_in + bot_in + pw * (2 + HS)
fig = plt.figure(figsize=(W, H))
gs = fig.add_gridspec(2, 6, left=L, right=Rt, top=1 - top_in / H, bottom=bot_in / H, wspace=WS, hspace=HS)
for r, m in enumerate(("erm", "anatoguard")):
    for j, (where, i) in enumerate(cases):
        img, msk = (kimg[i], kmask[i]) if where == "int" else (rimg[i], rmask[i])
        ax = fig.add_subplot(gs[r, j]); ax.imshow(img, cmap="gray", vmin=0, vmax=255)
        ax.imshow(maps[(m, j)], cmap="jet", alpha=0.42, vmin=0, vmax=1)
        ax.contour(msk, levels=[0.5], colors=["white"], linewidths=0.4)   # the notebook figure was drawn 2.1x larger
        if where == "ext" and rbox[i].any():
            ax.contour(rbox[i], levels=[0.5], colors=["#FF3B30"], linewidths=0.65)
        ax.axis("off")
        if r == 0:
            t = "Internal\npneumonia" if where == "int" else "External\nopacity"
            ax.set_title(t, fontsize=7, linespacing=1.1, pad=3)
        if j == 0:
            ax.text(-0.06, 0.5, "ERM" if m == "erm" else "AnatoGuard", transform=ax.transAxes, rotation=90,
                    ha="right", va="center", fontsize=7.5, fontweight="bold")
stem = "Figure3_cam_gallery_v7"
for ext in ("png", "pdf", "tif"):
    kw = dict(dpi=600) if ext != "pdf" else {}
    if ext == "tif":
        kw["pil_kwargs"] = {"compression": "tiff_lzw"}
    fig.savefig(OUT / f"{stem}.{ext}", bbox_inches="tight", pad_inches=0.02, **kw)
json.dump(dict(temperatures=T, cases=rows), open(OUT / "figure3_cases.json", "w"), indent=1, default=str)
print("saved", stem)
