**Training hyper-parameters and computing environment.**

| Item                                      | Value                                                                    |
|:------------------------------------------|:-------------------------------------------------------------------------|
| Input size                                | 224×224 (cached 256²)                                                    |
| Optimizer                                 | AdamW                                                                    |
| Learning rate (backbone / head)           | 0.0002 / 0.002                                                           |
| Weight decay                              | 0.05                                                                     |
| Schedule                                  | linear warm-up 1 ep + cosine                                             |
| Epochs (max) / patience                   | 15 / 5                                                                   |
| Batch size                                | 32                                                                       |
| Loss                                      | class-weighted cross-entropy                                             |
| Mixed precision                           | fp16 autocast + GradScaler; RRR in fp32, micro-batches of 16             |
| Gradient clipping                         | 1.0                                                                      |
| λ (LAC) / warm-up                         | 0.5 / 2 ep                                                               |
| λ (RRR): comparison / higher-λ check      | 0.5 (matched to LAC) / 2, 5                                              |
| CCBS probability / dilation / feather     | 0.5 / 9 px / 11 px                                                       |
| Augmentation                              | rot ±7.0°, scale ±0.08, transl. ±0.05, brightness/contrast/gamma         |
| Checkpoint selection / early stopping     | minimum validation cross-entropy (protocol 2)                            |
| fp16 overflow guard                       | BatchNorm statistics restored and the batch recomputed in fp32           |
| Seeds                                     | 42, 1337, 2024                                                           |
| Conformal α                               | 0.05, 0.1                                                                |
| Conformal quantile                        | k-th smallest calibration score, k = ⌈(n+1)(1−α)⌉ (full sets when k > n) |
| Few-shot recalibration (images per class) | 4, 9, 19, 39, 59, 99, 199 × 100 draws                                    |
| Bootstrap resamples                       | 1000                                                                     |
| Python                                    | 3.13.16                                                                  |
| PyTorch                                   | 2.14.1+cu130                                                             |
| timm                                      | 1.0.31                                                                   |
| NumPy                                     | 2.4.6                                                                    |
| GPU                                       | Tesla T4                                                                 |
| AMP                                       | True                                                                     |
