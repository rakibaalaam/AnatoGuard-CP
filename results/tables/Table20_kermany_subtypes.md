**Kermany test set by pneumonia subtype: AUROC of each subtype against normal films and sensitivity/specificity at the validation-selected threshold (mean ± SD over runs; scopes as in Table 18).**

| direction   | role     | scope         | method                              |   n_seeds |   n_runs | AUC_bacteria   | AUC_virus     | Sens_bacteria   | Sens_virus    | Spec          |
|:------------|:---------|:--------------|:------------------------------------|----------:|---------:|:---------------|:--------------|:----------------|:--------------|:--------------|
| K2R         | internal | ResNet-50     | AnatoGuard (LAC+CCBS)               |         3 |        3 | 0.982 ± 0.005  | 0.987 ± 0.004 | 0.996 ± 0.000   | 1.000 ± 0.000 | 0.846 ± 0.026 |
| K2R         | internal | ResNet-50     | CCBS only                           |         3 |        3 | 0.989 ± 0.002  | 0.987 ± 0.004 | 0.996 ± 0.000   | 0.995 ± 0.008 | 0.813 ± 0.032 |
| K2R         | internal | ResNet-50     | ERM baseline                        |         3 |        3 | 0.992 ± 0.002  | 0.990 ± 0.003 | 0.999 ± 0.002   | 1.000 ± 0.000 | 0.840 ± 0.053 |
| K2R         | internal | ResNet-50     | LAC only                            |         3 |        3 | 0.976 ± 0.005  | 0.984 ± 0.002 | 0.996 ± 0.000   | 0.998 ± 0.004 | 0.812 ± 0.062 |
| K2R         | internal | ResNet-50     | Lung-masked input                   |         3 |        3 | 0.995 ± 0.001  | 0.990 ± 0.003 | 0.997 ± 0.002   | 0.998 ± 0.004 | 0.808 ± 0.023 |
| K2R         | internal | ResNet-50     | RRR-style input-gradient constraint |         3 |        3 | 0.985 ± 0.002  | 0.986 ± 0.002 | 0.979 ± 0.011   | 0.984 ± 0.010 | 0.840 ± 0.056 |
| K2R         | internal | all backbones | AnatoGuard (LAC+CCBS)               |         3 |       18 | 0.966 ± 0.015  | 0.975 ± 0.008 | 0.996 ± 0.002   | 0.999 ± 0.003 | 0.817 ± 0.044 |
| K2R         | internal | all backbones | ERM baseline                        |         3 |       18 | 0.989 ± 0.005  | 0.989 ± 0.004 | 0.994 ± 0.009   | 0.999 ± 0.003 | 0.828 ± 0.059 |
| K2R         | internal | all backbones | Lung-masked input                   |         3 |       18 | 0.992 ± 0.004  | 0.988 ± 0.004 | 0.995 ± 0.003   | 0.994 ± 0.009 | 0.819 ± 0.040 |
| R2K         | external | ResNet-50     | AnatoGuard (LAC+CCBS)               |         3 |        3 | 0.904 ± 0.020  | 0.888 ± 0.023 | 0.675 ± 0.060   | 0.624 ± 0.103 | 0.906 ± 0.004 |
| R2K         | external | ResNet-50     | AnatoGuard + view balancing         |         3 |        3 | 0.856 ± 0.053  | 0.872 ± 0.046 | 0.545 ± 0.091   | 0.556 ± 0.056 | 0.937 ± 0.019 |
| R2K         | external | ResNet-50     | CCBS only                           |         3 |        3 | 0.887 ± 0.054  | 0.871 ± 0.048 | 0.543 ± 0.075   | 0.518 ± 0.024 | 0.936 ± 0.043 |
| R2K         | external | ResNet-50     | ERM baseline                        |         3 |        3 | 0.894 ± 0.049  | 0.887 ± 0.027 | 0.588 ± 0.177   | 0.590 ± 0.072 | 0.932 ± 0.019 |
| R2K         | external | ResNet-50     | ERM + view balancing                |         3 |        3 | 0.906 ± 0.015  | 0.885 ± 0.028 | 0.756 ± 0.134   | 0.732 ± 0.140 | 0.853 ± 0.100 |
| R2K         | external | ResNet-50     | LAC only                            |         3 |        3 | 0.912 ± 0.033  | 0.918 ± 0.016 | 0.727 ± 0.175   | 0.721 ± 0.122 | 0.873 ± 0.057 |
| R2K         | external | ResNet-50     | Lung-masked input                   |         3 |        3 | 0.931 ± 0.030  | 0.871 ± 0.041 | 0.780 ± 0.060   | 0.610 ± 0.081 | 0.899 ± 0.098 |
| R2K         | external | ResNet-50     | RRR-style input-gradient constraint |         3 |        3 | 0.870 ± 0.048  | 0.870 ± 0.040 | 0.669 ± 0.237   | 0.655 ± 0.267 | 0.865 ± 0.080 |
| R2K         | external | all backbones | AnatoGuard (LAC+CCBS)               |         3 |       18 | 0.926 ± 0.036  | 0.892 ± 0.035 | 0.724 ± 0.169   | 0.604 ± 0.193 | 0.912 ± 0.069 |
| R2K         | external | all backbones | ERM baseline                        |         3 |       18 | 0.921 ± 0.044  | 0.902 ± 0.028 | 0.788 ± 0.168   | 0.720 ± 0.178 | 0.844 ± 0.116 |
| R2K         | external | all backbones | ERM + view balancing                |         3 |       18 | 0.899 ± 0.044  | 0.878 ± 0.035 | 0.786 ± 0.134   | 0.722 ± 0.195 | 0.811 ± 0.158 |
| R2K         | external | all backbones | Lung-masked input                   |         3 |       18 | 0.929 ± 0.036  | 0.899 ± 0.034 | 0.814 ± 0.102   | 0.735 ± 0.131 | 0.869 ± 0.092 |
