# Fallos programados

Fashion-MNIST, α = 0,5, 20 rondas. El cliente c1 cae en la ronda 5 (fase `aggregate`) y vuelve en la ronda 9 (fase `start`).

Media ± desviación típica muestral (ddof = 1) entre semillas.

| Método | Política | Precisión de prueba | F1 macro | Tiempo de comunicación (s) | Traspasos | Conmutaciones | Recuperaciones | n |
|---|---|---|---|---|---|---|---|---|
| fedavg | round_robin | 86.21 ± 0.48 % | 86.12 ± 0.30 % | 26.34 ± 6.37 | 20.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 3 |
| fedavg | lottery | 86.18 ± 0.46 % | 86.09 ± 0.30 % | 22.88 ± 5.11 | 12.33 ± 0.58 | 0.33 ± 0.58 | 0.33 ± 0.58 | 3 |
| fedavg | hysteresis | 86.21 ± 0.48 % | 86.12 ± 0.29 % | 15.04 ± 4.21 | 8.33 ± 0.58 | 0.33 ± 0.58 | 0.33 ± 0.58 | 3 |
| fedavg | adaptive | 86.19 ± 0.46 % | 86.09 ± 0.29 % | 14.59 ± 4.09 | 2.67 ± 1.15 | 0.00 ± 0.00 | 0.00 ± 0.00 | 3 |
| fedadam | round_robin | 86.35 ± 0.31 % | 86.23 ± 0.28 % | 34.87 ± 8.94 | 20.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 3 |
| fedadam | lottery | 86.36 ± 0.32 % | 86.25 ± 0.27 % | 27.15 ± 4.41 | 12.33 ± 0.58 | 0.33 ± 0.58 | 0.33 ± 0.58 | 3 |
| fedadam | hysteresis | 86.34 ± 0.32 % | 86.21 ± 0.30 % | 15.83 ± 4.27 | 7.00 ± 1.00 | 0.33 ± 0.58 | 0.33 ± 0.58 | 3 |
| fedadam | adaptive | 86.35 ± 0.33 % | 86.23 ± 0.30 % | 14.97 ± 4.04 | 2.67 ± 1.15 | 0.00 ± 0.00 | 0.00 ± 0.00 | 3 |
