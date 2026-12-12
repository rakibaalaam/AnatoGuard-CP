# Analysis plan (extract)

This file is an extract of the study's internal research-design document. It was copied into the repository on 25 November 2026, during the revision of the manuscript. The plan was written and versioned privately before the runs it covers. It was **not** registered with a public registry and carries **no external timestamp**, so readers can only take its dates on trust. The notebook version history (first cell of `AnatoGuard_CP_Pneumonia.ipynb`) records the same version notes.

## 1. Primary hypotheses (notebook v1.0–v1.3, set before the 72 main runs)

| | Hypothesis | Test |
|---|---|---|
| H1 | AnatoGuard raises the lung attribution ratio (LAR) over ERM | Paired Wilcoxon over backbone × seed × direction |
| H2 | AnatoGuard lowers the shortcut reliance index (SRI) on lung-occluded images | Paired Wilcoxon |
| H3 | AnatoGuard improves external AUROC in both directions | DeLong per pair with Holm correction; paired Wilcoxon over pairs |
| H4 | Under shift, conformal coverage falls below 1 − α, and the shortfall is smaller with AnatoGuard | Coverage gap against nominal, paired Wilcoxon |
| H5 | A small labeled target calibration set restores nominal coverage | Few-shot curve, k = 4–199 labeled images per class, 100 draws; only budgets with a finite conformal quantile count |

H1 and H2 use the training lung masks, so they are manipulation checks: they show that training did what it was designed to do, not that the model became more correct.

## 2. Secondary hypotheses (notebook v1.4, set before its 65 comparison runs; one Holm family)

| | Hypothesis | Test |
|---|---|---|
| H6 | A lung-masked input improves external AUROC over ERM in both directions | Paired Wilcoxon over direction × backbone × seed |
| H7 | View-balanced training lowers the view encoding of the score among RSNA normal films (RSNA source) | Paired Wilcoxon over backbone × seed |
| H8 | View-balanced training improves external AUROC (RSNA → Kermany) | Paired Wilcoxon over backbone × seed |
| H9 | With lung-only input, the score still separates AP from PA normal films (view encoding > 0.5, Kermany → RSNA) | One-sample Wilcoxon against 0.5 |

H6 and H9 were prompted by the ResNet-50 ablation of the first round of runs, so they are confirmatory only for the five other backbones. H7 and H8 were written before any view-balanced model was trained.

## 3. Settings fixed before training (not tuned)

| Setting | Value |
|---|---|
| LAC weight λ, warm-up | 0.5, linear ramp over the first 2 epochs |
| CCBS probability p | 0.5 per training image, donor of the opposite class from the same batch |
| Mask operations | LAC mask dilated by 5 px; CCBS keep mask: union of both lung masks dilated by 9 px, edge feathered over 11 px |
| Occlusion audit | lung mask dilated by 6 px, filled with the mean Kermany training intensity |
| Optimizer | AdamW, learning rate 2 × 10⁻⁴ (backbone) and 2 × 10⁻³ (head), weight decay 0.05, 1 warm-up epoch, cosine decay |
| Training length | batch size 32, at most 15 epochs, early stopping with patience 5 on validation cross-entropy |
| Seeds | 42, 1337, 2024 |
| Conformal level | α = 0.10 (main) and 0.05 |
| Decision threshold | Youden's J on source validation data, never on test data |

The λ sweep (0.1, 0.25, 1, 2; first seed in the core runs, all seeds from v1.4) and the RRR runs at λ = 2 and 5 (v1.6) are sensitivity analyses; λ was not tuned on them.

## 4. Analysis corrections recorded before the write-up (v1.3)

* The first H5 rule accepted budgets so small that the conformal quantile is infinite. Such prediction sets contain both classes, so their coverage is 1 by construction. v1.3 counts only budgets with a finite quantile and reports the referral rate at that budget.
* `np.quantile(..., method="higher")` was replaced by the exact k-th order statistic; the old rule was one order statistic too conservative.

Neither change touched training, and neither changed a hypothesis.

## 5. Analyses added during the revision (post hoc, November 2026)

These were not in the plan. They answer reviewer-style questions and are reported as post hoc in the manuscript and in `analysis/`:

* a linear mixed-effects model for the AnatoGuard − ERM contrasts (random intercept for backbone, backbone × direction variance component);
* label-free weighted split conformal prediction (likelihood-ratio weights from a domain classifier);
* 500 shared re-splits of the 1,800 labeled RSNA images for view-by-class coverage;
* SRI under five further occlusion settings (dilation 0, 12 and 18 px; per-image background mean; inpainting) for the ResNet-50 main runs;
* the shortcut audit in the better and worse halves of the pediatric lung masks;
* a check of the near-duplicate threshold (NCC ≥ 0.98) on altered copies of 300 images.
