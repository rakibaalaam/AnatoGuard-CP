**Datasets, splits and class balance (patient-disjoint).**

| Dataset             | Split   |   Images |   Patients |   Normal/neg (n) |   Pneumonia/opacity (n) |   Prevalence (%) |   Mean lung area (%) |   Mask fallbacks |
|:--------------------|:--------|---------:|-----------:|-----------------:|------------------------:|-----------------:|---------------------:|-----------------:|
| Kermany (pediatric) | train   |     4128 |       2122 |             1078 |                    3050 |             73.9 |                 35.2 |                8 |
| Kermany (pediatric) | val     |      527 |        264 |              146 |                     381 |             72.3 |                 34.8 |                0 |
| Kermany (pediatric) | cal     |      577 |        264 |              125 |                     452 |             78.3 |                 35.5 |                0 |
| Kermany (pediatric) | test    |      624 |        431 |              234 |                     390 |             62.5 |                 36.6 |                1 |
| RSNA (adult)        | train   |     3600 |       3600 |             1800 |                    1800 |             50   |                 29.6 |               12 |
| RSNA (adult)        | val     |      600 |        600 |              300 |                     300 |             50   |                 29.8 |                1 |
| RSNA (adult)        | cal     |      600 |        600 |              300 |                     300 |             50   |                 29.5 |                2 |
| RSNA (adult)        | test    |     1200 |       1200 |              600 |                     600 |             50   |                 29.7 |                2 |
| RSNA (adult)        | hardneg |     1000 |       1000 |             1000 |                       0 |              0   |                 28.7 |                1 |
| RSNA (adult)        | unlab   |     1000 |       1000 |              836 |                     164 |             16.4 |                 29.5 |                2 |
