"""Revised main-text figures (1, 2, 4, 5) for the AIA manuscript, drawn at final print width (6.5 in).

Reads the saved run predictions (read-only), results_final tables and the revision analyses in out/.
usage: python -I -X utf8 make_figures.py <results_root> <out_dir> [fig1 fig2 fig4 fig5]
"""
import json, sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch, Patch
from scipy import ndimage
from sklearn.metrics import roc_auc_score

ROOT, OUT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
WHICH = set(sys.argv[3:]) or {"fig1", "fig2", "fig4", "fig5"}
HERE = Path(__file__).resolve().parent
TAB = HERE.parent.parent / "results_final" / "tables"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7, "axes.titlesize": 7.5, "axes.labelsize": 7,
                     "xtick.labelsize": 6.5, "ytick.labelsize": 6.5, "legend.fontsize": 6.5, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
                     "legend.frameon": False, "pdf.fonttype": 42, "savefig.dpi": 300, "lines.linewidth": 1.1})
COL = {"erm": "#7F7F7F", "lungmask": "#E69F00", "anatoguard": "#0072B2", "erm_vb": "#D55E00", "anatoguard_vb": "#000000",
       "rrr": "#CC79A7"}
LAB = {"erm": "ERM", "lungmask": "Lung-masked\ninput", "anatoguard": "AnatoGuard", "erm_vb": "ERM +\nview bal.",
       "anatoguard_vb": "AnatoGuard +\nview bal.", "rrr": "RRR"}
TEAL = "#21798E"

def panel(ax, s, x=-0.16, y=1.04):
    ax.text(x, y, s, transform=ax.transAxes, fontsize=8.5, fontweight="bold", va="bottom", ha="left")

def save(fig, name):
    for ext in ("png", "pdf"):
        fig.savefig(OUT / f"{name}.{ext}", bbox_inches="tight", pad_inches=0.03, dpi=600)   # >= 300 dpi at the placed width
    plt.close(fig); print("saved", name)

def runs(direction=None, methods=None, groups=None):
    out = []
    for d in sorted((ROOT / "runs").iterdir()):
        if d.name.startswith("_") or not (d / "DONE.json").exists(): continue
        i = json.load(open(d / "run_config.json"))
        if direction and i["direction"] != direction: continue
        if methods and i["method"] not in methods: continue
        if groups and i["group"] not in groups: continue
        out.append((d, i))
    return out

def margin(z): return z[:, 1] - z[:, 0]
def softmax1(z):
    z = z - z.max(1, keepdims=True); e = np.exp(z); return (e / e.sum(1, keepdims=True))[:, 1]

# ---------------------------------------------------------------------------------------------- Figure 1
def fig1():
    fig, ax = plt.subplots(figsize=(6.5, 3.0)); ax.set_xlim(0, 100); ax.set_ylim(0, 52); ax.axis("off")   # printed at full width, so 5.8 pt stays 5.8 pt
    fs = 5.8
    def col(x, w, title, color):
        ax.add_patch(FancyBboxPatch((x, 1), w, 49, boxstyle="round,pad=0.2,rounding_size=1.2", fc=color, ec="none", alpha=0.55))
        ax.text(x + w / 2, 47.6, title, ha="center", va="center", fontsize=7, fontweight="bold", color="#1A1A1A")
    def box(x, y, w, h, txt, fc="white", bold=False, size=fs, ec="#4D4D4D"):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.25,rounding_size=0.7", fc=fc, ec=ec, lw=0.6))
        ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center", fontsize=size, fontweight="bold" if bold else "normal",
                linespacing=1.3)
    def arr(p, q, c="#4D4D4D"):
        ax.annotate("", xy=q, xytext=p, arrowprops=dict(arrowstyle="-|>", lw=0.7, color=c, shrinkA=0, shrinkB=0,
                                                        mutation_scale=6))
    col(1, 22, "1  Data and protocol", "#DCEAF3"); col(25, 21, "2  Lung prior", "#DDEEDD")
    col(48, 26, "3  AnatoGuard training", "#F6E6D2"); col(76, 23, "4  Audit and triage", "#E9E0EF")
    box(2.5, 35, 19, 10, "Kermany (pediatric)\n5,856 images\nlabel: pneumonia,\nclinical diagnosis")
    box(2.5, 23.5, 19, 10, "RSNA (adult)\n8,000 images\nlabel: lung opacity,\nradiologist boxes")
    box(2.5, 13, 19, 8.5, "Patient-disjoint\ntrain/val/cal/test\nNCC duplicate audit")
    box(2.5, 2.5, 19, 8.5, "Two directions\nK2R: Kermany → RSNA\nR2K: RSNA → Kermany")
    arr((12, 35), (12, 33.5)); arr((12, 23.5), (12, 21.5)); arr((12, 13), (12, 11))
    box(26.5, 34.5, 18, 10, "Lung segmentation\nChestX-Det PSPNet\n(TorchXRayVision)")
    box(26.5, 20, 18, 11, "Post-processing:\nfill holes, keep the\ntwo largest parts,\nquality flag")
    box(26.5, 2.5, 18, 14, "Lung mask M\nused in training\nand the audit only\n(not needed at\ndeployment)", fc="#F1FAF1")
    arr((35.5, 34.5), (35.5, 31)); arr((35.5, 20), (35.5, 16.5))
    arr((21.5, 40), (26.5, 40)); arr((21.5, 28.5), (26.5, 38))
    box(49.5, 37, 23, 7.5, "Cross-class background\nswap (CCBS, p = 0.5)")
    box(49.5, 27, 23, 7.5, "Six ImageNet backbones\n(five CNNs, Swin-T)")
    box(49.5, 17, 23, 7.5, "CAM head: class-evidence\nmaps Z (exact CAM)")
    box(49.5, 8.5, 11, 6.5, "LAC: evidence\noutside lungs", size=5.3)
    box(61.5, 8.5, 11, 6.5, "Mean pool →\nlogits, CE", size=5.3)
    box(49.5, 2, 23, 4.8, "L = CE + λ(t) · LAC", fc="#FDF0DE", bold=True, size=6.6)
    arr((61, 37), (61, 34.5)); arr((61, 27), (61, 24.5)); arr((57, 17), (55, 15)); arr((65, 17), (67, 15))
    ax.plot([44.5, 46.8, 46.8], [9.5, 9.5, 40.75], color="#2E7D32", lw=0.7)
    arr((46.8, 40.75), (49.5, 40.75), c="#2E7D32"); arr((46.8, 11.75), (49.5, 11.75), c="#2E7D32")
    box(77.5, 35.5, 20, 9.5, "Shortcut audit:\nlung-occluded and\nlung-only images\n(SRI, LAR, PG, EIB)")
    box(77.5, 25.5, 20, 7.5, "Temperature scaling\n(source validation)")
    box(77.5, 13.5, 20, 9.5, "Mondrian split\nconformal: source,\nweighted or target\ncalibration")
    box(77.5, 2.5, 20, 8.5, "Triage: {N} or {P}\nautomatic; {N, P} or ∅\nreferred to a reader", fc="#F6F0F9")
    ax.plot([72.5, 75, 75], [4.4, 4.4, 40.25], color="#4D4D4D", lw=0.7); arr((75, 40.25), (77.5, 40.25))
    arr((87.5, 35.5), (87.5, 33)); arr((87.5, 25.5), (87.5, 23)); arr((87.5, 13.5), (87.5, 11))
    save(fig, "Figure1_framework_rev")

# ---------------------------------------------------------------------------------------------- Figure 2
def occlude_np(x, m, r, fill, mean_value):
    md = ndimage.maximum_filter(m.astype(float), size=2 * r + 1) if r else m.astype(float)
    if fill == "lungonly":
        return x * md + mean_value * (1 - md)
    return x * (1 - md) + mean_value * md

def fig2():
    rob = pd.read_csv(HERE / "sri_robustness.csv")
    per = pd.read_csv(HERE / "out" / "per_run_metrics.csv")
    ker, rsn = np.load(ROOT / "cache" / "kermany_data.npz"), np.load(ROOT / "cache" / "rsna_data.npz")
    km, rm = pd.read_csv(ROOT / "cache" / "kermany_meta.csv"), pd.read_csv(ROOT / "cache" / "rsna_meta.csv")
    fillv = float(ker["img"][km.split.values == "train"].mean() / 255.0)
    rng = np.random.default_rng(42)
    ik = rng.choice(np.where((km.split.values == "test") & (km.label.values == 1))[0])
    ir = rng.choice(np.where((rm.split.values == "test") & (rm.label.values == 1))[0])
    fig = plt.figure(figsize=(6.5, 2.55))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.15, 1.0, 1.0], wspace=0.72, left=0.02, right=0.99, bottom=0.27, top=0.9)
    # (a) one mosaic: rows = pediatric, adult; columns = original, lungs occluded, lung only
    ax = fig.add_subplot(gs[0]); gap = 6
    tiles = []
    for img, m in [(ker["img"][ik] / 255, ker["mask"][ik]), (rsn["img"][ir] / 255, rsn["mask"][ir])]:
        row = [img, occlude_np(img, m, 6, "occ", fillv), occlude_np(img, m, 6, "lungonly", fillv)]
        sep = np.ones((img.shape[0], gap))
        tiles.append(np.concatenate([row[0], sep, row[1], sep, row[2]], 1))
    H, W = tiles[0].shape
    mosaic = np.concatenate([tiles[0], np.ones((gap, W)), tiles[1]], 0)
    ax.imshow(mosaic, cmap="gray", vmin=0, vmax=1, interpolation="lanczos"); ax.axis("off")
    tw = (W - 2 * gap) / 3
    for j, t in enumerate(["Original", "Lungs\noccluded", "Lung\nonly"]):
        ax.text(j * (tw + gap) + tw / 2, -8, t, ha="center", va="bottom", fontsize=6.2, linespacing=1.1)
    for i, t in enumerate(["Pediatric", "Adult"]):
        ax.text(-10, i * (H + gap) + H / 2, t, ha="right", va="center", rotation=90, fontsize=6.3)
    ax.set_xlim(-40, W + 2); ax.set_ylim(2 * H + gap + 2, -75)
    off = {("K2R", "erm"): -0.27, ("K2R", "anatoguard"): -0.09, ("R2K", "erm"): 0.09, ("R2K", "anatoguard"): 0.27}
    def mark(dr, me):
        return dict(marker="o" if dr == "K2R" else "D", mfc=COL[me] if dr == "K2R" else "white", mec=COL[me],
                    ms=3.8 if dr == "K2R" else 3.4, mew=0.9, color=COL[me], ls="")
    # (b) internal SRI per backbone, horizontal
    ax = fig.add_subplot(gs[1])
    bbs = ["resnet50", "densenet121", "efficientnet_b0", "mobilenetv2", "convnext_tiny", "swin_tiny"]
    bl = ["ResNet-50", "DenseNet-121", "EfficientNet-B0", "MobileNetV2", "ConvNeXt-T", "Swin-T"]
    D = per[(per.group == "main") & per.method.isin(["erm", "anatoguard"])]
    for (dr, me), dy in off.items():
        g = D[(D.direction == dr) & (D.method == me)]
        for j, bb in enumerate(bbs):
            v = g[g.backbone == bb].SRI_int.values
            ax.scatter(v, np.full(len(v), j + dy), s=4, color=COL[me], alpha=0.35, lw=0, zorder=2)
            ax.plot([np.nanmean(v)], [j + dy], zorder=3, **mark(dr, me))
    ax.set_yticks(range(6)); ax.set_yticklabels(bl); ax.set_ylim(5.6, -0.6)
    for j in range(5): ax.axhline(j + 0.5, color="#E6E6E6", lw=0.5, zorder=0)
    ax.set_xlim(-0.03, 1.03); ax.set_xlabel("Internal SRI (lower is better)")
    # (c) ResNet-50 internal SRI under six occlusion settings, horizontal
    ax = fig.add_subplot(gs[2])
    settings = [("dataset_mean", 6, "Constant, 6 px*"), ("dataset_mean", 0, "Constant, 0 px"),
                ("dataset_mean", 12, "Constant, 12 px"), ("dataset_mean", 18, "Constant, 18 px"),
                ("image_background_mean", 6, "Image mean, 6 px"), ("inpaint", 6, "Inpainted, 6 px")]
    R = rob[rob.role == "internal"]
    for (dr, me), dy in off.items():
        for j, (f, r_, _) in enumerate(settings):
            v = R[(R.direction == dr) & (R.method == me) & (R.fill == f) & (R.dilation == r_)].SRI.values
            if len(v) == 0: continue
            sd = v.std(ddof=1) if len(v) > 1 else 0.0; ax.errorbar([v.mean()], [j + dy], xerr=[[min(sd, v.mean())], [sd]], elinewidth=0.7, capsize=1.3, zorder=3,
                        **mark(dr, me))
    ax.set_yticks(range(len(settings))); ax.set_yticklabels([s[2] for s in settings]); ax.set_ylim(len(settings) - 0.4, -0.6)
    for j in range(len(settings) - 1): ax.axhline(j + 0.5, color="#E6E6E6", lw=0.5, zorder=0)
    ax.set_xlim(-0.03, 1.03); ax.set_xlabel("Internal SRI, ResNet-50")
    h = [Line2D([], [], label="ERM, K2R", **mark("K2R", "erm")), Line2D([], [], label="AnatoGuard, K2R", **mark("K2R", "anatoguard")),
         Line2D([], [], label="ERM, R2K", **mark("R2K", "erm")), Line2D([], [], label="AnatoGuard, R2K", **mark("R2K", "anatoguard"))]
    fig.legend(handles=h, loc="lower center", bbox_to_anchor=(0.66, 0.0), ncol=4, columnspacing=1.2, handletextpad=0.3)
    fig.canvas.draw()
    axs_ = fig.axes
    for a_, lab, dx in zip(axs_, ["(a)", "(b)", "(c)"], [0.0, 0.115, 0.105]):
        x0 = a_.get_position().x0 if lab != "(a)" else 0.005
        fig.text(x0 - dx, 0.965, lab, fontsize=8.5, fontweight="bold", ha="left", va="top")
    save(fig, "Figure2_shortcut_audit_rev")

# ---------------------------------------------------------------------------------------------- Figure 4
def vm_auc(y, s, v):
    num = den = 0.0
    for g in np.unique(v):
        m = v == g; n1 = int(y[m].sum()); n0 = int(m.sum()) - n1
        if n1 and n0:
            num += roc_auc_score(y[m], s[m]) * n1 * n0; den += n1 * n0
    return num / den

def fig4():
    rm = pd.read_csv(ROOT / "cache" / "rsna_meta.csv"); t = rm[rm.split == "test"].reset_index(drop=True)
    y, v = t.label.values, t.view.fillna("NA").astype(str).values
    normal = y == 0
    def collect(direction, methods, key):
        rows = []
        for d, i in runs(direction=direction, methods=methods, groups=("main", "ablation", "baseline", "viewbal", "comparison")):
            if i["method"] in ("lac", "ccbs"): continue
            z = np.load(d / "preds.npz")[f"{key}_logits"]; s = margin(z)
            rows.append(dict(method=i["method"], raw=roc_auc_score(y, s), vm=vm_auc(y, s, v),
                             enc=roc_auc_score((v[normal] == "AP").astype(int), s[normal]),
                             p_ap=softmax1(z)[normal & (v == "AP")], p_pa=softmax1(z)[normal & (v == "PA")]))
        return pd.DataFrame(rows)
    k2r = collect("K2R", ["erm", "lungmask", "anatoguard"], "ext_test")
    r2k = collect("R2K", ["erm", "erm_vb", "lungmask", "anatoguard", "anatoguard_vb", "rrr"], "test")
    fig, axs = plt.subplots(1, 3, figsize=(6.5, 2.45), gridspec_kw=dict(width_ratios=[0.95, 1.3, 1.25], wspace=0.5))
    SH = {"erm": "ERM", "lungmask": "Lung mask", "anatoguard": "AnatoGuard", "erm_vb": "ERM+VB",
          "anatoguard_vb": "AnatoGuard+VB", "rrr": "RRR"}
    # (a) raw vs view-matched AUROC, K2R external
    ax = axs[0]; ms = ["erm", "lungmask", "anatoguard"]
    for j, me in enumerate(ms):
        g = k2r[k2r.method == me]
        ax.scatter(np.full(len(g), j - 0.14) + np.random.default_rng(j).uniform(-0.04, 0.04, len(g)), g.raw, s=5, facecolor="none",
                   edgecolor=COL[me], lw=0.5, alpha=0.6)
        ax.scatter(np.full(len(g), j + 0.14) + np.random.default_rng(j + 9).uniform(-0.04, 0.04, len(g)), g.vm, s=5, color=COL[me],
                   alpha=0.6, lw=0)
        ax.plot([j - 0.14, j + 0.14], [g.raw.mean(), g.vm.mean()], color=COL[me], lw=1.2)
        ax.scatter([j - 0.14], [g.raw.mean()], s=26, facecolor="white", edgecolor=COL[me], lw=1.1, zorder=3)
        ax.scatter([j + 0.14], [g.vm.mean()], s=26, color=COL[me], zorder=3)
    ax.set_xticks(range(3)); ax.set_xticklabels([SH[m] for m in ms], rotation=40, ha="right", rotation_mode="anchor")
    ax.set_xlim(-0.5, 2.5); ax.set_ylabel("AUROC on RSNA (K2R external test)"); ax.set_ylim(0.58, 1.0)
    ax.legend(handles=[Line2D([], [], marker="o", ls="", mfc="white", mec="#333", ms=4, label="Raw"),
                       Line2D([], [], marker="o", ls="", color="#333", ms=4, label="View-matched")],
              loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, handletextpad=0.1, columnspacing=0.8)
    panel(ax, "(a)", x=-0.42, y=1.1)
    # (b) view encoding among RSNA normal films when RSNA is the training source
    ax = axs[1]; ms = ["erm", "erm_vb", "lungmask", "anatoguard", "anatoguard_vb", "rrr"]
    for j, me in enumerate(ms):
        g = r2k[r2k.method == me].enc.values
        ax.scatter(j + np.random.default_rng(j).uniform(-0.12, 0.12, len(g)), g, s=5, color=COL[me], alpha=0.45, lw=0)
        ax.errorbar(j, g.mean(), yerr=g.std(ddof=1) if len(g) > 1 else 0, fmt="o", ms=4, color=COL[me], capsize=1.5, elinewidth=0.8)
    ax.axhline(0.5, ls=":", color="#555", lw=0.7)
    ax.text(-0.45, 0.485, "chance:\nno view\nsignal", fontsize=5.4, color="#555", ha="left", va="top", linespacing=1.15)
    ax.set_xticks(range(len(ms))); ax.set_xticklabels([SH[m] for m in ms], rotation=40, ha="right", rotation_mode="anchor")
    ax.set_xlim(-0.6, 5.6); ax.set_ylim(0.2, 1.0); ax.set_ylabel("View encoding, normal films\n(AUROC for AP vs PA; R2K internal)")
    panel(ax, "(b)", x=-0.3, y=1.1)
    # (c) score of normal films by view, K2R external
    ax = axs[2]; ms = ["erm", "lungmask", "anatoguard"]
    for j, me in enumerate(ms):
        g = k2r[k2r.method == me]
        pa, ap = np.concatenate(g.p_pa.values), np.concatenate(g.p_ap.values)
        for vals, col, dx in [(pa, "#9ecae1", -0.18), (ap, "#08519c", 0.18)]:
            bp = ax.boxplot(vals, positions=[j + dx], widths=0.3, patch_artist=True, showfliers=False,
                            medianprops=dict(color="black", lw=0.8), whiskerprops=dict(lw=0.6), capprops=dict(lw=0.6))
            bp["boxes"][0].set(facecolor=col, edgecolor="#333", lw=0.6)
    ax.set_xticks(range(3)); ax.set_xticklabels([SH[m] for m in ms], rotation=40, ha="right", rotation_mode="anchor")
    ax.set_xlim(-0.55, 2.55); ax.set_ylim(-0.02, 1.02); ax.set_ylabel("P(opacity) for normal RSNA films\n(K2R external test)")
    ax.legend(handles=[Patch(fc="#9ecae1", ec="#333", label="PA view"), Patch(fc="#08519c", ec="#333", label="AP view")],
              loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, handlelength=1, columnspacing=0.8)
    panel(ax, "(c)", x=-0.3, y=1.1)
    save(fig, "Figure4_view_confound_rev")
    k2r.drop(columns=["p_ap", "p_pa"]).to_csv(HERE / "out" / "fig4_k2r.csv", index=False)
    r2k.drop(columns=["p_ap", "p_pa"]).to_csv(HERE / "out" / "fig4_r2k.csv", index=False)

# ---------------------------------------------------------------------------------------------- Figure 5
def fig5():
    fs = pd.read_csv(TAB / "Table15_fewshot_recalibration.csv"); fs = fs[fs.alpha == 0.10]
    g = fs.groupby(["direction", "n"])[["coverage", "coverage_p10", "referral"]].mean().reset_index()
    rs = pd.read_csv(HERE / "out" / "R2a_cells_resplits.csv"); fx = pd.read_csv(HERE / "out" / "R2a_cells_fixed_split.csv")
    fx = fx[fx.alpha == 0.10]
    fig, axs = plt.subplots(1, 3, figsize=(6.5, 2.45), gridspec_kw=dict(width_ratios=[1, 1, 1.4], wspace=0.45))
    dcol = {"K2R": TEAL, "R2K": "#C44E52"}
    for dr in ("K2R", "R2K"):
        h = g[g.direction == dr]; fin = h.n >= 18
        axs[0].plot(h.n[fin], h.coverage[fin], "-o", ms=2.8, color=dcol[dr])
        axs[0].plot(h.n[fin], h.coverage_p10[fin], "--", lw=0.9, color=dcol[dr])
        axs[1].plot(h.n[fin], 100 * h.referral[fin], "-o", ms=2.8, color=dcol[dr])
    for ax in axs[:2]:
        ax.set_xscale("log"); ax.set_xticks([18, 38, 78, 198, 398]); ax.set_xticklabels(["18", "38", "78", "198", "398"])
        ax.minorticks_off(); ax.set_xlabel("Labeled target images")
    axs[0].axhline(0.90, color="#555", lw=0.7, ls=":")
    axs[0].set_ylim(0.80, 0.93); axs[0].set_ylabel("Coverage on target test (α = 0.10)")
    axs[1].set_ylim(0, 40); axs[1].set_ylabel("Referral rate (%)")
    panel(axs[0], "(a)", x=-0.33, y=1.1); panel(axs[1], "(b)", x=-0.3, y=1.1)
    hd = [Line2D([], [], color=TEAL, marker="o", ms=2.8, label="K2R"), Line2D([], [], color="#C44E52", marker="o", ms=2.8, label="R2K"),
          Line2D([], [], color="#333", lw=1.1, label="mean"), Line2D([], [], color="#333", lw=0.9, ls="--", label="10th pct. of draws"),
          Line2D([], [], color="#555", lw=0.7, ls=":", label="nominal 0.90")]
    axs[1].legend(handles=hd, loc="upper right", ncol=1, fontsize=5.5, handlelength=1.6, columnspacing=0.7,
                  borderaxespad=0.3)
    ax = axs[2]
    cells = [("AP_0", "AP\nnormal"), ("AP_1", "AP\nopacity"), ("PA_0", "PA\nnormal"), ("PA_1", "PA\nopacity")]
    per_split = rs.groupby(["by_view", "b"])[[c for c, _ in cells]].mean().reset_index()
    for j, (c, _) in enumerate(cells):
        for bv, col, dx in [(False, "#BDBDBD", -0.19), (True, "#6BAED6", 0.19)]:
            vals = per_split[per_split.by_view == bv][c].values
            bp = ax.boxplot(vals, positions=[j + dx], widths=0.32, patch_artist=True, showfliers=False,
                            medianprops=dict(color="black", lw=0.8), whiskerprops=dict(lw=0.6), capprops=dict(lw=0.6))
            bp["boxes"][0].set(facecolor=col, edgecolor="#333", lw=0.6)
            ax.scatter([j + dx], [fx[fx.by_view == bv][c].mean()], marker="D", s=13, color="#B2182B", zorder=4)
    ax.axhline(0.90, color="#555", lw=0.7, ls=":")
    ax.set_xticks(range(4)); ax.set_xticklabels([l for _, l in cells]); ax.set_ylim(0.3, 1.02)
    ax.set_ylabel("Coverage per view × class cell\n(K2R, RSNA test, α = 0.10)")
    ax.legend(handles=[Patch(fc="#BDBDBD", ec="#333", label="class-conditional"),
                       Patch(fc="#6BAED6", ec="#333", label="view × class"),
                       Line2D([], [], marker="D", ls="", color="#B2182B", ms=3.5, label="fixed split (Table 5)")],
              loc="lower left", bbox_to_anchor=(0.0, 1.0), ncol=2, fontsize=5.6, handlelength=1.0, columnspacing=0.7,
              handletextpad=0.3, borderaxespad=0.2)
    panel(ax, "(c)", x=-0.24, y=1.1)
    save(fig, "Figure5_conformal_rev")

for f in ("fig1", "fig2", "fig4", "fig5"):
    if f in WHICH: globals()[f]()
