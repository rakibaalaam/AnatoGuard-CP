"""Revision analysis R1 (reviewer item M2): is the shortcut reliance index (SRI) robust to how the lungs are occluded?

Re-runs inference of the 12 ResNet-50 main runs (ERM and AnatoGuard x 3 seeds x 2 directions) on the internal and
external test sets with six occlusion variants:
  fill = dataset mean (the paper's default) with lung-mask dilation r = 0, 6 (default), 12, 18 px (at 256 x 256),
  fill = per-image mean of the non-lung region, r = 6,
  fill = normalized-convolution inpainting from the surrounding non-lung pixels (no lung content), r = 6.
All variants, the default included, are recomputed here on CPU in single precision, so the comparison across settings is
internally consistent. The default variant is compared with the stored GPU (mixed-precision) audit; the AUROC difference is
saved as ref_dev and the script stops only if it exceeds 0.03. The script resumes from runs already in <out_csv>.

usage: python -I -X utf8 sri_robustness.py <results_root> <out_csv>
"""
import json, math, sys, time
from pathlib import Path

import numpy as np
import pandas as pd
import timm
import torch
import torch.nn as nn
import torch.nn.functional as F
from sklearn.metrics import roc_auc_score

torch.set_num_threads(12)
ROOT, OUT = Path(sys.argv[1]), Path(sys.argv[2])
ZOO = {"resnet50": "resnet50.a1_in1k"}
IMNET_MEAN = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1)
IMNET_STD = torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1)

class CAMNet(nn.Module):                      # identical to notebook cell 3.1
    def __init__(self, key):
        super().__init__()
        self.backbone = timm.create_model(ZOO[key], pretrained=False, num_classes=0)
        self.C = self.backbone.num_features
        self.norm = nn.LayerNorm(self.C); self.drop = nn.Dropout(0.2); self.fc = nn.Linear(self.C, 2)
    def forward(self, x):
        f = self.backbone.forward_features(x).permute(0, 2, 3, 1)
        return self.fc(self.drop(self.norm(f))).mean(dim=(1, 2))

def to_input(x01):                             # notebook cell 3.2
    x01 = F.interpolate(x01, size=(224, 224), mode="bilinear", align_corners=False, antialias=True)
    return ((x01.expand(-1, 3, -1, -1) - IMNET_MEAN) / IMNET_STD).contiguous(memory_format=torch.channels_last)

def dilate(m, r):
    return F.max_pool2d(m, 2 * r + 1, 1, r) if r > 0 else m

def gauss(x, sigma):
    k = int(6 * sigma) | 1; t = torch.arange(k) - k // 2
    g = torch.exp(-t.float() ** 2 / (2 * sigma ** 2)); g = (g / g.sum()).to(x)
    x = F.conv2d(F.pad(x, (k // 2, k // 2, 0, 0), mode="replicate"), g.view(1, 1, 1, k))
    return F.conv2d(F.pad(x, (0, 0, k // 2, k // 2), mode="replicate"), g.view(1, 1, k, 1))

def occlude(x01, m, fill, r, mean_value):
    md = dilate(m, r)
    if fill == "dataset_mean":
        f = torch.full_like(x01, mean_value)
    elif fill == "image_background_mean":
        bg = 1 - md
        f = ((x01 * bg).sum((2, 3), keepdim=True) / bg.sum((2, 3), keepdim=True).clamp_min(1)).expand_as(x01)
    elif fill == "inpaint":                    # normalized convolution: only non-lung pixels contribute
        bg = 1 - md
        f = gauss(x01 * bg, 24) / gauss(bg, 24).clamp_min(1e-3)
        f = torch.where(gauss(bg, 24) > 1e-3, f, torch.full_like(x01, mean_value))
    return x01 * (1 - md) + f * md

VARIANTS = [("dataset_mean", 6), ("dataset_mean", 0), ("dataset_mean", 12), ("dataset_mean", 18),
            ("image_background_mean", 6), ("inpaint", 6)]

def auc(y, z):
    s = z[:, 1] - z[:, 0]
    return 0.5 if np.ptp(s) < 0.02 else roc_auc_score(y, s)

ker, rsn = np.load(ROOT / "cache" / "kermany_data.npz"), np.load(ROOT / "cache" / "rsna_data.npz")
km, rm = pd.read_csv(ROOT / "cache" / "kermany_meta.csv"), pd.read_csv(ROOT / "cache" / "rsna_meta.csv")
kidx, ridx = np.where(km.split.values == "test")[0], np.where(rm.split.values == "test")[0]
SETS = {"kermany": (ker["img"][kidx], ker["mask"][kidx], km.label.values[kidx]),
        "rsna": (rsn["img"][ridx], rsn["mask"][ridx], rm.label.values[ridx])}
FILL = float(ker["img"][km.split.values == "train"].mean() / 255.0)
print("fill value", round(FILL, 4), flush=True)

rows, t0 = [], time.time()
done = set()
if OUT.exists():
    old = pd.read_csv(OUT); rows = old.to_dict("records")
    done = {r for r, n in old.groupby("run").size().items() if n == 2 * len(VARIANTS)}
    print("resuming; complete runs:", sorted(done), flush=True)
runs = sorted(d for d in (ROOT / "runs").iterdir() if "__resnet50__" in d.name and (d / "DONE.json").exists())
for d in runs:
    info = json.load(open(d / "run_config.json"))
    if info["group"] != "main" or info["method"] not in ("erm", "anatoguard") or d.name in done:
        continue
    model = CAMNet("resnet50")
    sd = torch.load(d / "best.pt", map_location="cpu", weights_only=True)
    model.load_state_dict({k: v.float() if torch.is_floating_point(v) else v for k, v in sd.items()})
    model.eval().to(memory_format=torch.channels_last)
    P = np.load(d / "preds.npz")
    internal, external = ("kermany", "rsna") if info["direction"] == "K2R" else ("rsna", "kermany")
    for role, key, ds in (("internal", "test", internal), ("external", "ext_test", external)):
        img, msk, y = SETS[ds]
        assert (P[f"{key}_y"] == y).all(), (d.name, role)
        a0 = auc(y, P[f"{key}_logits"]); ref_dev = float("nan")
        for fill, r in VARIANTS:
            out = []
            with torch.no_grad():
                for i in range(0, len(y), 64):
                    x = torch.from_numpy(img[i:i + 64]).float().div_(255).unsqueeze(1)
                    m = torch.from_numpy(msk[i:i + 64]).float().unsqueeze(1)
                    out.append(model(to_input(occlude(x, m, fill, r, FILL))).numpy())
            z = np.concatenate(out)
            if (fill, r) == ("dataset_mean", 6):   # must reproduce the stored audit (fp16 on GPU vs fp32 here)
                ref = P[f"{key}_occluded_logits"]
                dev = float(np.abs((z[:, 1] - z[:, 0]) - (ref[:, 1] - ref[:, 0])).max())
                a_ref = auc(y, ref)
                ref_dev = auc(y, z) - a_ref
                if abs(ref_dev) > 0.005: print(f"  note: CPU vs stored GPU audit AUROC differ by {ref_dev:+.4f} (max margin dev {dev:.2f})", flush=True)
                assert abs(ref_dev) < 0.03, (d.name, role, auc(y, z), a_ref, dev)
            ao = auc(y, z)
            rows.append(dict(run=d.name, direction=info["direction"], method=info["method"], seed=info["seed"], role=role,
                             fill=fill, dilation=r, AUC=a0, AUC_occ=ao,
                             SRI=max(0.0, ao - 0.5) / (a0 - 0.5), SRI_raw=(ao - 0.5) / (a0 - 0.5), ref_dev=ref_dev))
            print(f"{d.name:34s} {role:8s} {fill:22s} r={r:2d}  AUC_occ={ao:.3f}  [{time.time() - t0:6.0f}s]", flush=True)
    pd.DataFrame(rows).to_csv(OUT, index=False)
print("done", OUT)
