**Internal-test AUROC with and without the test images that are near-duplicates (NCC ≥ 0.98) of the training pool.**

| direction   | backbone        | method                |   n_seeds | AUC           | AUC_dedup     |   Near-duplicates removed (n) |
|:------------|:----------------|:----------------------|----------:|:--------------|:--------------|------------------------------:|
| K2R         | ConvNeXt-T      | AnatoGuard (LAC+CCBS) |         3 | 0.963 ± 0.003 | 0.963 ± 0.003 |                             0 |
| K2R         | ConvNeXt-T      | ERM baseline          |         3 | 0.993 ± 0.002 | 0.993 ± 0.002 |                             0 |
| K2R         | DenseNet-121    | AnatoGuard (LAC+CCBS) |         3 | 0.973 ± 0.010 | 0.973 ± 0.010 |                             0 |
| K2R         | DenseNet-121    | ERM baseline          |         3 | 0.991 ± 0.008 | 0.991 ± 0.008 |                             0 |
| K2R         | EfficientNet-B0 | AnatoGuard (LAC+CCBS) |         3 | 0.973 ± 0.013 | 0.973 ± 0.013 |                             0 |
| K2R         | EfficientNet-B0 | ERM baseline          |         3 | 0.984 ± 0.004 | 0.984 ± 0.004 |                             0 |
| K2R         | MobileNetV2     | AnatoGuard (LAC+CCBS) |         3 | 0.959 ± 0.010 | 0.959 ± 0.010 |                             0 |
| K2R         | MobileNetV2     | ERM baseline          |         3 | 0.987 ± 0.000 | 0.987 ± 0.000 |                             0 |
| K2R         | ResNet-50       | AnatoGuard (LAC+CCBS) |         3 | 0.984 ± 0.005 | 0.984 ± 0.005 |                             0 |
| K2R         | ResNet-50       | ERM baseline          |         3 | 0.991 ± 0.002 | 0.991 ± 0.002 |                             0 |
| K2R         | Swin-T          | AnatoGuard (LAC+CCBS) |         3 | 0.962 ± 0.014 | 0.962 ± 0.014 |                             0 |
| K2R         | Swin-T          | ERM baseline          |         3 | 0.989 ± 0.003 | 0.989 ± 0.003 |                             0 |
| R2K         | ConvNeXt-T      | AnatoGuard (LAC+CCBS) |         3 | 0.985 ± 0.003 | 0.985 ± 0.003 |                             0 |
| R2K         | ConvNeXt-T      | ERM baseline          |         3 | 0.986 ± 0.003 | 0.986 ± 0.003 |                             0 |
| R2K         | DenseNet-121    | AnatoGuard (LAC+CCBS) |         3 | 0.984 ± 0.005 | 0.984 ± 0.005 |                             0 |
| R2K         | DenseNet-121    | ERM baseline          |         3 | 0.983 ± 0.003 | 0.983 ± 0.003 |                             0 |
| R2K         | EfficientNet-B0 | AnatoGuard (LAC+CCBS) |         3 | 0.981 ± 0.004 | 0.981 ± 0.004 |                             0 |
| R2K         | EfficientNet-B0 | ERM baseline          |         3 | 0.980 ± 0.001 | 0.980 ± 0.001 |                             0 |
| R2K         | MobileNetV2     | AnatoGuard (LAC+CCBS) |         3 | 0.977 ± 0.002 | 0.977 ± 0.002 |                             0 |
| R2K         | MobileNetV2     | ERM baseline          |         3 | 0.977 ± 0.002 | 0.977 ± 0.002 |                             0 |
| R2K         | ResNet-50       | AnatoGuard (LAC+CCBS) |         3 | 0.982 ± 0.002 | 0.982 ± 0.002 |                             0 |
| R2K         | ResNet-50       | ERM baseline          |         3 | 0.977 ± 0.002 | 0.977 ± 0.002 |                             0 |
| R2K         | Swin-T          | AnatoGuard (LAC+CCBS) |         3 | 0.983 ± 0.004 | 0.983 ± 0.004 |                             0 |
| R2K         | Swin-T          | ERM baseline          |         3 | 0.984 ± 0.004 | 0.984 ± 0.004 |                             0 |
