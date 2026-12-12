# AnatoGuard-CP

Code, split definitions and run-level results for the article

> Alam, R., Sayeed, M. S., & Abdul Razak, S. F. *Lung Constraints Change Where Pneumonia Classifiers Look but Not How They Transfer: A Bidirectional Pediatric–Adult Chest X-Ray Audit with Conformal Triage.*

The study trains pneumonia classifiers on pediatric chest X-rays (Kermany) and tests them on adult radiographs (RSNA), and the reverse. It asks two questions. Does a lung constraint make the classifier transfer better? And what does it take to keep conformal triage valid at a new site?

## What is in this repository

| Path | Content |
|---|---|
| `AnatoGuard_CP_Pneumonia.ipynb` | The single Google Colab notebook that downloads the data, builds the splits and lung masks, trains all 163 runs, and produces every table and figure |
| `splits/kermany_splits.csv` | Kermany file name, label, subtype, patient ID and split assignment (train / val / cal / test) for all 5,856 images |
| `splits/rsna_splits.csv` | RSNA `patientId`, label, group (main / hard negative / unlabeled pool), split and view position for the 8,000 sampled images |
| `results/tables/` | All result tables as CSV, Markdown and LaTeX (Tables 01–20) |
| `results/figures/` | All figures as PNG (300 dpi) and vector PDF |
| `results/runs/<run_id>/` | Per run: `run_config.json`, `history.json` (per-epoch training log) and `DONE.json` (final metrics) |
| `results/registry.json` | Registry of every run with its direction, backbone, method, seed and λ |
| `results/RESULTS_SUMMARY.md` | Text summary of the results and figure captions |
| `results/config_snapshot.json` | Full configuration of the final analysis |
| `ANALYSIS_PLAN.md` | Extract of the analysis plan: hypotheses H1–H9, settings fixed before training, version notes and the post hoc analyses of the revision |
| `analysis/` | Scripts of the revision analyses (mixed model with variance components and t(5) inference, weighted conformal prediction and its weight diagnostics, view-by-class re-splits, patient-level bootstrap, operating points at the source threshold, occlusion-setting robustness of the SRI, mask-quality halves, near-duplicate threshold check) and of the manuscript figures (`make_figures.py`, `make_figure3_cam.py`, `make_supp_figures.py`), with their outputs in `analysis/out/` and `analysis/sri_robustness.csv` |
| `VALUE_TRACE.md` | Which file and script each table, figure and number of the manuscript and its supplement comes from |
| `tools/verify_refs.py` | The check of the manuscript's references against Crossref and the proceedings pages |

Not included: the images (see *Data* below), model checkpoints (about 5 GB) and per-image predictions (`preds.npz`, about 270 MB). The notebook regenerates all of them. The authors can share the predictions on request. The scripts in `analysis/` read the notebook's output folder (`MyDrive/AnatoGuard_Pneumonia/`, passed as the first argument), so they need these files; `sri_robustness.py` also needs the ResNet-50 checkpoints.

## Method in brief

* **Classifier with exact class-evidence maps.** The pooling layer sits behind a per-location classifier, so the class activation map (CAM) sums exactly to the logit.
* **AnatoGuard** adds two training-time components and has no inference cost:
  * the *lung attribution constraint* (LAC) penalizes the share of positive class evidence outside the dilated lung mask;
  * the *cross-class background swap* (CCBS) pastes an image's lungs onto the background of an opposite-class image, so the background stops predicting the label.
* **Comparisons:** standard training (ERM), a lung-masked input, an input-gradient constraint in the style of right-for-the-right-reasons (RRR), and view-balanced training.
* **Shortcut audit:** lung-occluded and lung-only test images, the shortcut reliance index (SRI), the lung attribution ratio (LAR), and the pointing game against RSNA radiologist boxes.
* **Shift-aware conformal triage:** Mondrian split conformal prediction with source calibration, AdaBN, full and few-shot target recalibration, and view-by-class recalibration.

## Main results (mean over 18 runs per direction; six backbones × three seeds)

| | ERM | Lung-masked input | AnatoGuard |
|---|---|---|---|
| Internal LAR, both directions | 0.439 | – | 0.878 |
| Internal SRI, both directions | 0.613 | – | 0.084 |
| External AUROC, Kermany → RSNA | 0.910 | 0.926 | 0.886 |
| External AUROC, RSNA → Kermany | 0.914 | 0.917 | 0.913 |

* View position alone predicts the RSNA label (AUROC 0.818), and models that see only the lung field still encode view.
* AnatoGuard lowered external AUROC in Kermany → RSNA (mixed-model difference −0.024, 95% CI −0.041 to −0.008) and left it unchanged in RSNA → Kermany (−0.001).
* Conformal sets calibrated at the source covered only 50–69% of external cases (target 90%); label-free weighted calibration reached 81–89%. Recalibration with 18 labeled target images restored mean coverage, as theory predicts, at 25–31% referrals.

See the article and `results/RESULTS_SUMMARY.md` for the full results and statistics.

## Reproducing the study

1. Open `AnatoGuard_CP_Pneumonia.ipynb` in Google Colab and choose `Runtime → Change runtime type → T4 GPU`.
2. Give the notebook your Kaggle credentials through **Colab Secrets** (`KAGGLE_USERNAME` and `KAGGLE_KEY`, with notebook access enabled), or upload `kaggle.json` when it asks. Never commit credentials to the repository.
3. Accept the rules of the [RSNA Pneumonia Detection Challenge](https://www.kaggle.com/competitions/rsna-pneumonia-detection-challenge/rules) once on Kaggle; the download needs this.
4. Choose `Runtime → Run all`. Outputs go to `MyDrive/AnatoGuard_Pneumonia/`.

The full study takes about 20 T4-hours. Every stage is cached or checkpointed in Google Drive, so after a disconnect, `Run all` again resumes where it stopped. The analysis cells read only the saved run files and work with partial results.

Software versions of the reported runs: Python 3.13, PyTorch 2.14.1, timm 1.0.31 and NumPy 2.4.6 on an NVIDIA Tesla T4 (see `requirements.txt`).

## Data

The images are not redistributed here. Both datasets are public:

* **Kermany pediatric chest X-rays** (version 3, 5,856 images): [Kaggle mirror](https://www.kaggle.com/datasets/tolgadincer/labeled-chest-xray-images). Original publication: Kermany et al., *Cell*, 2018, https://doi.org/10.1016/j.cell.2018.02.010.
* **RSNA Pneumonia Detection Challenge** (adult radiographs from the NIH chest X-ray collection): [Kaggle competition](https://www.kaggle.com/c/rsna-pneumonia-detection-challenge). Shih et al., *Radiology: Artificial Intelligence*, 2019, https://doi.org/10.1148/ryai.2019180041.

Use of the data is subject to the terms of the original providers:

* the Kermany images are released under CC BY 4.0;
* the RSNA images may be used under the competition's rules on Kaggle and may not be redistributed, so this repository holds only the split manifests (`splits/`), which list image IDs, labels, splits and view positions. Accept the competition rules on Kaggle and download the images there; the manifests record exactly which images went into each split.

## Citation

If you use this code or these results, please cite the article (citation details will be updated after publication) or use `CITATION.cff`.

## License

The code is released under the MIT License (see `LICENSE`). The datasets keep their own licenses.

## Contact

Corresponding author: Md. Shohel Sayeed, Multimedia University, Malaysia (shohel.sayeed@mmu.edu.my).
