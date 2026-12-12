"""Second-round revision analyses from the saved predictions (no retraining).

P1  patient-level bootstrap CIs of run-averaged AUROC (all, view-matched, AP-only, PA-only) and of the method differences.
    Unit of resampling: the patient (Kermany patients contribute several images; RSNA has one image per patient).
    The same 2,000 resamples are applied to every run, so the CI describes test-patient sampling with the trained models
    held fixed; run-to-run variation is described by the mixed model of revision_analyses.py.
P2  threshold metrics at the source-validation Youden threshold (temperature-scaled probabilities, as in the notebook):
    sensitivity, specificity, PPV, NPV and confusion counts on the internal, external and hard-negative sets.
P3  diagnostics of the label-free weighted conformal calibration: effective sample size, weight concentration, overlap,
    and coverage when the likelihood-ratio model or the weights change.

usage: python -I -X utf8 patient_level_stats.py <results_root> <out_dir>
"""
import json, math, sys, warnings
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn.functional as F
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, roc_curve
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

warnings.filterwarnings("ignore")
ROOT, OUT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(exist_ok=True)
B = 2000
km, rm = pd.read_csv(ROOT / "cache" / "kermany_meta.csv"), pd.read_csv(ROOT / "cache" / "rsna_meta.csv")
kt, rt = km[km.split == "test"].reset_index(drop=True), rm[rm.split == "test"].reset_index(drop=True)
GROUPS = {"erm": ("main",), "anatoguard": ("main",), "lungmask": ("ablation", "baseline")}
RUNS = []
for d in sorted((ROOT / "runs").iterdir()):
    if (d / "DONE.json").exists() and not d.name.startswith("_"):
        i = json.load(open(d / "run_config.json"))
        if i["method"] in GROUPS and i["group"] in GROUPS[i["method"]]:
            RUNS.append((d, i))
print(len(RUNS), "runs")


def sm(z):
    z = z - z.max(1, keepdims=True); e = np.exp(z); return e / e.sum(1, keepdims=True)


def fit_temperature(z, y):                      # the notebook's routine (LBFGS on log T, float64)
    zt = torch.tensor(np.asarray(z), dtype=torch.float64); yt = torch.tensor(np.asarray(y), dtype=torch.long)
    logT = torch.zeros(1, dtype=torch.float64, requires_grad=True)
    opt = torch.optim.LBFGS([logT], lr=0.1, max_iter=200, line_search_fn="strong_wolfe")
    def closure():
        opt.zero_grad(); loss = F.cross_entropy(zt / torch.exp(logT), yt); loss.backward(); return loss
    opt.step(closure)
    return float(torch.exp(logT).clamp(0.05, 20.0))


def youden(y, p):
    fpr, tpr, thr = roc_curve(y, p); return float(np.clip(thr[np.argmax(tpr - fpr)], 1e-6, 1 - 1e-6))


# ------------------------------------------------------------------ bootstrap weights (patient clusters)
rng = np.random.default_rng(20261202)
def cluster_weights(groups, y):
    """B x n matrix of image weights: patients drawn with replacement, every image of a drawn patient counted"""
    codes, uniq = pd.factorize(groups)
    W = np.zeros((B, len(groups)))
    b = 0
    while b < B:
        cnt = np.bincount(rng.integers(0, len(uniq), len(uniq)), minlength=len(uniq)).astype(float)
        w = cnt[codes]
        if w[y == 1].sum() > 0 and w[y == 0].sum() > 0:
            W[b] = w; b += 1
    return W
SETS = {"kermany": (kt.patient_id.values, kt.label.values, None),
        "rsna": (rt.patient_id.values, rt.label.values, rt.view.fillna("NA").astype(str).values)}
WB = {k: cluster_weights(g, y) for k, (g, y, _) in SETS.items()}


def wauc(s, y, W):
    """weighted AUROC for each row of W; tied scores count one half (logits come from fp16 inference, so ties occur)"""
    o = np.argsort(s, kind="mergesort"); ss, ys, Ws = s[o], y[o], W[:, o]
    starts = np.r_[0, np.flatnonzero(np.diff(ss)) + 1]          # first index of each group of equal scores
    neg = np.add.reduceat(Ws * (ys == 0), starts, axis=1); pos = np.add.reduceat(Ws * (ys == 1), starts, axis=1)
    below = np.cumsum(neg, 1) - neg
    return (pos * (below + 0.5 * neg)).sum(1) / (pos.sum(1) * neg.sum(1))


def metric_boot(s, y, view, W, kind):
    """point estimate (W = ones) and bootstrap values for AUROC, AUROC within AP / PA, and view-matched AUROC"""
    if kind == "all":
        return wauc(s, y, W)
    if kind in ("AP", "PA"):
        m = view == kind; return wauc(s[m], y[m], W[:, m])
    num = den = 0.0
    for v in ("AP", "PA"):
        m = view == v; Wm = W[:, m]; ym = y[m]
        n1, n0 = (Wm * (ym == 1)).sum(1), (Wm * (ym == 0)).sum(1)
        num = num + wauc(s[m], ym, Wm) * n1 * n0; den = den + n1 * n0
    return num / den


rows_boot, rows_thr, rows_cm = [], [], []
VALS = {}                                         # (direction, test, kind, method) -> list over runs of (point, boot)
for d, info in RUNS:
    P = np.load(d / "preds.npz"); dr, meth = info["direction"], info["method"]
    T = fit_temperature(P["val_logits"], P["val_y"])
    thr = youden(P["val_y"], sm(P["val_logits"] / T)[:, 1])
    for key, role in (("test", "internal"), ("ext_test", "external"), ("hardneg", "hard negatives")):
        z, y = P[f"{key}_logits"], P[f"{key}_y"].astype(int)
        pred = (sm(z / T)[:, 1] >= thr).astype(int)
        tp, fn = int(((pred == 1) & (y == 1)).sum()), int(((pred == 0) & (y == 1)).sum())
        tn, fp = int(((pred == 0) & (y == 0)).sum()), int(((pred == 1) & (y == 0)).sum())
        div = lambda a, b: a / b if b else np.nan
        rows_thr.append(dict(run=d.name, direction=dr, method=meth, backbone=info["backbone"], seed=info["seed"], set=role,
                             threshold=thr, T=T, TP=tp, FN=fn, TN=tn, FP=fp, sens=div(tp, tp + fn), spec=div(tn, tn + fp),
                             ppv=div(tp, tp + fp), npv=div(tn, tn + fn), balacc=(div(tp, tp + fn) + div(tn, tn + fp)) / 2
                             if role != "hard negatives" else np.nan, fpr=div(fp, fp + tn)))
        if role == "hard negatives":
            continue
        dataset = ("kermany" if dr == "K2R" else "rsna") if role == "internal" else ("rsna" if dr == "K2R" else "kermany")
        g, ysets, view = SETS[dataset]
        assert (ysets == y).all(), (d.name, key, "label order differs from the meta file")
        s = z[:, 1] - z[:, 0]
        kinds = ("all",) if dataset == "kermany" else ("all", "matched", "AP", "PA")
        for kind in kinds:
            pt = float(metric_boot(s, y, view, np.ones((1, len(y))), kind)[0])
            bt = metric_boot(s, y, view, WB[dataset], kind)
            VALS.setdefault((dr, role, kind, meth), []).append((info["backbone"], info["seed"], pt, bt))

for (dr, role, kind, meth), lst in sorted(VALS.items()):
    pts = np.array([x[2] for x in lst]); bts = np.mean([x[3] for x in lst], 0)
    rows_boot.append(dict(direction=dr, test=role, metric=kind, method=meth, runs=len(lst), mean=pts.mean(), sd=pts.std(ddof=1),
                          ci_lo=np.percentile(bts, 2.5), ci_hi=np.percentile(bts, 97.5), contrast=""))
    if meth == "erm":
        continue
    ref = {(b, s_): bt for b, s_, _, bt in VALS[(dr, role, kind, "erm")]}
    refp = {(b, s_): p for b, s_, p, _ in VALS[(dr, role, kind, "erm")]}
    diff_b = np.mean([bt - ref[(b, s_)] for b, s_, _, bt in lst], 0)
    diff_p = np.mean([p - refp[(b, s_)] for b, s_, p, _ in lst])
    rows_boot.append(dict(direction=dr, test=role, metric=kind, method=f"{meth} - erm", runs=len(lst), mean=diff_p, sd=np.nan,
                          ci_lo=np.percentile(diff_b, 2.5), ci_hi=np.percentile(diff_b, 97.5), contrast="paired by backbone and seed",
                          p_boot=float(min(1.0, 2 * min((diff_b <= 0).mean(), (diff_b >= 0).mean())))))
PB = pd.DataFrame(rows_boot); PB.to_csv(OUT / "P1_patient_bootstrap.csv", index=False)
TH = pd.DataFrame(rows_thr); TH.to_csv(OUT / "P2_threshold_metrics_per_run.csv", index=False)
agg = TH.groupby(["direction", "set", "method"]).agg(
    runs=("run", "size"), sens=("sens", "mean"), sens_sd=("sens", "std"), spec=("spec", "mean"), spec_sd=("spec", "std"),
    ppv=("ppv", "mean"), ppv_sd=("ppv", "std"), npv=("npv", "mean"), npv_sd=("npv", "std"), balacc=("balacc", "mean"),
    fpr=("fpr", "mean"), TP=("TP", "mean"), FN=("FN", "mean"), TN=("TN", "mean"), FP=("FP", "mean")).reset_index()
agg.to_csv(OUT / "P2_threshold_metrics.csv", index=False)

# ------------------------------------------------------------------ P3: weighted conformal diagnostics
def weighted_q(s, w, w_test, a):
    o = np.argsort(s); s, w = s[o], w[o]
    cw = np.cumsum(w) / (w.sum() + w_test)
    j = np.searchsorted(cw, 1 - a - 1e-12)
    return np.inf if j >= len(s) else s[j]

def weighted_sets(ss, ys, ws, wt, pt, a=0.10):
    sets = np.zeros((len(pt), 2), bool)
    for c in (0, 1):
        m = ys == c
        qs = np.array([weighted_q(ss[m], ws[m], wt[i], a) for i in range(len(pt))])
        sets[:, c] = (1 - pt[:, c]) <= qs + 1e-12
    return sets

wrows = []
for d, info in RUNS:
    if info["method"] not in ("erm", "anatoguard"):
        continue
    P = np.load(d / "preds.npz")
    zs, ys, zu = P["cal_logits"], P["cal_y"], P["ext_cal_logits"]
    zt, yt = P["ext_test_logits"], P["ext_test_y"]
    feat = lambda z: np.c_[z[:, 1] - z[:, 0], z.sum(1)]
    ps, pt = sm(zs), sm(zt); ss = 1 - ps[np.arange(len(ys)), ys]
    ratio = len(zs) / len(zu)
    out = dict(direction=info["direction"], method=info["method"], backbone=info["backbone"], seed=info["seed"])
    for name, deg in (("quadratic", 2), ("linear", 1)):
        clf = make_pipeline(StandardScaler(), PolynomialFeatures(deg), LogisticRegression(C=1.0, max_iter=2000))
        X = np.r_[feat(zs), feat(zu)]; lab = np.r_[np.zeros(len(zs)), np.ones(len(zu))]
        clf.fit(X, lab)
        pr = lambda z: np.clip(clf.predict_proba(feat(z))[:, 1], 1e-6, 1 - 1e-6)
        ws, wt = pr(zs) / (1 - pr(zs)) * ratio, pr(zt) / (1 - pr(zt)) * ratio
        variants = {name: (ws, wt)}
        if name == "quadratic":
            out["domain_auc"] = roc_auc_score(lab, clf.predict_proba(X)[:, 1])
            for c in (0, 1):
                w_c = ws[ys == c]
                out[f"ess_{c}"] = w_c.sum() ** 2 / (w_c ** 2).sum()
                out[f"n_{c}"] = int((ys == c).sum())
                out[f"maxshare_{c}"] = w_c.max() / w_c.sum()
                out[f"top5share_{c}"] = np.sort(w_c)[::-1][:max(1, int(math.ceil(0.05 * len(w_c))))].sum() / w_c.sum()
            # overlap: target test images whose weight exceeds every source calibration weight of either class
            out["target_beyond_source_max"] = float((wt > ws.max()).mean())
            out["target_p_domain_gt_0.95"] = float((pr(zt) > 0.95).mean())
            for q in (95, 99):
                cap = np.percentile(ws, q)
                variants[f"trunc{q}"] = (np.minimum(ws, cap), np.minimum(wt, cap))
            variants["unweighted"] = (np.ones_like(ws), np.ones_like(wt))
        for vn, (a_, b_) in variants.items():
            S = weighted_sets(ss, ys, a_, b_, pt)
            out[f"cov_{vn}"] = S[np.arange(len(yt)), yt].mean(); out[f"refer_{vn}"] = (S.sum(1) != 1).mean()
    wrows.append(out)
WD = pd.DataFrame(wrows); WD.to_csv(OUT / "P3_weighted_cp_diagnostics_per_run.csv", index=False)
WS = WD.groupby(["direction", "method"]).mean(numeric_only=True).drop(columns=["seed"]).round(3).reset_index()
WS.to_csv(OUT / "P3_weighted_cp_diagnostics.csv", index=False)

pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
print(PB.round(3).to_string(index=False)); print(agg.round(3).to_string(index=False)); print(WS.to_string(index=False))
