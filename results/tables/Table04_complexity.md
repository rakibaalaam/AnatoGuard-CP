**Backbone complexity: parameters, FLOPs and batch-1 latency.**

| Backbone        | Family             | timm_id                              |   Params_M |   GFLOPs |   GMACs |   Latency_ms | Device   |
|:----------------|:-------------------|:-------------------------------------|-----------:|---------:|--------:|-------------:|:---------|
| ResNet-50       | CNN                | resnet50.a1_in1k                     |      23.52 |     8.17 |    4.09 |         7.31 | cuda     |
| DenseNet-121    | CNN                | densenet121.tv_in1k                  |       6.96 |     5.67 |    2.83 |        24.55 | cuda     |
| EfficientNet-B0 | CNN (mobile)       | efficientnet_b0.ra_in1k              |       4.01 |     0.77 |    0.38 |        10.43 | cuda     |
| MobileNetV2     | CNN (mobile)       | mobilenetv2_100.ra_in1k              |       2.23 |     0.6  |    0.3  |         7    | cuda     |
| ConvNeXt-T      | Modern CNN         | convnext_tiny.fb_in1k                |      27.82 |     8.91 |    4.45 |         7.18 | cuda     |
| Swin-T          | Vision Transformer | swin_tiny_patch4_window7_224.ms_in1k |      27.52 |     8.98 |    4.49 |        17.5  | cuda     |
