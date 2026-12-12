**Exploratory (post hoc) Wilcoxon signed-rank tests over matched (backbone, seed) pairs on the RSNA test set; delta = second − first method named in 'comparison' (written 'second vs first').**

| direction   | role     | comparison                                           | metric          |   n_pairs |   mean_first |   mean_second |   delta |      p |
|:------------|:---------|:-----------------------------------------------------|:----------------|----------:|-------------:|--------------:|--------:|-------:|
| K2R         | external | AnatoGuard (LAC+CCBS) vs ERM baseline                | AUC_all         |        18 |       0.9103 |        0.8859 | -0.0243 | 0.0237 |
| K2R         | external | AnatoGuard (LAC+CCBS) vs ERM baseline                | AUC_viewmatched |        18 |       0.8117 |        0.7485 | -0.0633 | 0.0047 |
| K2R         | external | AnatoGuard (LAC+CCBS) vs ERM baseline                | ViewEnc_normals |        18 |       0.9007 |        0.9105 |  0.0098 | 0.1674 |
| K2R         | external | Lung-masked input vs ERM baseline                    | AUC_all         |        18 |       0.9103 |        0.9265 |  0.0162 | 0.0599 |
| K2R         | external | Lung-masked input vs ERM baseline                    | AUC_viewmatched |        18 |       0.8117 |        0.8397 |  0.028  | 0.1187 |
| K2R         | external | Lung-masked input vs ERM baseline                    | ViewEnc_normals |        18 |       0.9007 |        0.9006 | -0      | 0.865  |
| K2R         | external | AnatoGuard (LAC+CCBS) vs Lung-masked input           | AUC_all         |        18 |       0.9265 |        0.8859 | -0.0406 | 0.0001 |
| K2R         | external | AnatoGuard (LAC+CCBS) vs Lung-masked input           | AUC_viewmatched |        18 |       0.8397 |        0.7485 | -0.0912 | 0.0001 |
| K2R         | external | AnatoGuard (LAC+CCBS) vs Lung-masked input           | ViewEnc_normals |        18 |       0.9006 |        0.9105 |  0.0099 | 0.1674 |
| K2R         | external | RRR-style input-gradient constraint vs ERM baseline  | AUC_all         |         3 |       0.9128 |        0.8518 | -0.061  | 0.25   |
| K2R         | external | RRR-style input-gradient constraint vs ERM baseline  | AUC_viewmatched |         3 |       0.8122 |        0.7258 | -0.0863 | 0.25   |
| K2R         | external | RRR-style input-gradient constraint vs ERM baseline  | ViewEnc_normals |         3 |       0.8738 |        0.7537 | -0.1201 | 0.25   |
| R2K         | internal | AnatoGuard (LAC+CCBS) vs ERM baseline                | AUC_all         |        18 |       0.981  |        0.9821 |  0.0011 | 0.2645 |
| R2K         | internal | AnatoGuard (LAC+CCBS) vs ERM baseline                | AUC_viewmatched |        18 |       0.9603 |        0.9631 |  0.0027 | 0.154  |
| R2K         | internal | AnatoGuard (LAC+CCBS) vs ERM baseline                | ViewEnc_normals |        18 |       0.7521 |        0.6957 | -0.0565 | 0.0182 |
| R2K         | internal | Lung-masked input vs ERM baseline                    | AUC_all         |        18 |       0.981  |        0.984  |  0.003  | 0.0028 |
| R2K         | internal | Lung-masked input vs ERM baseline                    | AUC_viewmatched |        18 |       0.9603 |        0.9666 |  0.0062 | 0.0047 |
| R2K         | internal | Lung-masked input vs ERM baseline                    | ViewEnc_normals |        18 |       0.7521 |        0.7282 | -0.024  | 0.3465 |
| R2K         | internal | AnatoGuard (LAC+CCBS) vs Lung-masked input           | AUC_all         |        18 |       0.984  |        0.9821 | -0.0019 | 0.0237 |
| R2K         | internal | AnatoGuard (LAC+CCBS) vs Lung-masked input           | AUC_viewmatched |        18 |       0.9666 |        0.9631 | -0.0035 | 0.0599 |
| R2K         | internal | AnatoGuard (LAC+CCBS) vs Lung-masked input           | ViewEnc_normals |        18 |       0.7282 |        0.6957 | -0.0325 | 0.2645 |
| R2K         | internal | RRR-style input-gradient constraint vs ERM baseline  | AUC_all         |         3 |       0.9766 |        0.9665 | -0.0101 | 0.25   |
| R2K         | internal | RRR-style input-gradient constraint vs ERM baseline  | AUC_viewmatched |         3 |       0.9498 |        0.9288 | -0.021  | 0.25   |
| R2K         | internal | RRR-style input-gradient constraint vs ERM baseline  | ViewEnc_normals |         3 |       0.7067 |        0.7759 |  0.0692 | 0.25   |
| R2K         | internal | ERM + view balancing vs ERM baseline                 | AUC_all         |        18 |       0.981  |        0.9767 | -0.0043 | 0.0139 |
| R2K         | internal | ERM + view balancing vs ERM baseline                 | AUC_viewmatched |        18 |       0.9603 |        0.9594 | -0.0009 | 0.865  |
| R2K         | internal | ERM + view balancing vs ERM baseline                 | ViewEnc_normals |        18 |       0.7521 |        0.4963 | -0.2559 | 0      |
| R2K         | internal | AnatoGuard + view balancing vs AnatoGuard (LAC+CCBS) | AUC_all         |         3 |       0.9815 |        0.9777 | -0.0039 | 0.25   |
| R2K         | internal | AnatoGuard + view balancing vs AnatoGuard (LAC+CCBS) | AUC_viewmatched |         3 |       0.9596 |        0.9605 |  0.0008 | 1      |
| R2K         | internal | AnatoGuard + view balancing vs AnatoGuard (LAC+CCBS) | ViewEnc_normals |         3 |       0.6576 |        0.472  | -0.1855 | 0.25   |
