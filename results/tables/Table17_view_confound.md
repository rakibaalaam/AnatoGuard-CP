**RSNA view-position confound: raw AUROC, within-view AUROC, view-matched AUROC (positive/negative pairs of the same view) and view encoding of the score among normals and opacities (mean ± SD over backbones × seeds, or seeds for the ablation backbone).**

| scope         | direction   | role     | method                              |   n_seeds | AUC_all       | AUC_AP        | AUC_PA        | AUC_viewmatched   | ViewEnc_normals   | ViewEnc_opacity   |
|:--------------|:------------|:---------|:------------------------------------|----------:|:--------------|:--------------|:--------------|:------------------|:------------------|:------------------|
| all backbones | K2R         | external | AnatoGuard (LAC+CCBS)               |         3 | 0.886 ± 0.028 | 0.650 ± 0.129 | 0.814 ± 0.038 | 0.748 ± 0.056     | 0.910 ± 0.026     | 0.839 ± 0.045     |
| all backbones | K2R         | external | ERM baseline                        |         3 | 0.910 ± 0.027 | 0.824 ± 0.071 | 0.804 ± 0.050 | 0.812 ± 0.056     | 0.901 ± 0.035     | 0.901 ± 0.052     |
| all backbones | K2R         | external | Lung-masked input                   |         3 | 0.926 ± 0.018 | 0.843 ± 0.077 | 0.838 ± 0.030 | 0.840 ± 0.041     | 0.901 ± 0.020     | 0.920 ± 0.034     |
| all backbones | R2K         | internal | AnatoGuard (LAC+CCBS)               |         3 | 0.982 ± 0.004 | 0.981 ± 0.005 | 0.951 ± 0.012 | 0.963 ± 0.008     | 0.696 ± 0.078     | 0.692 ± 0.073     |
| all backbones | R2K         | internal | ERM baseline                        |         3 | 0.981 ± 0.004 | 0.981 ± 0.006 | 0.947 ± 0.013 | 0.960 ± 0.010     | 0.752 ± 0.068     | 0.772 ± 0.045     |
| all backbones | R2K         | internal | ERM + view balancing                |         3 | 0.977 ± 0.007 | 0.980 ± 0.006 | 0.946 ± 0.014 | 0.959 ± 0.010     | 0.496 ± 0.087     | 0.694 ± 0.040     |
| all backbones | R2K         | internal | Lung-masked input                   |         3 | 0.984 ± 0.003 | 0.986 ± 0.003 | 0.954 ± 0.010 | 0.967 ± 0.007     | 0.728 ± 0.072     | 0.757 ± 0.046     |
| ResNet-50     | K2R         | external | AnatoGuard (LAC+CCBS)               |         3 | 0.894 ± 0.021 | 0.677 ± 0.071 | 0.825 ± 0.012 | 0.766 ± 0.035     | 0.912 ± 0.010     | 0.845 ± 0.050     |
| ResNet-50     | K2R         | external | CCBS only                           |         3 | 0.915 ± 0.021 | 0.805 ± 0.081 | 0.818 ± 0.030 | 0.813 ± 0.047     | 0.896 ± 0.021     | 0.900 ± 0.033     |
| ResNet-50     | K2R         | external | ERM baseline                        |         3 | 0.913 ± 0.006 | 0.852 ± 0.027 | 0.786 ± 0.027 | 0.812 ± 0.026     | 0.874 ± 0.032     | 0.892 ± 0.053     |
| ResNet-50     | K2R         | external | LAC only                            |         3 | 0.885 ± 0.023 | 0.708 ± 0.055 | 0.802 ± 0.030 | 0.764 ± 0.039     | 0.891 ± 0.039     | 0.832 ± 0.057     |
| ResNet-50     | K2R         | external | Lung-masked input                   |         3 | 0.939 ± 0.002 | 0.914 ± 0.008 | 0.840 ± 0.002 | 0.869 ± 0.002     | 0.903 ± 0.017     | 0.947 ± 0.018     |
| ResNet-50     | K2R         | external | RRR-style input-gradient constraint |         3 | 0.852 ± 0.013 | 0.775 ± 0.028 | 0.693 ± 0.024 | 0.726 ± 0.025     | 0.754 ± 0.092     | 0.827 ± 0.041     |
| ResNet-50     | R2K         | internal | AnatoGuard (LAC+CCBS)               |         3 | 0.982 ± 0.002 | 0.984 ± 0.003 | 0.943 ± 0.012 | 0.960 ± 0.007     | 0.658 ± 0.053     | 0.725 ± 0.030     |
| ResNet-50     | R2K         | internal | AnatoGuard + view balancing         |         3 | 0.978 ± 0.001 | 0.979 ± 0.004 | 0.948 ± 0.003 | 0.960 ± 0.001     | 0.472 ± 0.079     | 0.691 ± 0.034     |
| ResNet-50     | R2K         | internal | CCBS only                           |         3 | 0.981 ± 0.001 | 0.982 ± 0.003 | 0.946 ± 0.004 | 0.961 ± 0.002     | 0.734 ± 0.071     | 0.750 ± 0.037     |
| ResNet-50     | R2K         | internal | ERM baseline                        |         3 | 0.977 ± 0.002 | 0.976 ± 0.003 | 0.932 ± 0.014 | 0.950 ± 0.007     | 0.707 ± 0.052     | 0.766 ± 0.019     |
| ResNet-50     | R2K         | internal | ERM + view balancing                |         3 | 0.977 ± 0.005 | 0.980 ± 0.000 | 0.942 ± 0.004 | 0.957 ± 0.003     | 0.553 ± 0.091     | 0.702 ± 0.025     |
| ResNet-50     | R2K         | internal | LAC only                            |         3 | 0.984 ± 0.001 | 0.985 ± 0.001 | 0.951 ± 0.005 | 0.965 ± 0.003     | 0.725 ± 0.034     | 0.741 ± 0.012     |
| ResNet-50     | R2K         | internal | Lung-masked input                   |         3 | 0.984 ± 0.001 | 0.987 ± 0.001 | 0.952 ± 0.007 | 0.966 ± 0.004     | 0.716 ± 0.042     | 0.755 ± 0.031     |
| ResNet-50     | R2K         | internal | RRR-style input-gradient constraint |         3 | 0.967 ± 0.004 | 0.962 ± 0.007 | 0.906 ± 0.020 | 0.929 ± 0.011     | 0.776 ± 0.044     | 0.764 ± 0.009     |
