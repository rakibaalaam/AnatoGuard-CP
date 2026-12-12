**Net benefit at threshold probabilities 0.1–0.5 (temperature-scaled probabilities, mean ± SD over runs) against treat-all; treat-none = 0. 'all backbones' pools the methods trained on every backbone; the ResNet-50 block compares every method on one backbone. Prevalence is fixed by the study design.**

| direction   | set           | scope         | method                              | n_seeds   | n_runs   | NB@0.1        | NB@0.2        | NB@0.3        | NB@0.5        |
|:------------|:--------------|:--------------|:------------------------------------|:----------|:---------|:--------------|:--------------|:--------------|:--------------|
| K2R         | External test | ResNet-50     | AnatoGuard (LAC+CCBS)               | 3         | 3        | 0.454 ± 0.001 | 0.428 ± 0.004 | 0.405 ± 0.009 | 0.339 ± 0.022 |
| K2R         | External test | ResNet-50     | CCBS only                           | 3         | 3        | 0.453 ± 0.006 | 0.420 ± 0.021 | 0.383 ± 0.037 | 0.298 ± 0.082 |
| K2R         | External test | ResNet-50     | ERM baseline                        | 3         | 3        | 0.452 ± 0.004 | 0.420 ± 0.007 | 0.388 ± 0.017 | 0.306 ± 0.053 |
| K2R         | External test | ResNet-50     | LAC only                            | 3         | 3        | 0.452 ± 0.005 | 0.423 ± 0.003 | 0.396 ± 0.006 | 0.320 ± 0.021 |
| K2R         | External test | ResNet-50     | Lung-masked input                   | 3         | 3        | 0.456 ± 0.003 | 0.431 ± 0.004 | 0.402 ± 0.004 | 0.326 ± 0.011 |
| K2R         | External test | ResNet-50     | RRR-style input-gradient constraint | 3         | 3        | 0.436 ± 0.016 | 0.385 ± 0.013 | 0.344 ± 0.018 | 0.247 ± 0.054 |
| K2R         | External test | all backbones | AnatoGuard (LAC+CCBS)               | 3         | 18       | 0.455 ± 0.005 | 0.427 ± 0.012 | 0.400 ± 0.019 | 0.324 ± 0.041 |
| K2R         | External test | all backbones | ERM baseline                        | 3         | 18       | 0.452 ± 0.007 | 0.419 ± 0.016 | 0.384 ± 0.034 | 0.289 ± 0.092 |
| K2R         | External test | all backbones | Lung-masked input                   | 3         | 18       | 0.457 ± 0.004 | 0.427 ± 0.012 | 0.393 ± 0.022 | 0.302 ± 0.055 |
| K2R         | External test | –             | Treat all                           | –         | –        | 0.444         | 0.375         | 0.286         | 0.000         |
| K2R         | Internal test | ResNet-50     | AnatoGuard (LAC+CCBS)               | 3         | 3        | 0.614 ± 0.001 | 0.606 ± 0.003 | 0.594 ± 0.005 | 0.563 ± 0.014 |
| K2R         | Internal test | ResNet-50     | CCBS only                           | 3         | 3        | 0.608 ± 0.002 | 0.596 ± 0.005 | 0.582 ± 0.005 | 0.550 ± 0.004 |
| K2R         | Internal test | ResNet-50     | ERM baseline                        | 3         | 3        | 0.610 ± 0.001 | 0.597 ± 0.002 | 0.584 ± 0.006 | 0.551 ± 0.011 |
| K2R         | Internal test | ResNet-50     | LAC only                            | 3         | 3        | 0.613 ± 0.003 | 0.601 ± 0.005 | 0.589 ± 0.009 | 0.553 ± 0.020 |
| K2R         | Internal test | ResNet-50     | Lung-masked input                   | 3         | 3        | 0.610 ± 0.002 | 0.597 ± 0.004 | 0.582 ± 0.006 | 0.545 ± 0.007 |
| K2R         | Internal test | ResNet-50     | RRR-style input-gradient constraint | 3         | 3        | 0.607 ± 0.002 | 0.590 ± 0.005 | 0.579 ± 0.006 | 0.551 ± 0.019 |
| K2R         | Internal test | all backbones | AnatoGuard (LAC+CCBS)               | 3         | 18       | 0.612 ± 0.003 | 0.600 ± 0.006 | 0.587 ± 0.009 | 0.547 ± 0.019 |
| K2R         | Internal test | all backbones | ERM baseline                        | 3         | 18       | 0.608 ± 0.004 | 0.595 ± 0.007 | 0.580 ± 0.011 | 0.541 ± 0.021 |
| K2R         | Internal test | all backbones | Lung-masked input                   | 3         | 18       | 0.608 ± 0.002 | 0.595 ± 0.005 | 0.580 ± 0.007 | 0.542 ± 0.013 |
| K2R         | Internal test | –             | Treat all                           | –         | –        | 0.583         | 0.531         | 0.464         | 0.250         |
| R2K         | External test | ResNet-50     | AnatoGuard (LAC+CCBS)               | 3         | 3        | 0.587 ± 0.006 | 0.541 ± 0.001 | 0.496 ± 0.013 | 0.385 ± 0.033 |
| R2K         | External test | ResNet-50     | AnatoGuard + view balancing         | 3         | 3        | 0.559 ± 0.023 | 0.485 ± 0.015 | 0.419 ± 0.018 | 0.319 ± 0.011 |
| R2K         | External test | ResNet-50     | CCBS only                           | 3         | 3        | 0.569 ± 0.020 | 0.514 ± 0.034 | 0.455 ± 0.023 | 0.338 ± 0.035 |
| R2K         | External test | ResNet-50     | ERM + view balancing                | 3         | 3        | 0.576 ± 0.021 | 0.532 ± 0.026 | 0.490 ± 0.034 | 0.402 ± 0.056 |
| R2K         | External test | ResNet-50     | ERM baseline                        | 3         | 3        | 0.571 ± 0.023 | 0.519 ± 0.048 | 0.470 ± 0.062 | 0.374 ± 0.074 |
| R2K         | External test | ResNet-50     | LAC only                            | 3         | 3        | 0.587 ± 0.005 | 0.551 ± 0.020 | 0.515 ± 0.023 | 0.429 ± 0.044 |
| R2K         | External test | ResNet-50     | Lung-masked input                   | 3         | 3        | 0.555 ± 0.031 | 0.497 ± 0.029 | 0.449 ± 0.019 | 0.360 ± 0.023 |
| R2K         | External test | ResNet-50     | RRR-style input-gradient constraint | 3         | 3        | 0.579 ± 0.011 | 0.535 ± 0.019 | 0.485 ± 0.032 | 0.393 ± 0.069 |
| R2K         | External test | all backbones | AnatoGuard (LAC+CCBS)               | 3         | 18       | 0.579 ± 0.017 | 0.536 ± 0.032 | 0.499 ± 0.047 | 0.412 ± 0.081 |
| R2K         | External test | all backbones | ERM + view balancing                | 3         | 18       | 0.570 ± 0.022 | 0.524 ± 0.035 | 0.480 ± 0.053 | 0.396 ± 0.067 |
| R2K         | External test | all backbones | ERM baseline                        | 3         | 18       | 0.586 ± 0.013 | 0.551 ± 0.027 | 0.513 ± 0.038 | 0.433 ± 0.062 |
| R2K         | External test | all backbones | Lung-masked input                   | 3         | 18       | 0.579 ± 0.020 | 0.538 ± 0.036 | 0.503 ± 0.043 | 0.428 ± 0.057 |
| R2K         | External test | –             | Treat all                           | –         | –        | 0.583         | 0.531         | 0.464         | 0.250         |
| R2K         | Internal test | ResNet-50     | AnatoGuard (LAC+CCBS)               | 3         | 3        | 0.476 ± 0.003 | 0.463 ± 0.001 | 0.454 ± 0.006 | 0.436 ± 0.008 |
| R2K         | Internal test | ResNet-50     | AnatoGuard + view balancing         | 3         | 3        | 0.473 ± 0.002 | 0.457 ± 0.003 | 0.448 ± 0.004 | 0.431 ± 0.005 |
| R2K         | Internal test | ResNet-50     | CCBS only                           | 3         | 3        | 0.476 ± 0.002 | 0.463 ± 0.002 | 0.452 ± 0.003 | 0.429 ± 0.005 |
| R2K         | Internal test | ResNet-50     | ERM + view balancing                | 3         | 3        | 0.470 ± 0.004 | 0.460 ± 0.006 | 0.449 ± 0.004 | 0.430 ± 0.005 |
| R2K         | Internal test | ResNet-50     | ERM baseline                        | 3         | 3        | 0.471 ± 0.003 | 0.458 ± 0.003 | 0.450 ± 0.004 | 0.429 ± 0.007 |
| R2K         | Internal test | ResNet-50     | LAC only                            | 3         | 3        | 0.479 ± 0.001 | 0.468 ± 0.002 | 0.458 ± 0.002 | 0.439 ± 0.008 |
| R2K         | Internal test | ResNet-50     | Lung-masked input                   | 3         | 3        | 0.476 ± 0.001 | 0.466 ± 0.004 | 0.458 ± 0.003 | 0.442 ± 0.004 |
| R2K         | Internal test | ResNet-50     | RRR-style input-gradient constraint | 3         | 3        | 0.467 ± 0.004 | 0.451 ± 0.002 | 0.439 ± 0.002 | 0.415 ± 0.006 |
| R2K         | Internal test | all backbones | AnatoGuard (LAC+CCBS)               | 3         | 18       | 0.476 ± 0.004 | 0.465 ± 0.005 | 0.456 ± 0.006 | 0.440 ± 0.009 |
| R2K         | Internal test | all backbones | ERM + view balancing                | 3         | 18       | 0.472 ± 0.005 | 0.459 ± 0.007 | 0.448 ± 0.009 | 0.428 ± 0.013 |
| R2K         | Internal test | all backbones | ERM baseline                        | 3         | 18       | 0.475 ± 0.004 | 0.463 ± 0.006 | 0.454 ± 0.006 | 0.436 ± 0.008 |
| R2K         | Internal test | all backbones | Lung-masked input                   | 3         | 18       | 0.476 ± 0.003 | 0.465 ± 0.004 | 0.457 ± 0.005 | 0.441 ± 0.006 |
| R2K         | Internal test | –             | Treat all                           | –         | –        | 0.444         | 0.375         | 0.286         | 0.000         |
