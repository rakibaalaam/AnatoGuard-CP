# AnatoGuard-CP – results summary (2026-11-17 15:51)

Finished runs: 163 / 163 | representative backbone (fixed in advance): ResNet-50

## Figures
- **Fig01_framework**: Overview of AnatoGuard-CP: data protocol, anatomical prior, anatomy-guided training (CCBS + LAC) and shift-aware conformal triage.
- **Fig02_samples**: Representative pediatric (Kermany) and adult (RSNA) radiographs: automatically derived lung masks and RSNA bounding boxes, the lung-only and lung-occluded inputs used by the shortcut audit, and a cross-class background swap (CCBS) example.
- **Fig03_dataset_shift**: (a) Class composition of all splits; (b) images per patient; (c) lung-area and (d) intensity distributions revealing the pediatric↔adult shift.
- **Fig04_leakage_audit**: Image-level leakage audit: maximum normalised cross-correlation (64×64 thumbnails) between each test image and the training pool, with the most similar pair shown for visual verification.
- **Fig05_training_curves**: Training cross-entropy and validation AUROC (mean ± SD over seeds) for ERM and AnatoGuard in both transfer directions.
- **Fig06_ROC**: ROC curves of seed-ensembles (ERM dashed, AnatoGuard solid) on internal and external test sets for both directions.
- **Fig07_PR**: Precision–recall curves of seed-ensembles; dotted line = prevalence.
- **Fig08_confusion**: Confusion matrices (ResNet-50 seed-ensemble, validation-selected threshold).
- **Fig09_generalization_gap**: Internal (●) versus external (△) AUROC per backbone (mean ± SD over seeds); line length = generalisation gap.
- **Fig10_shortcut_audit**: Shortcut audit. (a) Counterfactual inputs (Kermany test pneumonia cases); (b) AUROC on original, lung-occluded and lung-only images (mean ± SD over seeds; AUROC below 0.5 = inverse ranking); (c) Shortcut Reliance Index per seed and mean.
- **Fig11_CAM_gallery**: Class-evidence maps (ResNet-50, K2R, seed 42) for internal and external pneumonia cases drawn at random (fixed seed) from all test pneumonia images, not selected by appearance. White: lung mask; red: RSNA box.
- **Fig12_XAI_quantitative**: Quantitative explanation analysis: (a,b) lung attribution ratio; (c) pointing game and energy-in-box against RSNA boxes, with trivial baselines.
- **Fig13_reliability**: Reliability diagrams (ResNet-50, pooled over seeds) before and after temperature scaling fitted on source validation data.
- **Fig14_conformal_triage**: Conformal triage at α = 0.1: coverage and referral rate in-distribution and under shift, and the effect of AdaBN and target recalibration (mean ± SD over backbones × seeds).
- **Fig15_fewshot_recalibration**: Labelled-data budget for restoring conformal validity at a new site: target coverage (mean ± SD over backbones × seeds) and referral rate versus the number of labelled target calibration images; 100 random draws each. Per-class sizes k satisfy (k+1)(1−α) ∈ ℕ, so the expected coverage under exchangeability is exactly 1 − α.
- **Fig16_risk_coverage**: Risk–coverage curves for selective prediction (ResNet-50 seed-ensemble); lower AURC is better.
- **Fig17_ablation**: Ablation and comparison methods on ResNet-50 (large dot = mean ± SD, small dots = seeds): LAC and CCBS, the lung-masked-input alternative, an RRR-style input-gradient constraint, and view balancing (VB, RSNA source only).
- **Fig18_lambda_sensitivity**: Sensitivity to the LAC weight λ (ResNet-50, K2R; 3 seed(s), mean ± SD, small dots = seeds; λ = 0 is CCBS only); dotted line = default λ.
- **Fig19_efficiency**: Accuracy–efficiency trade-off: external AUROC versus GFLOPs (marker area ∝ parameters; labels give batch-1 latency).
- **Fig20_forest_dAUC**: Paired-bootstrap ΔAUROC (seed-ensembles) with Holm-adjusted DeLong p-values; blue = significant improvement.
- **Fig21_tsne_domain**: t-SNE of penultimate embeddings (ResNet-50, K2R); the domain-probe AUROC measures how separable source and target remain (lower = more domain-invariant).
- **Fig22_hardneg_adabn**: (a) False positives on RSNA abnormal-but-not-opacity radiographs; (b) effect of unsupervised AdaBN adaptation on external AUROC and ECE.
- **Fig23_view_confound**: RSNA view-position confound. View position alone predicts the RSNA label with AUROC 0.818. (a, b) Pediatric → Adult (Kermany → RSNA): raw AUROC (hollow) versus view-matched AUROC, which compares only images of the same view (filled); mean ± SD over seeds. (c) With RSNA as the training source: view encoding of the score among normal films (0.5 = none) and view-matched AUROC, with and without view balancing (VB); small dots = runs. (d) Scores of normal radiographs by view.
- **Fig24_decision_curves**: Decision-curve analysis (ResNet-50 seed-ensembles, temperature-scaled probabilities): net benefit versus threshold probability against treat-all and treat-none. Test-set prevalence is fixed by the study design (RSNA test 50%), so absolute net benefit at clinical prevalence differs.
- **Fig25_rrr_lambda**: RRR-style input-gradient constraint at the matched λ = 0.5 and at higher λ (ResNet-50, seed(s) 42; exploratory check added in v1.6). (a) Each run's own training penalty per epoch (RRR: share of input-gradient energy outside the lungs; LAC: share of CAM energy outside the lungs). (b–d) External AUROC, internal LAR and internal SRI versus λ; horizontal lines = LAC only on the same seed(s).

## Tables
- **Table01_datasets**: Datasets, splits and class balance (patient-disjoint).
- **Table02_leakage_audit**: Leakage audit: patient-ID overlap and image-level near-duplicates (64×64 thumbnail NCC) between splits.
- **Table03_hyperparameters**: Training hyper-parameters and computing environment.
- **Table04_complexity**: Backbone complexity: parameters, FLOPs and batch-1 latency.
- **Table05_internal_results**: Internal test performance (mean ± SD over seeds).
- **Table06_external_results**: External (cross-population) test performance (mean ± SD over seeds); AUC_broadneg (K2R only) adds RSNA 'No Lung Opacity / Not Normal' images to the negatives.
- **Table05b_dedup_sensitivity**: Internal-test AUROC with and without the test images that are near-duplicates (NCC ≥ 0.98) of the training pool.
- **Table06b_lungmask_baseline**: Lung-masked-input baseline versus ERM and AnatoGuard on every backbone (mean ± SD over seeds).
- **Table07_ensemble_CI**: Seed-ensemble performance with bootstrap 95% confidence intervals.
- **Table08a_DeLong_McNemar**: Paired comparison of AnatoGuard vs ERM seed-ensembles: ΔAUROC (paired bootstrap 95% CI), DeLong and McNemar tests with Holm correction.
- **Table08b_Wilcoxon**: Wilcoxon signed-rank tests over (backbone, seed) pairs, AnatoGuard vs ERM.
- **Table09_ablation**: Ablation and comparison methods on ResNet-50 (mean ± SD over seeds; for the lung-masked input the lung-occluded image is blank, so its SRI is 0 by construction): LAC and CCBS, lung-masked input, RRR-style input-gradient constraint, and view balancing (RSNA source only).
- **Table10_calibration_uncertainty**: Calibration and selective-prediction metrics before/after temperature scaling, and with AdaBN.
- **Table11_conformal_triage**: Conformal triage (Mondrian split conformal): coverage, class-conditional coverage, set size, referral rate and selective accuracy (mean/SD over backbones × seeds).
- **Table12_shortcut_xai**: Shortcut audit and quantitative explanation metrics. SRI is clipped at 0; SRI_raw is unclipped (negative = lung-occluded images ranked inversely). LSR exceeds 1 when lung-only images are ranked better than full images.
- **Table13_lambda_sensitivity**: Sensitivity to the LAC weight λ (ResNet-50, K2R; mean ± SD over 3 seed(s); a single seed gives no SD).
- **Table13b_rrr_lambda**: RRR-style input-gradient constraint at the matched λ and at higher λ, with LAC only (λ = 0.5) on the same seed(s) as reference (exploratory check added in v1.6; mean over seeds). pen_first / pen_best / pen_last = the run's own training penalty (share of attribution energy outside the lungs: input gradients for RRR, CAM for LAC) at the first epoch, the selected epoch and the last epoch.
- **Table08c_method_comparisons**: Seed-ensemble comparisons of the additional methods per backbone: ΔAUROC = second − first method named in 'comparison' (paired bootstrap 95% CI), DeLong and McNemar tests, DeLong p Holm-corrected within each comparison, direction and set.
- **Table14b_secondary_hypotheses**: Secondary hypotheses H6–H9 (registered in v1.4 before the additional runs): paired Wilcoxon signed-rank tests over matched (backbone, seed) pairs, Holm-corrected as one family; delta = new − reference.
- **Table18_decision_curve**: Net benefit at threshold probabilities 0.1–0.5 (temperature-scaled probabilities, mean ± SD over runs) against treat-all; treat-none = 0. 'all backbones' pools the methods trained on every backbone; the ResNet-50 block compares every method on one backbone. Prevalence is fixed by the study design.
- **Table19_conformal_by_view**: Conformal coverage within view × class cells of the RSNA test set (Kermany → RSNA) for source calibration, class-conditional target recalibration and view × class target recalibration (mean ± SD over runs; scopes as in Table 18).
- **Table20_kermany_subtypes**: Kermany test set by pneumonia subtype: AUROC of each subtype against normal films and sensitivity/specificity at the validation-selected threshold (mean ± SD over runs; scopes as in Table 18).
- **Table14_hypotheses**: Pre-registered hypotheses H1–H5: outcome of paired Wilcoxon tests. For H5 the mean_* columns give the smallest labelled target budget n (both classes) whose conformal quantile is finite and whose mean coverage reaches 1 − α − 0.01; budgets with an infinite quantile (full sets, trivial coverage) are excluded.
- **Table16_rsna_subgroups**: AUROC on the RSNA test set by view position, sex and age (mean ± SD over seeds). View position alone predicts the label with AUROC 0.818 (AP films: 79% of opacity vs 15% of normal images), so the within-view and view-matched columns are the confound-free estimates. ViewEnc_normals = AUROC with which the score separates AP from PA normal films.
- **Table17_view_confound**: RSNA view-position confound: raw AUROC, within-view AUROC, view-matched AUROC (positive/negative pairs of the same view) and view encoding of the score among normals and opacities (mean ± SD over backbones × seeds, or seeds for the ablation backbone).
- **Table17b_view_confound_tests**: Exploratory (post hoc) Wilcoxon signed-rank tests over matched (backbone, seed) pairs on the RSNA test set; delta = second − first method named in 'comparison' (written 'second vs first').
- **Table15_fewshot_recalibration**: Few-shot target recalibration with k labelled target images per class (n = 2k): coverage (mean/SD over backbones × seeds), coverage_p10 = 10th percentile over 100 random draws (an unlucky calibration draw), set size and referral rate. finite_q = False: the quantile is infinite, every set is full and coverage is trivially 1.

## Hypotheses
| Hypothesis   | Statement                                                        |   n_pairs |   mean_ERM |   mean_AnatoGuard |    delta |        p | Supported   | Note                                                                                                                               |
|:-------------|:-----------------------------------------------------------------|----------:|-----------:|------------------:|---------:|---------:|:------------|:-----------------------------------------------------------------------------------------------------------------------------------|
| H1           | AnatoGuard increases lung attribution (LAR, internal test)       |        36 |     0.439  |            0.8776 |   0.4386 |   0      | Yes         |                                                                                                                                    |
| H2           | AnatoGuard lowers shortcut reliance (SRI, internal test)         |        36 |     0.6131 |            0.0839 |  -0.5293 |   0      | Yes         | SRI is clipped at 0; Table12 also gives the unclipped SRI_raw and AUC_occ                                                          |
| H3           | AnatoGuard improves external AUROC (both directions)             |        36 |     0.912  |            0.8994 |  -0.0126 |   0.0797 | No          | raw AUROC; Table17 gives the view-matched AUROC on RSNA                                                                            |
| H4           | AnatoGuard shrinks the external conformal coverage gap (α=0.10)  |        36 |     0.3057 |            0.305  |  -0.0007 |   0.9687 | No          |                                                                                                                                    |
| H5           | Few-shot target recalibration restores nominal coverage (α=0.10) |       nan |    18      |           18      | nan      | nan      | Yes         | mean_* = smallest labelled target budget n (both classes) with a finite quantile; referral rate at that n: ERM 26%, AnatoGuard 30% |

## Secondary hypotheses (H6–H9, Holm-corrected)
| Hypothesis   | Statement                                                                                                    |   n |   mean_reference |   mean_new |   delta |      p | Note                                                     |   p_Holm | Supported   |
|:-------------|:-------------------------------------------------------------------------------------------------------------|----:|-----------------:|-----------:|--------:|-------:|:---------------------------------------------------------|---------:|:------------|
| H6           | Lung-masked input improves external AUROC over ERM (both directions)                                         |  36 |           0.912  |     0.922  |  0.0099 | 0.0915 | paired over direction × backbone × seed                  |   0.0915 | No          |
| H7           | View-balanced training lowers view encoding among RSNA normals (RSNA → Kermany, RSNA test)                   |  18 |           0.7521 |     0.4963 | -0.2559 | 0      |                                                          |   0      | Yes         |
| H8           | View-balanced training improves external AUROC (RSNA → Kermany)                                              |  18 |           0.9138 |     0.8911 | -0.0227 | 0.0066 |                                                          |   0.0132 | No          |
| H9           | With lung-only input the score still separates AP from PA normal films (view encoding > 0.5; Kermany → RSNA) |  18 |           0.5    |     0.9006 |  0.4006 | 0      | one-sample Wilcoxon against 0.5; mean_reference = chance |   0      | Yes         |

## Seed-ensemble AUROC (95% CI)
- K2R · Internal test · ResNet-50 · ERM baseline: 0.994 [0.989, 0.997]
- K2R · External test · ResNet-50 · ERM baseline: 0.927 [0.910, 0.941]
- K2R · Internal test · ResNet-50 · AnatoGuard (LAC+CCBS): 0.990 [0.982, 0.997]
- K2R · External test · ResNet-50 · AnatoGuard (LAC+CCBS): 0.908 [0.890, 0.925]
- K2R · Internal test · DenseNet-121 · ERM baseline: 0.993 [0.988, 0.997]
- K2R · External test · DenseNet-121 · ERM baseline: 0.926 [0.910, 0.939]
- K2R · Internal test · DenseNet-121 · AnatoGuard (LAC+CCBS): 0.984 [0.973, 0.993]
- K2R · External test · DenseNet-121 · AnatoGuard (LAC+CCBS): 0.919 [0.902, 0.933]
- K2R · Internal test · EfficientNet-B0 · ERM baseline: 0.990 [0.981, 0.996]
- K2R · External test · EfficientNet-B0 · ERM baseline: 0.930 [0.914, 0.943]
- K2R · Internal test · EfficientNet-B0 · AnatoGuard (LAC+CCBS): 0.987 [0.976, 0.996]
- K2R · External test · EfficientNet-B0 · AnatoGuard (LAC+CCBS): 0.881 [0.859, 0.900]
- K2R · Internal test · MobileNetV2 · ERM baseline: 0.990 [0.982, 0.996]
- K2R · External test · MobileNetV2 · ERM baseline: 0.936 [0.923, 0.948]
- K2R · Internal test · MobileNetV2 · AnatoGuard (LAC+CCBS): 0.971 [0.955, 0.985]
- K2R · External test · MobileNetV2 · AnatoGuard (LAC+CCBS): 0.903 [0.884, 0.920]
- K2R · Internal test · ConvNeXt-T · ERM baseline: 0.994 [0.989, 0.998]
- K2R · External test · ConvNeXt-T · ERM baseline: 0.915 [0.898, 0.930]
- K2R · Internal test · ConvNeXt-T · AnatoGuard (LAC+CCBS): 0.973 [0.956, 0.987]
- K2R · External test · ConvNeXt-T · AnatoGuard (LAC+CCBS): 0.902 [0.883, 0.920]
- K2R · Internal test · Swin-T · ERM baseline: 0.992 [0.987, 0.997]
- K2R · External test · Swin-T · ERM baseline: 0.884 [0.864, 0.903]
- K2R · Internal test · Swin-T · AnatoGuard (LAC+CCBS): 0.973 [0.958, 0.986]
- K2R · External test · Swin-T · AnatoGuard (LAC+CCBS): 0.905 [0.887, 0.923]
- R2K · Internal test · ResNet-50 · ERM baseline: 0.982 [0.976, 0.988]
- R2K · External test · ResNet-50 · ERM baseline: 0.924 [0.901, 0.943]
- R2K · Internal test · ResNet-50 · AnatoGuard (LAC+CCBS): 0.986 [0.980, 0.990]
- R2K · External test · ResNet-50 · AnatoGuard (LAC+CCBS): 0.928 [0.905, 0.947]
- R2K · Internal test · DenseNet-121 · ERM baseline: 0.987 [0.981, 0.991]
- R2K · External test · DenseNet-121 · ERM baseline: 0.958 [0.942, 0.969]
- R2K · Internal test · DenseNet-121 · AnatoGuard (LAC+CCBS): 0.990 [0.985, 0.994]
- R2K · External test · DenseNet-121 · AnatoGuard (LAC+CCBS): 0.939 [0.922, 0.956]
- R2K · Internal test · EfficientNet-B0 · ERM baseline: 0.984 [0.978, 0.989]
- R2K · External test · EfficientNet-B0 · ERM baseline: 0.908 [0.884, 0.930]
- R2K · Internal test · EfficientNet-B0 · AnatoGuard (LAC+CCBS): 0.986 [0.980, 0.990]
- R2K · External test · EfficientNet-B0 · AnatoGuard (LAC+CCBS): 0.930 [0.908, 0.949]
- R2K · Internal test · MobileNetV2 · ERM baseline: 0.982 [0.975, 0.987]
- R2K · External test · MobileNetV2 · ERM baseline: 0.898 [0.872, 0.923]
- R2K · Internal test · MobileNetV2 · AnatoGuard (LAC+CCBS): 0.983 [0.976, 0.989]
- R2K · External test · MobileNetV2 · AnatoGuard (LAC+CCBS): 0.886 [0.858, 0.911]
- R2K · Internal test · ConvNeXt-T · ERM baseline: 0.989 [0.985, 0.993]
- R2K · External test · ConvNeXt-T · ERM baseline: 0.944 [0.927, 0.962]
- R2K · Internal test · ConvNeXt-T · AnatoGuard (LAC+CCBS): 0.989 [0.984, 0.993]
- R2K · External test · ConvNeXt-T · AnatoGuard (LAC+CCBS): 0.960 [0.945, 0.973]
- R2K · Internal test · Swin-T · ERM baseline: 0.987 [0.981, 0.991]
- R2K · External test · Swin-T · ERM baseline: 0.972 [0.961, 0.982]
- R2K · Internal test · Swin-T · AnatoGuard (LAC+CCBS): 0.987 [0.981, 0.992]
- R2K · External test · Swin-T · AnatoGuard (LAC+CCBS): 0.959 [0.942, 0.973]

## RSNA view-position confound
- View position alone predicts the RSNA label with AUROC 0.818 (AP films: 79% of opacity vs 15% of normal images).
- Table16/Table17 give within-view and view-matched AUROC; Fig23 shows the effect.

Mean over available runs (ablation methods: ablation backbone only):
```
                                  AUC_all  AUC_viewmatched  ViewEnc_normals
direction role     method                                                  
K2R       external anatoguard       0.886            0.748            0.910
                   ccbs             0.915            0.813            0.896
                   erm              0.910            0.812            0.901
                   lac              0.885            0.764            0.891
                   lungmask         0.926            0.840            0.901
                   rrr              0.852            0.726            0.754
R2K       internal anatoguard       0.982            0.963            0.696
                   anatoguard_vb    0.978            0.960            0.472
                   ccbs             0.981            0.961            0.734
                   erm              0.981            0.960            0.752
                   erm_vb           0.977            0.959            0.496
                   lac              0.984            0.965            0.725
                   lungmask         0.984            0.967            0.728
                   rrr              0.967            0.929            0.776
```

Exploratory paired tests:
```
direction     role                                           comparison          metric  n_pairs  mean_a  mean_b   delta      p
      K2R external                AnatoGuard (LAC+CCBS) vs ERM baseline         AUC_all       18  0.9103  0.8859 -0.0243 0.0237
      K2R external                AnatoGuard (LAC+CCBS) vs ERM baseline AUC_viewmatched       18  0.8117  0.7485 -0.0633 0.0047
      K2R external                AnatoGuard (LAC+CCBS) vs ERM baseline ViewEnc_normals       18  0.9007  0.9105  0.0098 0.1674
      K2R external                    Lung-masked input vs ERM baseline         AUC_all       18  0.9103  0.9265  0.0162 0.0599
      K2R external                    Lung-masked input vs ERM baseline AUC_viewmatched       18  0.8117  0.8397  0.0280 0.1187
      K2R external                    Lung-masked input vs ERM baseline ViewEnc_normals       18  0.9007  0.9006 -0.0000 0.8650
      K2R external           AnatoGuard (LAC+CCBS) vs Lung-masked input         AUC_all       18  0.9265  0.8859 -0.0406 0.0001
      K2R external           AnatoGuard (LAC+CCBS) vs Lung-masked input AUC_viewmatched       18  0.8397  0.7485 -0.0912 0.0001
      K2R external           AnatoGuard (LAC+CCBS) vs Lung-masked input ViewEnc_normals       18  0.9006  0.9105  0.0099 0.1674
      K2R external  RRR-style input-gradient constraint vs ERM baseline         AUC_all        3  0.9128  0.8518 -0.0610 0.2500
      K2R external  RRR-style input-gradient constraint vs ERM baseline AUC_viewmatched        3  0.8122  0.7258 -0.0863 0.2500
      K2R external  RRR-style input-gradient constraint vs ERM baseline ViewEnc_normals        3  0.8738  0.7537 -0.1201 0.2500
      R2K internal                AnatoGuard (LAC+CCBS) vs ERM baseline         AUC_all       18  0.9810  0.9821  0.0011 0.2645
      R2K internal                AnatoGuard (LAC+CCBS) vs ERM baseline AUC_viewmatched       18  0.9603  0.9631  0.0027 0.1540
      R2K internal                AnatoGuard (LAC+CCBS) vs ERM baseline ViewEnc_normals       18  0.7521  0.6957 -0.0565 0.0182
      R2K internal                    Lung-masked input vs ERM baseline         AUC_all       18  0.9810  0.9840  0.0030 0.0028
      R2K internal                    Lung-masked input vs ERM baseline AUC_viewmatched       18  0.9603  0.9666  0.0062 0.0047
      R2K internal                    Lung-masked input vs ERM baseline ViewEnc_normals       18  0.7521  0.7282 -0.0240 0.3465
      R2K internal           AnatoGuard (LAC+CCBS) vs Lung-masked input         AUC_all       18  0.9840  0.9821 -0.0019 0.0237
      R2K internal           AnatoGuard (LAC+CCBS) vs Lung-masked input AUC_viewmatched       18  0.9666  0.9631 -0.0035 0.0599
      R2K internal           AnatoGuard (LAC+CCBS) vs Lung-masked input ViewEnc_normals       18  0.7282  0.6957 -0.0325 0.2645
      R2K internal  RRR-style input-gradient constraint vs ERM baseline         AUC_all        3  0.9766  0.9665 -0.0101 0.2500
      R2K internal  RRR-style input-gradient constraint vs ERM baseline AUC_viewmatched        3  0.9498  0.9288 -0.0210 0.2500
      R2K internal  RRR-style input-gradient constraint vs ERM baseline ViewEnc_normals        3  0.7067  0.7759  0.0692 0.2500
      R2K internal                 ERM + view balancing vs ERM baseline         AUC_all       18  0.9810  0.9767 -0.0043 0.0139
      R2K internal                 ERM + view balancing vs ERM baseline AUC_viewmatched       18  0.9603  0.9594 -0.0009 0.8650
      R2K internal                 ERM + view balancing vs ERM baseline ViewEnc_normals       18  0.7521  0.4963 -0.2559 0.0000
      R2K internal AnatoGuard + view balancing vs AnatoGuard (LAC+CCBS)         AUC_all        3  0.9815  0.9777 -0.0039 0.2500
      R2K internal AnatoGuard + view balancing vs AnatoGuard (LAC+CCBS) AUC_viewmatched        3  0.9596  0.9605  0.0008 1.0000
      R2K internal AnatoGuard + view balancing vs AnatoGuard (LAC+CCBS) ViewEnc_normals        3  0.6576  0.4720 -0.1855 0.2500
```