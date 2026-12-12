**Leakage audit: patient-ID overlap and image-level near-duplicates (64×64 thumbnail NCC) between splits.**

| Dataset   | Split A   | Split B   |   Images A |   Patient-ID overlap |   Median max-NCC |   Near-duplicates (NCC ≥ 0.98) |   Exact duplicates (NCC ≥ 0.999) |
|:----------|:----------|:----------|-----------:|---------------------:|-----------------:|-------------------------------:|---------------------------------:|
| Kermany   | test      | train     |        624 |                    0 |           0.9043 |                              0 |                                0 |
| Kermany   | test      | val       |        624 |                    0 |           0.8859 |                              0 |                                0 |
| Kermany   | test      | cal       |        624 |                    0 |           0.8881 |                              0 |                                0 |
| Kermany   | val       | train     |        527 |                    0 |           0.9041 |                              0 |                                0 |
| Kermany   | cal       | train     |        577 |                    0 |           0.9057 |                              0 |                                0 |
| RSNA      | test      | train     |       1200 |                    0 |           0.8944 |                              0 |                                0 |
| RSNA      | test      | val       |       1200 |                    0 |           0.8711 |                              0 |                                0 |
| RSNA      | test      | cal       |       1200 |                    0 |           0.8708 |                              0 |                                0 |
| RSNA      | val       | train     |        600 |                    0 |           0.8943 |                              0 |                                0 |
| RSNA      | cal       | train     |        600 |                    0 |           0.8934 |                              0 |                                0 |
