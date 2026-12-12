"""Revision analyses that need only the saved predictions (no retraining, no GPU).

R2 (M4)  conformal: per-cell sizes and coverage, 500 random re-splits of the RSNA calibration/test pool, and a
         label-free weighted conformal baseline (covariate-shift weights from a domain classifier on the logits)
R3 (M5)  linear mixed-effects models (backbone random effect, direction fixed effect and interaction)
R4 (M3)  lung-mask plausibility score and sensitivity of LAR / SRI to restricting Kermany to the better half
R5 (m2)  NCC of mildly altered copies of the same radiograph versus the cross-split maxima
R6 (M2)  which AnatoGuard component produces below-chance lung-occluded AUROC (stored ablation predictions)

usage: python -I -X utf8 revision_analyses.py <results_root> <out_dir>
"""
import json, math, sys, warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import ndimage
from scipy.spatial import ConvexHull
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.pipeline import make_pipeline

warnings.filterwarnings("ignore")
ROOT, OUT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(exist_ok=True)
ONLY = sys.argv[3] if len(sys.argv) > 3 else None   # e.g. "R2a" recomputes that section only
rng = np.random.default_rng(2024)
km, rm = pd.read_csv(ROOT / "cache" / "kermany_meta.csv"), pd.read_csv(ROOT / "cache" / "rsna_meta.csv")
RUNS = []
for d in sorted((ROOT / "runs").iterdir()):
    if (d / "DONE.json").exists() and not d.name.startswith("_"):
        RUNS.append((d, json.load(open(d / "run_config.json"))))
MAIN = [(d, i) for d, i in RUNS if i["group"] == "main" and i["method"] in ("erm", "anatoguard")]
report = {}

def sm(z):
    z = z - z.max(1, keepdims=True); e = np.exp(z); return e / e.sum(1, keepdims=True)
def k_of(n, a): return math.ceil((n + 1) * (1 - a) - 1e-9)
def q_of(s, a):
    n = len(s); k = k_of(n, a); return np.inf if (n == 0 or k > n) else float(np.sort(s)[k - 1])
def auc(y, z):
    s = z[:, 1] - z[:, 0]; return 0.5 if np.ptp(s) < 0.02 else roc_auc_score(y, s)

# ------------------------------------------------------------------ R2a: view x class cells, fixed split and re-splits
pool = rm[(rm.group == "main") & rm.split.isin(["cal", "test"])].copy()
cal_ix, test_ix = np.where(rm.split.values == "cal")[0], np.where(rm.split.values == "test")[0]
view = rm.view.fillna("NA").astype(str).values; lab = rm.label.values
cells = [("AP", 0), ("AP", 1), ("PA", 0), ("PA", 1)]
def cell_cov(Pc, yc, vc, Pt, yt, vt, a, by_view):
    """coverage per view x class cell of the test set for class-conditional or view x class calibration"""
    out = {}
    for v, c in cells:
        mt = (vt == v) & (yt == c)
        mc = ((vc == v) & (yc == c)) if by_view else (yc == c)
        q = q_of(1 - Pc[mc, c], a)
        out[(v, c)] = float(((1 - Pt[mt, c]) <= q + 1e-12).mean())
    return out
rows, rs_rows = [], []
# the SAME 500 re-splits for every model, so that the mean over models is comparable with the fixed split
_idx = np.concatenate([cal_ix, test_ix])
SPLITS = []
for b in range(500):
    cal_b = np.concatenate([rng.choice(_idx[lab[_idx] == c], 300, replace=False) for c in (0, 1)])
    SPLITS.append((cal_b, np.setdiff1d(_idx, cal_b)))
for d, info in MAIN:
    if info["direction"] != "K2R": continue
    P = np.load(d / "preds.npz")
    pc, pt = sm(P["ext_cal_logits"]), sm(P["ext_test_logits"])
    Pall = np.zeros((len(rm), 2)); Pall[cal_ix] = pc; Pall[test_ix] = pt
    for a in (0.10, 0.05):
        for by_view in (False, True):
            cc = cell_cov(pc, lab[cal_ix], view[cal_ix], pt, lab[test_ix], view[test_ix], a, by_view)
            rows.append(dict(method=info["method"], seed=info["seed"], backbone=info["backbone"], alpha=a, by_view=by_view,
                             **{f"{v}_{c}": x for (v, c), x in cc.items()}, worst=min(cc.values())))
    # 500 re-splits of the same 1,800 labeled RSNA images: 300 + 300 calibration, the rest test (as in the design)
    for b, (cal_b, test_b) in enumerate(SPLITS):
        for by_view in (False, True):
            cc = cell_cov(Pall[cal_b], lab[cal_b], view[cal_b], Pall[test_b], lab[test_b], view[test_b], 0.10, by_view)
            rs_rows.append(dict(method=info["method"], seed=info["seed"], backbone=info["backbone"], b=b, by_view=by_view,
                                **{f"{v}_{c}": x for (v, c), x in cc.items()}, worst=min(cc.values())))
fx, rs = pd.DataFrame(rows), pd.DataFrame(rs_rows)
fx.to_csv(OUT / "R2a_cells_fixed_split.csv", index=False); rs.to_csv(OUT / "R2a_cells_resplits.csv", index=False)
cols = ["AP_0", "AP_1", "PA_0", "PA_1", "worst"]
summ = {}
for by_view in (False, True):
    for meth in ("erm", "anatoguard"):
        f = fx[(fx.alpha == 0.10) & (fx.by_view == by_view) & (fx.method == meth)][cols].mean()
        r_ = rs[(rs.by_view == by_view) & (rs.method == meth)]
        per_split = r_.groupby("b")[cols].mean()            # mean over the 18 runs for each re-split
        summ[f"{'viewxclass' if by_view else 'class'}_{meth}"] = dict(
            fixed=f.round(3).to_dict(), resplit_mean=per_split.mean().round(3).to_dict(),
            resplit_p10=per_split.quantile(0.10).round(3).to_dict(),
            fixed_split_percentile_of_worst=float((per_split["worst"] <= f["worst"]).mean()))
n_cells = {f"cal_{v}{c}": int(((view[cal_ix] == v) & (lab[cal_ix] == c)).sum()) for v, c in cells}
n_cells.update({f"test_{v}{c}": int(((view[test_ix] == v) & (lab[test_ix] == c)).sum()) for v, c in cells})
report["R2a"] = dict(n_cells=n_cells, summary=summ)

if ONLY == "R2a":
    old = json.load(open(OUT / "revision_report.json")); old["R2a"] = report["R2a"]
    json.dump(old, open(OUT / "revision_report.json", "w"), indent=1, default=float)
    print(json.dumps(report["R2a"], indent=1)); sys.exit(0)

# ------------------------------------------------------------------ R2b: label-free weighted conformal (covariate shift)
def weighted_q(s, w, w_test, a):
    """smallest calibration score t with sum_{s_i<=t} p_i >= 1-a, p_i = w_i/(sum w + w_test); inf if not reached"""
    o = np.argsort(s); s, w = s[o], w[o]
    cw = np.cumsum(w) / (w.sum() + w_test)
    j = np.searchsorted(cw, 1 - a - 1e-12)
    return np.inf if j >= len(s) else s[j]
wrows = []
for d, info in MAIN:
    P = np.load(d / "preds.npz")
    zs, ys = P["cal_logits"], P["cal_y"]                    # source calibration split
    zu = P["ext_cal_logits"]                                # target calibration images, labels NOT used
    zt, yt = P["ext_test_logits"], P["ext_test_y"]
    feat = lambda z: np.c_[z[:, 1] - z[:, 0], z.sum(1)]
    clf = make_pipeline(StandardScaler(), PolynomialFeatures(2), LogisticRegression(C=1.0, max_iter=2000))
    clf.fit(np.r_[feat(zs), feat(zu)], np.r_[np.zeros(len(zs)), np.ones(len(zu))])
    ratio = len(zs) / len(zu)
    w = lambda z: np.clip(clf.predict_proba(feat(z))[:, 1], 1e-6, 1 - 1e-6)
    ws, wt = w(zs) / (1 - w(zs)) * ratio, w(zt) / (1 - w(zt)) * ratio
    ps, pt = sm(zs), sm(zt); ss = 1 - ps[np.arange(len(ys)), ys]
    for a in (0.10,):
        sets = np.zeros((len(yt), 2), bool)
        for c in (0, 1):
            m = ys == c
            qs = np.array([weighted_q(ss[m], ws[m], wt[i], a) for i in range(len(yt))])
            sets[:, c] = (1 - pt[:, c]) <= qs + 1e-12
        cov = sets[np.arange(len(yt)), yt]; size = sets.sum(1)
        ess = {c: float(ws[ys == c].sum() ** 2 / (ws[ys == c] ** 2).sum()) for c in (0, 1)}
        # unweighted Mondrian with source calibration, for reference (must match Table 6)
        q0 = np.array([q_of(ss[ys == c], a) for c in (0, 1)])
        s0 = (1 - pt) <= q0[None, :] + 1e-12
        wrows.append(dict(direction=info["direction"], method=info["method"], backbone=info["backbone"], seed=info["seed"],
                          cov_weighted=cov.mean(), refer_weighted=(size != 1).mean(),
                          cov_source=s0[np.arange(len(yt)), yt].mean(), refer_source=(s0.sum(1) != 1).mean(),
                          ess_normal=ess[0], ess_pneu=ess[1], n_cal=len(ys),
                          domain_auc=roc_auc_score(np.r_[np.zeros(len(zs)), np.ones(len(zu))],
                                                   clf.predict_proba(np.r_[feat(zs), feat(zu)])[:, 1])))
W = pd.DataFrame(wrows); W.to_csv(OUT / "R2b_weighted_conformal.csv", index=False)
report["R2b"] = W.groupby(["direction", "method"])[["cov_source", "refer_source", "cov_weighted", "refer_weighted",
                                                     "ess_normal", "ess_pneu", "domain_auc"]].mean().round(3).reset_index().to_dict("records")

# ------------------------------------------------------------------ per-run metrics for R3 / R4 / R6
def run_metrics(d, info):
    P = np.load(d / "preds.npz"); out = {}
    for key, role in (("test", "int"), ("ext_test", "ext")):
        y = P[f"{key}_y"]; a0 = auc(y, P[f"{key}_logits"]); ao = auc(y, P[f"{key}_occluded_logits"])
        out[f"AUC_{role}"] = a0; out[f"AUCocc_{role}"] = ao
        out[f"SRI_{role}"] = max(0, ao - 0.5) / (a0 - 0.5) if a0 - 0.5 >= 0.05 else np.nan
        out[f"LAR_{role}"] = float(np.nanmean(P[f"{key}_lar"]))
    return out
M = pd.DataFrame([dict(run=d.name, direction=i["direction"], method=i["method"], backbone=i["backbone"], seed=i["seed"],
                       group=i["group"], **run_metrics(d, i)) for d, i in RUNS
                  if i["method"] in ("erm", "anatoguard", "lac", "ccbs") and i["group"] in ("main", "ablation")])
M.to_csv(OUT / "per_run_metrics.csv", index=False)

# ------------------------------------------------------------------ R3: mixed-effects models
import statsmodels.formula.api as smf
mm = {}
D = M[(M.group == "main") & M.method.isin(["erm", "anatoguard"])].copy()
D["ag"] = (D.method == "anatoguard").astype(int); D["r2k"] = (D.direction == "R2K").astype(int)
for y in ("AUC_ext", "AUC_int", "LAR_int", "SRI_int"):
    fit = smf.mixedlm(f"{y} ~ ag * r2k", D, groups="backbone", vc_formula={"bd": "0 + C(direction)"}).fit(reml=True)
    names = list(fit.fe_params.index)
    def con(w):
        r = np.zeros((1, len(names)))
        for nm, v in w.items(): r[0, names.index(nm)] = v
        return fit.t_test(r)
    k2r = con({"ag": 1}); r2k = con({"ag": 1, "ag:r2k": 1}); inter = con({"ag:r2k": 1})
    g = lambda t: dict(est=float(np.squeeze(t.effect)), lo=float(t.conf_int()[0][0]), hi=float(t.conf_int()[0][1]),
                       p=float(np.squeeze(t.pvalue)))
    mm[y] = dict(K2R=g(k2r), R2K=g(r2k), interaction=g(inter))
report["R3"] = mm

# ------------------------------------------------------------------ R4: lung-mask plausibility on Kermany
ker = np.load(ROOT / "cache" / "kermany_data.npz")
kt = np.where(km.split.values == "test")[0]
def mask_quality(m):
    lab_, n = ndimage.label(m > 0)
    if n < 2: return dict(n=n, lr=0.0, solidity=0.0)
    sizes = ndimage.sum(np.ones_like(lab_), lab_, range(1, n + 1)); top = np.argsort(sizes)[-2:] + 1
    sol = []
    for t in top:
        pts = np.argwhere(lab_ == t)
        sol.append(len(pts) / ConvexHull(pts).volume if len(pts) > 10 else 0.0)
    a, b = sorted(sizes[top - 1])
    return dict(n=n, lr=float(a / b), solidity=float(np.mean(sol)))
Q = pd.DataFrame([mask_quality(ker["mask"][i]) for i in kt]); Q["fallback"] = km.mask_fallback.values[kt]
Q["score"] = Q.lr * Q.solidity * (~Q.fallback)
good = (Q.score >= Q.score.median()).values
r4 = []
for d, info in MAIN:
    P = np.load(d / "preds.npz"); key = "test" if info["direction"] == "K2R" else "ext_test"
    y = P[f"{key}_y"]
    for name, msk in (("all", np.ones(len(y), bool)), ("better_half", good), ("worse_half", ~good)):
        a0, ao = auc(y[msk], P[f"{key}_logits"][msk]), auc(y[msk], P[f"{key}_occluded_logits"][msk])
        r4.append(dict(direction=info["direction"], method=info["method"], subset=name,
                       LAR=float(np.nanmean(P[f"{key}_lar"][msk])), AUC_occ=ao, SRI=max(0, ao - 0.5) / (a0 - 0.5)))
R4 = pd.DataFrame(r4).groupby(["direction", "method", "subset"]).mean().round(3).reset_index()
R4.to_csv(OUT / "R4_mask_quality_sensitivity.csv", index=False)
report["R4"] = dict(quality=Q.describe().round(3).to_dict(), table=R4.to_dict("records"))

# ------------------------------------------------------------------ R5: NCC of altered copies vs cross-split maxima
import torch, torch.nn.functional as F
def thumbs(imgs):
    t = torch.from_numpy(np.ascontiguousarray(imgs)).float()[:, None]
    v = F.interpolate(t, size=(64, 64), mode="area").reshape(len(imgs), -1)
    v = v - v.mean(1, keepdim=True); return (v / (v.norm(dim=1, keepdim=True) + 1e-6)).numpy()
tr = np.where(km.split.values == "train")[0]
sel = rng.choice(tr, 300, replace=False); X = ker["img"][sel].astype(np.float32)
def crop_resize(x, f):
    c = int(256 * f); t = torch.from_numpy(x[:, c:256 - c, c:256 - c])[:, None]
    return F.interpolate(t, size=(256, 256), mode="bilinear", align_corners=False)[:, 0].numpy()
def rotate(x, deg):
    return np.stack([ndimage.rotate(i, deg, reshape=False, mode="nearest") for i in x])
alts = {"brightness/contrast +-10%": np.clip(X * 1.1 - 10, 0, 255), "crop 5% and resize": crop_resize(X, 0.05),
        "rotation 3 degrees": rotate(X, 3), "downsample x2 and upsample": F.interpolate(F.interpolate(torch.from_numpy(X)[:, None], scale_factor=0.5, mode="area"), size=(256, 256), mode="bilinear", align_corners=False)[:, 0].numpy(),
        "gaussian noise sd 8": X + rng.normal(0, 8, X.shape)}
T0 = thumbs(X); r5 = {}
for nm, A in alts.items():
    c = (T0 * thumbs(A)).sum(1); r5[nm] = dict(median=float(np.median(c)), min=float(c.min()), share_ge_098=float((c >= 0.98).mean()))
# cross-split maxima (test vs train) for both datasets
rsn = np.load(ROOT / "cache" / "rsna_data.npz")
for nm, (img, meta) in {"kermany": (ker["img"], km), "rsna": (rsn["img"], rm)}.items():
    A, B = thumbs(img[meta.split.values == "test"]), thumbs(img[meta.split.values == "train"])
    mx = np.concatenate([(A[i:i + 256] @ B.T).max(1) for i in range(0, len(A), 256)])
    r5[f"{nm}_test_vs_train"] = dict(median=float(np.median(mx)), p99=float(np.quantile(mx, 0.99)), max=float(mx.max()))
report["R5"] = r5

# ------------------------------------------------------------------ R6: lung-occluded AUROC by component (ResNet-50)
r6 = M[(M.backbone == "resnet50")].groupby(["direction", "method"])[["AUCocc_int", "SRI_int", "LAR_int"]].mean().round(3)
report["R6"] = r6.reset_index().to_dict("records")

json.dump(report, open(OUT / "revision_report.json", "w"), indent=1, default=float)
print(json.dumps(report, indent=1, default=float)[:12000])
