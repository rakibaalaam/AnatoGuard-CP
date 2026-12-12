# Where every reported value comes from

The notebook `AnatoGuard_CP_Pneumonia.ipynb` trains the 163 runs and writes, for each run, `runs/<run_id>/{run_config.json, history.json, preds.npz, best.pt}` and the summary tables in `results/tables/`. The scripts in `analysis/` read those run files (read-only) and write to `analysis/out/` or to the figure folders. No script retrains a model.

Run every script from `analysis/` with the notebook's output folder as the first argument:

```
python -I -X utf8 revision_analyses.py   <results_root> out
python -I -X utf8 patient_level_stats.py <results_root> out
python -I -X utf8 stats_details.py       <results_root> out
python -I -X utf8 sri_robustness.py      <results_root>          # needs the ResNet-50 checkpoints
python -I -X utf8 make_figures.py        <results_root> <fig_dir> fig1 fig2 fig4 fig5
python -I -X utf8 make_figure3_cam.py    <results_root> <fig_dir> # needs the two ResNet-50 K2R seed-42 checkpoints
python -I -X utf8 make_supp_figures.py   <results_root> <fig_dir>
```

`<results_root>` is the notebook folder (`MyDrive/AnatoGuard_Pneumonia/`); `preds.npz` and `best.pt` are not in this repository (see the README).

## Main text

| Item | Values | Source file(s) | Written by |
|---|---|---|---|
| Abstract, Results text | all numbers | the tables and outputs below | as below |
| Table 1 | related work | the cited papers | (literature) |
| Table 2 | images, patients, class counts, prevalence, lung area | `results/tables/Table01_datasets.csv`; leakage audit `Table02_leakage_audit.csv` | notebook |
| Table 3 | internal and external AUROC, external balanced accuracy (mean ± SD over 18 runs) | `analysis/out/per_run_metrics.csv`, `results/tables/Table05_internal_results.csv`, `Table06_external_results.csv`, `Table06b_lungmask_baseline.csv` | notebook, `revision_analyses.py` |
| Table 3 | external ECE after temperature scaling | `results/tables/Table10_calibration_uncertainty.csv` (`ECE_TS`) | notebook |
| Table 3 | view-matched AUROC | `results/tables/Table17_view_confound.csv`; patient-level version `analysis/out/P1_patient_bootstrap.csv` | notebook, `patient_level_stats.py` |
| Table 3 | mixed-model differences [95% CI] | `analysis/out/revision_report.json` (R3), `analysis/out/S_stats_details.json` | `revision_analyses.py`, `stats_details.py` |
| Table 4 | lung-occluded AUROC, SRI, LAR, pointing game, energy in box | `results/tables/Table12_shortcut_xai.csv`, `analysis/out/per_run_metrics.csv` | notebook |
| Table 5 | conformal coverage and referral rate (source, AdaBN, full target calibration) | `results/tables/Table11_conformal_triage.csv` | notebook |
| Table 5 | weighted source calibration | `analysis/out/R2b_weighted_conformal.csv` | `revision_analyses.py` |
| Figure 1 | study overview (diagram) | none | `make_figures.py fig1` |
| Figure 2 | shortcut audit panels | `analysis/out/per_run_metrics.csv`, `results/tables/Table12_shortcut_xai.csv` | `make_figures.py fig2` |
| Figure 3 | class-evidence maps | ResNet-50 K2R seed-42 checkpoints; cases and probabilities in `analysis/out/figure3_cases.csv` | `make_figure3_cam.py` |
| Figure 4 | view-matched AUROC, view encoding, opacity probability by view | `analysis/out/fig4_k2r.csv`, `fig4_r2k.csv`, `results/tables/Table17_view_confound.csv` | `make_figures.py fig4` |
| Figure 5 | target recalibration curves, view-by-class coverage | `results/tables/Table15_fewshot_recalibration.csv`, `analysis/out/R2a_cells_resplits.csv`, `R2a_cells_fixed_split.csv` | `make_figures.py fig5` |

## Supplementary Material

| Item | Source file(s) | Written by |
|---|---|---|
| Table S1 | `results/registry.json` (163 run IDs) | notebook |
| Tables S2–S4 | `results/tables/Table03_hyperparameters.csv`, `Table04_complexity.csv`, `Table02_leakage_audit.csv` | notebook |
| Table S5 | `results/tables/Table12_shortcut_xai.csv` | notebook |
| Tables S6, S7 | `results/tables/Table13_lambda_sensitivity.csv`, `Table13b_rrr_lambda.csv` | notebook |
| Table S8 | `results/tables/Table11_conformal_triage.csv` (α = 0.05) | notebook |
| Table S9 | `results/tables/Table20_kermany_subtypes.csv` | notebook |
| Table S10 | `results/tables/Table09_ablation.csv`, `Table17_view_confound.csv` (view-matched column) | notebook |
| Table S11 | `analysis/sri_robustness.csv` | `sri_robustness.py` |
| Table S12 | `analysis/out/R4_mask_quality_sensitivity.csv` | `revision_analyses.py` |
| Table S13 | `analysis/out/R2a_cells_fixed_split.csv`, `R2a_cells_resplits.csv` | `revision_analyses.py` |
| Table S14 | `analysis/out/R2b_weighted_conformal.csv` | `revision_analyses.py` |
| Table S15 | `analysis/out/revision_report.json` (R5) | `revision_analyses.py` |
| Table S16 | `analysis/out/P1_patient_bootstrap.csv` | `patient_level_stats.py` |
| Table S17 | `analysis/out/P2_threshold_metrics.csv` (per run: `P2_threshold_metrics_per_run.csv`) | `patient_level_stats.py` |
| Table S18 | `analysis/out/P3_weighted_cp_diagnostics.csv` (per run: `P3_weighted_cp_diagnostics_per_run.csv`) | `patient_level_stats.py` |
| Table S19, Section S17 | `analysis/out/S_stats_details.json` | `stats_details.py` |
| Table S20 | `results/tables/Table14_hypotheses.csv` (H1–H4), `Table14b_secondary_hypotheses.csv` (H6–H9, Holm-adjusted p), `Table15_fewshot_recalibration.csv` (H5) | notebook |
| Figures S1–S3, S5, S7, S8, S10 | recomputed from `preds.npz`, `history.json` and `analysis/out/per_run_metrics.csv`; plotted values in `analysis/out/supplementary_figures/s*_values.csv` | `make_supp_figures.py` |
| Figure S4 | `results/tables/Table11_conformal_triage.csv` | notebook (`results/figures/Fig14_conformal_triage`) |
| Figure S6 | `results/tables/Table09_ablation.csv` | notebook (`results/figures/Fig17_ablation`) |
| Figure S9 | `results/tables/Table08a_DeLong_McNemar.csv` | notebook (`results/figures/Fig20_forest_dAUC`) |

## Checks that tie the scripts to the notebook

- `make_supp_figures.py` reproduces Table 7 (ResNet-50 seed-ensemble AUROC), Table 13 (λ sweep) and Table 13b (RRR) exactly at three decimals.
- `patient_level_stats.py` prints the run-averaged AUROCs next to their patient-level intervals (`analysis/out/P_log.txt`); they equal Table 3 (for example K2R external 0.910 / 0.926 / 0.886 for ERM, lung-masked input and AnatoGuard, and view-matched 0.812 / 0.840 / 0.748).
- `make_figure3_cam.py` checks that the recomputed logits equal the stored `preds.npz` logits (largest difference 0.15, at most 1.1% of the logit: fp16 on the GPU against fp32 on the CPU).
