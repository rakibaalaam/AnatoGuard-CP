"""Redrawn supplementary figures S1, S2, S3, S5, S7, S8 and S10, drawn at their placed width (6.3 in).

The quantities are the ones the study notebook plotted, recomputed from the saved run predictions (read-only):
seed ensembles average the softmax over the three seeds; temperature scaling is fitted per run on its source
validation logits; ECE uses 15 equal-width confidence bins; SRI = max(0, AUROC_lungs-occluded - 0.5) / (AUROC - 0.5).
Every legend sits outside the plotting area, and each figure passes an automatic check that no text box overlaps
another text box or the plotted data before it is saved.

usage: python -I -X utf8 make_supp_figures.py <results_root> <out_dir> [s1 s2 s3 s5 s7 s8 s10]
"""
import json, sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.collections import LineCollection, PathCollection
from matplotlib.legend import Legend
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.text import Text
from scipy.optimize import minimize_scalar
from sklearn.metrics import roc_auc_score, roc_curve

ROOT, OUT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
WHICH = set(sys.argv[3:]) or {"s1", "s2", "s3", "s5", "s7", "s8", "s10"}
HERE = Path(__file__).resolve().parent
CFG = json.load(open(ROOT / "config_snapshot.json"))
BBS, DIRS = CFG["backbones"], CFG["directions"]
W = 6.3                                             # placed width in the supplement (inches)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7, "axes.titlesize": 7.2, "axes.labelsize": 7,
                     "xtick.labelsize": 6.3, "ytick.labelsize": 6.3, "legend.fontsize": 6.5, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
                     "xtick.major.size": 2.5, "ytick.major.size": 2.5, "legend.frameon": False, "pdf.fonttype": 42,
                     "lines.linewidth": 1.0, "axes.titlepad": 4})
COL = {"erm": "#7F7F7F", "lungmask": "#E69F00", "lac": "#56B4E9", "ccbs": "#009E73", "anatoguard": "#0072B2",
       "rrr": "#CC79A7", "erm_vb": "#D55E00", "anatoguard_vb": "#000000"}
NAME = {"erm": "ERM", "lungmask": "Lung-masked input", "lac": "LAC", "ccbs": "CCBS", "anatoguard": "AnatoGuard",
        "rrr": "RRR", "erm_vb": "ERM + view balancing", "anatoguard_vb": "AnatoGuard + view balancing"}
BBL = {"resnet50": "ResNet-50", "densenet121": "DenseNet-121", "efficientnet_b0": "EfficientNet-B0",
       "mobilenetv2": "MobileNetV2", "convnext_tiny": "ConvNeXt-T", "swin_tiny": "Swin-T"}
DLAB = {"K2R": "K2R (Kermany → RSNA)", "R2K": "R2K (RSNA → Kermany)"}
SLAB = {"test": "internal", "ext_test": "external"}
CMP_GROUPS = {"erm": ("main",), "anatoguard": ("main",), "lungmask": ("ablation", "baseline"), "lac": ("ablation",),
              "ccbs": ("ablation",), "rrr": ("comparison",), "erm_vb": ("viewbal",), "anatoguard_vb": ("viewbal",)}
BEST_BB = CFG.get("display_backbone") or "resnet50"
GRID = "#E6E6E6"

# ------------------------------------------------------------------------------------------- run data
RUNS = []
for d in sorted((ROOT / "runs").iterdir()):
    if d.name.startswith("_") or not (d / "DONE.json").exists():
        continue
    RUNS.append((d, json.load(open(d / "run_config.json"))))
_P, _T = {}, {}

def preds(d):
    if d not in _P:
        with np.load(d / "preds.npz", allow_pickle=False) as z:
            _P[d] = {k: z[k] for k in z.files if not k.endswith("_emb")}
    return _P[d]

def runs_of(direction, backbone, method, groups=None):
    groups = groups or CMP_GROUPS.get(method, ("main",))
    return [(d, i) for d, i in RUNS if i["direction"] == direction and i["backbone"] == backbone
            and i["method"] == method and i["group"] in groups]

def softmax(z, T=1.0):
    z = np.asarray(z, np.float64) / T; z = z - z.max(1, keepdims=True); e = np.exp(z); return e / e.sum(1, keepdims=True)

def temperature(d):
    """Per-run temperature: minimiser of the validation NLL over log T, T clamped to [0.05, 20] as in the notebook."""
    if d not in _T:
        P = preds(d); z, y = P["val_logits"].astype(np.float64), P["val_y"].astype(int)
        def nll(lt):
            s = z / np.exp(lt); s = s - s.max(1, keepdims=True)
            return float((np.log(np.exp(s).sum(1)) - s[np.arange(len(y)), y]).mean())
        _T[d] = float(np.exp(minimize_scalar(nll, bounds=(np.log(0.05), np.log(20)), method="bounded",
                                             options={"xatol": 1e-7}).x))
    return _T[d]

def ensemble(direction, backbone, method, key, ts=False, groups=None):
    rs = [(d, i) for d, i in runs_of(direction, backbone, method, groups) if f"{key}_logits" in preds(d)]
    if not rs:
        return None, None
    Pm = np.mean([softmax(preds(d)[f"{key}_logits"], temperature(d) if ts else 1.0) for d, _ in rs], 0)
    return Pm, preds(rs[0][0])[f"{key}_y"].astype(int)

def pooled(direction, backbone, method, key, ts):
    ps, ys = [], []
    for d, _ in runs_of(direction, backbone, method, ("main",)):
        P = preds(d); ps.append(softmax(P[f"{key}_logits"], temperature(d) if ts else 1.0)); ys.append(P[f"{key}_y"].astype(int))
    return np.concatenate(ps), np.concatenate(ys)

def ece(y, P, n_bins=15):
    conf, acc = P.max(1), (P.argmax(1) == y); e = 0.0; edges = np.linspace(0, 1, n_bins + 1)
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (conf > lo) & (conf <= hi)
        if m.any():
            e += m.mean() * abs(acc[m].mean() - conf[m].mean())
    return e

def risk_coverage(y, P):
    err = (P.argmax(1) != y).astype(float)[np.argsort(-P.max(1), kind="mergesort")]
    k = np.arange(1, len(y) + 1); risk = np.cumsum(err) / k
    return k / len(y), risk, risk.mean()

def run_metrics(d, key):
    """AUROC, LAR and SRI of one run on one test set, as in the notebook's analyze_run."""
    P = preds(d); y = P[f"{key}_y"].astype(int); auc = roc_auc_score(y, softmax(P[f"{key}_logits"])[:, 1])
    zo = P[f"{key}_occluded_logits"]
    auc_occ = 0.5 if np.ptp(zo[:, 1] - zo[:, 0]) < CFG.get("const_logit_tol", 0.02) else roc_auc_score(y, softmax(zo)[:, 1])
    den = auc - 0.5
    sri = max(0.0, auc_occ - 0.5) / den if den >= 0.05 else np.nan
    return dict(AUC=auc, LAR=float(np.nanmean(P[f"{key}_lar"])), SRI=sri)

# ------------------------------------------------------------------------------------------- layout check
def _dense(xy, step=1.0):
    if len(xy) < 2:
        return xy
    seg = np.diff(xy, axis=0); n = np.maximum(1, np.ceil(np.hypot(seg[:, 0], seg[:, 1]) / step).astype(int))
    t = np.concatenate([np.linspace(0, 1, k, endpoint=False) for k in n])
    i = np.repeat(np.arange(len(seg)), n)
    return np.vstack([xy[i] + seg[i] * t[:, None], xy[-1:]])

def data_points(ax):
    out = _data_points(ax)
    bb = ax.get_window_extent()          # drawn data is clipped to the axes
    return out[(out[:, 0] >= bb.x0 - 1) & (out[:, 0] <= bb.x1 + 1) & (out[:, 1] >= bb.y0 - 1) & (out[:, 1] <= bb.y1 + 1)]

def _data_points(ax):
    pts = []
    for ln in ax.lines:
        if not ln.get_visible():
            continue
        xy = np.c_[np.asarray(ln.get_xdata(orig=False), float), np.asarray(ln.get_ydata(orig=False), float)]
        xy = ln.get_transform().transform(xy); xy = xy[np.isfinite(xy).all(1)]
        pts.append(_dense(xy) if ln.get_linestyle() not in ("None", "", " ") else xy)
    for c in ax.collections:
        if isinstance(c, PathCollection) and len(c.get_offsets()):
            pts.append(c.get_offset_transform().transform(c.get_offsets()))
        elif isinstance(c, LineCollection):
            for s in c.get_segments():
                pts.append(_dense(c.get_transform().transform(s)))
    return np.vstack(pts) if pts else np.zeros((0, 2))

def _inside(bb, pts, pad):
    return int(((pts[:, 0] > bb.x0 - pad) & (pts[:, 0] < bb.x1 + pad) & (pts[:, 1] > bb.y0 - pad) & (pts[:, 1] < bb.y1 + pad)).sum())

def check(fig, name):
    """Text boxes must not overlap each other, and no text box may cover plotted data."""
    fig.canvas.draw(); r = fig.canvas.get_renderer(); issues = []
    legends = list(fig.legends) + [a.get_legend() for a in fig.axes if a.get_legend()]
    in_legend = {id(t) for lg in legends for t in lg.get_texts() + [lg.get_title()]}
    for a in fig.axes:                   # tick labels outside the view interval exist but are never drawn
        for axis in (a.xaxis, a.yaxis):
            drawn = {id(x) for t in axis._update_ticks() for x in (t.label1, t.label2)}
            in_legend |= {id(x) for t in axis.get_major_ticks() + axis.get_minor_ticks() for x in (t.label1, t.label2)
                          if id(x) not in drawn}
    boxes = [(f"legend {k}", lg.get_window_extent(r), None) for k, lg in enumerate(legends)]
    for t in fig.findobj(Text):
        if id(t) in in_legend or not t.get_visible() or not t.get_text().strip():
            continue
        bb = t.get_window_extent(r)
        if bb.width > 0.5 and bb.height > 0.5:
            ax = t.axes if (t.axes is not None and t in t.axes.texts) else None
            boxes.append((t.get_text().replace("\n", " ")[:28], bb, ax))
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i][1], boxes[j][1]
            if min(a.x1, b.x1) - max(a.x0, b.x0) > 0.5 and min(a.y1, b.y1) - max(a.y0, b.y0) > 0.5:
                issues.append(f"text overlap: '{boxes[i][0]}' / '{boxes[j][0]}'")
    pts = {id(ax): data_points(ax) for ax in fig.axes}
    for lab, bb, ax in boxes:
        targets = fig.axes if (ax is None and lab.startswith("legend")) else ([ax] if ax is not None else [])
        for a in targets:
            P_ = pts[id(a)]; n = _inside(bb, P_, 1.5)
            if n:
                k = np.flatnonzero((P_[:, 0] > bb.x0 - 1.5) & (P_[:, 0] < bb.x1 + 1.5) & (P_[:, 1] > bb.y0 - 1.5)
                                   & (P_[:, 1] < bb.y1 + 1.5))[0]
                fx, fy = a.transAxes.inverted().transform(P_[k])
                issues.append(f"'{lab}' covers {n} data px (first at axes fraction {fx:.2f}, {fy:.2f})")
    print(f"[check] {name}: " + ("OK" if not issues else f"{len(issues)} issue(s)"))
    for s in issues[:12]:
        print("   ", s)
    return issues

def corner_note(ax, items, fs=5.8, order=("lr", "ul", "ur", "ll")):
    """Write colored lines of text in the corner of the axes that covers the fewest data pixels."""
    fig = ax.figure; fig.canvas.draw(); r = fig.canvas.get_renderer(); pts = data_points(ax)
    best = None
    for c in order:
        top = c[0] == "u"; x = 0.97 if c[1] == "r" else 0.03; y = 0.97 if top else 0.03
        n = len(items); ts = []
        for k, (s, col) in enumerate(items):
            off = -(k * fs * 1.25) if top else (n - 1 - k) * fs * 1.25
            ts.append(ax.annotate(s, (x, y), xycoords="axes fraction", xytext=(0, off), textcoords="offset points",
                                  ha="right" if c[1] == "r" else "left", va="top" if top else "bottom", fontsize=fs, color=col))
        cover = sum(_inside(t.get_window_extent(r), pts, 2.0) for t in ts)
        if best is None or cover < best[0]:
            if best:
                [t.remove() for t in best[1]]
            best = (cover, ts)
        else:
            [t.remove() for t in ts]
    return best[0]

def save(fig, name):
    check(fig, name)
    for ext in ("png", "pdf"):
        fig.savefig(OUT / f"{name}.{ext}", bbox_inches="tight", pad_inches=0.03, dpi=600)
    plt.close(fig); print("saved", name)

def strip(ax, text):
    """Row label on the right of the last column (keeps the left side for the y-axis label)."""
    ax.yaxis.set_label_position("right"); ax.set_ylabel(text, rotation=-90, va="bottom", fontsize=7, fontweight="bold")

# ------------------------------------------------------------------------------------------- figures
def s1():
    """Internal versus external AUROC per backbone (generalisation gap)."""
    M = pd.read_csv(HERE / "out" / "per_run_metrics.csv"); M = M[M.group == "main"]
    fig, axes = plt.subplots(1, 2, figsize=(W, 2.55), sharey=True, layout="constrained")
    for ax, d in zip(axes, DIRS):
        for k, bb in enumerate(BBS):
            for off, m in [(-0.17, "erm"), (0.17, "anatoguard")]:
                g = M[(M.direction == d) & (M.backbone == bb) & (M.method == m)]
                a, b = g.AUC_int, g.AUC_ext
                ax.plot([a.mean(), b.mean()], [k + off] * 2, color=COL[m], lw=1.0, zorder=1)
                ax.errorbar(a.mean(), k + off, xerr=a.std(), fmt="o", color=COL[m], ms=3.6, capsize=1.6, elinewidth=0.7, zorder=2)
                ax.errorbar(b.mean(), k + off, xerr=b.std(), fmt="^", color=COL[m], mfc="white", ms=4.2, capsize=1.6,
                            elinewidth=0.7, mew=0.9, zorder=2)
        ax.set_title(DLAB[d]); ax.set_xlabel("AUROC"); ax.grid(axis="x", color=GRID, lw=0.5); ax.set_axisbelow(True)
        ax.set_ylim(len(BBS) - 0.5, -0.5)
    axes[0].set_yticks(range(len(BBS))); axes[0].set_yticklabels([BBL[b] for b in BBS])
    h = [Line2D([], [], color=COL["erm"], label="ERM"), Line2D([], [], color=COL["anatoguard"], label="AnatoGuard"),
         Line2D([], [], marker="o", ls="", color="#333333", ms=3.6, label="Internal test"),
         Line2D([], [], marker="^", ls="", color="#333333", mfc="white", ms=4.2, label="External test")]
    fig.legend(handles=h, loc="outside lower center", ncol=4, handlelength=1.8, columnspacing=1.6)
    save(fig, "FigS1_generalization_gap")

def s2():
    """ROC curves of the seed ensembles: rows = direction x test set, columns = backbones."""
    combos = [(d, s) for d in DIRS for s in ("test", "ext_test")]
    fig, axes = plt.subplots(len(combos), len(BBS), figsize=(W, 5.05), sharex=True, sharey=True, layout="constrained")
    fig.get_layout_engine().set(w_pad=0.02, h_pad=0.03, wspace=0.03, hspace=0.04)
    out = []
    for i, (d, s) in enumerate(combos):
        for j, bb in enumerate(BBS):
            ax = axes[i, j]; ax.set_box_aspect(1)
            ax.plot([0, 1], [0, 1], ":", color="#B3B3B3", lw=0.6)
            note = []
            for m, ls in [("erm", "--"), ("anatoguard", "-")]:
                P, y = ensemble(d, bb, m, s)
                fpr, tpr, _ = roc_curve(y, P[:, 1]); auc = roc_auc_score(y, P[:, 1])
                ax.plot(fpr, tpr, ls=ls, color=COL[m], lw=0.95)
                note.append((f"{'ERM' if m == 'erm' else 'AG'} {auc:.3f}", COL[m])); out.append((d, s, bb, m, round(auc, 3)))
            ax.set_xlim(-0.02, 1.02); ax.set_ylim(-0.02, 1.02); ax.set_xticks([0, 0.5, 1]); ax.set_yticks([0, 0.5, 1])
            ax.set_xticklabels(["0", "0.5", "1"]); ax.set_yticklabels(["0", "0.5", "1"])
            corner_note(ax, note, fs=5.6, order=("lr", "ul"))
            if i == 0:
                ax.set_title(BBL[bb], fontsize=6.8)
            if j == len(BBS) - 1:
                strip(ax, f"{d} {SLAB[s]}")
    h = [Line2D([], [], color=COL["erm"], ls="--", label="ERM"), Line2D([], [], color=COL["anatoguard"], label="AnatoGuard (AG)"),
         Line2D([], [], color="#B3B3B3", ls=":", label="Chance")]
    fig.legend(handles=h, loc="outside upper center", ncol=3, handlelength=2.2, columnspacing=1.8)
    fig.supxlabel("1 − specificity", fontsize=7); fig.supylabel("Sensitivity", fontsize=7)
    save(fig, "FigS2_ROC")
    return pd.DataFrame(out, columns=["direction", "set", "backbone", "method", "AUC"])

def s3():
    """Reliability diagrams (ResNet-50, pooled over seeds), raw and temperature-scaled."""
    cols = [("test", False), ("test", True), ("ext_test", False), ("ext_test", True)]
    fig, axes = plt.subplots(len(DIRS), 4, figsize=(W, 3.55), sharex=True, sharey=True, layout="constrained")
    fig.get_layout_engine().set(w_pad=0.03, h_pad=0.04, wspace=0.04, hspace=0.06)
    edges = np.linspace(0, 1, 11); out = []
    for i, d in enumerate(DIRS):
        for j, (s, ts) in enumerate(cols):
            ax = axes[i, j]; ax.set_box_aspect(1); ax.plot([0, 1], [0, 1], ":", color="#999999", lw=0.7)
            note = []
            for m in ("erm", "anatoguard"):
                P, y = pooled(d, BEST_BB, m, s, ts)
                p = P[:, 1]; b = np.clip(np.digitize(p, edges) - 1, 0, 9)
                keep = [k for k in range(10) if (b == k).sum() > 5]
                ax.plot([p[b == k].mean() for k in keep], [y[b == k].mean() for k in keep], "o-", color=COL[m], ms=2.6, lw=0.9)
                e = ece(y, P); note.append((f"ECE {'ERM' if m == 'erm' else 'AG'} {e:.3f}", COL[m])); out.append((d, s, ts, m, round(e, 3)))
            ax.set_xlim(-0.02, 1.02); ax.set_ylim(-0.02, 1.02); ax.set_xticks([0, 0.5, 1]); ax.set_yticks([0, 0.5, 1])
            ax.set_xticklabels(["0", "0.5", "1"]); ax.set_yticklabels(["0", "0.5", "1"])
            corner_note(ax, note, fs=5.6, order=("ul", "lr"))
            if i == 0:
                ax.set_title(f"{SLAB[s].capitalize()} test, {'temperature-scaled' if ts else 'raw'}", fontsize=6.8)
            if j == 3:
                strip(ax, d)
    h = [Line2D([], [], color=COL["erm"], marker="o", ms=2.6, label="ERM"),
         Line2D([], [], color=COL["anatoguard"], marker="o", ms=2.6, label="AnatoGuard (AG)"),
         Line2D([], [], color="#999999", ls=":", label="Perfect calibration")]
    fig.legend(handles=h, loc="outside upper center", ncol=3, columnspacing=1.8)
    fig.supxlabel("Predicted probability of the positive class", fontsize=7); fig.supylabel("Observed frequency", fontsize=7)
    save(fig, "FigS3_reliability")
    return pd.DataFrame(out, columns=["direction", "set", "TS", "method", "ECE"])

def s5():
    """Risk-coverage curves (ResNet-50 seed ensembles)."""
    panels = [(d, s) for d in DIRS for s in ("test", "ext_test")]
    fig, axes = plt.subplots(1, 4, figsize=(W, 2.05), layout="constrained")
    fig.get_layout_engine().set(w_pad=0.03, wspace=0.05)
    out = []
    for ax, (d, s) in zip(axes, panels):
        note = []
        for m in ("erm", "anatoguard"):
            P, y = ensemble(d, BEST_BB, m, s)
            cov, risk, aurc = risk_coverage(y, P)
            ax.plot(cov, risk, color=COL[m], lw=1.0, ls="--" if m == "erm" else "-")
            note.append((f"AURC {'ERM' if m == 'erm' else 'AG'} {aurc:.3f}", COL[m])); out.append((d, s, m, round(aurc, 3)))
        ax.set_xlim(0, 1.0); ax.set_ylim(0, None); ax.set_xticks([0, 0.5, 1]); ax.set_xticklabels(["0", "0.5", "1"])
        ax.set_title(f"{d} {SLAB[s]}"); ax.set_xlabel("Coverage"); ax.grid(color=GRID, lw=0.5); ax.set_axisbelow(True)
        ax.set_ylim(0, ax.get_ylim()[1] * 1.32)          # head room for the AURC note
        corner_note(ax, note, fs=5.6, order=("ul", "ur", "lr"))
    axes[0].set_ylabel("Risk (error rate)")
    h = [Line2D([], [], color=COL["erm"], ls="--", label="ERM"), Line2D([], [], color=COL["anatoguard"], label="AnatoGuard (AG)")]
    fig.legend(handles=h, loc="outside upper center", ncol=2, columnspacing=1.8)
    save(fig, "FigS5_risk_coverage")
    return pd.DataFrame(out, columns=["direction", "set", "method", "AURC"])

def s7():
    """Sensitivity to the LAC weight (ResNet-50, K2R, three seeds; lambda = 0 is CCBS only)."""
    d0, bb = DIRS[0], CFG["ablation_backbone"]; rows = []
    for d, i in RUNS:
        if i["direction"] != d0 or i["backbone"] != bb:
            continue
        if i["method"] == "anatoguard" and i["group"] in ("main", "sensitivity"):
            lam = float(i["lam"])
        elif i["method"] == "ccbs" and i["group"] == "ablation":
            lam = 0.0
        else:
            continue
        for s in ("test", "ext_test"):
            rows.append(dict(lam=lam, seed=i["seed"], set=s, **run_metrics(d, s)))
    L = pd.DataFrame(rows); lams = sorted(L.lam.unique()); pos = {l_: k for k, l_ in enumerate(lams)}
    mets = [("AUC", "test", "Internal AUROC"), ("AUC", "ext_test", "External AUROC"), ("LAR", "test", "Internal LAR"),
            ("SRI", "test", "Internal SRI (lower is better)")]
    fig, axes = plt.subplots(1, 4, figsize=(W, 1.95), layout="constrained")
    fig.get_layout_engine().set(w_pad=0.03, wspace=0.06)
    rng = np.random.default_rng(0)
    for ax, (met, s, title) in zip(axes, mets):
        v = L[L.set == s]; x = v.lam.map(pos).values + rng.uniform(-0.12, 0.12, len(v))
        ax.axvspan(pos[CFG["lambda_lac"]] - 0.38, pos[CFG["lambda_lac"]] + 0.38, color="#EDEDED", lw=0, zorder=0)
        ax.scatter(x, v[met], s=6, color=COL["anatoguard"], alpha=0.45, lw=0, zorder=2)
        g = v.groupby("lam")[met]; mu, sd = g.mean(), g.std()
        ax.errorbar([pos[l_] for l_ in mu.index], mu.values, yerr=sd.values, fmt="o-", ms=3.2, color=COL["anatoguard"],
                    capsize=1.6, lw=0.9, elinewidth=0.7, zorder=3)
        ax.set_xticks(range(len(lams))); ax.set_xticklabels([f"{l_:g}" for l_ in lams]); ax.set_xlim(-0.5, len(lams) - 0.5)
        ax.set_xlabel("λ (LAC weight)"); ax.set_title(title)
        lo = min(np.nanmin(v[met]), np.nanmin(mu - sd)); hi = max(np.nanmax(v[met]), np.nanmax(mu + sd))   # seeds and SD bars
        pad = 0.08 * (hi - lo if hi > lo else 1)
        ax.set_ylim(lo - pad, hi + pad)
    h = [Line2D([], [], marker="o", ls="", color=COL["anatoguard"], alpha=0.45, ms=2.6, label="Seed"),
         Line2D([], [], marker="o", color=COL["anatoguard"], ms=3.2, label="Mean ± SD"),
         Patch(color="#EDEDED", label=f"Default λ = {CFG['lambda_lac']:g}")]
    fig.legend(handles=h, loc="outside upper center", ncol=3, columnspacing=1.8)
    save(fig, "FigS7_lambda_sensitivity")
    return L.groupby(["set", "lam"])[["AUC", "LAR", "SRI"]].agg(["mean", "std"]).round(3)

def s8():
    """RRR-style input-gradient constraint at the matched and at higher weights (ResNet-50, first seed)."""
    seed, bb = CFG["seeds"][0], CFG["ablation_backbone"]; rows = []
    for d, i in RUNS:
        if i["backbone"] != bb or i["seed"] != seed:
            continue
        if not ((i["method"] == "rrr" and i["group"] in ("comparison", "rrr_lambda")) or (i["method"] == "lac" and i["group"] == "ablation")):
            continue
        h = json.load(open(d / "history.json")); pen = np.array([float(e["lac"]) for e in h])
        rows.append(dict(direction=i["direction"], method=i["method"], lam=float(i["lam"]), pen=pen,
                         AUC_ext=run_metrics(d, "ext_test")["AUC"], **{f"{k}_int": v for k, v in run_metrics(d, "test").items()}))
    R = pd.DataFrame(rows); rr, lac = R[R.method == "rrr"], R[R.method == "lac"]
    lams = sorted(rr.lam.unique()); shade = dict(zip(lams, ["#E7A9CE", "#CC79A7", "#7D2E61"]))
    dls = {DIRS[0]: "-", DIRS[1]: (0, (4, 2))}
    fig, axes = plt.subplots(2, 2, figsize=(W, 4.1), layout="constrained")
    fig.get_layout_engine().set(w_pad=0.04, h_pad=0.05, wspace=0.08, hspace=0.08)
    ax = axes[0, 0]
    for _, r in rr.iterrows():
        ax.plot(np.arange(1, len(r.pen) + 1), r.pen, color=shade[r.lam], ls=dls[r.direction], lw=1.0)
    for _, r in lac.iterrows():
        ax.plot(np.arange(1, len(r.pen) + 1), r.pen, color=COL["lac"], ls=dls[r.direction], lw=1.0)
    ax.set_ylim(0, 1); ax.set_xlabel("Epoch"); ax.set_ylabel("Attribution share\noutside the lungs")
    ax.set_title("(a) Training penalty of each run", loc="left"); ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
    ax.grid(color=GRID, lw=0.5); ax.set_axisbelow(True)
    for ax, (c, title) in zip([axes[0, 1], axes[1, 0], axes[1, 1]], [("AUC_ext", "(b) External AUROC"), ("LAR_int", "(c) Internal LAR"),
                                                                    ("SRI_int", "(d) Internal SRI (lower is better)")]):
        for d in DIRS:
            v = rr[rr.direction == d].sort_values("lam")
            ax.plot(v.lam, v[c], ls=dls[d], color="#8C8C8C", lw=0.9, zorder=1)
            ax.scatter(v.lam, v[c], c=[shade[l_] for l_ in v.lam], s=22, marker="o" if d == DIRS[0] else "D",
                       edgecolors="#333333", linewidths=0.4, zorder=3)
            ref = lac[lac.direction == d][c].mean()
            ax.axhline(ref, color=COL["lac"], ls=dls[d], lw=1.0, zorder=0)
        ax.set_xscale("log"); ax.set_xticks(lams); ax.set_xticklabels([f"{l_:g}" for l_ in lams]); ax.minorticks_off()
        ax.set_xlim(lams[0] / 1.5, lams[-1] * 1.5); ax.set_xlabel("RRR λ"); ax.set_title(title, loc="left")
        ax.grid(color=GRID, lw=0.5); ax.set_axisbelow(True)
        lo = min(rr[c].min(), lac[c].min()); hi = max(rr[c].max(), lac[c].max()); pad = 0.1 * (hi - lo)
        ax.set_ylim(lo - pad, hi + pad)
    h = [Line2D([], [], color=shade[l_], lw=1.6, label=f"RRR λ = {l_:g}") for l_ in lams]
    h += [Line2D([], [], color=COL["lac"], lw=1.6, label=f"LAC λ = {CFG['lambda_lac']:g} (CAM)")]
    h += [Line2D([], [], color="#8C8C8C", ls=dls[DIRS[0]], marker="o", ms=4, mfc="#CC79A7", mec="#333333", mew=0.4, label=DIRS[0]),
          Line2D([], [], color="#8C8C8C", ls=dls[DIRS[1]], marker="D", ms=3.6, mfc="#CC79A7", mec="#333333", mew=0.4, label=DIRS[1])]
    fig.legend(handles=h, loc="outside lower center", ncol=6, handlelength=2.4, columnspacing=1.4)
    save(fig, "FigS8_rrr_lambda")
    return R.drop(columns="pen").round(3)

def s10():
    """Decision curves (ResNet-50 seed ensembles, temperature-scaled probabilities)."""
    pts = np.linspace(0.02, 0.6, 59)
    def nb(y, p):
        n = len(y); return np.array([((p >= t) & (y == 1)).sum() / n - ((p >= t) & (y == 0)).sum() / n * t / (1 - t) for t in pts])
    fig, axes = plt.subplots(2, 2, figsize=(W, 4.0), sharex=True, layout="constrained")
    fig.get_layout_engine().set(w_pad=0.04, h_pad=0.05, wspace=0.08, hspace=0.08)
    meths = ["erm", "lungmask", "anatoguard", "rrr", "erm_vb", "anatoguard_vb"]; seen = {}
    for i, d in enumerate(DIRS):
        for j, s in enumerate(("test", "ext_test")):
            ax = axes[i, j]; prev = None
            for m in meths:
                P, y = ensemble(d, BEST_BB, m, s, ts=True)
                if P is None:
                    continue
                seen[m] = ax.plot(pts, nb(y, P[:, 1]), color=COL[m], lw=1.0)[0]; prev = y.mean()
            ax.plot(pts, prev - (1 - prev) * pts / (1 - pts), ls="--", color="k", lw=0.8)
            ax.axhline(0, color="k", lw=0.6, ls=":")
            ax.set_ylim(-0.05, prev + 0.05); ax.set_xlim(0, 0.62)
            ax.set_title(f"{d} {SLAB[s]} (prevalence {prev:.2f})"); ax.grid(color=GRID, lw=0.5); ax.set_axisbelow(True)
            if j == 0:
                ax.set_ylabel("Net benefit")
            if i == 1:
                ax.set_xlabel("Threshold probability")
    h = [Line2D([], [], color=COL[m], lw=1.4, label=NAME[m]) for m in meths if m in seen]
    h += [Line2D([], [], color="k", ls="--", lw=0.8, label="Treat all"), Line2D([], [], color="k", ls=":", lw=0.8, label="Treat none")]
    fig.legend(handles=h, loc="outside lower center", ncol=4, columnspacing=1.6)
    save(fig, "FigS10_decision_curves")

if __name__ == "__main__":
    pd.set_option("display.width", 200); pd.set_option("display.max_rows", 200)
    for k in ("s1", "s2", "s3", "s5", "s7", "s8", "s10"):
        if k in WHICH:
            res = globals()[k]()
            if res is not None:
                res.to_csv(OUT / f"{k}_values.csv"); print(res.to_string()[:3000])
