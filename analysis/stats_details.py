"""Details for the statistical reporting of the revision (round 2).

* view-balancing weights w = p(v) / p(v | y) on the RSNA training split: range and effective sample size
* the mixed models of revision_analyses.py (R3) with their variance components, Wald z p-values and, as a
  small-sample check, p-values from a t distribution with (number of backbones - 1) degrees of freedom

usage: python -I -X utf8 stats_details.py <results_root> <out_dir>
"""
import json, sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
from scipy import stats
warnings.filterwarnings("ignore")
ROOT, OUT = Path(sys.argv[1]), Path(sys.argv[2])
rm = pd.read_csv(ROOT / "cache" / "rsna_meta.csv"); tr = rm[rm.split == "train"]
pv = tr.view.value_counts(normalize=True); pvy = tr.groupby("label").view.value_counts(normalize=True)
w = np.array([pv[v] / pvy[(y, v)] for v, y in zip(tr.view, tr.label)])
vb = dict(n=len(w), w_min=float(w.min()), w_max=float(w.max()), ess=float(w.sum() ** 2 / (w ** 2).sum()),
          ess_share=float(w.sum() ** 2 / (w ** 2).sum() / len(w)),
          minority_share_of_weight=float(w[((tr.view == "AP") & (tr.label == 0)) | ((tr.view == "PA") & (tr.label == 1))].sum() / w.sum()),
          cells={f"{v}_{y}": int(((tr.view == v) & (tr.label == y)).sum()) for v in ("AP", "PA") for y in (0, 1)})
M = pd.read_csv(OUT / "per_run_metrics.csv")
D = M[(M.group == "main") & M.method.isin(["erm", "anatoguard"])].copy()
D["ag"] = (D.method == "anatoguard").astype(int); D["r2k"] = (D.direction == "R2K").astype(int)
mm = {}
for y in ("AUC_ext", "AUC_int", "LAR_int", "SRI_int"):
    fit = smf.mixedlm(f"{y} ~ ag * r2k", D, groups="backbone", vc_formula={"bd": "0 + C(direction)"}).fit(reml=True)
    names = list(fit.fe_params.index); dfree = fit.model.n_groups - 1
    res = dict(var_backbone=float(fit.cov_re.iloc[0, 0]) if fit.cov_re.size else 0.0,
               var_backbone_direction=float(fit.vcomp[0]), var_residual=float(fit.scale), n=int(fit.nobs), groups=int(fit.model.n_groups))
    for lab, wts in (("K2R", {"ag": 1}), ("R2K", {"ag": 1, "ag:r2k": 1}), ("interaction", {"ag:r2k": 1})):
        r = np.zeros((1, len(names)))
        for k, v in wts.items(): r[0, names.index(k)] = v
        t = fit.t_test(r); est, se = float(np.squeeze(t.effect)), float(np.squeeze(t.sd))
        res[lab] = dict(est=est, se=se, z=est / se, p_wald=float(np.squeeze(t.pvalue)), p_t=float(2 * stats.t.sf(abs(est / se), dfree)),
                        ci_wald=[float(t.conf_int()[0][0]), float(t.conf_int()[0][1])],
                        ci_t=[est - stats.t.ppf(0.975, dfree) * se, est + stats.t.ppf(0.975, dfree) * se])
    mm[y] = res
json.dump(dict(view_balancing=vb, mixed_models=mm), open(OUT / "S_stats_details.json", "w"), indent=1)
print(json.dumps(vb, indent=1))
for y, r in mm.items():
    print(y, {k: (round(v["est"], 4), round(v["p_wald"], 4), round(v["p_t"], 4), [round(x, 3) for x in v["ci_t"]]) for k, v in r.items() if isinstance(v, dict)},
          'var', round(r["var_backbone"], 6), round(r["var_backbone_direction"], 6), round(r["var_residual"], 6))
