# Resultados de los experimentos

Desviación típica muestral (ddof = 1). Las celdas con n < 3 se marcan.

## fashion · Fashion-MNIST

| Paradigma | Política | Método | α | Métrica | Media | Desv. típ. | n |
|---|---|---|---|---|---|---|---|
| traditional | — | — | — | Precisión de prueba | 88.17 % | 0.47 % | 3 |
| traditional | — | — | — | F1 macro | 87.94 % | 0.56 % | 3 |
| traditional | — | — | — | Pérdida de prueba | 0.3812 | 0.0100 | 3 |
| traditional | — | — | — | Bytes totales | 0 | 0 | 3 |
| traditional | — | — | — | Bytes por ronda | 0 | 0 | 3 |
| traditional | — | — | — | Bytes de estado | 0 | 0 | 3 |
| traditional | — | — | — | Tiempo total (s) | 24.00 | 0.00 | 3 |
| traditional | — | — | — | Tiempo de comunicación (s) | 0.00 | 0.00 | 3 |
| traditional | — | — | — | Traspasos | 0.00 | 0.00 | 3 |
| traditional | — | — | — | Aportes válidos por MiB | — | — | 0 (n < 3) |
| traditional | — | — | — | Índice de Jain | — | — | 0 (n < 3) |
| traditional | — | — | — | Rondas hasta el 90 % | 1.00 | 0.00 | 3 |
| cenfl | — | fedavg | 0.1 | Precisión de prueba | 79.66 % | 2.98 % | 3 |
| cenfl | — | fedavg | 0.1 | F1 macro | 78.55 % | 3.52 % | 3 |
| cenfl | — | fedavg | 0.1 | Pérdida de prueba | 0.5780 | 0.0858 | 3 |
| cenfl | — | fedavg | 0.1 | Bytes totales | 13,113,600 | 0 | 3 |
| cenfl | — | fedavg | 0.1 | Bytes por ronda | 655,680 | 0 | 3 |
| cenfl | — | fedavg | 0.1 | Bytes de estado | 81,960 | 0 | 3 |
| cenfl | — | fedavg | 0.1 | Tiempo total (s) | 85.30 | 22.72 | 3 |
| cenfl | — | fedavg | 0.1 | Tiempo de comunicación (s) | 11.91 | 5.63 | 3 |
| cenfl | — | fedavg | 0.1 | Traspasos | 0.00 | 0.00 | 3 |
| cenfl | — | fedavg | 0.1 | Aportes válidos por MiB | 6.40 | 0.00 | 3 |
| cenfl | — | fedavg | 0.1 | Índice de Jain | — | — | 0 (n < 3) |
| cenfl | — | fedavg | 0.1 | Rondas hasta el 90 % | 13.00 | — | 1 (n < 3) |
| cenfl | — | fedavg | 0.5 | Precisión de prueba | 86.21 % | 0.49 % | 3 |
| cenfl | — | fedavg | 0.5 | F1 macro | 86.10 % | 0.33 % | 3 |
| cenfl | — | fedavg | 0.5 | Pérdida de prueba | 0.3838 | 0.0118 | 3 |
| cenfl | — | fedavg | 0.5 | Bytes totales | 13,113,600 | 0 | 3 |
| cenfl | — | fedavg | 0.5 | Bytes por ronda | 655,680 | 0 | 3 |
| cenfl | — | fedavg | 0.5 | Bytes de estado | 81,960 | 0 | 3 |
| cenfl | — | fedavg | 0.5 | Tiempo total (s) | 60.07 | 8.43 | 3 |
| cenfl | — | fedavg | 0.5 | Tiempo de comunicación (s) | 11.91 | 5.63 | 3 |
| cenfl | — | fedavg | 0.5 | Traspasos | 0.00 | 0.00 | 3 |
| cenfl | — | fedavg | 0.5 | Aportes válidos por MiB | 6.40 | 0.00 | 3 |
| cenfl | — | fedavg | 0.5 | Índice de Jain | — | — | 0 (n < 3) |
| cenfl | — | fedavg | 0.5 | Rondas hasta el 90 % | 4.33 | 1.15 | 3 |
| cenfl | — | fedavg | 1 | Precisión de prueba | 86.23 % | 0.47 % | 3 |
| cenfl | — | fedavg | 1 | F1 macro | 86.31 % | 0.35 % | 3 |
| cenfl | — | fedavg | 1 | Pérdida de prueba | 0.3796 | 0.0058 | 3 |
| cenfl | — | fedavg | 1 | Bytes totales | 13,113,600 | 0 | 3 |
| cenfl | — | fedavg | 1 | Bytes por ronda | 655,680 | 0 | 3 |
| cenfl | — | fedavg | 1 | Bytes de estado | 81,960 | 0 | 3 |
| cenfl | — | fedavg | 1 | Tiempo total (s) | 50.46 | 12.36 | 3 |
| cenfl | — | fedavg | 1 | Tiempo de comunicación (s) | 11.91 | 5.63 | 3 |
| cenfl | — | fedavg | 1 | Traspasos | 0.00 | 0.00 | 3 |
| cenfl | — | fedavg | 1 | Aportes válidos por MiB | 6.40 | 0.00 | 3 |
| cenfl | — | fedavg | 1 | Índice de Jain | — | — | 0 (n < 3) |
| cenfl | — | fedavg | 1 | Rondas hasta el 90 % | 3.67 | 0.58 | 3 |
| cenfl | — | fedavg | 10 | Precisión de prueba | 86.81 % | 0.74 % | 3 |
| cenfl | — | fedavg | 10 | F1 macro | 86.84 % | 0.76 % | 3 |
| cenfl | — | fedavg | 10 | Pérdida de prueba | 0.3652 | 0.0207 | 3 |
| cenfl | — | fedavg | 10 | Bytes totales | 13,113,600 | 0 | 3 |
| cenfl | — | fedavg | 10 | Bytes por ronda | 655,680 | 0 | 3 |
| cenfl | — | fedavg | 10 | Bytes de estado | 81,960 | 0 | 3 |
| cenfl | — | fedavg | 10 | Tiempo total (s) | 54.16 | 11.56 | 3 |
| cenfl | — | fedavg | 10 | Tiempo de comunicación (s) | 11.91 | 5.63 | 3 |
| cenfl | — | fedavg | 10 | Traspasos | 0.00 | 0.00 | 3 |
| cenfl | — | fedavg | 10 | Aportes válidos por MiB | 6.40 | 0.00 | 3 |
| cenfl | — | fedavg | 10 | Índice de Jain | — | — | 0 (n < 3) |
| cenfl | — | fedavg | 10 | Rondas hasta el 90 % | 3.00 | 0.00 | 3 |
| cenfl | — | fedavgm | 0.1 | Precisión de prueba | 81.74 % | 1.98 % | 3 |
| cenfl | — | fedavgm | 0.1 | F1 macro | 81.00 % | 2.58 % | 3 |
| cenfl | — | fedavgm | 0.1 | Pérdida de prueba | 0.6782 | 0.0383 | 3 |
| cenfl | — | fedavgm | 0.1 | Bytes totales | 13,113,600 | 0 | 3 |
| cenfl | — | fedavgm | 0.1 | Bytes por ronda | 655,680 | 0 | 3 |
| cenfl | — | fedavgm | 0.1 | Bytes de estado | 163,920 | 0 | 3 |
| cenfl | — | fedavgm | 0.1 | Tiempo total (s) | 85.30 | 22.72 | 3 |
| cenfl | — | fedavgm | 0.1 | Tiempo de comunicación (s) | 11.91 | 5.63 | 3 |
| cenfl | — | fedavgm | 0.1 | Traspasos | 0.00 | 0.00 | 3 |
| cenfl | — | fedavgm | 0.1 | Aportes válidos por MiB | 6.40 | 0.00 | 3 |
| cenfl | — | fedavgm | 0.1 | Índice de Jain | — | — | 0 (n < 3) |
| cenfl | — | fedavgm | 0.1 | Rondas hasta el 90 % | 10.00 | 2.65 | 3 |
| cenfl | — | fedavgm | 0.5 | Precisión de prueba | 86.31 % | 0.46 % | 3 |
| cenfl | — | fedavgm | 0.5 | F1 macro | 86.18 % | 0.61 % | 3 |
| cenfl | — | fedavgm | 0.5 | Pérdida de prueba | 0.4875 | 0.0133 | 3 |
| cenfl | — | fedavgm | 0.5 | Bytes totales | 13,113,600 | 0 | 3 |
| cenfl | — | fedavgm | 0.5 | Bytes por ronda | 655,680 | 0 | 3 |
| cenfl | — | fedavgm | 0.5 | Bytes de estado | 163,920 | 0 | 3 |
| cenfl | — | fedavgm | 0.5 | Tiempo total (s) | 60.07 | 8.43 | 3 |
| cenfl | — | fedavgm | 0.5 | Tiempo de comunicación (s) | 11.91 | 5.63 | 3 |
| cenfl | — | fedavgm | 0.5 | Traspasos | 0.00 | 0.00 | 3 |
| cenfl | — | fedavgm | 0.5 | Aportes válidos por MiB | 6.40 | 0.00 | 3 |
| cenfl | — | fedavgm | 0.5 | Índice de Jain | — | — | 0 (n < 3) |
| cenfl | — | fedavgm | 0.5 | Rondas hasta el 90 % | 4.67 | 1.15 | 3 |
| cenfl | — | fedavgm | 1 | Precisión de prueba | 87.00 % | 0.28 % | 3 |
| cenfl | — | fedavgm | 1 | F1 macro | 87.05 % | 0.32 % | 3 |
| cenfl | — | fedavgm | 1 | Pérdida de prueba | 0.4506 | 0.0301 | 3 |
| cenfl | — | fedavgm | 1 | Bytes totales | 13,113,600 | 0 | 3 |
| cenfl | — | fedavgm | 1 | Bytes por ronda | 655,680 | 0 | 3 |
| cenfl | — | fedavgm | 1 | Bytes de estado | 163,920 | 0 | 3 |
| cenfl | — | fedavgm | 1 | Tiempo total (s) | 50.46 | 12.36 | 3 |
| cenfl | — | fedavgm | 1 | Tiempo de comunicación (s) | 11.91 | 5.63 | 3 |
| cenfl | — | fedavgm | 1 | Traspasos | 0.00 | 0.00 | 3 |
| cenfl | — | fedavgm | 1 | Aportes válidos por MiB | 6.40 | 0.00 | 3 |
| cenfl | — | fedavgm | 1 | Índice de Jain | — | — | 0 (n < 3) |
| cenfl | — | fedavgm | 1 | Rondas hasta el 90 % | 3.67 | 0.58 | 3 |
| cenfl | — | fedavgm | 10 | Precisión de prueba | 87.41 % | 0.32 % | 3 |
| cenfl | — | fedavgm | 10 | F1 macro | 87.46 % | 0.29 % | 3 |
| cenfl | — | fedavgm | 10 | Pérdida de prueba | 0.4375 | 0.0154 | 3 |
| cenfl | — | fedavgm | 10 | Bytes totales | 13,113,600 | 0 | 3 |
| cenfl | — | fedavgm | 10 | Bytes por ronda | 655,680 | 0 | 3 |
| cenfl | — | fedavgm | 10 | Bytes de estado | 163,920 | 0 | 3 |
| cenfl | — | fedavgm | 10 | Tiempo total (s) | 54.16 | 11.56 | 3 |
| cenfl | — | fedavgm | 10 | Tiempo de comunicación (s) | 11.91 | 5.63 | 3 |
| cenfl | — | fedavgm | 10 | Traspasos | 0.00 | 0.00 | 3 |
| cenfl | — | fedavgm | 10 | Aportes válidos por MiB | 6.40 | 0.00 | 3 |
| cenfl | — | fedavgm | 10 | Índice de Jain | — | — | 0 (n < 3) |
| cenfl | — | fedavgm | 10 | Rondas hasta el 90 % | 3.00 | 0.00 | 3 |
| cenfl | — | fedadam | 0.1 | Precisión de prueba | 81.70 % | 1.86 % | 3 |
| cenfl | — | fedadam | 0.1 | F1 macro | 81.04 % | 1.99 % | 3 |
| cenfl | — | fedadam | 0.1 | Pérdida de prueba | 0.5622 | 0.0557 | 3 |
| cenfl | — | fedadam | 0.1 | Bytes totales | 13,113,600 | 0 | 3 |
| cenfl | — | fedadam | 0.1 | Bytes por ronda | 655,680 | 0 | 3 |
| cenfl | — | fedadam | 0.1 | Bytes de estado | 245,880 | 0 | 3 |
| cenfl | — | fedadam | 0.1 | Tiempo total (s) | 85.30 | 22.72 | 3 |
| cenfl | — | fedadam | 0.1 | Tiempo de comunicación (s) | 11.91 | 5.63 | 3 |
| cenfl | — | fedadam | 0.1 | Traspasos | 0.00 | 0.00 | 3 |
| cenfl | — | fedadam | 0.1 | Aportes válidos por MiB | 6.40 | 0.00 | 3 |
| cenfl | — | fedadam | 0.1 | Índice de Jain | — | — | 0 (n < 3) |
| cenfl | — | fedadam | 0.1 | Rondas hasta el 90 % | 15.00 | 5.66 | 2 (n < 3) |
| cenfl | — | fedadam | 0.5 | Precisión de prueba | 86.67 % | 0.44 % | 3 |
| cenfl | — | fedadam | 0.5 | F1 macro | 86.62 % | 0.34 % | 3 |
| cenfl | — | fedadam | 0.5 | Pérdida de prueba | 0.3926 | 0.0165 | 3 |
| cenfl | — | fedadam | 0.5 | Bytes totales | 13,113,600 | 0 | 3 |
| cenfl | — | fedadam | 0.5 | Bytes por ronda | 655,680 | 0 | 3 |
| cenfl | — | fedadam | 0.5 | Bytes de estado | 245,880 | 0 | 3 |
| cenfl | — | fedadam | 0.5 | Tiempo total (s) | 60.07 | 8.43 | 3 |
| cenfl | — | fedadam | 0.5 | Tiempo de comunicación (s) | 11.91 | 5.63 | 3 |
| cenfl | — | fedadam | 0.5 | Traspasos | 0.00 | 0.00 | 3 |
| cenfl | — | fedadam | 0.5 | Aportes válidos por MiB | 6.40 | 0.00 | 3 |
| cenfl | — | fedadam | 0.5 | Índice de Jain | — | — | 0 (n < 3) |
| cenfl | — | fedadam | 0.5 | Rondas hasta el 90 % | 7.33 | 1.15 | 3 |
| cenfl | — | fedadam | 1 | Precisión de prueba | 86.81 % | 0.54 % | 3 |
| cenfl | — | fedadam | 1 | F1 macro | 86.71 % | 0.56 % | 3 |
| cenfl | — | fedadam | 1 | Pérdida de prueba | 0.3848 | 0.0134 | 3 |
| cenfl | — | fedadam | 1 | Bytes totales | 13,113,600 | 0 | 3 |
| cenfl | — | fedadam | 1 | Bytes por ronda | 655,680 | 0 | 3 |
| cenfl | — | fedadam | 1 | Bytes de estado | 245,880 | 0 | 3 |
| cenfl | — | fedadam | 1 | Tiempo total (s) | 50.46 | 12.36 | 3 |
| cenfl | — | fedadam | 1 | Tiempo de comunicación (s) | 11.91 | 5.63 | 3 |
| cenfl | — | fedadam | 1 | Traspasos | 0.00 | 0.00 | 3 |
| cenfl | — | fedadam | 1 | Aportes válidos por MiB | 6.40 | 0.00 | 3 |
| cenfl | — | fedadam | 1 | Índice de Jain | — | — | 0 (n < 3) |
| cenfl | — | fedadam | 1 | Rondas hasta el 90 % | 6.67 | 0.58 | 3 |
| cenfl | — | fedadam | 10 | Precisión de prueba | 87.08 % | 0.66 % | 3 |
| cenfl | — | fedadam | 10 | F1 macro | 87.16 % | 0.54 % | 3 |
| cenfl | — | fedadam | 10 | Pérdida de prueba | 0.3745 | 0.0074 | 3 |
| cenfl | — | fedadam | 10 | Bytes totales | 13,113,600 | 0 | 3 |
| cenfl | — | fedadam | 10 | Bytes por ronda | 655,680 | 0 | 3 |
| cenfl | — | fedadam | 10 | Bytes de estado | 245,880 | 0 | 3 |
| cenfl | — | fedadam | 10 | Tiempo total (s) | 54.16 | 11.56 | 3 |
| cenfl | — | fedadam | 10 | Tiempo de comunicación (s) | 11.91 | 5.63 | 3 |
| cenfl | — | fedadam | 10 | Traspasos | 0.00 | 0.00 | 3 |
| cenfl | — | fedadam | 10 | Aportes válidos por MiB | 6.40 | 0.00 | 3 |
| cenfl | — | fedadam | 10 | Índice de Jain | — | — | 0 (n < 3) |
| cenfl | — | fedadam | 10 | Rondas hasta el 90 % | 6.00 | 0.00 | 3 |
| semifl | round_robin | fedavg | 0.1 | Precisión de prueba | 79.66 % | 2.98 % | 3 |
| semifl | round_robin | fedavg | 0.1 | F1 macro | 78.55 % | 3.52 % | 3 |
| semifl | round_robin | fedavg | 0.1 | Pérdida de prueba | 0.5780 | 0.0858 | 3 |
| semifl | round_robin | fedavg | 0.1 | Bytes totales | 11,392,440 | 0 | 3 |
| semifl | round_robin | fedavg | 0.1 | Bytes por ronda | 569,622 | 0 | 3 |
| semifl | round_robin | fedavg | 0.1 | Bytes de estado | 81,960 | 0 | 3 |
| semifl | round_robin | fedavg | 0.1 | Tiempo total (s) | 91.91 | 11.92 | 3 |
| semifl | round_robin | fedavg | 0.1 | Tiempo de comunicación (s) | 27.15 | 5.42 | 3 |
| semifl | round_robin | fedavg | 0.1 | Traspasos | 19.00 | 0.00 | 3 |
| semifl | round_robin | fedavg | 0.1 | Aportes válidos por MiB | 7.36 | 0.00 | 3 |
| semifl | round_robin | fedavg | 0.1 | Índice de Jain | 1.0000 | 0.0000 | 3 |
| semifl | round_robin | fedavg | 0.1 | Rondas hasta el 90 % | 13.00 | — | 1 (n < 3) |
| semifl | round_robin | fedavg | 0.5 | Precisión de prueba | 86.21 % | 0.49 % | 3 |
| semifl | round_robin | fedavg | 0.5 | F1 macro | 86.10 % | 0.33 % | 3 |
| semifl | round_robin | fedavg | 0.5 | Pérdida de prueba | 0.3838 | 0.0118 | 3 |
| semifl | round_robin | fedavg | 0.5 | Bytes totales | 11,392,440 | 0 | 3 |
| semifl | round_robin | fedavg | 0.5 | Bytes por ronda | 569,622 | 0 | 3 |
| semifl | round_robin | fedavg | 0.5 | Bytes de estado | 81,960 | 0 | 3 |
| semifl | round_robin | fedavg | 0.5 | Tiempo total (s) | 83.09 | 15.54 | 3 |
| semifl | round_robin | fedavg | 0.5 | Tiempo de comunicación (s) | 27.15 | 5.42 | 3 |
| semifl | round_robin | fedavg | 0.5 | Traspasos | 19.00 | 0.00 | 3 |
| semifl | round_robin | fedavg | 0.5 | Aportes válidos por MiB | 7.36 | 0.00 | 3 |
| semifl | round_robin | fedavg | 0.5 | Índice de Jain | 1.0000 | 0.0000 | 3 |
| semifl | round_robin | fedavg | 0.5 | Rondas hasta el 90 % | 4.33 | 1.15 | 3 |
| semifl | round_robin | fedavg | 1 | Precisión de prueba | 86.23 % | 0.47 % | 3 |
| semifl | round_robin | fedavg | 1 | F1 macro | 86.31 % | 0.35 % | 3 |
| semifl | round_robin | fedavg | 1 | Pérdida de prueba | 0.3796 | 0.0058 | 3 |
| semifl | round_robin | fedavg | 1 | Bytes totales | 11,392,440 | 0 | 3 |
| semifl | round_robin | fedavg | 1 | Bytes por ronda | 569,622 | 0 | 3 |
| semifl | round_robin | fedavg | 1 | Bytes de estado | 81,960 | 0 | 3 |
| semifl | round_robin | fedavg | 1 | Tiempo total (s) | 68.94 | 10.06 | 3 |
| semifl | round_robin | fedavg | 1 | Tiempo de comunicación (s) | 27.15 | 5.42 | 3 |
| semifl | round_robin | fedavg | 1 | Traspasos | 19.00 | 0.00 | 3 |
| semifl | round_robin | fedavg | 1 | Aportes válidos por MiB | 7.36 | 0.00 | 3 |
| semifl | round_robin | fedavg | 1 | Índice de Jain | 1.0000 | 0.0000 | 3 |
| semifl | round_robin | fedavg | 1 | Rondas hasta el 90 % | 3.67 | 0.58 | 3 |
| semifl | round_robin | fedavg | 10 | Precisión de prueba | 86.81 % | 0.74 % | 3 |
| semifl | round_robin | fedavg | 10 | F1 macro | 86.84 % | 0.76 % | 3 |
| semifl | round_robin | fedavg | 10 | Pérdida de prueba | 0.3652 | 0.0207 | 3 |
| semifl | round_robin | fedavg | 10 | Bytes totales | 11,392,440 | 0 | 3 |
| semifl | round_robin | fedavg | 10 | Bytes por ronda | 569,622 | 0 | 3 |
| semifl | round_robin | fedavg | 10 | Bytes de estado | 81,960 | 0 | 3 |
| semifl | round_robin | fedavg | 10 | Tiempo total (s) | 76.07 | 7.26 | 3 |
| semifl | round_robin | fedavg | 10 | Tiempo de comunicación (s) | 27.15 | 5.42 | 3 |
| semifl | round_robin | fedavg | 10 | Traspasos | 19.00 | 0.00 | 3 |
| semifl | round_robin | fedavg | 10 | Aportes válidos por MiB | 7.36 | 0.00 | 3 |
| semifl | round_robin | fedavg | 10 | Índice de Jain | 1.0000 | 0.0000 | 3 |
| semifl | round_robin | fedavg | 10 | Rondas hasta el 90 % | 3.00 | 0.00 | 3 |
| semifl | round_robin | fedavgm | 0.1 | Precisión de prueba | 81.74 % | 1.98 % | 3 |
| semifl | round_robin | fedavgm | 0.1 | F1 macro | 81.00 % | 2.58 % | 3 |
| semifl | round_robin | fedavgm | 0.1 | Pérdida de prueba | 0.6782 | 0.0383 | 3 |
| semifl | round_robin | fedavgm | 0.1 | Bytes totales | 12,949,680 | 0 | 3 |
| semifl | round_robin | fedavgm | 0.1 | Bytes por ronda | 647,484 | 0 | 3 |
| semifl | round_robin | fedavgm | 0.1 | Bytes de estado | 163,920 | 0 | 3 |
| semifl | round_robin | fedavgm | 0.1 | Tiempo total (s) | 96.12 | 12.44 | 3 |
| semifl | round_robin | fedavgm | 0.1 | Tiempo de comunicación (s) | 31.36 | 6.22 | 3 |
| semifl | round_robin | fedavgm | 0.1 | Traspasos | 19.00 | 0.00 | 3 |
| semifl | round_robin | fedavgm | 0.1 | Aportes válidos por MiB | 6.48 | 0.00 | 3 |
| semifl | round_robin | fedavgm | 0.1 | Índice de Jain | 1.0000 | 0.0000 | 3 |
| semifl | round_robin | fedavgm | 0.1 | Rondas hasta el 90 % | 10.00 | 2.65 | 3 |
| semifl | round_robin | fedavgm | 0.5 | Precisión de prueba | 86.31 % | 0.46 % | 3 |
| semifl | round_robin | fedavgm | 0.5 | F1 macro | 86.18 % | 0.61 % | 3 |
| semifl | round_robin | fedavgm | 0.5 | Pérdida de prueba | 0.4875 | 0.0133 | 3 |
| semifl | round_robin | fedavgm | 0.5 | Bytes totales | 12,949,680 | 0 | 3 |
| semifl | round_robin | fedavgm | 0.5 | Bytes por ronda | 647,484 | 0 | 3 |
| semifl | round_robin | fedavgm | 0.5 | Bytes de estado | 163,920 | 0 | 3 |
| semifl | round_robin | fedavgm | 0.5 | Tiempo total (s) | 87.30 | 16.24 | 3 |
| semifl | round_robin | fedavgm | 0.5 | Tiempo de comunicación (s) | 31.36 | 6.22 | 3 |
| semifl | round_robin | fedavgm | 0.5 | Traspasos | 19.00 | 0.00 | 3 |
| semifl | round_robin | fedavgm | 0.5 | Aportes válidos por MiB | 6.48 | 0.00 | 3 |
| semifl | round_robin | fedavgm | 0.5 | Índice de Jain | 1.0000 | 0.0000 | 3 |
| semifl | round_robin | fedavgm | 0.5 | Rondas hasta el 90 % | 4.67 | 1.15 | 3 |
| semifl | round_robin | fedavgm | 1 | Precisión de prueba | 87.00 % | 0.28 % | 3 |
| semifl | round_robin | fedavgm | 1 | F1 macro | 87.05 % | 0.32 % | 3 |
| semifl | round_robin | fedavgm | 1 | Pérdida de prueba | 0.4506 | 0.0301 | 3 |
| semifl | round_robin | fedavgm | 1 | Bytes totales | 12,949,680 | 0 | 3 |
| semifl | round_robin | fedavgm | 1 | Bytes por ronda | 647,484 | 0 | 3 |
| semifl | round_robin | fedavgm | 1 | Bytes de estado | 163,920 | 0 | 3 |
| semifl | round_robin | fedavgm | 1 | Tiempo total (s) | 73.15 | 10.72 | 3 |
| semifl | round_robin | fedavgm | 1 | Tiempo de comunicación (s) | 31.36 | 6.22 | 3 |
| semifl | round_robin | fedavgm | 1 | Traspasos | 19.00 | 0.00 | 3 |
| semifl | round_robin | fedavgm | 1 | Aportes válidos por MiB | 6.48 | 0.00 | 3 |
| semifl | round_robin | fedavgm | 1 | Índice de Jain | 1.0000 | 0.0000 | 3 |
| semifl | round_robin | fedavgm | 1 | Rondas hasta el 90 % | 3.67 | 0.58 | 3 |
| semifl | round_robin | fedavgm | 10 | Precisión de prueba | 87.41 % | 0.32 % | 3 |
| semifl | round_robin | fedavgm | 10 | F1 macro | 87.46 % | 0.29 % | 3 |
| semifl | round_robin | fedavgm | 10 | Pérdida de prueba | 0.4375 | 0.0154 | 3 |
| semifl | round_robin | fedavgm | 10 | Bytes totales | 12,949,680 | 0 | 3 |
| semifl | round_robin | fedavgm | 10 | Bytes por ronda | 647,484 | 0 | 3 |
| semifl | round_robin | fedavgm | 10 | Bytes de estado | 163,920 | 0 | 3 |
| semifl | round_robin | fedavgm | 10 | Tiempo total (s) | 80.28 | 8.05 | 3 |
| semifl | round_robin | fedavgm | 10 | Tiempo de comunicación (s) | 31.36 | 6.22 | 3 |
| semifl | round_robin | fedavgm | 10 | Traspasos | 19.00 | 0.00 | 3 |
| semifl | round_robin | fedavgm | 10 | Aportes válidos por MiB | 6.48 | 0.00 | 3 |
| semifl | round_robin | fedavgm | 10 | Índice de Jain | 1.0000 | 0.0000 | 3 |
| semifl | round_robin | fedavgm | 10 | Rondas hasta el 90 % | 3.00 | 0.00 | 3 |
| semifl | round_robin | fedadam | 0.1 | Precisión de prueba | 81.70 % | 1.86 % | 3 |
| semifl | round_robin | fedadam | 0.1 | F1 macro | 81.04 % | 1.99 % | 3 |
| semifl | round_robin | fedadam | 0.1 | Pérdida de prueba | 0.5622 | 0.0557 | 3 |
| semifl | round_robin | fedadam | 0.1 | Bytes totales | 14,506,920 | 0 | 3 |
| semifl | round_robin | fedadam | 0.1 | Bytes por ronda | 725,346 | 0 | 3 |
| semifl | round_robin | fedadam | 0.1 | Bytes de estado | 245,880 | 0 | 3 |
| semifl | round_robin | fedadam | 0.1 | Tiempo total (s) | 100.33 | 12.99 | 3 |
| semifl | round_robin | fedadam | 0.1 | Tiempo de comunicación (s) | 35.58 | 7.01 | 3 |
| semifl | round_robin | fedadam | 0.1 | Traspasos | 19.00 | 0.00 | 3 |
| semifl | round_robin | fedadam | 0.1 | Aportes válidos por MiB | 5.78 | 0.00 | 3 |
| semifl | round_robin | fedadam | 0.1 | Índice de Jain | 1.0000 | 0.0000 | 3 |
| semifl | round_robin | fedadam | 0.1 | Rondas hasta el 90 % | 15.00 | 5.66 | 2 (n < 3) |
| semifl | round_robin | fedadam | 0.5 | Precisión de prueba | 86.67 % | 0.44 % | 3 |
| semifl | round_robin | fedadam | 0.5 | F1 macro | 86.62 % | 0.34 % | 3 |
| semifl | round_robin | fedadam | 0.5 | Pérdida de prueba | 0.3926 | 0.0165 | 3 |
| semifl | round_robin | fedadam | 0.5 | Bytes totales | 14,506,920 | 0 | 3 |
| semifl | round_robin | fedadam | 0.5 | Bytes por ronda | 725,346 | 0 | 3 |
| semifl | round_robin | fedadam | 0.5 | Bytes de estado | 245,880 | 0 | 3 |
| semifl | round_robin | fedadam | 0.5 | Tiempo total (s) | 91.51 | 16.95 | 3 |
| semifl | round_robin | fedadam | 0.5 | Tiempo de comunicación (s) | 35.58 | 7.01 | 3 |
| semifl | round_robin | fedadam | 0.5 | Traspasos | 19.00 | 0.00 | 3 |
| semifl | round_robin | fedadam | 0.5 | Aportes válidos por MiB | 5.78 | 0.00 | 3 |
| semifl | round_robin | fedadam | 0.5 | Índice de Jain | 1.0000 | 0.0000 | 3 |
| semifl | round_robin | fedadam | 0.5 | Rondas hasta el 90 % | 7.33 | 1.15 | 3 |
| semifl | round_robin | fedadam | 1 | Precisión de prueba | 86.81 % | 0.54 % | 3 |
| semifl | round_robin | fedadam | 1 | F1 macro | 86.71 % | 0.56 % | 3 |
| semifl | round_robin | fedadam | 1 | Pérdida de prueba | 0.3848 | 0.0134 | 3 |
| semifl | round_robin | fedadam | 1 | Bytes totales | 14,506,920 | 0 | 3 |
| semifl | round_robin | fedadam | 1 | Bytes por ronda | 725,346 | 0 | 3 |
| semifl | round_robin | fedadam | 1 | Bytes de estado | 245,880 | 0 | 3 |
| semifl | round_robin | fedadam | 1 | Tiempo total (s) | 77.36 | 11.40 | 3 |
| semifl | round_robin | fedadam | 1 | Tiempo de comunicación (s) | 35.58 | 7.01 | 3 |
| semifl | round_robin | fedadam | 1 | Traspasos | 19.00 | 0.00 | 3 |
| semifl | round_robin | fedadam | 1 | Aportes válidos por MiB | 5.78 | 0.00 | 3 |
| semifl | round_robin | fedadam | 1 | Índice de Jain | 1.0000 | 0.0000 | 3 |
| semifl | round_robin | fedadam | 1 | Rondas hasta el 90 % | 6.67 | 0.58 | 3 |
| semifl | round_robin | fedadam | 10 | Precisión de prueba | 87.08 % | 0.66 % | 3 |
| semifl | round_robin | fedadam | 10 | F1 macro | 87.16 % | 0.54 % | 3 |
| semifl | round_robin | fedadam | 10 | Pérdida de prueba | 0.3745 | 0.0074 | 3 |
| semifl | round_robin | fedadam | 10 | Bytes totales | 14,506,920 | 0 | 3 |
| semifl | round_robin | fedadam | 10 | Bytes por ronda | 725,346 | 0 | 3 |
| semifl | round_robin | fedadam | 10 | Bytes de estado | 245,880 | 0 | 3 |
| semifl | round_robin | fedadam | 10 | Tiempo total (s) | 84.49 | 8.84 | 3 |
| semifl | round_robin | fedadam | 10 | Tiempo de comunicación (s) | 35.58 | 7.01 | 3 |
| semifl | round_robin | fedadam | 10 | Traspasos | 19.00 | 0.00 | 3 |
| semifl | round_robin | fedadam | 10 | Aportes válidos por MiB | 5.78 | 0.00 | 3 |
| semifl | round_robin | fedadam | 10 | Índice de Jain | 1.0000 | 0.0000 | 3 |
| semifl | round_robin | fedadam | 10 | Rondas hasta el 90 % | 6.00 | 0.00 | 3 |
| semifl | lottery | fedavg | 0.1 | Precisión de prueba | 79.66 % | 2.98 % | 3 |
| semifl | lottery | fedavg | 0.1 | F1 macro | 78.55 % | 3.52 % | 3 |
| semifl | lottery | fedavg | 0.1 | Pérdida de prueba | 0.5780 | 0.0858 | 3 |
| semifl | lottery | fedavg | 0.1 | Bytes totales | 10,791,400 | 125,196 | 3 |
| semifl | lottery | fedavg | 0.1 | Bytes por ronda | 539,570 | 6,260 | 3 |
| semifl | lottery | fedavg | 0.1 | Bytes de estado | 81,960 | 0 | 3 |
| semifl | lottery | fedavg | 0.1 | Tiempo total (s) | 87.27 | 10.37 | 3 |
| semifl | lottery | fedavg | 0.1 | Tiempo de comunicación (s) | 22.51 | 4.88 | 3 |
| semifl | lottery | fedavg | 0.1 | Traspasos | 11.67 | 1.53 | 3 |
| semifl | lottery | fedavg | 0.1 | Aportes válidos por MiB | 7.77 | 0.09 | 3 |
| semifl | lottery | fedavg | 0.1 | Índice de Jain | 0.9123 | 0.0665 | 3 |
| semifl | lottery | fedavg | 0.1 | Rondas hasta el 90 % | 13.00 | — | 1 (n < 3) |
| semifl | lottery | fedavg | 0.5 | Precisión de prueba | 86.21 % | 0.49 % | 3 |
| semifl | lottery | fedavg | 0.5 | F1 macro | 86.10 % | 0.33 % | 3 |
| semifl | lottery | fedavg | 0.5 | Pérdida de prueba | 0.3838 | 0.0118 | 3 |
| semifl | lottery | fedavg | 0.5 | Bytes totales | 10,791,400 | 125,196 | 3 |
| semifl | lottery | fedavg | 0.5 | Bytes por ronda | 539,570 | 6,260 | 3 |
| semifl | lottery | fedavg | 0.5 | Bytes de estado | 81,960 | 0 | 3 |
| semifl | lottery | fedavg | 0.5 | Tiempo total (s) | 78.45 | 14.11 | 3 |
| semifl | lottery | fedavg | 0.5 | Tiempo de comunicación (s) | 22.51 | 4.88 | 3 |
| semifl | lottery | fedavg | 0.5 | Traspasos | 11.67 | 1.53 | 3 |
| semifl | lottery | fedavg | 0.5 | Aportes válidos por MiB | 7.77 | 0.09 | 3 |
| semifl | lottery | fedavg | 0.5 | Índice de Jain | 0.9123 | 0.0665 | 3 |
| semifl | lottery | fedavg | 0.5 | Rondas hasta el 90 % | 4.33 | 1.15 | 3 |
| semifl | lottery | fedavg | 1 | Precisión de prueba | 86.23 % | 0.47 % | 3 |
| semifl | lottery | fedavg | 1 | F1 macro | 86.31 % | 0.35 % | 3 |
| semifl | lottery | fedavg | 1 | Pérdida de prueba | 0.3796 | 0.0058 | 3 |
| semifl | lottery | fedavg | 1 | Bytes totales | 10,791,400 | 125,196 | 3 |
| semifl | lottery | fedavg | 1 | Bytes por ronda | 539,570 | 6,260 | 3 |
| semifl | lottery | fedavg | 1 | Bytes de estado | 81,960 | 0 | 3 |
| semifl | lottery | fedavg | 1 | Tiempo total (s) | 64.30 | 8.58 | 3 |
| semifl | lottery | fedavg | 1 | Tiempo de comunicación (s) | 22.51 | 4.88 | 3 |
| semifl | lottery | fedavg | 1 | Traspasos | 11.67 | 1.53 | 3 |
| semifl | lottery | fedavg | 1 | Aportes válidos por MiB | 7.77 | 0.09 | 3 |
| semifl | lottery | fedavg | 1 | Índice de Jain | 0.9123 | 0.0665 | 3 |
| semifl | lottery | fedavg | 1 | Rondas hasta el 90 % | 3.67 | 0.58 | 3 |
| semifl | lottery | fedavg | 10 | Precisión de prueba | 86.81 % | 0.74 % | 3 |
| semifl | lottery | fedavg | 10 | F1 macro | 86.84 % | 0.76 % | 3 |
| semifl | lottery | fedavg | 10 | Pérdida de prueba | 0.3652 | 0.0207 | 3 |
| semifl | lottery | fedavg | 10 | Bytes totales | 10,791,400 | 125,196 | 3 |
| semifl | lottery | fedavg | 10 | Bytes por ronda | 539,570 | 6,260 | 3 |
| semifl | lottery | fedavg | 10 | Bytes de estado | 81,960 | 0 | 3 |
| semifl | lottery | fedavg | 10 | Tiempo total (s) | 71.43 | 6.20 | 3 |
| semifl | lottery | fedavg | 10 | Tiempo de comunicación (s) | 22.51 | 4.88 | 3 |
| semifl | lottery | fedavg | 10 | Traspasos | 11.67 | 1.53 | 3 |
| semifl | lottery | fedavg | 10 | Aportes válidos por MiB | 7.77 | 0.09 | 3 |
| semifl | lottery | fedavg | 10 | Índice de Jain | 0.9123 | 0.0665 | 3 |
| semifl | lottery | fedavg | 10 | Rondas hasta el 90 % | 3.00 | 0.00 | 3 |
| semifl | lottery | fedavgm | 0.1 | Precisión de prueba | 81.74 % | 1.98 % | 3 |
| semifl | lottery | fedavgm | 0.1 | F1 macro | 81.00 % | 2.58 % | 3 |
| semifl | lottery | fedavgm | 0.1 | Pérdida de prueba | 0.6782 | 0.0383 | 3 |
| semifl | lottery | fedavgm | 0.1 | Bytes totales | 11,747,600 | 250,392 | 3 |
| semifl | lottery | fedavgm | 0.1 | Bytes por ronda | 587,380 | 12,520 | 3 |
| semifl | lottery | fedavgm | 0.1 | Bytes de estado | 163,920 | 0 | 3 |
| semifl | lottery | fedavgm | 0.1 | Tiempo total (s) | 89.12 | 10.17 | 3 |
| semifl | lottery | fedavgm | 0.1 | Tiempo de comunicación (s) | 24.36 | 4.56 | 3 |
| semifl | lottery | fedavgm | 0.1 | Traspasos | 11.67 | 1.53 | 3 |
| semifl | lottery | fedavgm | 0.1 | Aportes válidos por MiB | 7.14 | 0.15 | 3 |
| semifl | lottery | fedavgm | 0.1 | Índice de Jain | 0.9123 | 0.0665 | 3 |
| semifl | lottery | fedavgm | 0.1 | Rondas hasta el 90 % | 10.00 | 2.65 | 3 |
| semifl | lottery | fedavgm | 0.5 | Precisión de prueba | 86.31 % | 0.46 % | 3 |
| semifl | lottery | fedavgm | 0.5 | F1 macro | 86.18 % | 0.61 % | 3 |
| semifl | lottery | fedavgm | 0.5 | Pérdida de prueba | 0.4875 | 0.0133 | 3 |
| semifl | lottery | fedavgm | 0.5 | Bytes totales | 11,747,600 | 250,392 | 3 |
| semifl | lottery | fedavgm | 0.5 | Bytes por ronda | 587,380 | 12,520 | 3 |
| semifl | lottery | fedavgm | 0.5 | Bytes de estado | 163,920 | 0 | 3 |
| semifl | lottery | fedavgm | 0.5 | Tiempo total (s) | 80.30 | 13.82 | 3 |
| semifl | lottery | fedavgm | 0.5 | Tiempo de comunicación (s) | 24.36 | 4.56 | 3 |
| semifl | lottery | fedavgm | 0.5 | Traspasos | 11.67 | 1.53 | 3 |
| semifl | lottery | fedavgm | 0.5 | Aportes válidos por MiB | 7.14 | 0.15 | 3 |
| semifl | lottery | fedavgm | 0.5 | Índice de Jain | 0.9123 | 0.0665 | 3 |
| semifl | lottery | fedavgm | 0.5 | Rondas hasta el 90 % | 4.67 | 1.15 | 3 |
| semifl | lottery | fedavgm | 1 | Precisión de prueba | 87.00 % | 0.28 % | 3 |
| semifl | lottery | fedavgm | 1 | F1 macro | 87.05 % | 0.32 % | 3 |
| semifl | lottery | fedavgm | 1 | Pérdida de prueba | 0.4506 | 0.0301 | 3 |
| semifl | lottery | fedavgm | 1 | Bytes totales | 11,747,600 | 250,392 | 3 |
| semifl | lottery | fedavgm | 1 | Bytes por ronda | 587,380 | 12,520 | 3 |
| semifl | lottery | fedavgm | 1 | Bytes de estado | 163,920 | 0 | 3 |
| semifl | lottery | fedavgm | 1 | Tiempo total (s) | 66.15 | 8.31 | 3 |
| semifl | lottery | fedavgm | 1 | Tiempo de comunicación (s) | 24.36 | 4.56 | 3 |
| semifl | lottery | fedavgm | 1 | Traspasos | 11.67 | 1.53 | 3 |
| semifl | lottery | fedavgm | 1 | Aportes válidos por MiB | 7.14 | 0.15 | 3 |
| semifl | lottery | fedavgm | 1 | Índice de Jain | 0.9123 | 0.0665 | 3 |
| semifl | lottery | fedavgm | 1 | Rondas hasta el 90 % | 3.67 | 0.58 | 3 |
| semifl | lottery | fedavgm | 10 | Precisión de prueba | 87.41 % | 0.32 % | 3 |
| semifl | lottery | fedavgm | 10 | F1 macro | 87.46 % | 0.29 % | 3 |
| semifl | lottery | fedavgm | 10 | Pérdida de prueba | 0.4375 | 0.0154 | 3 |
| semifl | lottery | fedavgm | 10 | Bytes totales | 11,747,600 | 250,392 | 3 |
| semifl | lottery | fedavgm | 10 | Bytes por ronda | 587,380 | 12,520 | 3 |
| semifl | lottery | fedavgm | 10 | Bytes de estado | 163,920 | 0 | 3 |
| semifl | lottery | fedavgm | 10 | Tiempo total (s) | 73.28 | 5.86 | 3 |
| semifl | lottery | fedavgm | 10 | Tiempo de comunicación (s) | 24.36 | 4.56 | 3 |
| semifl | lottery | fedavgm | 10 | Traspasos | 11.67 | 1.53 | 3 |
| semifl | lottery | fedavgm | 10 | Aportes válidos por MiB | 7.14 | 0.15 | 3 |
| semifl | lottery | fedavgm | 10 | Índice de Jain | 0.9123 | 0.0665 | 3 |
| semifl | lottery | fedavgm | 10 | Rondas hasta el 90 % | 3.00 | 0.00 | 3 |
| semifl | lottery | fedadam | 0.1 | Precisión de prueba | 81.70 % | 1.86 % | 3 |
| semifl | lottery | fedadam | 0.1 | F1 macro | 81.04 % | 1.99 % | 3 |
| semifl | lottery | fedadam | 0.1 | Pérdida de prueba | 0.5622 | 0.0557 | 3 |
| semifl | lottery | fedadam | 0.1 | Bytes totales | 12,703,800 | 375,588 | 3 |
| semifl | lottery | fedadam | 0.1 | Bytes por ronda | 635,190 | 18,779 | 3 |
| semifl | lottery | fedadam | 0.1 | Bytes de estado | 245,880 | 0 | 3 |
| semifl | lottery | fedadam | 0.1 | Tiempo total (s) | 90.97 | 9.99 | 3 |
| semifl | lottery | fedadam | 0.1 | Tiempo de comunicación (s) | 26.21 | 4.26 | 3 |
| semifl | lottery | fedadam | 0.1 | Traspasos | 11.67 | 1.53 | 3 |
| semifl | lottery | fedadam | 0.1 | Aportes válidos por MiB | 6.61 | 0.20 | 3 |
| semifl | lottery | fedadam | 0.1 | Índice de Jain | 0.9123 | 0.0665 | 3 |
| semifl | lottery | fedadam | 0.1 | Rondas hasta el 90 % | 15.00 | 5.66 | 2 (n < 3) |
| semifl | lottery | fedadam | 0.5 | Precisión de prueba | 86.67 % | 0.44 % | 3 |
| semifl | lottery | fedadam | 0.5 | F1 macro | 86.62 % | 0.34 % | 3 |
| semifl | lottery | fedadam | 0.5 | Pérdida de prueba | 0.3926 | 0.0165 | 3 |
| semifl | lottery | fedadam | 0.5 | Bytes totales | 12,703,800 | 375,588 | 3 |
| semifl | lottery | fedadam | 0.5 | Bytes por ronda | 635,190 | 18,779 | 3 |
| semifl | lottery | fedadam | 0.5 | Bytes de estado | 245,880 | 0 | 3 |
| semifl | lottery | fedadam | 0.5 | Tiempo total (s) | 82.15 | 13.53 | 3 |
| semifl | lottery | fedadam | 0.5 | Tiempo de comunicación (s) | 26.21 | 4.26 | 3 |
| semifl | lottery | fedadam | 0.5 | Traspasos | 11.67 | 1.53 | 3 |
| semifl | lottery | fedadam | 0.5 | Aportes válidos por MiB | 6.61 | 0.20 | 3 |
| semifl | lottery | fedadam | 0.5 | Índice de Jain | 0.9123 | 0.0665 | 3 |
| semifl | lottery | fedadam | 0.5 | Rondas hasta el 90 % | 7.33 | 1.15 | 3 |
| semifl | lottery | fedadam | 1 | Precisión de prueba | 86.81 % | 0.54 % | 3 |
| semifl | lottery | fedadam | 1 | F1 macro | 86.71 % | 0.56 % | 3 |
| semifl | lottery | fedadam | 1 | Pérdida de prueba | 0.3848 | 0.0134 | 3 |
| semifl | lottery | fedadam | 1 | Bytes totales | 12,703,800 | 375,588 | 3 |
| semifl | lottery | fedadam | 1 | Bytes por ronda | 635,190 | 18,779 | 3 |
| semifl | lottery | fedadam | 1 | Bytes de estado | 245,880 | 0 | 3 |
| semifl | lottery | fedadam | 1 | Tiempo total (s) | 68.00 | 8.04 | 3 |
| semifl | lottery | fedadam | 1 | Tiempo de comunicación (s) | 26.21 | 4.26 | 3 |
| semifl | lottery | fedadam | 1 | Traspasos | 11.67 | 1.53 | 3 |
| semifl | lottery | fedadam | 1 | Aportes válidos por MiB | 6.61 | 0.20 | 3 |
| semifl | lottery | fedadam | 1 | Índice de Jain | 0.9123 | 0.0665 | 3 |
| semifl | lottery | fedadam | 1 | Rondas hasta el 90 % | 6.67 | 0.58 | 3 |
| semifl | lottery | fedadam | 10 | Precisión de prueba | 87.08 % | 0.66 % | 3 |
| semifl | lottery | fedadam | 10 | F1 macro | 87.16 % | 0.54 % | 3 |
| semifl | lottery | fedadam | 10 | Pérdida de prueba | 0.3745 | 0.0074 | 3 |
| semifl | lottery | fedadam | 10 | Bytes totales | 12,703,800 | 375,588 | 3 |
| semifl | lottery | fedadam | 10 | Bytes por ronda | 635,190 | 18,779 | 3 |
| semifl | lottery | fedadam | 10 | Bytes de estado | 245,880 | 0 | 3 |
| semifl | lottery | fedadam | 10 | Tiempo total (s) | 75.13 | 5.52 | 3 |
| semifl | lottery | fedadam | 10 | Tiempo de comunicación (s) | 26.21 | 4.26 | 3 |
| semifl | lottery | fedadam | 10 | Traspasos | 11.67 | 1.53 | 3 |
| semifl | lottery | fedadam | 10 | Aportes válidos por MiB | 6.61 | 0.20 | 3 |
| semifl | lottery | fedadam | 10 | Índice de Jain | 0.9123 | 0.0665 | 3 |
| semifl | lottery | fedadam | 10 | Rondas hasta el 90 % | 6.00 | 0.00 | 3 |
| semifl | hysteresis | fedavg | 0.1 | Precisión de prueba | 79.66 % | 2.98 % | 3 |
| semifl | hysteresis | fedavg | 0.1 | F1 macro | 78.55 % | 3.52 % | 3 |
| semifl | hysteresis | fedavg | 0.1 | Pérdida de prueba | 0.5780 | 0.0858 | 3 |
| semifl | hysteresis | fedavg | 0.1 | Bytes totales | 10,518,200 | 47,320 | 3 |
| semifl | hysteresis | fedavg | 0.1 | Bytes por ronda | 525,910 | 2,366 | 3 |
| semifl | hysteresis | fedavg | 0.1 | Bytes de estado | 81,960 | 0 | 3 |
| semifl | hysteresis | fedavg | 0.1 | Tiempo total (s) | 80.07 | 11.42 | 3 |
| semifl | hysteresis | fedavg | 0.1 | Tiempo de comunicación (s) | 15.31 | 3.88 | 3 |
| semifl | hysteresis | fedavg | 0.1 | Traspasos | 8.33 | 0.58 | 3 |
| semifl | hysteresis | fedavg | 0.1 | Aportes válidos por MiB | 7.98 | 0.04 | 3 |
| semifl | hysteresis | fedavg | 0.1 | Índice de Jain | 0.4299 | 0.0294 | 3 |
| semifl | hysteresis | fedavg | 0.1 | Rondas hasta el 90 % | 13.00 | — | 1 (n < 3) |
| semifl | hysteresis | fedavg | 0.5 | Precisión de prueba | 86.21 % | 0.49 % | 3 |
| semifl | hysteresis | fedavg | 0.5 | F1 macro | 86.10 % | 0.33 % | 3 |
| semifl | hysteresis | fedavg | 0.5 | Pérdida de prueba | 0.3838 | 0.0118 | 3 |
| semifl | hysteresis | fedavg | 0.5 | Bytes totales | 10,518,200 | 47,320 | 3 |
| semifl | hysteresis | fedavg | 0.5 | Bytes por ronda | 525,910 | 2,366 | 3 |
| semifl | hysteresis | fedavg | 0.5 | Bytes de estado | 81,960 | 0 | 3 |
| semifl | hysteresis | fedavg | 0.5 | Tiempo total (s) | 71.24 | 14.50 | 3 |
| semifl | hysteresis | fedavg | 0.5 | Tiempo de comunicación (s) | 15.31 | 3.88 | 3 |
| semifl | hysteresis | fedavg | 0.5 | Traspasos | 8.33 | 0.58 | 3 |
| semifl | hysteresis | fedavg | 0.5 | Aportes válidos por MiB | 7.98 | 0.04 | 3 |
| semifl | hysteresis | fedavg | 0.5 | Índice de Jain | 0.4299 | 0.0294 | 3 |
| semifl | hysteresis | fedavg | 0.5 | Rondas hasta el 90 % | 4.33 | 1.15 | 3 |
| semifl | hysteresis | fedavg | 1 | Precisión de prueba | 86.23 % | 0.47 % | 3 |
| semifl | hysteresis | fedavg | 1 | F1 macro | 86.31 % | 0.35 % | 3 |
| semifl | hysteresis | fedavg | 1 | Pérdida de prueba | 0.3796 | 0.0058 | 3 |
| semifl | hysteresis | fedavg | 1 | Bytes totales | 10,518,200 | 47,320 | 3 |
| semifl | hysteresis | fedavg | 1 | Bytes por ronda | 525,910 | 2,366 | 3 |
| semifl | hysteresis | fedavg | 1 | Bytes de estado | 81,960 | 0 | 3 |
| semifl | hysteresis | fedavg | 1 | Tiempo total (s) | 57.10 | 9.19 | 3 |
| semifl | hysteresis | fedavg | 1 | Tiempo de comunicación (s) | 15.31 | 3.88 | 3 |
| semifl | hysteresis | fedavg | 1 | Traspasos | 8.33 | 0.58 | 3 |
| semifl | hysteresis | fedavg | 1 | Aportes válidos por MiB | 7.98 | 0.04 | 3 |
| semifl | hysteresis | fedavg | 1 | Índice de Jain | 0.4299 | 0.0294 | 3 |
| semifl | hysteresis | fedavg | 1 | Rondas hasta el 90 % | 3.67 | 0.58 | 3 |
| semifl | hysteresis | fedavg | 10 | Precisión de prueba | 86.81 % | 0.74 % | 3 |
| semifl | hysteresis | fedavg | 10 | F1 macro | 86.84 % | 0.76 % | 3 |
| semifl | hysteresis | fedavg | 10 | Pérdida de prueba | 0.3652 | 0.0207 | 3 |
| semifl | hysteresis | fedavg | 10 | Bytes totales | 10,518,200 | 47,320 | 3 |
| semifl | hysteresis | fedavg | 10 | Bytes por ronda | 525,910 | 2,366 | 3 |
| semifl | hysteresis | fedavg | 10 | Bytes de estado | 81,960 | 0 | 3 |
| semifl | hysteresis | fedavg | 10 | Tiempo total (s) | 64.22 | 5.89 | 3 |
| semifl | hysteresis | fedavg | 10 | Tiempo de comunicación (s) | 15.31 | 3.88 | 3 |
| semifl | hysteresis | fedavg | 10 | Traspasos | 8.33 | 0.58 | 3 |
| semifl | hysteresis | fedavg | 10 | Aportes válidos por MiB | 7.98 | 0.04 | 3 |
| semifl | hysteresis | fedavg | 10 | Índice de Jain | 0.4299 | 0.0294 | 3 |
| semifl | hysteresis | fedavg | 10 | Rondas hasta el 90 % | 3.00 | 0.00 | 3 |
| semifl | hysteresis | fedavgm | 0.1 | Precisión de prueba | 81.74 % | 1.98 % | 3 |
| semifl | hysteresis | fedavgm | 0.1 | F1 macro | 81.00 % | 2.58 % | 3 |
| semifl | hysteresis | fedavgm | 0.1 | Pérdida de prueba | 0.6782 | 0.0383 | 3 |
| semifl | hysteresis | fedavgm | 0.1 | Bytes totales | 10,982,640 | 0 | 3 |
| semifl | hysteresis | fedavgm | 0.1 | Bytes por ronda | 549,132 | 0 | 3 |
| semifl | hysteresis | fedavgm | 0.1 | Bytes de estado | 163,920 | 0 | 3 |
| semifl | hysteresis | fedavgm | 0.1 | Tiempo total (s) | 80.35 | 11.40 | 3 |
| semifl | hysteresis | fedavgm | 0.1 | Tiempo de comunicación (s) | 15.60 | 3.87 | 3 |
| semifl | hysteresis | fedavgm | 0.1 | Traspasos | 7.00 | 0.00 | 3 |
| semifl | hysteresis | fedavgm | 0.1 | Aportes válidos por MiB | 7.64 | 0.00 | 3 |
| semifl | hysteresis | fedavgm | 0.1 | Índice de Jain | 0.4808 | 0.0000 | 3 |
| semifl | hysteresis | fedavgm | 0.1 | Rondas hasta el 90 % | 10.00 | 2.65 | 3 |
| semifl | hysteresis | fedavgm | 0.5 | Precisión de prueba | 86.31 % | 0.46 % | 3 |
| semifl | hysteresis | fedavgm | 0.5 | F1 macro | 86.18 % | 0.61 % | 3 |
| semifl | hysteresis | fedavgm | 0.5 | Pérdida de prueba | 0.4875 | 0.0133 | 3 |
| semifl | hysteresis | fedavgm | 0.5 | Bytes totales | 10,982,640 | 0 | 3 |
| semifl | hysteresis | fedavgm | 0.5 | Bytes por ronda | 549,132 | 0 | 3 |
| semifl | hysteresis | fedavgm | 0.5 | Bytes de estado | 163,920 | 0 | 3 |
| semifl | hysteresis | fedavgm | 0.5 | Tiempo total (s) | 71.53 | 14.49 | 3 |
| semifl | hysteresis | fedavgm | 0.5 | Tiempo de comunicación (s) | 15.60 | 3.87 | 3 |
| semifl | hysteresis | fedavgm | 0.5 | Traspasos | 7.00 | 0.00 | 3 |
| semifl | hysteresis | fedavgm | 0.5 | Aportes válidos por MiB | 7.64 | 0.00 | 3 |
| semifl | hysteresis | fedavgm | 0.5 | Índice de Jain | 0.4808 | 0.0000 | 3 |
| semifl | hysteresis | fedavgm | 0.5 | Rondas hasta el 90 % | 4.67 | 1.15 | 3 |
| semifl | hysteresis | fedavgm | 1 | Precisión de prueba | 87.00 % | 0.28 % | 3 |
| semifl | hysteresis | fedavgm | 1 | F1 macro | 87.05 % | 0.32 % | 3 |
| semifl | hysteresis | fedavgm | 1 | Pérdida de prueba | 0.4506 | 0.0301 | 3 |
| semifl | hysteresis | fedavgm | 1 | Bytes totales | 10,982,640 | 0 | 3 |
| semifl | hysteresis | fedavgm | 1 | Bytes por ronda | 549,132 | 0 | 3 |
| semifl | hysteresis | fedavgm | 1 | Bytes de estado | 163,920 | 0 | 3 |
| semifl | hysteresis | fedavgm | 1 | Tiempo total (s) | 57.38 | 9.17 | 3 |
| semifl | hysteresis | fedavgm | 1 | Tiempo de comunicación (s) | 15.60 | 3.87 | 3 |
| semifl | hysteresis | fedavgm | 1 | Traspasos | 7.00 | 0.00 | 3 |
| semifl | hysteresis | fedavgm | 1 | Aportes válidos por MiB | 7.64 | 0.00 | 3 |
| semifl | hysteresis | fedavgm | 1 | Índice de Jain | 0.4808 | 0.0000 | 3 |
| semifl | hysteresis | fedavgm | 1 | Rondas hasta el 90 % | 3.67 | 0.58 | 3 |
| semifl | hysteresis | fedavgm | 10 | Precisión de prueba | 87.41 % | 0.32 % | 3 |
| semifl | hysteresis | fedavgm | 10 | F1 macro | 87.46 % | 0.29 % | 3 |
| semifl | hysteresis | fedavgm | 10 | Pérdida de prueba | 0.4375 | 0.0154 | 3 |
| semifl | hysteresis | fedavgm | 10 | Bytes totales | 10,982,640 | 0 | 3 |
| semifl | hysteresis | fedavgm | 10 | Bytes por ronda | 549,132 | 0 | 3 |
| semifl | hysteresis | fedavgm | 10 | Bytes de estado | 163,920 | 0 | 3 |
| semifl | hysteresis | fedavgm | 10 | Tiempo total (s) | 64.51 | 5.88 | 3 |
| semifl | hysteresis | fedavgm | 10 | Tiempo de comunicación (s) | 15.60 | 3.87 | 3 |
| semifl | hysteresis | fedavgm | 10 | Traspasos | 7.00 | 0.00 | 3 |
| semifl | hysteresis | fedavgm | 10 | Aportes válidos por MiB | 7.64 | 0.00 | 3 |
| semifl | hysteresis | fedavgm | 10 | Índice de Jain | 0.4808 | 0.0000 | 3 |
| semifl | hysteresis | fedavgm | 10 | Rondas hasta el 90 % | 3.00 | 0.00 | 3 |
| semifl | hysteresis | fedadam | 0.1 | Precisión de prueba | 81.70 % | 1.86 % | 3 |
| semifl | hysteresis | fedadam | 0.1 | F1 macro | 81.04 % | 1.99 % | 3 |
| semifl | hysteresis | fedadam | 0.1 | Pérdida de prueba | 0.5622 | 0.0557 | 3 |
| semifl | hysteresis | fedadam | 0.1 | Bytes totales | 11,474,400 | 141,959 | 3 |
| semifl | hysteresis | fedadam | 0.1 | Bytes por ronda | 573,720 | 7,098 | 3 |
| semifl | hysteresis | fedadam | 0.1 | Bytes de estado | 245,880 | 0 | 3 |
| semifl | hysteresis | fedadam | 0.1 | Tiempo total (s) | 80.73 | 11.48 | 3 |
| semifl | hysteresis | fedadam | 0.1 | Tiempo de comunicación (s) | 15.98 | 4.00 | 3 |
| semifl | hysteresis | fedadam | 0.1 | Traspasos | 6.67 | 0.58 | 3 |
| semifl | hysteresis | fedadam | 0.1 | Aportes válidos por MiB | 7.31 | 0.09 | 3 |
| semifl | hysteresis | fedadam | 0.1 | Índice de Jain | 0.4808 | 0.0000 | 3 |
| semifl | hysteresis | fedadam | 0.1 | Rondas hasta el 90 % | 15.00 | 5.66 | 2 (n < 3) |
| semifl | hysteresis | fedadam | 0.5 | Precisión de prueba | 86.67 % | 0.44 % | 3 |
| semifl | hysteresis | fedadam | 0.5 | F1 macro | 86.62 % | 0.34 % | 3 |
| semifl | hysteresis | fedadam | 0.5 | Pérdida de prueba | 0.3926 | 0.0165 | 3 |
| semifl | hysteresis | fedadam | 0.5 | Bytes totales | 11,474,400 | 141,959 | 3 |
| semifl | hysteresis | fedadam | 0.5 | Bytes por ronda | 573,720 | 7,098 | 3 |
| semifl | hysteresis | fedadam | 0.5 | Bytes de estado | 245,880 | 0 | 3 |
| semifl | hysteresis | fedadam | 0.5 | Tiempo total (s) | 71.91 | 14.61 | 3 |
| semifl | hysteresis | fedadam | 0.5 | Tiempo de comunicación (s) | 15.98 | 4.00 | 3 |
| semifl | hysteresis | fedadam | 0.5 | Traspasos | 6.67 | 0.58 | 3 |
| semifl | hysteresis | fedadam | 0.5 | Aportes válidos por MiB | 7.31 | 0.09 | 3 |
| semifl | hysteresis | fedadam | 0.5 | Índice de Jain | 0.4808 | 0.0000 | 3 |
| semifl | hysteresis | fedadam | 0.5 | Rondas hasta el 90 % | 7.33 | 1.15 | 3 |
| semifl | hysteresis | fedadam | 1 | Precisión de prueba | 86.81 % | 0.54 % | 3 |
| semifl | hysteresis | fedadam | 1 | F1 macro | 86.71 % | 0.56 % | 3 |
| semifl | hysteresis | fedadam | 1 | Pérdida de prueba | 0.3848 | 0.0134 | 3 |
| semifl | hysteresis | fedadam | 1 | Bytes totales | 11,474,400 | 141,959 | 3 |
| semifl | hysteresis | fedadam | 1 | Bytes por ronda | 573,720 | 7,098 | 3 |
| semifl | hysteresis | fedadam | 1 | Bytes de estado | 245,880 | 0 | 3 |
| semifl | hysteresis | fedadam | 1 | Tiempo total (s) | 57.76 | 9.28 | 3 |
| semifl | hysteresis | fedadam | 1 | Tiempo de comunicación (s) | 15.98 | 4.00 | 3 |
| semifl | hysteresis | fedadam | 1 | Traspasos | 6.67 | 0.58 | 3 |
| semifl | hysteresis | fedadam | 1 | Aportes válidos por MiB | 7.31 | 0.09 | 3 |
| semifl | hysteresis | fedadam | 1 | Índice de Jain | 0.4808 | 0.0000 | 3 |
| semifl | hysteresis | fedadam | 1 | Rondas hasta el 90 % | 6.67 | 0.58 | 3 |
| semifl | hysteresis | fedadam | 10 | Precisión de prueba | 87.08 % | 0.66 % | 3 |
| semifl | hysteresis | fedadam | 10 | F1 macro | 87.16 % | 0.54 % | 3 |
| semifl | hysteresis | fedadam | 10 | Pérdida de prueba | 0.3745 | 0.0074 | 3 |
| semifl | hysteresis | fedadam | 10 | Bytes totales | 11,474,400 | 141,959 | 3 |
| semifl | hysteresis | fedadam | 10 | Bytes por ronda | 573,720 | 7,098 | 3 |
| semifl | hysteresis | fedadam | 10 | Bytes de estado | 245,880 | 0 | 3 |
| semifl | hysteresis | fedadam | 10 | Tiempo total (s) | 64.89 | 6.01 | 3 |
| semifl | hysteresis | fedadam | 10 | Tiempo de comunicación (s) | 15.98 | 4.00 | 3 |
| semifl | hysteresis | fedadam | 10 | Traspasos | 6.67 | 0.58 | 3 |
| semifl | hysteresis | fedadam | 10 | Aportes válidos por MiB | 7.31 | 0.09 | 3 |
| semifl | hysteresis | fedadam | 10 | Índice de Jain | 0.4808 | 0.0000 | 3 |
| semifl | hysteresis | fedadam | 10 | Rondas hasta el 90 % | 6.00 | 0.00 | 3 |
| semifl | adaptive | fedavg | 0.1 | Precisión de prueba | 79.66 % | 2.98 % | 3 |
| semifl | adaptive | fedavg | 0.1 | F1 macro | 78.55 % | 3.52 % | 3 |
| semifl | adaptive | fedavg | 0.1 | Pérdida de prueba | 0.5780 | 0.0858 | 3 |
| semifl | adaptive | fedavg | 0.1 | Bytes totales | 10,053,760 | 94,639 | 3 |
| semifl | adaptive | fedavg | 0.1 | Bytes por ronda | 502,688 | 4,732 | 3 |
| semifl | adaptive | fedavg | 0.1 | Bytes de estado | 81,960 | 0 | 3 |
| semifl | adaptive | fedavg | 0.1 | Tiempo total (s) | 79.70 | 11.59 | 3 |
| semifl | adaptive | fedavg | 0.1 | Tiempo de comunicación (s) | 14.95 | 3.70 | 3 |
| semifl | adaptive | fedavg | 0.1 | Traspasos | 2.67 | 1.15 | 3 |
| semifl | adaptive | fedavg | 0.1 | Aportes válidos por MiB | 8.34 | 0.08 | 3 |
| semifl | adaptive | fedavg | 0.1 | Índice de Jain | 0.2975 | 0.0369 | 3 |
| semifl | adaptive | fedavg | 0.1 | Rondas hasta el 90 % | 13.00 | — | 1 (n < 3) |
| semifl | adaptive | fedavg | 0.5 | Precisión de prueba | 86.21 % | 0.49 % | 3 |
| semifl | adaptive | fedavg | 0.5 | F1 macro | 86.10 % | 0.33 % | 3 |
| semifl | adaptive | fedavg | 0.5 | Pérdida de prueba | 0.3838 | 0.0118 | 3 |
| semifl | adaptive | fedavg | 0.5 | Bytes totales | 10,053,760 | 94,639 | 3 |
| semifl | adaptive | fedavg | 0.5 | Bytes por ronda | 502,688 | 4,732 | 3 |
| semifl | adaptive | fedavg | 0.5 | Bytes de estado | 81,960 | 0 | 3 |
| semifl | adaptive | fedavg | 0.5 | Tiempo total (s) | 70.88 | 14.54 | 3 |
| semifl | adaptive | fedavg | 0.5 | Tiempo de comunicación (s) | 14.95 | 3.70 | 3 |
| semifl | adaptive | fedavg | 0.5 | Traspasos | 2.67 | 1.15 | 3 |
| semifl | adaptive | fedavg | 0.5 | Aportes válidos por MiB | 8.34 | 0.08 | 3 |
| semifl | adaptive | fedavg | 0.5 | Índice de Jain | 0.2975 | 0.0369 | 3 |
| semifl | adaptive | fedavg | 0.5 | Rondas hasta el 90 % | 4.33 | 1.15 | 3 |
| semifl | adaptive | fedavg | 1 | Precisión de prueba | 86.23 % | 0.47 % | 3 |
| semifl | adaptive | fedavg | 1 | F1 macro | 86.31 % | 0.35 % | 3 |
| semifl | adaptive | fedavg | 1 | Pérdida de prueba | 0.3796 | 0.0058 | 3 |
| semifl | adaptive | fedavg | 1 | Bytes totales | 10,053,760 | 94,639 | 3 |
| semifl | adaptive | fedavg | 1 | Bytes por ronda | 502,688 | 4,732 | 3 |
| semifl | adaptive | fedavg | 1 | Bytes de estado | 81,960 | 0 | 3 |
| semifl | adaptive | fedavg | 1 | Tiempo total (s) | 56.73 | 9.28 | 3 |
| semifl | adaptive | fedavg | 1 | Tiempo de comunicación (s) | 14.95 | 3.70 | 3 |
| semifl | adaptive | fedavg | 1 | Traspasos | 2.67 | 1.15 | 3 |
| semifl | adaptive | fedavg | 1 | Aportes válidos por MiB | 8.34 | 0.08 | 3 |
| semifl | adaptive | fedavg | 1 | Índice de Jain | 0.2975 | 0.0369 | 3 |
| semifl | adaptive | fedavg | 1 | Rondas hasta el 90 % | 3.67 | 0.58 | 3 |
| semifl | adaptive | fedavg | 10 | Precisión de prueba | 86.81 % | 0.74 % | 3 |
| semifl | adaptive | fedavg | 10 | F1 macro | 86.84 % | 0.76 % | 3 |
| semifl | adaptive | fedavg | 10 | Pérdida de prueba | 0.3652 | 0.0207 | 3 |
| semifl | adaptive | fedavg | 10 | Bytes totales | 10,053,760 | 94,639 | 3 |
| semifl | adaptive | fedavg | 10 | Bytes por ronda | 502,688 | 4,732 | 3 |
| semifl | adaptive | fedavg | 10 | Bytes de estado | 81,960 | 0 | 3 |
| semifl | adaptive | fedavg | 10 | Tiempo total (s) | 63.86 | 5.83 | 3 |
| semifl | adaptive | fedavg | 10 | Tiempo de comunicación (s) | 14.95 | 3.70 | 3 |
| semifl | adaptive | fedavg | 10 | Traspasos | 2.67 | 1.15 | 3 |
| semifl | adaptive | fedavg | 10 | Aportes válidos por MiB | 8.34 | 0.08 | 3 |
| semifl | adaptive | fedavg | 10 | Índice de Jain | 0.2975 | 0.0369 | 3 |
| semifl | adaptive | fedavg | 10 | Rondas hasta el 90 % | 3.00 | 0.00 | 3 |
| semifl | adaptive | fedavgm | 0.1 | Precisión de prueba | 81.74 % | 1.98 % | 3 |
| semifl | adaptive | fedavgm | 0.1 | F1 macro | 81.00 % | 2.58 % | 3 |
| semifl | adaptive | fedavgm | 0.1 | Pérdida de prueba | 0.6782 | 0.0383 | 3 |
| semifl | adaptive | fedavgm | 0.1 | Bytes totales | 10,272,320 | 189,279 | 3 |
| semifl | adaptive | fedavgm | 0.1 | Bytes por ronda | 513,616 | 9,464 | 3 |
| semifl | adaptive | fedavgm | 0.1 | Bytes de estado | 163,920 | 0 | 3 |
| semifl | adaptive | fedavgm | 0.1 | Tiempo total (s) | 79.89 | 11.68 | 3 |
| semifl | adaptive | fedavgm | 0.1 | Tiempo de comunicación (s) | 15.14 | 3.67 | 3 |
| semifl | adaptive | fedavgm | 0.1 | Traspasos | 2.67 | 1.15 | 3 |
| semifl | adaptive | fedavgm | 0.1 | Aportes válidos por MiB | 8.17 | 0.15 | 3 |
| semifl | adaptive | fedavgm | 0.1 | Índice de Jain | 0.2975 | 0.0369 | 3 |
| semifl | adaptive | fedavgm | 0.1 | Rondas hasta el 90 % | 10.00 | 2.65 | 3 |
| semifl | adaptive | fedavgm | 0.5 | Precisión de prueba | 86.31 % | 0.46 % | 3 |
| semifl | adaptive | fedavgm | 0.5 | F1 macro | 86.18 % | 0.61 % | 3 |
| semifl | adaptive | fedavgm | 0.5 | Pérdida de prueba | 0.4875 | 0.0133 | 3 |
| semifl | adaptive | fedavgm | 0.5 | Bytes totales | 10,272,320 | 189,279 | 3 |
| semifl | adaptive | fedavgm | 0.5 | Bytes por ronda | 513,616 | 9,464 | 3 |
| semifl | adaptive | fedavgm | 0.5 | Bytes de estado | 163,920 | 0 | 3 |
| semifl | adaptive | fedavgm | 0.5 | Tiempo total (s) | 71.06 | 14.59 | 3 |
| semifl | adaptive | fedavgm | 0.5 | Tiempo de comunicación (s) | 15.14 | 3.67 | 3 |
| semifl | adaptive | fedavgm | 0.5 | Traspasos | 2.67 | 1.15 | 3 |
| semifl | adaptive | fedavgm | 0.5 | Aportes válidos por MiB | 8.17 | 0.15 | 3 |
| semifl | adaptive | fedavgm | 0.5 | Índice de Jain | 0.2975 | 0.0369 | 3 |
| semifl | adaptive | fedavgm | 0.5 | Rondas hasta el 90 % | 4.67 | 1.15 | 3 |
| semifl | adaptive | fedavgm | 1 | Precisión de prueba | 87.00 % | 0.28 % | 3 |
| semifl | adaptive | fedavgm | 1 | F1 macro | 87.05 % | 0.32 % | 3 |
| semifl | adaptive | fedavgm | 1 | Pérdida de prueba | 0.4506 | 0.0301 | 3 |
| semifl | adaptive | fedavgm | 1 | Bytes totales | 10,272,320 | 189,279 | 3 |
| semifl | adaptive | fedavgm | 1 | Bytes por ronda | 513,616 | 9,464 | 3 |
| semifl | adaptive | fedavgm | 1 | Bytes de estado | 163,920 | 0 | 3 |
| semifl | adaptive | fedavgm | 1 | Tiempo total (s) | 56.92 | 9.35 | 3 |
| semifl | adaptive | fedavgm | 1 | Tiempo de comunicación (s) | 15.14 | 3.67 | 3 |
| semifl | adaptive | fedavgm | 1 | Traspasos | 2.67 | 1.15 | 3 |
| semifl | adaptive | fedavgm | 1 | Aportes válidos por MiB | 8.17 | 0.15 | 3 |
| semifl | adaptive | fedavgm | 1 | Índice de Jain | 0.2975 | 0.0369 | 3 |
| semifl | adaptive | fedavgm | 1 | Rondas hasta el 90 % | 3.67 | 0.58 | 3 |
| semifl | adaptive | fedavgm | 10 | Precisión de prueba | 87.41 % | 0.32 % | 3 |
| semifl | adaptive | fedavgm | 10 | F1 macro | 87.46 % | 0.29 % | 3 |
| semifl | adaptive | fedavgm | 10 | Pérdida de prueba | 0.4375 | 0.0154 | 3 |
| semifl | adaptive | fedavgm | 10 | Bytes totales | 10,272,320 | 189,279 | 3 |
| semifl | adaptive | fedavgm | 10 | Bytes por ronda | 513,616 | 9,464 | 3 |
| semifl | adaptive | fedavgm | 10 | Bytes de estado | 163,920 | 0 | 3 |
| semifl | adaptive | fedavgm | 10 | Tiempo total (s) | 64.05 | 5.85 | 3 |
| semifl | adaptive | fedavgm | 10 | Tiempo de comunicación (s) | 15.14 | 3.67 | 3 |
| semifl | adaptive | fedavgm | 10 | Traspasos | 2.67 | 1.15 | 3 |
| semifl | adaptive | fedavgm | 10 | Aportes válidos por MiB | 8.17 | 0.15 | 3 |
| semifl | adaptive | fedavgm | 10 | Índice de Jain | 0.2975 | 0.0369 | 3 |
| semifl | adaptive | fedavgm | 10 | Rondas hasta el 90 % | 3.00 | 0.00 | 3 |
| semifl | adaptive | fedadam | 0.1 | Precisión de prueba | 81.70 % | 1.86 % | 3 |
| semifl | adaptive | fedadam | 0.1 | F1 macro | 81.04 % | 1.99 % | 3 |
| semifl | adaptive | fedadam | 0.1 | Pérdida de prueba | 0.5622 | 0.0557 | 3 |
| semifl | adaptive | fedadam | 0.1 | Bytes totales | 10,490,880 | 283,918 | 3 |
| semifl | adaptive | fedadam | 0.1 | Bytes por ronda | 524,544 | 14,196 | 3 |
| semifl | adaptive | fedadam | 0.1 | Bytes de estado | 245,880 | 0 | 3 |
| semifl | adaptive | fedadam | 0.1 | Tiempo total (s) | 80.08 | 11.77 | 3 |
| semifl | adaptive | fedadam | 0.1 | Tiempo de comunicación (s) | 15.32 | 3.64 | 3 |
| semifl | adaptive | fedadam | 0.1 | Traspasos | 2.67 | 1.15 | 3 |
| semifl | adaptive | fedadam | 0.1 | Aportes válidos por MiB | 8.00 | 0.21 | 3 |
| semifl | adaptive | fedadam | 0.1 | Índice de Jain | 0.2975 | 0.0369 | 3 |
| semifl | adaptive | fedadam | 0.1 | Rondas hasta el 90 % | 15.00 | 5.66 | 2 (n < 3) |
| semifl | adaptive | fedadam | 0.5 | Precisión de prueba | 86.67 % | 0.44 % | 3 |
| semifl | adaptive | fedadam | 0.5 | F1 macro | 86.62 % | 0.34 % | 3 |
| semifl | adaptive | fedadam | 0.5 | Pérdida de prueba | 0.3926 | 0.0165 | 3 |
| semifl | adaptive | fedadam | 0.5 | Bytes totales | 10,490,880 | 283,918 | 3 |
| semifl | adaptive | fedadam | 0.5 | Bytes por ronda | 524,544 | 14,196 | 3 |
| semifl | adaptive | fedadam | 0.5 | Bytes de estado | 245,880 | 0 | 3 |
| semifl | adaptive | fedadam | 0.5 | Tiempo total (s) | 71.25 | 14.64 | 3 |
| semifl | adaptive | fedadam | 0.5 | Tiempo de comunicación (s) | 15.32 | 3.64 | 3 |
| semifl | adaptive | fedadam | 0.5 | Traspasos | 2.67 | 1.15 | 3 |
| semifl | adaptive | fedadam | 0.5 | Aportes válidos por MiB | 8.00 | 0.21 | 3 |
| semifl | adaptive | fedadam | 0.5 | Índice de Jain | 0.2975 | 0.0369 | 3 |
| semifl | adaptive | fedadam | 0.5 | Rondas hasta el 90 % | 7.33 | 1.15 | 3 |
| semifl | adaptive | fedadam | 1 | Precisión de prueba | 86.81 % | 0.54 % | 3 |
| semifl | adaptive | fedadam | 1 | F1 macro | 86.71 % | 0.56 % | 3 |
| semifl | adaptive | fedadam | 1 | Pérdida de prueba | 0.3848 | 0.0134 | 3 |
| semifl | adaptive | fedadam | 1 | Bytes totales | 10,490,880 | 283,918 | 3 |
| semifl | adaptive | fedadam | 1 | Bytes por ronda | 524,544 | 14,196 | 3 |
| semifl | adaptive | fedadam | 1 | Bytes de estado | 245,880 | 0 | 3 |
| semifl | adaptive | fedadam | 1 | Tiempo total (s) | 57.11 | 9.42 | 3 |
| semifl | adaptive | fedadam | 1 | Tiempo de comunicación (s) | 15.32 | 3.64 | 3 |
| semifl | adaptive | fedadam | 1 | Traspasos | 2.67 | 1.15 | 3 |
| semifl | adaptive | fedadam | 1 | Aportes válidos por MiB | 8.00 | 0.21 | 3 |
| semifl | adaptive | fedadam | 1 | Índice de Jain | 0.2975 | 0.0369 | 3 |
| semifl | adaptive | fedadam | 1 | Rondas hasta el 90 % | 6.67 | 0.58 | 3 |
| semifl | adaptive | fedadam | 10 | Precisión de prueba | 87.08 % | 0.66 % | 3 |
| semifl | adaptive | fedadam | 10 | F1 macro | 87.16 % | 0.54 % | 3 |
| semifl | adaptive | fedadam | 10 | Pérdida de prueba | 0.3745 | 0.0074 | 3 |
| semifl | adaptive | fedadam | 10 | Bytes totales | 10,490,880 | 283,918 | 3 |
| semifl | adaptive | fedadam | 10 | Bytes por ronda | 524,544 | 14,196 | 3 |
| semifl | adaptive | fedadam | 10 | Bytes de estado | 245,880 | 0 | 3 |
| semifl | adaptive | fedadam | 10 | Tiempo total (s) | 64.23 | 5.87 | 3 |
| semifl | adaptive | fedadam | 10 | Tiempo de comunicación (s) | 15.32 | 3.64 | 3 |
| semifl | adaptive | fedadam | 10 | Traspasos | 2.67 | 1.15 | 3 |
| semifl | adaptive | fedadam | 10 | Aportes válidos por MiB | 8.00 | 0.21 | 3 |
| semifl | adaptive | fedadam | 10 | Índice de Jain | 0.2975 | 0.0369 | 3 |
| semifl | adaptive | fedadam | 10 | Rondas hasta el 90 % | 6.00 | 0.00 | 3 |

## cifar10 · CIFAR-10

| Paradigma | Política | Método | α | Métrica | Media | Desv. típ. | n |
|---|---|---|---|---|---|---|---|
| traditional | — | — | — | Precisión de prueba | 61.24 % | 3.32 % | 3 |
| traditional | — | — | — | F1 macro | 61.20 % | 3.47 % | 3 |
| traditional | — | — | — | Pérdida de prueba | 1.9554 | 0.2250 | 3 |
| traditional | — | — | — | Bytes totales | 0 | 0 | 3 |
| traditional | — | — | — | Bytes por ronda | 0 | 0 | 3 |
| traditional | — | — | — | Bytes de estado | 0 | 0 | 3 |
| traditional | — | — | — | Tiempo total (s) | 24.00 | 0.00 | 3 |
| traditional | — | — | — | Tiempo de comunicación (s) | 0.00 | 0.00 | 3 |
| traditional | — | — | — | Traspasos | 0.00 | 0.00 | 3 |
| traditional | — | — | — | Aportes válidos por MiB | — | — | 0 (n < 3) |
| traditional | — | — | — | Índice de Jain | — | — | 0 (n < 3) |
| traditional | — | — | — | Rondas hasta el 90 % | 6.33 | 0.58 | 3 |
| cenfl | — | fedavg | 0.1 | Precisión de prueba | 49.04 % | 1.33 % | 3 |
| cenfl | — | fedavg | 0.1 | F1 macro | 46.18 % | 1.33 % | 3 |
| cenfl | — | fedavg | 0.1 | Pérdida de prueba | 1.4679 | 0.0623 | 3 |
| cenfl | — | fedavg | 0.1 | Bytes totales | 57,248,000 | 0 | 3 |
| cenfl | — | fedavg | 0.1 | Bytes por ronda | 2,862,400 | 0 | 3 |
| cenfl | — | fedavg | 0.1 | Bytes de estado | 357,800 | 0 | 3 |
| cenfl | — | fedavg | 0.1 | Tiempo total (s) | 122.75 | 40.22 | 3 |
| cenfl | — | fedavg | 0.1 | Tiempo de comunicación (s) | 49.29 | 24.58 | 3 |
| cenfl | — | fedavg | 0.1 | Traspasos | 0.00 | 0.00 | 3 |
| cenfl | — | fedavg | 0.1 | Aportes válidos por MiB | 1.47 | 0.00 | 3 |
| cenfl | — | fedavg | 0.1 | Índice de Jain | — | — | 0 (n < 3) |
| cenfl | — | fedavg | 0.1 | Rondas hasta el 90 % | — | — | 0 (n < 3) |
| cenfl | — | fedavg | 0.5 | Precisión de prueba | 55.74 % | 0.39 % | 3 |
| cenfl | — | fedavg | 0.5 | F1 macro | 55.23 % | 1.14 % | 3 |
| cenfl | — | fedavg | 0.5 | Pérdida de prueba | 1.2569 | 0.0281 | 3 |
| cenfl | — | fedavg | 0.5 | Bytes totales | 57,248,000 | 0 | 3 |
| cenfl | — | fedavg | 0.5 | Bytes por ronda | 2,862,400 | 0 | 3 |
| cenfl | — | fedavg | 0.5 | Bytes de estado | 357,800 | 0 | 3 |
| cenfl | — | fedavg | 0.5 | Tiempo total (s) | 97.51 | 26.13 | 3 |
| cenfl | — | fedavg | 0.5 | Tiempo de comunicación (s) | 49.29 | 24.58 | 3 |
| cenfl | — | fedavg | 0.5 | Traspasos | 0.00 | 0.00 | 3 |
| cenfl | — | fedavg | 0.5 | Aportes válidos por MiB | 1.47 | 0.00 | 3 |
| cenfl | — | fedavg | 0.5 | Índice de Jain | — | — | 0 (n < 3) |
| cenfl | — | fedavg | 0.5 | Rondas hasta el 90 % | 19.50 | 0.71 | 2 (n < 3) |
| cenfl | — | fedavg | 1 | Precisión de prueba | 56.77 % | 0.53 % | 3 |
| cenfl | — | fedavg | 1 | F1 macro | 55.18 % | 0.76 % | 3 |
| cenfl | — | fedavg | 1 | Pérdida de prueba | 1.2170 | 0.0452 | 3 |
| cenfl | — | fedavg | 1 | Bytes totales | 57,248,000 | 0 | 3 |
| cenfl | — | fedavg | 1 | Bytes por ronda | 2,862,400 | 0 | 3 |
| cenfl | — | fedavg | 1 | Bytes de estado | 357,800 | 0 | 3 |
| cenfl | — | fedavg | 1 | Tiempo total (s) | 87.91 | 30.44 | 3 |
| cenfl | — | fedavg | 1 | Tiempo de comunicación (s) | 49.29 | 24.58 | 3 |
| cenfl | — | fedavg | 1 | Traspasos | 0.00 | 0.00 | 3 |
| cenfl | — | fedavg | 1 | Aportes válidos por MiB | 1.47 | 0.00 | 3 |
| cenfl | — | fedavg | 1 | Índice de Jain | — | — | 0 (n < 3) |
| cenfl | — | fedavg | 1 | Rondas hasta el 90 % | 18.00 | — | 1 (n < 3) |
| cenfl | — | fedavg | 10 | Precisión de prueba | 59.31 % | 1.54 % | 3 |
| cenfl | — | fedavg | 10 | F1 macro | 58.74 % | 1.53 % | 3 |
| cenfl | — | fedavg | 10 | Pérdida de prueba | 1.1600 | 0.0416 | 3 |
| cenfl | — | fedavg | 10 | Bytes totales | 57,248,000 | 0 | 3 |
| cenfl | — | fedavg | 10 | Bytes por ronda | 2,862,400 | 0 | 3 |
| cenfl | — | fedavg | 10 | Bytes de estado | 357,800 | 0 | 3 |
| cenfl | — | fedavg | 10 | Tiempo total (s) | 91.61 | 30.44 | 3 |
| cenfl | — | fedavg | 10 | Tiempo de comunicación (s) | 49.29 | 24.58 | 3 |
| cenfl | — | fedavg | 10 | Traspasos | 0.00 | 0.00 | 3 |
| cenfl | — | fedavg | 10 | Aportes válidos por MiB | 1.47 | 0.00 | 3 |
| cenfl | — | fedavg | 10 | Índice de Jain | — | — | 0 (n < 3) |
| cenfl | — | fedavg | 10 | Rondas hasta el 90 % | 18.50 | 0.71 | 2 (n < 3) |
| cenfl | — | fedavgm | 0.1 | Precisión de prueba | 48.34 % | 0.16 % | 3 |
| cenfl | — | fedavgm | 0.1 | F1 macro | 47.28 % | 1.81 % | 3 |
| cenfl | — | fedavgm | 0.1 | Pérdida de prueba | 2.4929 | 0.4217 | 3 |
| cenfl | — | fedavgm | 0.1 | Bytes totales | 57,248,000 | 0 | 3 |
| cenfl | — | fedavgm | 0.1 | Bytes por ronda | 2,862,400 | 0 | 3 |
| cenfl | — | fedavgm | 0.1 | Bytes de estado | 715,600 | 0 | 3 |
| cenfl | — | fedavgm | 0.1 | Tiempo total (s) | 122.75 | 40.22 | 3 |
| cenfl | — | fedavgm | 0.1 | Tiempo de comunicación (s) | 49.29 | 24.58 | 3 |
| cenfl | — | fedavgm | 0.1 | Traspasos | 0.00 | 0.00 | 3 |
| cenfl | — | fedavgm | 0.1 | Aportes válidos por MiB | 1.47 | 0.00 | 3 |
| cenfl | — | fedavgm | 0.1 | Índice de Jain | — | — | 0 (n < 3) |
| cenfl | — | fedavgm | 0.1 | Rondas hasta el 90 % | — | — | 0 (n < 3) |
| cenfl | — | fedavgm | 0.5 | Precisión de prueba | 54.94 % | 2.07 % | 3 |
| cenfl | — | fedavgm | 0.5 | F1 macro | 54.87 % | 2.67 % | 3 |
| cenfl | — | fedavgm | 0.5 | Pérdida de prueba | 1.8707 | 0.1811 | 3 |
| cenfl | — | fedavgm | 0.5 | Bytes totales | 57,248,000 | 0 | 3 |
| cenfl | — | fedavgm | 0.5 | Bytes por ronda | 2,862,400 | 0 | 3 |
| cenfl | — | fedavgm | 0.5 | Bytes de estado | 715,600 | 0 | 3 |
| cenfl | — | fedavgm | 0.5 | Tiempo total (s) | 97.51 | 26.13 | 3 |
| cenfl | — | fedavgm | 0.5 | Tiempo de comunicación (s) | 49.29 | 24.58 | 3 |
| cenfl | — | fedavgm | 0.5 | Traspasos | 0.00 | 0.00 | 3 |
| cenfl | — | fedavgm | 0.5 | Aportes válidos por MiB | 1.47 | 0.00 | 3 |
| cenfl | — | fedavgm | 0.5 | Índice de Jain | — | — | 0 (n < 3) |
| cenfl | — | fedavgm | 0.5 | Rondas hasta el 90 % | 17.00 | — | 1 (n < 3) |
| cenfl | — | fedavgm | 1 | Precisión de prueba | 55.19 % | 1.37 % | 3 |
| cenfl | — | fedavgm | 1 | F1 macro | 54.40 % | 1.28 % | 3 |
| cenfl | — | fedavgm | 1 | Pérdida de prueba | 1.8790 | 0.0866 | 3 |
| cenfl | — | fedavgm | 1 | Bytes totales | 57,248,000 | 0 | 3 |
| cenfl | — | fedavgm | 1 | Bytes por ronda | 2,862,400 | 0 | 3 |
| cenfl | — | fedavgm | 1 | Bytes de estado | 715,600 | 0 | 3 |
| cenfl | — | fedavgm | 1 | Tiempo total (s) | 87.91 | 30.44 | 3 |
| cenfl | — | fedavgm | 1 | Tiempo de comunicación (s) | 49.29 | 24.58 | 3 |
| cenfl | — | fedavgm | 1 | Traspasos | 0.00 | 0.00 | 3 |
| cenfl | — | fedavgm | 1 | Aportes válidos por MiB | 1.47 | 0.00 | 3 |
| cenfl | — | fedavgm | 1 | Índice de Jain | — | — | 0 (n < 3) |
| cenfl | — | fedavgm | 1 | Rondas hasta el 90 % | — | — | 0 (n < 3) |
| cenfl | — | fedavgm | 10 | Precisión de prueba | 57.48 % | 2.37 % | 3 |
| cenfl | — | fedavgm | 10 | F1 macro | 57.10 % | 2.19 % | 3 |
| cenfl | — | fedavgm | 10 | Pérdida de prueba | 1.6055 | 0.1975 | 3 |
| cenfl | — | fedavgm | 10 | Bytes totales | 57,248,000 | 0 | 3 |
| cenfl | — | fedavgm | 10 | Bytes por ronda | 2,862,400 | 0 | 3 |
| cenfl | — | fedavgm | 10 | Bytes de estado | 715,600 | 0 | 3 |
| cenfl | — | fedavgm | 10 | Tiempo total (s) | 91.61 | 30.44 | 3 |
| cenfl | — | fedavgm | 10 | Tiempo de comunicación (s) | 49.29 | 24.58 | 3 |
| cenfl | — | fedavgm | 10 | Traspasos | 0.00 | 0.00 | 3 |
| cenfl | — | fedavgm | 10 | Aportes válidos por MiB | 1.47 | 0.00 | 3 |
| cenfl | — | fedavgm | 10 | Índice de Jain | — | — | 0 (n < 3) |
| cenfl | — | fedavgm | 10 | Rondas hasta el 90 % | 17.00 | 1.41 | 2 (n < 3) |
| cenfl | — | fedadam | 0.1 | Precisión de prueba | 48.18 % | 0.78 % | 3 |
| cenfl | — | fedadam | 0.1 | F1 macro | 46.35 % | 2.70 % | 3 |
| cenfl | — | fedadam | 0.1 | Pérdida de prueba | 1.5310 | 0.0920 | 3 |
| cenfl | — | fedadam | 0.1 | Bytes totales | 57,248,000 | 0 | 3 |
| cenfl | — | fedadam | 0.1 | Bytes por ronda | 2,862,400 | 0 | 3 |
| cenfl | — | fedadam | 0.1 | Bytes de estado | 1,073,400 | 0 | 3 |
| cenfl | — | fedadam | 0.1 | Tiempo total (s) | 122.75 | 40.22 | 3 |
| cenfl | — | fedadam | 0.1 | Tiempo de comunicación (s) | 49.29 | 24.58 | 3 |
| cenfl | — | fedadam | 0.1 | Traspasos | 0.00 | 0.00 | 3 |
| cenfl | — | fedadam | 0.1 | Aportes válidos por MiB | 1.47 | 0.00 | 3 |
| cenfl | — | fedadam | 0.1 | Índice de Jain | — | — | 0 (n < 3) |
| cenfl | — | fedadam | 0.1 | Rondas hasta el 90 % | — | — | 0 (n < 3) |
| cenfl | — | fedadam | 0.5 | Precisión de prueba | 55.02 % | 2.29 % | 3 |
| cenfl | — | fedadam | 0.5 | F1 macro | 54.60 % | 2.80 % | 3 |
| cenfl | — | fedadam | 0.5 | Pérdida de prueba | 1.2698 | 0.0557 | 3 |
| cenfl | — | fedadam | 0.5 | Bytes totales | 57,248,000 | 0 | 3 |
| cenfl | — | fedadam | 0.5 | Bytes por ronda | 2,862,400 | 0 | 3 |
| cenfl | — | fedadam | 0.5 | Bytes de estado | 1,073,400 | 0 | 3 |
| cenfl | — | fedadam | 0.5 | Tiempo total (s) | 97.51 | 26.13 | 3 |
| cenfl | — | fedadam | 0.5 | Tiempo de comunicación (s) | 49.29 | 24.58 | 3 |
| cenfl | — | fedadam | 0.5 | Traspasos | 0.00 | 0.00 | 3 |
| cenfl | — | fedadam | 0.5 | Aportes válidos por MiB | 1.47 | 0.00 | 3 |
| cenfl | — | fedadam | 0.5 | Índice de Jain | — | — | 0 (n < 3) |
| cenfl | — | fedadam | 0.5 | Rondas hasta el 90 % | — | — | 0 (n < 3) |
| cenfl | — | fedadam | 1 | Precisión de prueba | 55.34 % | 1.01 % | 3 |
| cenfl | — | fedadam | 1 | F1 macro | 54.69 % | 1.41 % | 3 |
| cenfl | — | fedadam | 1 | Pérdida de prueba | 1.2602 | 0.0337 | 3 |
| cenfl | — | fedadam | 1 | Bytes totales | 57,248,000 | 0 | 3 |
| cenfl | — | fedadam | 1 | Bytes por ronda | 2,862,400 | 0 | 3 |
| cenfl | — | fedadam | 1 | Bytes de estado | 1,073,400 | 0 | 3 |
| cenfl | — | fedadam | 1 | Tiempo total (s) | 87.91 | 30.44 | 3 |
| cenfl | — | fedadam | 1 | Tiempo de comunicación (s) | 49.29 | 24.58 | 3 |
| cenfl | — | fedadam | 1 | Traspasos | 0.00 | 0.00 | 3 |
| cenfl | — | fedadam | 1 | Aportes válidos por MiB | 1.47 | 0.00 | 3 |
| cenfl | — | fedadam | 1 | Índice de Jain | — | — | 0 (n < 3) |
| cenfl | — | fedadam | 1 | Rondas hasta el 90 % | — | — | 0 (n < 3) |
| cenfl | — | fedadam | 10 | Precisión de prueba | 53.59 % | 2.26 % | 3 |
| cenfl | — | fedadam | 10 | F1 macro | 53.27 % | 1.68 % | 3 |
| cenfl | — | fedadam | 10 | Pérdida de prueba | 1.3213 | 0.0766 | 3 |
| cenfl | — | fedadam | 10 | Bytes totales | 57,248,000 | 0 | 3 |
| cenfl | — | fedadam | 10 | Bytes por ronda | 2,862,400 | 0 | 3 |
| cenfl | — | fedadam | 10 | Bytes de estado | 1,073,400 | 0 | 3 |
| cenfl | — | fedadam | 10 | Tiempo total (s) | 91.61 | 30.44 | 3 |
| cenfl | — | fedadam | 10 | Tiempo de comunicación (s) | 49.29 | 24.58 | 3 |
| cenfl | — | fedadam | 10 | Traspasos | 0.00 | 0.00 | 3 |
| cenfl | — | fedadam | 10 | Aportes válidos por MiB | 1.47 | 0.00 | 3 |
| cenfl | — | fedadam | 10 | Índice de Jain | — | — | 0 (n < 3) |
| cenfl | — | fedadam | 10 | Rondas hasta el 90 % | — | — | 0 (n < 3) |
| semifl | round_robin | fedavg | 0.1 | Precisión de prueba | 49.04 % | 1.33 % | 3 |
| semifl | round_robin | fedavg | 0.1 | F1 macro | 46.18 % | 1.33 % | 3 |
| semifl | round_robin | fedavg | 0.1 | Pérdida de prueba | 1.4679 | 0.0623 | 3 |
| semifl | round_robin | fedavg | 0.1 | Bytes totales | 49,734,200 | 0 | 3 |
| semifl | round_robin | fedavg | 0.1 | Bytes por ronda | 2,486,710 | 0 | 3 |
| semifl | round_robin | fedavg | 0.1 | Bytes de estado | 357,800 | 0 | 3 |
| semifl | round_robin | fedavg | 0.1 | Tiempo total (s) | 179.38 | 26.28 | 3 |
| semifl | round_robin | fedavg | 0.1 | Tiempo de comunicación (s) | 114.56 | 23.68 | 3 |
| semifl | round_robin | fedavg | 0.1 | Traspasos | 19.00 | 0.00 | 3 |
| semifl | round_robin | fedavg | 0.1 | Aportes válidos por MiB | 1.69 | 0.00 | 3 |
| semifl | round_robin | fedavg | 0.1 | Índice de Jain | 1.0000 | 0.0000 | 3 |
| semifl | round_robin | fedavg | 0.1 | Rondas hasta el 90 % | — | — | 0 (n < 3) |
| semifl | round_robin | fedavg | 0.5 | Precisión de prueba | 55.74 % | 0.39 % | 3 |
| semifl | round_robin | fedavg | 0.5 | F1 macro | 55.23 % | 1.14 % | 3 |
| semifl | round_robin | fedavg | 0.5 | Pérdida de prueba | 1.2569 | 0.0281 | 3 |
| semifl | round_robin | fedavg | 0.5 | Bytes totales | 49,734,200 | 0 | 3 |
| semifl | round_robin | fedavg | 0.5 | Bytes por ronda | 2,486,710 | 0 | 3 |
| semifl | round_robin | fedavg | 0.5 | Bytes de estado | 357,800 | 0 | 3 |
| semifl | round_robin | fedavg | 0.5 | Tiempo total (s) | 170.55 | 31.84 | 3 |
| semifl | round_robin | fedavg | 0.5 | Tiempo de comunicación (s) | 114.56 | 23.68 | 3 |
| semifl | round_robin | fedavg | 0.5 | Traspasos | 19.00 | 0.00 | 3 |
| semifl | round_robin | fedavg | 0.5 | Aportes válidos por MiB | 1.69 | 0.00 | 3 |
| semifl | round_robin | fedavg | 0.5 | Índice de Jain | 1.0000 | 0.0000 | 3 |
| semifl | round_robin | fedavg | 0.5 | Rondas hasta el 90 % | 19.50 | 0.71 | 2 (n < 3) |
| semifl | round_robin | fedavg | 1 | Precisión de prueba | 56.77 % | 0.53 % | 3 |
| semifl | round_robin | fedavg | 1 | F1 macro | 55.18 % | 0.76 % | 3 |
| semifl | round_robin | fedavg | 1 | Pérdida de prueba | 1.2170 | 0.0452 | 3 |
| semifl | round_robin | fedavg | 1 | Bytes totales | 49,734,200 | 0 | 3 |
| semifl | round_robin | fedavg | 1 | Bytes por ronda | 2,486,710 | 0 | 3 |
| semifl | round_robin | fedavg | 1 | Bytes de estado | 357,800 | 0 | 3 |
| semifl | round_robin | fedavg | 1 | Tiempo total (s) | 156.41 | 26.34 | 3 |
| semifl | round_robin | fedavg | 1 | Tiempo de comunicación (s) | 114.56 | 23.68 | 3 |
| semifl | round_robin | fedavg | 1 | Traspasos | 19.00 | 0.00 | 3 |
| semifl | round_robin | fedavg | 1 | Aportes válidos por MiB | 1.69 | 0.00 | 3 |
| semifl | round_robin | fedavg | 1 | Índice de Jain | 1.0000 | 0.0000 | 3 |
| semifl | round_robin | fedavg | 1 | Rondas hasta el 90 % | 18.00 | — | 1 (n < 3) |
| semifl | round_robin | fedavg | 10 | Precisión de prueba | 59.31 % | 1.54 % | 3 |
| semifl | round_robin | fedavg | 10 | F1 macro | 58.74 % | 1.53 % | 3 |
| semifl | round_robin | fedavg | 10 | Pérdida de prueba | 1.1600 | 0.0416 | 3 |
| semifl | round_robin | fedavg | 10 | Bytes totales | 49,734,200 | 0 | 3 |
| semifl | round_robin | fedavg | 10 | Bytes por ronda | 2,486,710 | 0 | 3 |
| semifl | round_robin | fedavg | 10 | Bytes de estado | 357,800 | 0 | 3 |
| semifl | round_robin | fedavg | 10 | Tiempo total (s) | 163.54 | 25.23 | 3 |
| semifl | round_robin | fedavg | 10 | Tiempo de comunicación (s) | 114.56 | 23.68 | 3 |
| semifl | round_robin | fedavg | 10 | Traspasos | 19.00 | 0.00 | 3 |
| semifl | round_robin | fedavg | 10 | Aportes válidos por MiB | 1.69 | 0.00 | 3 |
| semifl | round_robin | fedavg | 10 | Índice de Jain | 1.0000 | 0.0000 | 3 |
| semifl | round_robin | fedavg | 10 | Rondas hasta el 90 % | 18.50 | 0.71 | 2 (n < 3) |
| semifl | round_robin | fedavgm | 0.1 | Precisión de prueba | 48.34 % | 0.16 % | 3 |
| semifl | round_robin | fedavgm | 0.1 | F1 macro | 47.28 % | 1.81 % | 3 |
| semifl | round_robin | fedavgm | 0.1 | Pérdida de prueba | 2.4929 | 0.4217 | 3 |
| semifl | round_robin | fedavgm | 0.1 | Bytes totales | 56,532,400 | 0 | 3 |
| semifl | round_robin | fedavgm | 0.1 | Bytes por ronda | 2,826,620 | 0 | 3 |
| semifl | round_robin | fedavgm | 0.1 | Bytes de estado | 715,600 | 0 | 3 |
| semifl | round_robin | fedavgm | 0.1 | Tiempo total (s) | 197.76 | 29.69 | 3 |
| semifl | round_robin | fedavgm | 0.1 | Tiempo de comunicación (s) | 132.95 | 27.15 | 3 |
| semifl | round_robin | fedavgm | 0.1 | Traspasos | 19.00 | 0.00 | 3 |
| semifl | round_robin | fedavgm | 0.1 | Aportes válidos por MiB | 1.48 | 0.00 | 3 |
| semifl | round_robin | fedavgm | 0.1 | Índice de Jain | 1.0000 | 0.0000 | 3 |
| semifl | round_robin | fedavgm | 0.1 | Rondas hasta el 90 % | — | — | 0 (n < 3) |
| semifl | round_robin | fedavgm | 0.5 | Precisión de prueba | 54.94 % | 2.07 % | 3 |
| semifl | round_robin | fedavgm | 0.5 | F1 macro | 54.87 % | 2.67 % | 3 |
| semifl | round_robin | fedavgm | 0.5 | Pérdida de prueba | 1.8707 | 0.1811 | 3 |
| semifl | round_robin | fedavgm | 0.5 | Bytes totales | 56,532,400 | 0 | 3 |
| semifl | round_robin | fedavgm | 0.5 | Bytes por ronda | 2,826,620 | 0 | 3 |
| semifl | round_robin | fedavgm | 0.5 | Bytes de estado | 715,600 | 0 | 3 |
| semifl | round_robin | fedavgm | 0.5 | Tiempo total (s) | 188.94 | 35.31 | 3 |
| semifl | round_robin | fedavgm | 0.5 | Tiempo de comunicación (s) | 132.95 | 27.15 | 3 |
| semifl | round_robin | fedavgm | 0.5 | Traspasos | 19.00 | 0.00 | 3 |
| semifl | round_robin | fedavgm | 0.5 | Aportes válidos por MiB | 1.48 | 0.00 | 3 |
| semifl | round_robin | fedavgm | 0.5 | Índice de Jain | 1.0000 | 0.0000 | 3 |
| semifl | round_robin | fedavgm | 0.5 | Rondas hasta el 90 % | 17.00 | — | 1 (n < 3) |
| semifl | round_robin | fedavgm | 1 | Precisión de prueba | 55.19 % | 1.37 % | 3 |
| semifl | round_robin | fedavgm | 1 | F1 macro | 54.40 % | 1.28 % | 3 |
| semifl | round_robin | fedavgm | 1 | Pérdida de prueba | 1.8790 | 0.0866 | 3 |
| semifl | round_robin | fedavgm | 1 | Bytes totales | 56,532,400 | 0 | 3 |
| semifl | round_robin | fedavgm | 1 | Bytes por ronda | 2,826,620 | 0 | 3 |
| semifl | round_robin | fedavgm | 1 | Bytes de estado | 715,600 | 0 | 3 |
| semifl | round_robin | fedavgm | 1 | Tiempo total (s) | 174.79 | 29.83 | 3 |
| semifl | round_robin | fedavgm | 1 | Tiempo de comunicación (s) | 132.95 | 27.15 | 3 |
| semifl | round_robin | fedavgm | 1 | Traspasos | 19.00 | 0.00 | 3 |
| semifl | round_robin | fedavgm | 1 | Aportes válidos por MiB | 1.48 | 0.00 | 3 |
| semifl | round_robin | fedavgm | 1 | Índice de Jain | 1.0000 | 0.0000 | 3 |
| semifl | round_robin | fedavgm | 1 | Rondas hasta el 90 % | — | — | 0 (n < 3) |
| semifl | round_robin | fedavgm | 10 | Precisión de prueba | 57.48 % | 2.37 % | 3 |
| semifl | round_robin | fedavgm | 10 | F1 macro | 57.10 % | 2.19 % | 3 |
| semifl | round_robin | fedavgm | 10 | Pérdida de prueba | 1.6055 | 0.1975 | 3 |
| semifl | round_robin | fedavgm | 10 | Bytes totales | 56,532,400 | 0 | 3 |
| semifl | round_robin | fedavgm | 10 | Bytes por ronda | 2,826,620 | 0 | 3 |
| semifl | round_robin | fedavgm | 10 | Bytes de estado | 715,600 | 0 | 3 |
| semifl | round_robin | fedavgm | 10 | Tiempo total (s) | 181.92 | 28.73 | 3 |
| semifl | round_robin | fedavgm | 10 | Tiempo de comunicación (s) | 132.95 | 27.15 | 3 |
| semifl | round_robin | fedavgm | 10 | Traspasos | 19.00 | 0.00 | 3 |
| semifl | round_robin | fedavgm | 10 | Aportes válidos por MiB | 1.48 | 0.00 | 3 |
| semifl | round_robin | fedavgm | 10 | Índice de Jain | 1.0000 | 0.0000 | 3 |
| semifl | round_robin | fedavgm | 10 | Rondas hasta el 90 % | 17.00 | 1.41 | 2 (n < 3) |
| semifl | round_robin | fedadam | 0.1 | Precisión de prueba | 48.18 % | 0.78 % | 3 |
| semifl | round_robin | fedadam | 0.1 | F1 macro | 46.35 % | 2.70 % | 3 |
| semifl | round_robin | fedadam | 0.1 | Pérdida de prueba | 1.5310 | 0.0920 | 3 |
| semifl | round_robin | fedadam | 0.1 | Bytes totales | 63,330,600 | 0 | 3 |
| semifl | round_robin | fedadam | 0.1 | Bytes por ronda | 3,166,530 | 0 | 3 |
| semifl | round_robin | fedadam | 0.1 | Bytes de estado | 1,073,400 | 0 | 3 |
| semifl | round_robin | fedadam | 0.1 | Tiempo total (s) | 216.15 | 33.12 | 3 |
| semifl | round_robin | fedadam | 0.1 | Tiempo de comunicación (s) | 151.34 | 30.62 | 3 |
| semifl | round_robin | fedadam | 0.1 | Traspasos | 19.00 | 0.00 | 3 |
| semifl | round_robin | fedadam | 0.1 | Aportes válidos por MiB | 1.32 | 0.00 | 3 |
| semifl | round_robin | fedadam | 0.1 | Índice de Jain | 1.0000 | 0.0000 | 3 |
| semifl | round_robin | fedadam | 0.1 | Rondas hasta el 90 % | — | — | 0 (n < 3) |
| semifl | round_robin | fedadam | 0.5 | Precisión de prueba | 55.02 % | 2.29 % | 3 |
| semifl | round_robin | fedadam | 0.5 | F1 macro | 54.60 % | 2.80 % | 3 |
| semifl | round_robin | fedadam | 0.5 | Pérdida de prueba | 1.2698 | 0.0557 | 3 |
| semifl | round_robin | fedadam | 0.5 | Bytes totales | 63,330,600 | 0 | 3 |
| semifl | round_robin | fedadam | 0.5 | Bytes por ronda | 3,166,530 | 0 | 3 |
| semifl | round_robin | fedadam | 0.5 | Bytes de estado | 1,073,400 | 0 | 3 |
| semifl | round_robin | fedadam | 0.5 | Tiempo total (s) | 207.33 | 38.78 | 3 |
| semifl | round_robin | fedadam | 0.5 | Tiempo de comunicación (s) | 151.34 | 30.62 | 3 |
| semifl | round_robin | fedadam | 0.5 | Traspasos | 19.00 | 0.00 | 3 |
| semifl | round_robin | fedadam | 0.5 | Aportes válidos por MiB | 1.32 | 0.00 | 3 |
| semifl | round_robin | fedadam | 0.5 | Índice de Jain | 1.0000 | 0.0000 | 3 |
| semifl | round_robin | fedadam | 0.5 | Rondas hasta el 90 % | — | — | 0 (n < 3) |
| semifl | round_robin | fedadam | 1 | Precisión de prueba | 55.34 % | 1.01 % | 3 |
| semifl | round_robin | fedadam | 1 | F1 macro | 54.69 % | 1.41 % | 3 |
| semifl | round_robin | fedadam | 1 | Pérdida de prueba | 1.2602 | 0.0337 | 3 |
| semifl | round_robin | fedadam | 1 | Bytes totales | 63,330,600 | 0 | 3 |
| semifl | round_robin | fedadam | 1 | Bytes por ronda | 3,166,530 | 0 | 3 |
| semifl | round_robin | fedadam | 1 | Bytes de estado | 1,073,400 | 0 | 3 |
| semifl | round_robin | fedadam | 1 | Tiempo total (s) | 193.18 | 33.31 | 3 |
| semifl | round_robin | fedadam | 1 | Tiempo de comunicación (s) | 151.34 | 30.62 | 3 |
| semifl | round_robin | fedadam | 1 | Traspasos | 19.00 | 0.00 | 3 |
| semifl | round_robin | fedadam | 1 | Aportes válidos por MiB | 1.32 | 0.00 | 3 |
| semifl | round_robin | fedadam | 1 | Índice de Jain | 1.0000 | 0.0000 | 3 |
| semifl | round_robin | fedadam | 1 | Rondas hasta el 90 % | — | — | 0 (n < 3) |
| semifl | round_robin | fedadam | 10 | Precisión de prueba | 53.59 % | 2.26 % | 3 |
| semifl | round_robin | fedadam | 10 | F1 macro | 53.27 % | 1.68 % | 3 |
| semifl | round_robin | fedadam | 10 | Pérdida de prueba | 1.3213 | 0.0766 | 3 |
| semifl | round_robin | fedadam | 10 | Bytes totales | 63,330,600 | 0 | 3 |
| semifl | round_robin | fedadam | 10 | Bytes por ronda | 3,166,530 | 0 | 3 |
| semifl | round_robin | fedadam | 10 | Bytes de estado | 1,073,400 | 0 | 3 |
| semifl | round_robin | fedadam | 10 | Tiempo total (s) | 200.31 | 32.23 | 3 |
| semifl | round_robin | fedadam | 10 | Tiempo de comunicación (s) | 151.34 | 30.62 | 3 |
| semifl | round_robin | fedadam | 10 | Traspasos | 19.00 | 0.00 | 3 |
| semifl | round_robin | fedadam | 10 | Aportes válidos por MiB | 1.32 | 0.00 | 3 |
| semifl | round_robin | fedadam | 10 | Índice de Jain | 1.0000 | 0.0000 | 3 |
| semifl | round_robin | fedadam | 10 | Rondas hasta el 90 % | — | — | 0 (n < 3) |
| semifl | lottery | fedavg | 0.1 | Precisión de prueba | 49.04 % | 1.33 % | 3 |
| semifl | lottery | fedavg | 0.1 | F1 macro | 46.18 % | 1.33 % | 3 |
| semifl | lottery | fedavg | 0.1 | Pérdida de prueba | 1.4679 | 0.0623 | 3 |
| semifl | lottery | fedavg | 0.1 | Bytes totales | 47,110,333 | 546,549 | 3 |
| semifl | lottery | fedavg | 0.1 | Bytes por ronda | 2,355,517 | 27,327 | 3 |
| semifl | lottery | fedavg | 0.1 | Bytes de estado | 357,800 | 0 | 3 |
| semifl | lottery | fedavg | 0.1 | Tiempo total (s) | 159.60 | 21.44 | 3 |
| semifl | lottery | fedavg | 0.1 | Tiempo de comunicación (s) | 94.80 | 21.39 | 3 |
| semifl | lottery | fedavg | 0.1 | Traspasos | 11.67 | 1.53 | 3 |
| semifl | lottery | fedavg | 0.1 | Aportes válidos por MiB | 1.78 | 0.02 | 3 |
| semifl | lottery | fedavg | 0.1 | Índice de Jain | 0.9123 | 0.0665 | 3 |
| semifl | lottery | fedavg | 0.1 | Rondas hasta el 90 % | — | — | 0 (n < 3) |
| semifl | lottery | fedavg | 0.5 | Precisión de prueba | 55.74 % | 0.39 % | 3 |
| semifl | lottery | fedavg | 0.5 | F1 macro | 55.23 % | 1.14 % | 3 |
| semifl | lottery | fedavg | 0.5 | Pérdida de prueba | 1.2569 | 0.0281 | 3 |
| semifl | lottery | fedavg | 0.5 | Bytes totales | 47,110,333 | 546,549 | 3 |
| semifl | lottery | fedavg | 0.5 | Bytes por ronda | 2,355,517 | 27,327 | 3 |
| semifl | lottery | fedavg | 0.5 | Bytes de estado | 357,800 | 0 | 3 |
| semifl | lottery | fedavg | 0.5 | Tiempo total (s) | 150.78 | 27.40 | 3 |
| semifl | lottery | fedavg | 0.5 | Tiempo de comunicación (s) | 94.80 | 21.39 | 3 |
| semifl | lottery | fedavg | 0.5 | Traspasos | 11.67 | 1.53 | 3 |
| semifl | lottery | fedavg | 0.5 | Aportes válidos por MiB | 1.78 | 0.02 | 3 |
| semifl | lottery | fedavg | 0.5 | Índice de Jain | 0.9123 | 0.0665 | 3 |
| semifl | lottery | fedavg | 0.5 | Rondas hasta el 90 % | 19.50 | 0.71 | 2 (n < 3) |
| semifl | lottery | fedavg | 1 | Precisión de prueba | 56.77 % | 0.53 % | 3 |
| semifl | lottery | fedavg | 1 | F1 macro | 55.18 % | 0.76 % | 3 |
| semifl | lottery | fedavg | 1 | Pérdida de prueba | 1.2170 | 0.0452 | 3 |
| semifl | lottery | fedavg | 1 | Bytes totales | 47,110,333 | 546,549 | 3 |
| semifl | lottery | fedavg | 1 | Bytes por ronda | 2,355,517 | 27,327 | 3 |
| semifl | lottery | fedavg | 1 | Bytes de estado | 357,800 | 0 | 3 |
| semifl | lottery | fedavg | 1 | Tiempo total (s) | 136.63 | 22.23 | 3 |
| semifl | lottery | fedavg | 1 | Tiempo de comunicación (s) | 94.80 | 21.39 | 3 |
| semifl | lottery | fedavg | 1 | Traspasos | 11.67 | 1.53 | 3 |
| semifl | lottery | fedavg | 1 | Aportes válidos por MiB | 1.78 | 0.02 | 3 |
| semifl | lottery | fedavg | 1 | Índice de Jain | 0.9123 | 0.0665 | 3 |
| semifl | lottery | fedavg | 1 | Rondas hasta el 90 % | 18.00 | — | 1 (n < 3) |
| semifl | lottery | fedavg | 10 | Precisión de prueba | 59.31 % | 1.54 % | 3 |
| semifl | lottery | fedavg | 10 | F1 macro | 58.74 % | 1.53 % | 3 |
| semifl | lottery | fedavg | 10 | Pérdida de prueba | 1.1600 | 0.0416 | 3 |
| semifl | lottery | fedavg | 10 | Bytes totales | 47,110,333 | 546,549 | 3 |
| semifl | lottery | fedavg | 10 | Bytes por ronda | 2,355,517 | 27,327 | 3 |
| semifl | lottery | fedavg | 10 | Bytes de estado | 357,800 | 0 | 3 |
| semifl | lottery | fedavg | 10 | Tiempo total (s) | 143.76 | 22.27 | 3 |
| semifl | lottery | fedavg | 10 | Tiempo de comunicación (s) | 94.80 | 21.39 | 3 |
| semifl | lottery | fedavg | 10 | Traspasos | 11.67 | 1.53 | 3 |
| semifl | lottery | fedavg | 10 | Aportes válidos por MiB | 1.78 | 0.02 | 3 |
| semifl | lottery | fedavg | 10 | Índice de Jain | 0.9123 | 0.0665 | 3 |
| semifl | lottery | fedavg | 10 | Rondas hasta el 90 % | 18.50 | 0.71 | 2 (n < 3) |
| semifl | lottery | fedavgm | 0.1 | Precisión de prueba | 48.34 % | 0.16 % | 3 |
| semifl | lottery | fedavgm | 0.1 | F1 macro | 47.28 % | 1.81 % | 3 |
| semifl | lottery | fedavgm | 0.1 | Pérdida de prueba | 2.4929 | 0.4217 | 3 |
| semifl | lottery | fedavgm | 0.1 | Bytes totales | 51,284,667 | 1,093,097 | 3 |
| semifl | lottery | fedavgm | 0.1 | Bytes por ronda | 2,564,233 | 54,655 | 3 |
| semifl | lottery | fedavgm | 0.1 | Bytes de estado | 715,600 | 0 | 3 |
| semifl | lottery | fedavgm | 0.1 | Tiempo total (s) | 167.68 | 19.97 | 3 |
| semifl | lottery | fedavgm | 0.1 | Tiempo de comunicación (s) | 102.87 | 20.03 | 3 |
| semifl | lottery | fedavgm | 0.1 | Traspasos | 11.67 | 1.53 | 3 |
| semifl | lottery | fedavgm | 0.1 | Aportes válidos por MiB | 1.64 | 0.04 | 3 |
| semifl | lottery | fedavgm | 0.1 | Índice de Jain | 0.9123 | 0.0665 | 3 |
| semifl | lottery | fedavgm | 0.1 | Rondas hasta el 90 % | — | — | 0 (n < 3) |
| semifl | lottery | fedavgm | 0.5 | Precisión de prueba | 54.94 % | 2.07 % | 3 |
| semifl | lottery | fedavgm | 0.5 | F1 macro | 54.87 % | 2.67 % | 3 |
| semifl | lottery | fedavgm | 0.5 | Pérdida de prueba | 1.8707 | 0.1811 | 3 |
| semifl | lottery | fedavgm | 0.5 | Bytes totales | 51,284,667 | 1,093,097 | 3 |
| semifl | lottery | fedavgm | 0.5 | Bytes por ronda | 2,564,233 | 54,655 | 3 |
| semifl | lottery | fedavgm | 0.5 | Bytes de estado | 715,600 | 0 | 3 |
| semifl | lottery | fedavgm | 0.5 | Tiempo total (s) | 158.86 | 25.92 | 3 |
| semifl | lottery | fedavgm | 0.5 | Tiempo de comunicación (s) | 102.87 | 20.03 | 3 |
| semifl | lottery | fedavgm | 0.5 | Traspasos | 11.67 | 1.53 | 3 |
| semifl | lottery | fedavgm | 0.5 | Aportes válidos por MiB | 1.64 | 0.04 | 3 |
| semifl | lottery | fedavgm | 0.5 | Índice de Jain | 0.9123 | 0.0665 | 3 |
| semifl | lottery | fedavgm | 0.5 | Rondas hasta el 90 % | 17.00 | — | 1 (n < 3) |
| semifl | lottery | fedavgm | 1 | Precisión de prueba | 55.19 % | 1.37 % | 3 |
| semifl | lottery | fedavgm | 1 | F1 macro | 54.40 % | 1.28 % | 3 |
| semifl | lottery | fedavgm | 1 | Pérdida de prueba | 1.8790 | 0.0866 | 3 |
| semifl | lottery | fedavgm | 1 | Bytes totales | 51,284,667 | 1,093,097 | 3 |
| semifl | lottery | fedavgm | 1 | Bytes por ronda | 2,564,233 | 54,655 | 3 |
| semifl | lottery | fedavgm | 1 | Bytes de estado | 715,600 | 0 | 3 |
| semifl | lottery | fedavgm | 1 | Tiempo total (s) | 144.71 | 20.76 | 3 |
| semifl | lottery | fedavgm | 1 | Tiempo de comunicación (s) | 102.87 | 20.03 | 3 |
| semifl | lottery | fedavgm | 1 | Traspasos | 11.67 | 1.53 | 3 |
| semifl | lottery | fedavgm | 1 | Aportes válidos por MiB | 1.64 | 0.04 | 3 |
| semifl | lottery | fedavgm | 1 | Índice de Jain | 0.9123 | 0.0665 | 3 |
| semifl | lottery | fedavgm | 1 | Rondas hasta el 90 % | — | — | 0 (n < 3) |
| semifl | lottery | fedavgm | 10 | Precisión de prueba | 57.48 % | 2.37 % | 3 |
| semifl | lottery | fedavgm | 10 | F1 macro | 57.10 % | 2.19 % | 3 |
| semifl | lottery | fedavgm | 10 | Pérdida de prueba | 1.6055 | 0.1975 | 3 |
| semifl | lottery | fedavgm | 10 | Bytes totales | 51,284,667 | 1,093,097 | 3 |
| semifl | lottery | fedavgm | 10 | Bytes por ronda | 2,564,233 | 54,655 | 3 |
| semifl | lottery | fedavgm | 10 | Bytes de estado | 715,600 | 0 | 3 |
| semifl | lottery | fedavgm | 10 | Tiempo total (s) | 151.84 | 20.85 | 3 |
| semifl | lottery | fedavgm | 10 | Tiempo de comunicación (s) | 102.87 | 20.03 | 3 |
| semifl | lottery | fedavgm | 10 | Traspasos | 11.67 | 1.53 | 3 |
| semifl | lottery | fedavgm | 10 | Aportes válidos por MiB | 1.64 | 0.04 | 3 |
| semifl | lottery | fedavgm | 10 | Índice de Jain | 0.9123 | 0.0665 | 3 |
| semifl | lottery | fedavgm | 10 | Rondas hasta el 90 % | 17.00 | 1.41 | 2 (n < 3) |
| semifl | lottery | fedadam | 0.1 | Precisión de prueba | 48.18 % | 0.78 % | 3 |
| semifl | lottery | fedadam | 0.1 | F1 macro | 46.35 % | 2.70 % | 3 |
| semifl | lottery | fedadam | 0.1 | Pérdida de prueba | 1.5310 | 0.0920 | 3 |
| semifl | lottery | fedadam | 0.1 | Bytes totales | 55,459,000 | 1,639,646 | 3 |
| semifl | lottery | fedadam | 0.1 | Bytes por ronda | 2,772,950 | 81,982 | 3 |
| semifl | lottery | fedadam | 0.1 | Bytes de estado | 1,073,400 | 0 | 3 |
| semifl | lottery | fedadam | 0.1 | Tiempo total (s) | 175.76 | 18.50 | 3 |
| semifl | lottery | fedadam | 0.1 | Tiempo de comunicación (s) | 110.95 | 18.69 | 3 |
| semifl | lottery | fedadam | 0.1 | Traspasos | 11.67 | 1.53 | 3 |
| semifl | lottery | fedadam | 0.1 | Aportes válidos por MiB | 1.51 | 0.05 | 3 |
| semifl | lottery | fedadam | 0.1 | Índice de Jain | 0.9123 | 0.0665 | 3 |
| semifl | lottery | fedadam | 0.1 | Rondas hasta el 90 % | — | — | 0 (n < 3) |
| semifl | lottery | fedadam | 0.5 | Precisión de prueba | 55.02 % | 2.29 % | 3 |
| semifl | lottery | fedadam | 0.5 | F1 macro | 54.60 % | 2.80 % | 3 |
| semifl | lottery | fedadam | 0.5 | Pérdida de prueba | 1.2698 | 0.0557 | 3 |
| semifl | lottery | fedadam | 0.5 | Bytes totales | 55,459,000 | 1,639,646 | 3 |
| semifl | lottery | fedadam | 0.5 | Bytes por ronda | 2,772,950 | 81,982 | 3 |
| semifl | lottery | fedadam | 0.5 | Bytes de estado | 1,073,400 | 0 | 3 |
| semifl | lottery | fedadam | 0.5 | Tiempo total (s) | 166.94 | 24.45 | 3 |
| semifl | lottery | fedadam | 0.5 | Tiempo de comunicación (s) | 110.95 | 18.69 | 3 |
| semifl | lottery | fedadam | 0.5 | Traspasos | 11.67 | 1.53 | 3 |
| semifl | lottery | fedadam | 0.5 | Aportes válidos por MiB | 1.51 | 0.05 | 3 |
| semifl | lottery | fedadam | 0.5 | Índice de Jain | 0.9123 | 0.0665 | 3 |
| semifl | lottery | fedadam | 0.5 | Rondas hasta el 90 % | — | — | 0 (n < 3) |
| semifl | lottery | fedadam | 1 | Precisión de prueba | 55.34 % | 1.01 % | 3 |
| semifl | lottery | fedadam | 1 | F1 macro | 54.69 % | 1.41 % | 3 |
| semifl | lottery | fedadam | 1 | Pérdida de prueba | 1.2602 | 0.0337 | 3 |
| semifl | lottery | fedadam | 1 | Bytes totales | 55,459,000 | 1,639,646 | 3 |
| semifl | lottery | fedadam | 1 | Bytes por ronda | 2,772,950 | 81,982 | 3 |
| semifl | lottery | fedadam | 1 | Bytes de estado | 1,073,400 | 0 | 3 |
| semifl | lottery | fedadam | 1 | Tiempo total (s) | 152.79 | 19.29 | 3 |
| semifl | lottery | fedadam | 1 | Tiempo de comunicación (s) | 110.95 | 18.69 | 3 |
| semifl | lottery | fedadam | 1 | Traspasos | 11.67 | 1.53 | 3 |
| semifl | lottery | fedadam | 1 | Aportes válidos por MiB | 1.51 | 0.05 | 3 |
| semifl | lottery | fedadam | 1 | Índice de Jain | 0.9123 | 0.0665 | 3 |
| semifl | lottery | fedadam | 1 | Rondas hasta el 90 % | — | — | 0 (n < 3) |
| semifl | lottery | fedadam | 10 | Precisión de prueba | 53.59 % | 2.26 % | 3 |
| semifl | lottery | fedadam | 10 | F1 macro | 53.27 % | 1.68 % | 3 |
| semifl | lottery | fedadam | 10 | Pérdida de prueba | 1.3213 | 0.0766 | 3 |
| semifl | lottery | fedadam | 10 | Bytes totales | 55,459,000 | 1,639,646 | 3 |
| semifl | lottery | fedadam | 10 | Bytes por ronda | 2,772,950 | 81,982 | 3 |
| semifl | lottery | fedadam | 10 | Bytes de estado | 1,073,400 | 0 | 3 |
| semifl | lottery | fedadam | 10 | Tiempo total (s) | 159.92 | 19.44 | 3 |
| semifl | lottery | fedadam | 10 | Tiempo de comunicación (s) | 110.95 | 18.69 | 3 |
| semifl | lottery | fedadam | 10 | Traspasos | 11.67 | 1.53 | 3 |
| semifl | lottery | fedadam | 10 | Aportes válidos por MiB | 1.51 | 0.05 | 3 |
| semifl | lottery | fedadam | 10 | Índice de Jain | 0.9123 | 0.0665 | 3 |
| semifl | lottery | fedadam | 10 | Rondas hasta el 90 % | — | — | 0 (n < 3) |
| semifl | hysteresis | fedavg | 0.1 | Precisión de prueba | 49.04 % | 1.33 % | 3 |
| semifl | hysteresis | fedavg | 0.1 | F1 macro | 46.18 % | 1.33 % | 3 |
| semifl | hysteresis | fedavg | 0.1 | Pérdida de prueba | 1.4679 | 0.0623 | 3 |
| semifl | hysteresis | fedavg | 0.1 | Bytes totales | 45,917,667 | 206,576 | 3 |
| semifl | hysteresis | fedavg | 0.1 | Bytes por ronda | 2,295,883 | 10,329 | 3 |
| semifl | hysteresis | fedavg | 0.1 | Bytes de estado | 357,800 | 0 | 3 |
| semifl | hysteresis | fedavg | 0.1 | Tiempo total (s) | 128.38 | 20.64 | 3 |
| semifl | hysteresis | fedavg | 0.1 | Tiempo de comunicación (s) | 63.60 | 16.89 | 3 |
| semifl | hysteresis | fedavg | 0.1 | Traspasos | 8.33 | 0.58 | 3 |
| semifl | hysteresis | fedavg | 0.1 | Aportes válidos por MiB | 1.83 | 0.01 | 3 |
| semifl | hysteresis | fedavg | 0.1 | Índice de Jain | 0.4299 | 0.0294 | 3 |
| semifl | hysteresis | fedavg | 0.1 | Rondas hasta el 90 % | — | — | 0 (n < 3) |
| semifl | hysteresis | fedavg | 0.5 | Precisión de prueba | 55.74 % | 0.39 % | 3 |
| semifl | hysteresis | fedavg | 0.5 | F1 macro | 55.23 % | 1.14 % | 3 |
| semifl | hysteresis | fedavg | 0.5 | Pérdida de prueba | 1.2569 | 0.0281 | 3 |
| semifl | hysteresis | fedavg | 0.5 | Bytes totales | 45,917,667 | 206,576 | 3 |
| semifl | hysteresis | fedavg | 0.5 | Bytes por ronda | 2,295,883 | 10,329 | 3 |
| semifl | hysteresis | fedavg | 0.5 | Bytes de estado | 357,800 | 0 | 3 |
| semifl | hysteresis | fedavg | 0.5 | Tiempo total (s) | 119.56 | 25.78 | 3 |
| semifl | hysteresis | fedavg | 0.5 | Tiempo de comunicación (s) | 63.60 | 16.89 | 3 |
| semifl | hysteresis | fedavg | 0.5 | Traspasos | 8.33 | 0.58 | 3 |
| semifl | hysteresis | fedavg | 0.5 | Aportes válidos por MiB | 1.83 | 0.01 | 3 |
| semifl | hysteresis | fedavg | 0.5 | Índice de Jain | 0.4299 | 0.0294 | 3 |
| semifl | hysteresis | fedavg | 0.5 | Rondas hasta el 90 % | 19.50 | 0.71 | 2 (n < 3) |
| semifl | hysteresis | fedavg | 1 | Precisión de prueba | 56.77 % | 0.53 % | 3 |
| semifl | hysteresis | fedavg | 1 | F1 macro | 55.18 % | 0.76 % | 3 |
| semifl | hysteresis | fedavg | 1 | Pérdida de prueba | 1.2170 | 0.0452 | 3 |
| semifl | hysteresis | fedavg | 1 | Bytes totales | 45,917,667 | 206,576 | 3 |
| semifl | hysteresis | fedavg | 1 | Bytes por ronda | 2,295,883 | 10,329 | 3 |
| semifl | hysteresis | fedavg | 1 | Bytes de estado | 357,800 | 0 | 3 |
| semifl | hysteresis | fedavg | 1 | Tiempo total (s) | 105.41 | 20.18 | 3 |
| semifl | hysteresis | fedavg | 1 | Tiempo de comunicación (s) | 63.60 | 16.89 | 3 |
| semifl | hysteresis | fedavg | 1 | Traspasos | 8.33 | 0.58 | 3 |
| semifl | hysteresis | fedavg | 1 | Aportes válidos por MiB | 1.83 | 0.01 | 3 |
| semifl | hysteresis | fedavg | 1 | Índice de Jain | 0.4299 | 0.0294 | 3 |
| semifl | hysteresis | fedavg | 1 | Rondas hasta el 90 % | 18.00 | — | 1 (n < 3) |
| semifl | hysteresis | fedavg | 10 | Precisión de prueba | 59.31 % | 1.54 % | 3 |
| semifl | hysteresis | fedavg | 10 | F1 macro | 58.74 % | 1.53 % | 3 |
| semifl | hysteresis | fedavg | 10 | Pérdida de prueba | 1.1600 | 0.0416 | 3 |
| semifl | hysteresis | fedavg | 10 | Bytes totales | 45,917,667 | 206,576 | 3 |
| semifl | hysteresis | fedavg | 10 | Bytes por ronda | 2,295,883 | 10,329 | 3 |
| semifl | hysteresis | fedavg | 10 | Bytes de estado | 357,800 | 0 | 3 |
| semifl | hysteresis | fedavg | 10 | Tiempo total (s) | 112.54 | 18.58 | 3 |
| semifl | hysteresis | fedavg | 10 | Tiempo de comunicación (s) | 63.60 | 16.89 | 3 |
| semifl | hysteresis | fedavg | 10 | Traspasos | 8.33 | 0.58 | 3 |
| semifl | hysteresis | fedavg | 10 | Aportes válidos por MiB | 1.83 | 0.01 | 3 |
| semifl | hysteresis | fedavg | 10 | Índice de Jain | 0.4299 | 0.0294 | 3 |
| semifl | hysteresis | fedavg | 10 | Rondas hasta el 90 % | 18.50 | 0.71 | 2 (n < 3) |
| semifl | hysteresis | fedavgm | 0.1 | Precisión de prueba | 48.34 % | 0.16 % | 3 |
| semifl | hysteresis | fedavgm | 0.1 | F1 macro | 47.28 % | 1.81 % | 3 |
| semifl | hysteresis | fedavgm | 0.1 | Pérdida de prueba | 2.4929 | 0.4217 | 3 |
| semifl | hysteresis | fedavgm | 0.1 | Bytes totales | 47,945,200 | 0 | 3 |
| semifl | hysteresis | fedavgm | 0.1 | Bytes por ronda | 2,397,260 | 0 | 3 |
| semifl | hysteresis | fedavgm | 0.1 | Bytes de estado | 715,600 | 0 | 3 |
| semifl | hysteresis | fedavgm | 0.1 | Tiempo total (s) | 129.72 | 20.60 | 3 |
| semifl | hysteresis | fedavgm | 0.1 | Tiempo de comunicación (s) | 64.93 | 16.88 | 3 |
| semifl | hysteresis | fedavgm | 0.1 | Traspasos | 7.00 | 0.00 | 3 |
| semifl | hysteresis | fedavgm | 0.1 | Aportes válidos por MiB | 1.75 | 0.00 | 3 |
| semifl | hysteresis | fedavgm | 0.1 | Índice de Jain | 0.4808 | 0.0000 | 3 |
| semifl | hysteresis | fedavgm | 0.1 | Rondas hasta el 90 % | — | — | 0 (n < 3) |
| semifl | hysteresis | fedavgm | 0.5 | Precisión de prueba | 54.94 % | 2.07 % | 3 |
| semifl | hysteresis | fedavgm | 0.5 | F1 macro | 54.87 % | 2.67 % | 3 |
| semifl | hysteresis | fedavgm | 0.5 | Pérdida de prueba | 1.8707 | 0.1811 | 3 |
| semifl | hysteresis | fedavgm | 0.5 | Bytes totales | 47,945,200 | 0 | 3 |
| semifl | hysteresis | fedavgm | 0.5 | Bytes por ronda | 2,397,260 | 0 | 3 |
| semifl | hysteresis | fedavgm | 0.5 | Bytes de estado | 715,600 | 0 | 3 |
| semifl | hysteresis | fedavgm | 0.5 | Tiempo total (s) | 120.89 | 25.76 | 3 |
| semifl | hysteresis | fedavgm | 0.5 | Tiempo de comunicación (s) | 64.93 | 16.88 | 3 |
| semifl | hysteresis | fedavgm | 0.5 | Traspasos | 7.00 | 0.00 | 3 |
| semifl | hysteresis | fedavgm | 0.5 | Aportes válidos por MiB | 1.75 | 0.00 | 3 |
| semifl | hysteresis | fedavgm | 0.5 | Índice de Jain | 0.4808 | 0.0000 | 3 |
| semifl | hysteresis | fedavgm | 0.5 | Rondas hasta el 90 % | 17.00 | — | 1 (n < 3) |
| semifl | hysteresis | fedavgm | 1 | Precisión de prueba | 55.19 % | 1.37 % | 3 |
| semifl | hysteresis | fedavgm | 1 | F1 macro | 54.40 % | 1.28 % | 3 |
| semifl | hysteresis | fedavgm | 1 | Pérdida de prueba | 1.8790 | 0.0866 | 3 |
| semifl | hysteresis | fedavgm | 1 | Bytes totales | 47,945,200 | 0 | 3 |
| semifl | hysteresis | fedavgm | 1 | Bytes por ronda | 2,397,260 | 0 | 3 |
| semifl | hysteresis | fedavgm | 1 | Bytes de estado | 715,600 | 0 | 3 |
| semifl | hysteresis | fedavgm | 1 | Tiempo total (s) | 106.75 | 20.16 | 3 |
| semifl | hysteresis | fedavgm | 1 | Tiempo de comunicación (s) | 64.93 | 16.88 | 3 |
| semifl | hysteresis | fedavgm | 1 | Traspasos | 7.00 | 0.00 | 3 |
| semifl | hysteresis | fedavgm | 1 | Aportes válidos por MiB | 1.75 | 0.00 | 3 |
| semifl | hysteresis | fedavgm | 1 | Índice de Jain | 0.4808 | 0.0000 | 3 |
| semifl | hysteresis | fedavgm | 1 | Rondas hasta el 90 % | — | — | 0 (n < 3) |
| semifl | hysteresis | fedavgm | 10 | Precisión de prueba | 57.48 % | 2.37 % | 3 |
| semifl | hysteresis | fedavgm | 10 | F1 macro | 57.10 % | 2.19 % | 3 |
| semifl | hysteresis | fedavgm | 10 | Pérdida de prueba | 1.6055 | 0.1975 | 3 |
| semifl | hysteresis | fedavgm | 10 | Bytes totales | 47,945,200 | 0 | 3 |
| semifl | hysteresis | fedavgm | 10 | Bytes por ronda | 2,397,260 | 0 | 3 |
| semifl | hysteresis | fedavgm | 10 | Bytes de estado | 715,600 | 0 | 3 |
| semifl | hysteresis | fedavgm | 10 | Tiempo total (s) | 113.87 | 18.56 | 3 |
| semifl | hysteresis | fedavgm | 10 | Tiempo de comunicación (s) | 64.93 | 16.88 | 3 |
| semifl | hysteresis | fedavgm | 10 | Traspasos | 7.00 | 0.00 | 3 |
| semifl | hysteresis | fedavgm | 10 | Aportes válidos por MiB | 1.75 | 0.00 | 3 |
| semifl | hysteresis | fedavgm | 10 | Índice de Jain | 0.4808 | 0.0000 | 3 |
| semifl | hysteresis | fedavgm | 10 | Rondas hasta el 90 % | 17.00 | 1.41 | 2 (n < 3) |
| semifl | hysteresis | fedadam | 0.1 | Precisión de prueba | 48.18 % | 0.78 % | 3 |
| semifl | hysteresis | fedadam | 0.1 | F1 macro | 46.35 % | 2.70 % | 3 |
| semifl | hysteresis | fedadam | 0.1 | Pérdida de prueba | 1.5310 | 0.0920 | 3 |
| semifl | hysteresis | fedadam | 0.1 | Bytes totales | 50,092,000 | 619,728 | 3 |
| semifl | hysteresis | fedadam | 0.1 | Bytes por ronda | 2,504,600 | 30,986 | 3 |
| semifl | hysteresis | fedadam | 0.1 | Bytes de estado | 1,073,400 | 0 | 3 |
| semifl | hysteresis | fedadam | 0.1 | Tiempo total (s) | 131.39 | 21.12 | 3 |
| semifl | hysteresis | fedadam | 0.1 | Tiempo de comunicación (s) | 66.61 | 17.42 | 3 |
| semifl | hysteresis | fedadam | 0.1 | Traspasos | 6.67 | 0.58 | 3 |
| semifl | hysteresis | fedadam | 0.1 | Aportes válidos por MiB | 1.67 | 0.02 | 3 |
| semifl | hysteresis | fedadam | 0.1 | Índice de Jain | 0.4808 | 0.0000 | 3 |
| semifl | hysteresis | fedadam | 0.1 | Rondas hasta el 90 % | — | — | 0 (n < 3) |
| semifl | hysteresis | fedadam | 0.5 | Precisión de prueba | 55.02 % | 2.29 % | 3 |
| semifl | hysteresis | fedadam | 0.5 | F1 macro | 54.60 % | 2.80 % | 3 |
| semifl | hysteresis | fedadam | 0.5 | Pérdida de prueba | 1.2698 | 0.0557 | 3 |
| semifl | hysteresis | fedadam | 0.5 | Bytes totales | 50,092,000 | 619,728 | 3 |
| semifl | hysteresis | fedadam | 0.5 | Bytes por ronda | 2,504,600 | 30,986 | 3 |
| semifl | hysteresis | fedadam | 0.5 | Bytes de estado | 1,073,400 | 0 | 3 |
| semifl | hysteresis | fedadam | 0.5 | Tiempo total (s) | 122.57 | 26.30 | 3 |
| semifl | hysteresis | fedadam | 0.5 | Tiempo de comunicación (s) | 66.61 | 17.42 | 3 |
| semifl | hysteresis | fedadam | 0.5 | Traspasos | 6.67 | 0.58 | 3 |
| semifl | hysteresis | fedadam | 0.5 | Aportes válidos por MiB | 1.67 | 0.02 | 3 |
| semifl | hysteresis | fedadam | 0.5 | Índice de Jain | 0.4808 | 0.0000 | 3 |
| semifl | hysteresis | fedadam | 0.5 | Rondas hasta el 90 % | — | — | 0 (n < 3) |
| semifl | hysteresis | fedadam | 1 | Precisión de prueba | 55.34 % | 1.01 % | 3 |
| semifl | hysteresis | fedadam | 1 | F1 macro | 54.69 % | 1.41 % | 3 |
| semifl | hysteresis | fedadam | 1 | Pérdida de prueba | 1.2602 | 0.0337 | 3 |
| semifl | hysteresis | fedadam | 1 | Bytes totales | 50,092,000 | 619,728 | 3 |
| semifl | hysteresis | fedadam | 1 | Bytes por ronda | 2,504,600 | 30,986 | 3 |
| semifl | hysteresis | fedadam | 1 | Bytes de estado | 1,073,400 | 0 | 3 |
| semifl | hysteresis | fedadam | 1 | Tiempo total (s) | 108.42 | 20.70 | 3 |
| semifl | hysteresis | fedadam | 1 | Tiempo de comunicación (s) | 66.61 | 17.42 | 3 |
| semifl | hysteresis | fedadam | 1 | Traspasos | 6.67 | 0.58 | 3 |
| semifl | hysteresis | fedadam | 1 | Aportes válidos por MiB | 1.67 | 0.02 | 3 |
| semifl | hysteresis | fedadam | 1 | Índice de Jain | 0.4808 | 0.0000 | 3 |
| semifl | hysteresis | fedadam | 1 | Rondas hasta el 90 % | — | — | 0 (n < 3) |
| semifl | hysteresis | fedadam | 10 | Precisión de prueba | 53.59 % | 2.26 % | 3 |
| semifl | hysteresis | fedadam | 10 | F1 macro | 53.27 % | 1.68 % | 3 |
| semifl | hysteresis | fedadam | 10 | Pérdida de prueba | 1.3213 | 0.0766 | 3 |
| semifl | hysteresis | fedadam | 10 | Bytes totales | 50,092,000 | 619,728 | 3 |
| semifl | hysteresis | fedadam | 10 | Bytes por ronda | 2,504,600 | 30,986 | 3 |
| semifl | hysteresis | fedadam | 10 | Bytes de estado | 1,073,400 | 0 | 3 |
| semifl | hysteresis | fedadam | 10 | Tiempo total (s) | 115.55 | 19.11 | 3 |
| semifl | hysteresis | fedadam | 10 | Tiempo de comunicación (s) | 66.61 | 17.42 | 3 |
| semifl | hysteresis | fedadam | 10 | Traspasos | 6.67 | 0.58 | 3 |
| semifl | hysteresis | fedadam | 10 | Aportes válidos por MiB | 1.67 | 0.02 | 3 |
| semifl | hysteresis | fedadam | 10 | Índice de Jain | 0.4808 | 0.0000 | 3 |
| semifl | hysteresis | fedadam | 10 | Rondas hasta el 90 % | — | — | 0 (n < 3) |
| semifl | adaptive | fedavg | 0.1 | Precisión de prueba | 49.04 % | 1.33 % | 3 |
| semifl | adaptive | fedavg | 0.1 | F1 macro | 46.18 % | 1.33 % | 3 |
| semifl | adaptive | fedavg | 0.1 | Pérdida de prueba | 1.4679 | 0.0623 | 3 |
| semifl | adaptive | fedavg | 0.1 | Bytes totales | 43,890,133 | 413,152 | 3 |
| semifl | adaptive | fedavg | 0.1 | Bytes por ronda | 2,194,507 | 20,658 | 3 |
| semifl | adaptive | fedavg | 0.1 | Bytes de estado | 357,800 | 0 | 3 |
| semifl | adaptive | fedavg | 0.1 | Tiempo total (s) | 127.17 | 20.58 | 3 |
| semifl | adaptive | fedavg | 0.1 | Tiempo de comunicación (s) | 62.38 | 16.16 | 3 |
| semifl | adaptive | fedavg | 0.1 | Traspasos | 2.67 | 1.15 | 3 |
| semifl | adaptive | fedavg | 0.1 | Aportes válidos por MiB | 1.91 | 0.02 | 3 |
| semifl | adaptive | fedavg | 0.1 | Índice de Jain | 0.2975 | 0.0369 | 3 |
| semifl | adaptive | fedavg | 0.1 | Rondas hasta el 90 % | — | — | 0 (n < 3) |
| semifl | adaptive | fedavg | 0.5 | Precisión de prueba | 55.74 % | 0.39 % | 3 |
| semifl | adaptive | fedavg | 0.5 | F1 macro | 55.23 % | 1.14 % | 3 |
| semifl | adaptive | fedavg | 0.5 | Pérdida de prueba | 1.2569 | 0.0281 | 3 |
| semifl | adaptive | fedavg | 0.5 | Bytes totales | 43,890,133 | 413,152 | 3 |
| semifl | adaptive | fedavg | 0.5 | Bytes por ronda | 2,194,507 | 20,658 | 3 |
| semifl | adaptive | fedavg | 0.5 | Bytes de estado | 357,800 | 0 | 3 |
| semifl | adaptive | fedavg | 0.5 | Tiempo total (s) | 118.34 | 25.52 | 3 |
| semifl | adaptive | fedavg | 0.5 | Tiempo de comunicación (s) | 62.38 | 16.16 | 3 |
| semifl | adaptive | fedavg | 0.5 | Traspasos | 2.67 | 1.15 | 3 |
| semifl | adaptive | fedavg | 0.5 | Aportes válidos por MiB | 1.91 | 0.02 | 3 |
| semifl | adaptive | fedavg | 0.5 | Índice de Jain | 0.2975 | 0.0369 | 3 |
| semifl | adaptive | fedavg | 0.5 | Rondas hasta el 90 % | 19.50 | 0.71 | 2 (n < 3) |
| semifl | adaptive | fedavg | 1 | Precisión de prueba | 56.77 % | 0.53 % | 3 |
| semifl | adaptive | fedavg | 1 | F1 macro | 55.18 % | 0.76 % | 3 |
| semifl | adaptive | fedavg | 1 | Pérdida de prueba | 1.2170 | 0.0452 | 3 |
| semifl | adaptive | fedavg | 1 | Bytes totales | 43,890,133 | 413,152 | 3 |
| semifl | adaptive | fedavg | 1 | Bytes por ronda | 2,194,507 | 20,658 | 3 |
| semifl | adaptive | fedavg | 1 | Bytes de estado | 357,800 | 0 | 3 |
| semifl | adaptive | fedavg | 1 | Tiempo total (s) | 104.20 | 19.90 | 3 |
| semifl | adaptive | fedavg | 1 | Tiempo de comunicación (s) | 62.38 | 16.16 | 3 |
| semifl | adaptive | fedavg | 1 | Traspasos | 2.67 | 1.15 | 3 |
| semifl | adaptive | fedavg | 1 | Aportes válidos por MiB | 1.91 | 0.02 | 3 |
| semifl | adaptive | fedavg | 1 | Índice de Jain | 0.2975 | 0.0369 | 3 |
| semifl | adaptive | fedavg | 1 | Rondas hasta el 90 % | 18.00 | — | 1 (n < 3) |
| semifl | adaptive | fedavg | 10 | Precisión de prueba | 59.31 % | 1.54 % | 3 |
| semifl | adaptive | fedavg | 10 | F1 macro | 58.74 % | 1.53 % | 3 |
| semifl | adaptive | fedavg | 10 | Pérdida de prueba | 1.1600 | 0.0416 | 3 |
| semifl | adaptive | fedavg | 10 | Bytes totales | 43,890,133 | 413,152 | 3 |
| semifl | adaptive | fedavg | 10 | Bytes por ronda | 2,194,507 | 20,658 | 3 |
| semifl | adaptive | fedavg | 10 | Bytes de estado | 357,800 | 0 | 3 |
| semifl | adaptive | fedavg | 10 | Tiempo total (s) | 111.32 | 18.00 | 3 |
| semifl | adaptive | fedavg | 10 | Tiempo de comunicación (s) | 62.38 | 16.16 | 3 |
| semifl | adaptive | fedavg | 10 | Traspasos | 2.67 | 1.15 | 3 |
| semifl | adaptive | fedavg | 10 | Aportes válidos por MiB | 1.91 | 0.02 | 3 |
| semifl | adaptive | fedavg | 10 | Índice de Jain | 0.2975 | 0.0369 | 3 |
| semifl | adaptive | fedavg | 10 | Rondas hasta el 90 % | 18.50 | 0.71 | 2 (n < 3) |
| semifl | adaptive | fedavgm | 0.1 | Precisión de prueba | 48.34 % | 0.16 % | 3 |
| semifl | adaptive | fedavgm | 0.1 | F1 macro | 47.28 % | 1.81 % | 3 |
| semifl | adaptive | fedavgm | 0.1 | Pérdida de prueba | 2.4929 | 0.4217 | 3 |
| semifl | adaptive | fedavgm | 0.1 | Bytes totales | 44,844,267 | 826,304 | 3 |
| semifl | adaptive | fedavgm | 0.1 | Bytes por ronda | 2,242,213 | 41,315 | 3 |
| semifl | adaptive | fedavgm | 0.1 | Bytes de estado | 715,600 | 0 | 3 |
| semifl | adaptive | fedavgm | 0.1 | Tiempo total (s) | 127.99 | 20.72 | 3 |
| semifl | adaptive | fedavgm | 0.1 | Tiempo de comunicación (s) | 63.21 | 16.02 | 3 |
| semifl | adaptive | fedavgm | 0.1 | Traspasos | 2.67 | 1.15 | 3 |
| semifl | adaptive | fedavgm | 0.1 | Aportes válidos por MiB | 1.87 | 0.03 | 3 |
| semifl | adaptive | fedavgm | 0.1 | Índice de Jain | 0.2975 | 0.0369 | 3 |
| semifl | adaptive | fedavgm | 0.1 | Rondas hasta el 90 % | — | — | 0 (n < 3) |
| semifl | adaptive | fedavgm | 0.5 | Precisión de prueba | 54.94 % | 2.07 % | 3 |
| semifl | adaptive | fedavgm | 0.5 | F1 macro | 54.87 % | 2.67 % | 3 |
| semifl | adaptive | fedavgm | 0.5 | Pérdida de prueba | 1.8707 | 0.1811 | 3 |
| semifl | adaptive | fedavgm | 0.5 | Bytes totales | 44,844,267 | 826,304 | 3 |
| semifl | adaptive | fedavgm | 0.5 | Bytes por ronda | 2,242,213 | 41,315 | 3 |
| semifl | adaptive | fedavgm | 0.5 | Bytes de estado | 715,600 | 0 | 3 |
| semifl | adaptive | fedavgm | 0.5 | Tiempo total (s) | 119.16 | 25.57 | 3 |
| semifl | adaptive | fedavgm | 0.5 | Tiempo de comunicación (s) | 63.21 | 16.02 | 3 |
| semifl | adaptive | fedavgm | 0.5 | Traspasos | 2.67 | 1.15 | 3 |
| semifl | adaptive | fedavgm | 0.5 | Aportes válidos por MiB | 1.87 | 0.03 | 3 |
| semifl | adaptive | fedavgm | 0.5 | Índice de Jain | 0.2975 | 0.0369 | 3 |
| semifl | adaptive | fedavgm | 0.5 | Rondas hasta el 90 % | 17.00 | — | 1 (n < 3) |
| semifl | adaptive | fedavgm | 1 | Precisión de prueba | 55.19 % | 1.37 % | 3 |
| semifl | adaptive | fedavgm | 1 | F1 macro | 54.40 % | 1.28 % | 3 |
| semifl | adaptive | fedavgm | 1 | Pérdida de prueba | 1.8790 | 0.0866 | 3 |
| semifl | adaptive | fedavgm | 1 | Bytes totales | 44,844,267 | 826,304 | 3 |
| semifl | adaptive | fedavgm | 1 | Bytes por ronda | 2,242,213 | 41,315 | 3 |
| semifl | adaptive | fedavgm | 1 | Bytes de estado | 715,600 | 0 | 3 |
| semifl | adaptive | fedavgm | 1 | Tiempo total (s) | 105.02 | 19.95 | 3 |
| semifl | adaptive | fedavgm | 1 | Tiempo de comunicación (s) | 63.21 | 16.02 | 3 |
| semifl | adaptive | fedavgm | 1 | Traspasos | 2.67 | 1.15 | 3 |
| semifl | adaptive | fedavgm | 1 | Aportes válidos por MiB | 1.87 | 0.03 | 3 |
| semifl | adaptive | fedavgm | 1 | Índice de Jain | 0.2975 | 0.0369 | 3 |
| semifl | adaptive | fedavgm | 1 | Rondas hasta el 90 % | — | — | 0 (n < 3) |
| semifl | adaptive | fedavgm | 10 | Precisión de prueba | 57.48 % | 2.37 % | 3 |
| semifl | adaptive | fedavgm | 10 | F1 macro | 57.10 % | 2.19 % | 3 |
| semifl | adaptive | fedavgm | 10 | Pérdida de prueba | 1.6055 | 0.1975 | 3 |
| semifl | adaptive | fedavgm | 10 | Bytes totales | 44,844,267 | 826,304 | 3 |
| semifl | adaptive | fedavgm | 10 | Bytes por ronda | 2,242,213 | 41,315 | 3 |
| semifl | adaptive | fedavgm | 10 | Bytes de estado | 715,600 | 0 | 3 |
| semifl | adaptive | fedavgm | 10 | Tiempo total (s) | 112.15 | 17.93 | 3 |
| semifl | adaptive | fedavgm | 10 | Tiempo de comunicación (s) | 63.21 | 16.02 | 3 |
| semifl | adaptive | fedavgm | 10 | Traspasos | 2.67 | 1.15 | 3 |
| semifl | adaptive | fedavgm | 10 | Aportes válidos por MiB | 1.87 | 0.03 | 3 |
| semifl | adaptive | fedavgm | 10 | Índice de Jain | 0.2975 | 0.0369 | 3 |
| semifl | adaptive | fedavgm | 10 | Rondas hasta el 90 % | 17.00 | 1.41 | 2 (n < 3) |
| semifl | adaptive | fedadam | 0.1 | Precisión de prueba | 48.18 % | 0.78 % | 3 |
| semifl | adaptive | fedadam | 0.1 | F1 macro | 46.35 % | 2.70 % | 3 |
| semifl | adaptive | fedadam | 0.1 | Pérdida de prueba | 1.5310 | 0.0920 | 3 |
| semifl | adaptive | fedadam | 0.1 | Bytes totales | 45,798,400 | 1,239,456 | 3 |
| semifl | adaptive | fedadam | 0.1 | Bytes por ronda | 2,289,920 | 61,973 | 3 |
| semifl | adaptive | fedadam | 0.1 | Bytes de estado | 1,073,400 | 0 | 3 |
| semifl | adaptive | fedadam | 0.1 | Tiempo total (s) | 128.81 | 20.88 | 3 |
| semifl | adaptive | fedadam | 0.1 | Tiempo de comunicación (s) | 64.03 | 15.90 | 3 |
| semifl | adaptive | fedadam | 0.1 | Traspasos | 2.67 | 1.15 | 3 |
| semifl | adaptive | fedadam | 0.1 | Aportes válidos por MiB | 1.83 | 0.05 | 3 |
| semifl | adaptive | fedadam | 0.1 | Índice de Jain | 0.2975 | 0.0369 | 3 |
| semifl | adaptive | fedadam | 0.1 | Rondas hasta el 90 % | — | — | 0 (n < 3) |
| semifl | adaptive | fedadam | 0.5 | Precisión de prueba | 55.02 % | 2.29 % | 3 |
| semifl | adaptive | fedadam | 0.5 | F1 macro | 54.60 % | 2.80 % | 3 |
| semifl | adaptive | fedadam | 0.5 | Pérdida de prueba | 1.2698 | 0.0557 | 3 |
| semifl | adaptive | fedadam | 0.5 | Bytes totales | 45,798,400 | 1,239,456 | 3 |
| semifl | adaptive | fedadam | 0.5 | Bytes por ronda | 2,289,920 | 61,973 | 3 |
| semifl | adaptive | fedadam | 0.5 | Bytes de estado | 1,073,400 | 0 | 3 |
| semifl | adaptive | fedadam | 0.5 | Tiempo total (s) | 119.99 | 25.64 | 3 |
| semifl | adaptive | fedadam | 0.5 | Tiempo de comunicación (s) | 64.03 | 15.90 | 3 |
| semifl | adaptive | fedadam | 0.5 | Traspasos | 2.67 | 1.15 | 3 |
| semifl | adaptive | fedadam | 0.5 | Aportes válidos por MiB | 1.83 | 0.05 | 3 |
| semifl | adaptive | fedadam | 0.5 | Índice de Jain | 0.2975 | 0.0369 | 3 |
| semifl | adaptive | fedadam | 0.5 | Rondas hasta el 90 % | — | — | 0 (n < 3) |
| semifl | adaptive | fedadam | 1 | Precisión de prueba | 55.34 % | 1.01 % | 3 |
| semifl | adaptive | fedadam | 1 | F1 macro | 54.69 % | 1.41 % | 3 |
| semifl | adaptive | fedadam | 1 | Pérdida de prueba | 1.2602 | 0.0337 | 3 |
| semifl | adaptive | fedadam | 1 | Bytes totales | 45,798,400 | 1,239,456 | 3 |
| semifl | adaptive | fedadam | 1 | Bytes por ronda | 2,289,920 | 61,973 | 3 |
| semifl | adaptive | fedadam | 1 | Bytes de estado | 1,073,400 | 0 | 3 |
| semifl | adaptive | fedadam | 1 | Tiempo total (s) | 105.84 | 20.02 | 3 |
| semifl | adaptive | fedadam | 1 | Tiempo de comunicación (s) | 64.03 | 15.90 | 3 |
| semifl | adaptive | fedadam | 1 | Traspasos | 2.67 | 1.15 | 3 |
| semifl | adaptive | fedadam | 1 | Aportes válidos por MiB | 1.83 | 0.05 | 3 |
| semifl | adaptive | fedadam | 1 | Índice de Jain | 0.2975 | 0.0369 | 3 |
| semifl | adaptive | fedadam | 1 | Rondas hasta el 90 % | — | — | 0 (n < 3) |
| semifl | adaptive | fedadam | 10 | Precisión de prueba | 53.59 % | 2.26 % | 3 |
| semifl | adaptive | fedadam | 10 | F1 macro | 53.27 % | 1.68 % | 3 |
| semifl | adaptive | fedadam | 10 | Pérdida de prueba | 1.3213 | 0.0766 | 3 |
| semifl | adaptive | fedadam | 10 | Bytes totales | 45,798,400 | 1,239,456 | 3 |
| semifl | adaptive | fedadam | 10 | Bytes por ronda | 2,289,920 | 61,973 | 3 |
| semifl | adaptive | fedadam | 10 | Bytes de estado | 1,073,400 | 0 | 3 |
| semifl | adaptive | fedadam | 10 | Tiempo total (s) | 112.97 | 17.87 | 3 |
| semifl | adaptive | fedadam | 10 | Tiempo de comunicación (s) | 64.03 | 15.90 | 3 |
| semifl | adaptive | fedadam | 10 | Traspasos | 2.67 | 1.15 | 3 |
| semifl | adaptive | fedadam | 10 | Aportes válidos por MiB | 1.83 | 0.05 | 3 |
| semifl | adaptive | fedadam | 10 | Índice de Jain | 0.2975 | 0.0369 | 3 |
| semifl | adaptive | fedadam | 10 | Rondas hasta el 90 % | — | — | 0 (n < 3) |

## har · HAR

| Paradigma | Política | Método | α | Métrica | Media | Desv. típ. | n |
|---|---|---|---|---|---|---|---|
| traditional | — | — | — | Precisión de prueba | 93.89 % | 0.50 % | 3 |
| traditional | — | — | — | F1 macro | 93.94 % | 0.49 % | 3 |
| traditional | — | — | — | Pérdida de prueba | 0.1933 | 0.0112 | 3 |
| traditional | — | — | — | Bytes totales | 0 | 0 | 3 |
| traditional | — | — | — | Bytes por ronda | 0 | 0 | 3 |
| traditional | — | — | — | Bytes de estado | 0 | 0 | 3 |
| traditional | — | — | — | Tiempo total (s) | 13.23 | 0.00 | 3 |
| traditional | — | — | — | Tiempo de comunicación (s) | 0.00 | 0.00 | 3 |
| traditional | — | — | — | Traspasos | 0.00 | 0.00 | 3 |
| traditional | — | — | — | Aportes válidos por MiB | — | — | 0 (n < 3) |
| traditional | — | — | — | Índice de Jain | — | — | 0 (n < 3) |
| traditional | — | — | — | Rondas hasta el 90 % | 1.00 | 0.00 | 3 |
| cenfl | — | fedavg | 0.1 | Precisión de prueba | 92.04 % | 1.77 % | 3 |
| cenfl | — | fedavg | 0.1 | F1 macro | 91.81 % | 1.99 % | 3 |
| cenfl | — | fedavg | 0.1 | Pérdida de prueba | 0.1957 | 0.0433 | 3 |
| cenfl | — | fedavg | 0.1 | Bytes totales | 23,269,120 | 0 | 3 |
| cenfl | — | fedavg | 0.1 | Bytes por ronda | 1,163,456 | 0 | 3 |
| cenfl | — | fedavg | 0.1 | Bytes de estado | 145,432 | 0 | 3 |
| cenfl | — | fedavg | 0.1 | Tiempo total (s) | 43.00 | 13.99 | 3 |
| cenfl | — | fedavg | 0.1 | Tiempo de comunicación (s) | 20.51 | 9.99 | 3 |
| cenfl | — | fedavg | 0.1 | Traspasos | 0.00 | 0.00 | 3 |
| cenfl | — | fedavg | 0.1 | Aportes válidos por MiB | 3.61 | 0.00 | 3 |
| cenfl | — | fedavg | 0.1 | Índice de Jain | — | — | 0 (n < 3) |
| cenfl | — | fedavg | 0.1 | Rondas hasta el 90 % | 5.67 | 0.58 | 3 |
| cenfl | — | fedavg | 0.5 | Precisión de prueba | 93.59 % | 0.77 % | 3 |
| cenfl | — | fedavg | 0.5 | F1 macro | 93.57 % | 0.74 % | 3 |
| cenfl | — | fedavg | 0.5 | Pérdida de prueba | 0.1663 | 0.0167 | 3 |
| cenfl | — | fedavg | 0.5 | Bytes totales | 23,269,120 | 0 | 3 |
| cenfl | — | fedavg | 0.5 | Bytes por ronda | 1,163,456 | 0 | 3 |
| cenfl | — | fedavg | 0.5 | Bytes de estado | 145,432 | 0 | 3 |
| cenfl | — | fedavg | 0.5 | Tiempo total (s) | 42.44 | 9.67 | 3 |
| cenfl | — | fedavg | 0.5 | Tiempo de comunicación (s) | 20.51 | 9.99 | 3 |
| cenfl | — | fedavg | 0.5 | Traspasos | 0.00 | 0.00 | 3 |
| cenfl | — | fedavg | 0.5 | Aportes válidos por MiB | 3.61 | 0.00 | 3 |
| cenfl | — | fedavg | 0.5 | Índice de Jain | — | — | 0 (n < 3) |
| cenfl | — | fedavg | 0.5 | Rondas hasta el 90 % | 2.67 | 0.58 | 3 |
| cenfl | — | fedavg | 1 | Precisión de prueba | 93.78 % | 0.40 % | 3 |
| cenfl | — | fedavg | 1 | F1 macro | 93.72 % | 0.37 % | 3 |
| cenfl | — | fedavg | 1 | Pérdida de prueba | 0.1592 | 0.0117 | 3 |
| cenfl | — | fedavg | 1 | Bytes totales | 23,269,120 | 0 | 3 |
| cenfl | — | fedavg | 1 | Bytes por ronda | 1,163,456 | 0 | 3 |
| cenfl | — | fedavg | 1 | Bytes de estado | 145,432 | 0 | 3 |
| cenfl | — | fedavg | 1 | Tiempo total (s) | 46.54 | 14.66 | 3 |
| cenfl | — | fedavg | 1 | Tiempo de comunicación (s) | 20.51 | 9.99 | 3 |
| cenfl | — | fedavg | 1 | Traspasos | 0.00 | 0.00 | 3 |
| cenfl | — | fedavg | 1 | Aportes válidos por MiB | 3.61 | 0.00 | 3 |
| cenfl | — | fedavg | 1 | Índice de Jain | — | — | 0 (n < 3) |
| cenfl | — | fedavg | 1 | Rondas hasta el 90 % | 2.33 | 0.58 | 3 |
| cenfl | — | fedavg | 10 | Precisión de prueba | 94.49 % | 0.29 % | 3 |
| cenfl | — | fedavg | 10 | F1 macro | 94.47 % | 0.31 % | 3 |
| cenfl | — | fedavg | 10 | Pérdida de prueba | 0.1499 | 0.0029 | 3 |
| cenfl | — | fedavg | 10 | Bytes totales | 23,269,120 | 0 | 3 |
| cenfl | — | fedavg | 10 | Bytes por ronda | 1,163,456 | 0 | 3 |
| cenfl | — | fedavg | 10 | Bytes de estado | 145,432 | 0 | 3 |
| cenfl | — | fedavg | 10 | Tiempo total (s) | 44.43 | 13.71 | 3 |
| cenfl | — | fedavg | 10 | Tiempo de comunicación (s) | 20.51 | 9.99 | 3 |
| cenfl | — | fedavg | 10 | Traspasos | 0.00 | 0.00 | 3 |
| cenfl | — | fedavg | 10 | Aportes válidos por MiB | 3.61 | 0.00 | 3 |
| cenfl | — | fedavg | 10 | Índice de Jain | — | — | 0 (n < 3) |
| cenfl | — | fedavg | 10 | Rondas hasta el 90 % | 2.00 | 0.00 | 3 |
| cenfl | — | fedavgm | 0.1 | Precisión de prueba | 91.14 % | 1.24 % | 3 |
| cenfl | — | fedavgm | 0.1 | F1 macro | 90.99 % | 1.33 % | 3 |
| cenfl | — | fedavgm | 0.1 | Pérdida de prueba | 0.6296 | 0.0455 | 3 |
| cenfl | — | fedavgm | 0.1 | Bytes totales | 23,269,120 | 0 | 3 |
| cenfl | — | fedavgm | 0.1 | Bytes por ronda | 1,163,456 | 0 | 3 |
| cenfl | — | fedavgm | 0.1 | Bytes de estado | 290,864 | 0 | 3 |
| cenfl | — | fedavgm | 0.1 | Tiempo total (s) | 43.00 | 13.99 | 3 |
| cenfl | — | fedavgm | 0.1 | Tiempo de comunicación (s) | 20.51 | 9.99 | 3 |
| cenfl | — | fedavgm | 0.1 | Traspasos | 0.00 | 0.00 | 3 |
| cenfl | — | fedavgm | 0.1 | Aportes válidos por MiB | 3.61 | 0.00 | 3 |
| cenfl | — | fedavgm | 0.1 | Índice de Jain | — | — | 0 (n < 3) |
| cenfl | — | fedavgm | 0.1 | Rondas hasta el 90 % | 4.33 | 0.58 | 3 |
| cenfl | — | fedavgm | 0.5 | Precisión de prueba | 93.50 % | 0.56 % | 3 |
| cenfl | — | fedavgm | 0.5 | F1 macro | 93.49 % | 0.56 % | 3 |
| cenfl | — | fedavgm | 0.5 | Pérdida de prueba | 0.6793 | 0.0595 | 3 |
| cenfl | — | fedavgm | 0.5 | Bytes totales | 23,269,120 | 0 | 3 |
| cenfl | — | fedavgm | 0.5 | Bytes por ronda | 1,163,456 | 0 | 3 |
| cenfl | — | fedavgm | 0.5 | Bytes de estado | 290,864 | 0 | 3 |
| cenfl | — | fedavgm | 0.5 | Tiempo total (s) | 42.44 | 9.67 | 3 |
| cenfl | — | fedavgm | 0.5 | Tiempo de comunicación (s) | 20.51 | 9.99 | 3 |
| cenfl | — | fedavgm | 0.5 | Traspasos | 0.00 | 0.00 | 3 |
| cenfl | — | fedavgm | 0.5 | Aportes válidos por MiB | 3.61 | 0.00 | 3 |
| cenfl | — | fedavgm | 0.5 | Índice de Jain | — | — | 0 (n < 3) |
| cenfl | — | fedavgm | 0.5 | Rondas hasta el 90 % | 3.00 | 1.00 | 3 |
| cenfl | — | fedavgm | 1 | Precisión de prueba | 93.17 % | 1.24 % | 3 |
| cenfl | — | fedavgm | 1 | F1 macro | 93.11 % | 1.24 % | 3 |
| cenfl | — | fedavgm | 1 | Pérdida de prueba | 0.6919 | 0.1017 | 3 |
| cenfl | — | fedavgm | 1 | Bytes totales | 23,269,120 | 0 | 3 |
| cenfl | — | fedavgm | 1 | Bytes por ronda | 1,163,456 | 0 | 3 |
| cenfl | — | fedavgm | 1 | Bytes de estado | 290,864 | 0 | 3 |
| cenfl | — | fedavgm | 1 | Tiempo total (s) | 46.54 | 14.66 | 3 |
| cenfl | — | fedavgm | 1 | Tiempo de comunicación (s) | 20.51 | 9.99 | 3 |
| cenfl | — | fedavgm | 1 | Traspasos | 0.00 | 0.00 | 3 |
| cenfl | — | fedavgm | 1 | Aportes válidos por MiB | 3.61 | 0.00 | 3 |
| cenfl | — | fedavgm | 1 | Índice de Jain | — | — | 0 (n < 3) |
| cenfl | — | fedavgm | 1 | Rondas hasta el 90 % | 2.67 | 0.58 | 3 |
| cenfl | — | fedavgm | 10 | Precisión de prueba | 92.79 % | 1.15 % | 3 |
| cenfl | — | fedavgm | 10 | F1 macro | 92.74 % | 1.16 % | 3 |
| cenfl | — | fedavgm | 10 | Pérdida de prueba | 0.8458 | 0.2303 | 3 |
| cenfl | — | fedavgm | 10 | Bytes totales | 23,269,120 | 0 | 3 |
| cenfl | — | fedavgm | 10 | Bytes por ronda | 1,163,456 | 0 | 3 |
| cenfl | — | fedavgm | 10 | Bytes de estado | 290,864 | 0 | 3 |
| cenfl | — | fedavgm | 10 | Tiempo total (s) | 44.43 | 13.71 | 3 |
| cenfl | — | fedavgm | 10 | Tiempo de comunicación (s) | 20.51 | 9.99 | 3 |
| cenfl | — | fedavgm | 10 | Traspasos | 0.00 | 0.00 | 3 |
| cenfl | — | fedavgm | 10 | Aportes válidos por MiB | 3.61 | 0.00 | 3 |
| cenfl | — | fedavgm | 10 | Índice de Jain | — | — | 0 (n < 3) |
| cenfl | — | fedavgm | 10 | Rondas hasta el 90 % | 2.33 | 0.58 | 3 |
| cenfl | — | fedadam | 0.1 | Precisión de prueba | 91.82 % | 1.34 % | 3 |
| cenfl | — | fedadam | 0.1 | F1 macro | 91.58 % | 1.57 % | 3 |
| cenfl | — | fedadam | 0.1 | Pérdida de prueba | 0.2964 | 0.0351 | 3 |
| cenfl | — | fedadam | 0.1 | Bytes totales | 23,269,120 | 0 | 3 |
| cenfl | — | fedadam | 0.1 | Bytes por ronda | 1,163,456 | 0 | 3 |
| cenfl | — | fedadam | 0.1 | Bytes de estado | 436,296 | 0 | 3 |
| cenfl | — | fedadam | 0.1 | Tiempo total (s) | 43.00 | 13.99 | 3 |
| cenfl | — | fedadam | 0.1 | Tiempo de comunicación (s) | 20.51 | 9.99 | 3 |
| cenfl | — | fedadam | 0.1 | Traspasos | 0.00 | 0.00 | 3 |
| cenfl | — | fedadam | 0.1 | Aportes válidos por MiB | 3.61 | 0.00 | 3 |
| cenfl | — | fedadam | 0.1 | Índice de Jain | — | — | 0 (n < 3) |
| cenfl | — | fedadam | 0.1 | Rondas hasta el 90 % | 7.67 | 0.58 | 3 |
| cenfl | — | fedadam | 0.5 | Precisión de prueba | 93.62 % | 0.24 % | 3 |
| cenfl | — | fedadam | 0.5 | F1 macro | 93.58 % | 0.25 % | 3 |
| cenfl | — | fedadam | 0.5 | Pérdida de prueba | 0.2605 | 0.0213 | 3 |
| cenfl | — | fedadam | 0.5 | Bytes totales | 23,269,120 | 0 | 3 |
| cenfl | — | fedadam | 0.5 | Bytes por ronda | 1,163,456 | 0 | 3 |
| cenfl | — | fedadam | 0.5 | Bytes de estado | 436,296 | 0 | 3 |
| cenfl | — | fedadam | 0.5 | Tiempo total (s) | 42.44 | 9.67 | 3 |
| cenfl | — | fedadam | 0.5 | Tiempo de comunicación (s) | 20.51 | 9.99 | 3 |
| cenfl | — | fedadam | 0.5 | Traspasos | 0.00 | 0.00 | 3 |
| cenfl | — | fedadam | 0.5 | Aportes válidos por MiB | 3.61 | 0.00 | 3 |
| cenfl | — | fedadam | 0.5 | Índice de Jain | — | — | 0 (n < 3) |
| cenfl | — | fedadam | 0.5 | Rondas hasta el 90 % | 4.33 | 1.53 | 3 |
| cenfl | — | fedadam | 1 | Precisión de prueba | 93.67 % | 0.25 % | 3 |
| cenfl | — | fedadam | 1 | F1 macro | 93.58 % | 0.22 % | 3 |
| cenfl | — | fedadam | 1 | Pérdida de prueba | 0.2677 | 0.0139 | 3 |
| cenfl | — | fedadam | 1 | Bytes totales | 23,269,120 | 0 | 3 |
| cenfl | — | fedadam | 1 | Bytes por ronda | 1,163,456 | 0 | 3 |
| cenfl | — | fedadam | 1 | Bytes de estado | 436,296 | 0 | 3 |
| cenfl | — | fedadam | 1 | Tiempo total (s) | 46.54 | 14.66 | 3 |
| cenfl | — | fedadam | 1 | Tiempo de comunicación (s) | 20.51 | 9.99 | 3 |
| cenfl | — | fedadam | 1 | Traspasos | 0.00 | 0.00 | 3 |
| cenfl | — | fedadam | 1 | Aportes válidos por MiB | 3.61 | 0.00 | 3 |
| cenfl | — | fedadam | 1 | Índice de Jain | — | — | 0 (n < 3) |
| cenfl | — | fedadam | 1 | Rondas hasta el 90 % | 5.00 | 1.73 | 3 |
| cenfl | — | fedadam | 10 | Precisión de prueba | 93.26 % | 1.22 % | 3 |
| cenfl | — | fedadam | 10 | F1 macro | 93.17 % | 1.28 % | 3 |
| cenfl | — | fedadam | 10 | Pérdida de prueba | 0.2759 | 0.0543 | 3 |
| cenfl | — | fedadam | 10 | Bytes totales | 23,269,120 | 0 | 3 |
| cenfl | — | fedadam | 10 | Bytes por ronda | 1,163,456 | 0 | 3 |
| cenfl | — | fedadam | 10 | Bytes de estado | 436,296 | 0 | 3 |
| cenfl | — | fedadam | 10 | Tiempo total (s) | 44.43 | 13.71 | 3 |
| cenfl | — | fedadam | 10 | Tiempo de comunicación (s) | 20.51 | 9.99 | 3 |
| cenfl | — | fedadam | 10 | Traspasos | 0.00 | 0.00 | 3 |
| cenfl | — | fedadam | 10 | Aportes válidos por MiB | 3.61 | 0.00 | 3 |
| cenfl | — | fedadam | 10 | Índice de Jain | — | — | 0 (n < 3) |
| cenfl | — | fedadam | 10 | Rondas hasta el 90 % | 4.00 | 1.73 | 3 |
| semifl | round_robin | fedavg | 0.1 | Precisión de prueba | 92.04 % | 1.77 % | 3 |
| semifl | round_robin | fedavg | 0.1 | F1 macro | 91.81 % | 1.99 % | 3 |
| semifl | round_robin | fedavg | 0.1 | Pérdida de prueba | 0.1957 | 0.0433 | 3 |
| semifl | round_robin | fedavg | 0.1 | Bytes totales | 20,215,048 | 0 | 3 |
| semifl | round_robin | fedavg | 0.1 | Bytes por ronda | 1,010,752 | 0 | 3 |
| semifl | round_robin | fedavg | 0.1 | Bytes de estado | 145,432 | 0 | 3 |
| semifl | round_robin | fedavg | 0.1 | Tiempo total (s) | 80.53 | 21.05 | 3 |
| semifl | round_robin | fedavg | 0.1 | Tiempo de comunicación (s) | 47.27 | 9.62 | 3 |
| semifl | round_robin | fedavg | 0.1 | Traspasos | 19.00 | 0.00 | 3 |
| semifl | round_robin | fedavg | 0.1 | Aportes válidos por MiB | 4.15 | 0.00 | 3 |
| semifl | round_robin | fedavg | 0.1 | Índice de Jain | 1.0000 | 0.0000 | 3 |
| semifl | round_robin | fedavg | 0.1 | Rondas hasta el 90 % | 5.67 | 0.58 | 3 |
| semifl | round_robin | fedavg | 0.5 | Precisión de prueba | 93.59 % | 0.77 % | 3 |
| semifl | round_robin | fedavg | 0.5 | F1 macro | 93.57 % | 0.74 % | 3 |
| semifl | round_robin | fedavg | 0.5 | Pérdida de prueba | 0.1663 | 0.0167 | 3 |
| semifl | round_robin | fedavg | 0.5 | Bytes totales | 20,215,048 | 0 | 3 |
| semifl | round_robin | fedavg | 0.5 | Bytes por ronda | 1,010,752 | 0 | 3 |
| semifl | round_robin | fedavg | 0.5 | Bytes de estado | 145,432 | 0 | 3 |
| semifl | round_robin | fedavg | 0.5 | Tiempo total (s) | 73.41 | 18.77 | 3 |
| semifl | round_robin | fedavg | 0.5 | Tiempo de comunicación (s) | 47.27 | 9.62 | 3 |
| semifl | round_robin | fedavg | 0.5 | Traspasos | 19.00 | 0.00 | 3 |
| semifl | round_robin | fedavg | 0.5 | Aportes válidos por MiB | 4.15 | 0.00 | 3 |
| semifl | round_robin | fedavg | 0.5 | Índice de Jain | 1.0000 | 0.0000 | 3 |
| semifl | round_robin | fedavg | 0.5 | Rondas hasta el 90 % | 2.67 | 0.58 | 3 |
| semifl | round_robin | fedavg | 1 | Precisión de prueba | 93.78 % | 0.40 % | 3 |
| semifl | round_robin | fedavg | 1 | F1 macro | 93.72 % | 0.37 % | 3 |
| semifl | round_robin | fedavg | 1 | Pérdida de prueba | 0.1592 | 0.0117 | 3 |
| semifl | round_robin | fedavg | 1 | Bytes totales | 20,215,048 | 0 | 3 |
| semifl | round_robin | fedavg | 1 | Bytes por ronda | 1,010,752 | 0 | 3 |
| semifl | round_robin | fedavg | 1 | Bytes de estado | 145,432 | 0 | 3 |
| semifl | round_robin | fedavg | 1 | Tiempo total (s) | 74.14 | 10.93 | 3 |
| semifl | round_robin | fedavg | 1 | Tiempo de comunicación (s) | 47.27 | 9.62 | 3 |
| semifl | round_robin | fedavg | 1 | Traspasos | 19.00 | 0.00 | 3 |
| semifl | round_robin | fedavg | 1 | Aportes válidos por MiB | 4.15 | 0.00 | 3 |
| semifl | round_robin | fedavg | 1 | Índice de Jain | 1.0000 | 0.0000 | 3 |
| semifl | round_robin | fedavg | 1 | Rondas hasta el 90 % | 2.33 | 0.58 | 3 |
| semifl | round_robin | fedavg | 10 | Precisión de prueba | 94.49 % | 0.29 % | 3 |
| semifl | round_robin | fedavg | 10 | F1 macro | 94.47 % | 0.31 % | 3 |
| semifl | round_robin | fedavg | 10 | Pérdida de prueba | 0.1499 | 0.0029 | 3 |
| semifl | round_robin | fedavg | 10 | Bytes totales | 20,215,048 | 0 | 3 |
| semifl | round_robin | fedavg | 10 | Bytes por ronda | 1,010,752 | 0 | 3 |
| semifl | round_robin | fedavg | 10 | Bytes de estado | 145,432 | 0 | 3 |
| semifl | round_robin | fedavg | 10 | Tiempo total (s) | 73.14 | 9.76 | 3 |
| semifl | round_robin | fedavg | 10 | Tiempo de comunicación (s) | 47.27 | 9.62 | 3 |
| semifl | round_robin | fedavg | 10 | Traspasos | 19.00 | 0.00 | 3 |
| semifl | round_robin | fedavg | 10 | Aportes válidos por MiB | 4.15 | 0.00 | 3 |
| semifl | round_robin | fedavg | 10 | Índice de Jain | 1.0000 | 0.0000 | 3 |
| semifl | round_robin | fedavg | 10 | Rondas hasta el 90 % | 2.00 | 0.00 | 3 |
| semifl | round_robin | fedavgm | 0.1 | Precisión de prueba | 91.14 % | 1.24 % | 3 |
| semifl | round_robin | fedavgm | 0.1 | F1 macro | 90.99 % | 1.33 % | 3 |
| semifl | round_robin | fedavgm | 0.1 | Pérdida de prueba | 0.6296 | 0.0455 | 3 |
| semifl | round_robin | fedavgm | 0.1 | Bytes totales | 22,978,256 | 0 | 3 |
| semifl | round_robin | fedavgm | 0.1 | Bytes por ronda | 1,148,913 | 0 | 3 |
| semifl | round_robin | fedavgm | 0.1 | Bytes de estado | 290,864 | 0 | 3 |
| semifl | round_robin | fedavgm | 0.1 | Tiempo total (s) | 88.00 | 22.03 | 3 |
| semifl | round_robin | fedavgm | 0.1 | Tiempo de comunicación (s) | 54.74 | 11.03 | 3 |
| semifl | round_robin | fedavgm | 0.1 | Traspasos | 19.00 | 0.00 | 3 |
| semifl | round_robin | fedavgm | 0.1 | Aportes válidos por MiB | 3.65 | 0.00 | 3 |
| semifl | round_robin | fedavgm | 0.1 | Índice de Jain | 1.0000 | 0.0000 | 3 |
| semifl | round_robin | fedavgm | 0.1 | Rondas hasta el 90 % | 4.33 | 0.58 | 3 |
| semifl | round_robin | fedavgm | 0.5 | Precisión de prueba | 93.50 % | 0.56 % | 3 |
| semifl | round_robin | fedavgm | 0.5 | F1 macro | 93.49 % | 0.56 % | 3 |
| semifl | round_robin | fedavgm | 0.5 | Pérdida de prueba | 0.6793 | 0.0595 | 3 |
| semifl | round_robin | fedavgm | 0.5 | Bytes totales | 22,978,256 | 0 | 3 |
| semifl | round_robin | fedavgm | 0.5 | Bytes por ronda | 1,148,913 | 0 | 3 |
| semifl | round_robin | fedavgm | 0.5 | Bytes de estado | 290,864 | 0 | 3 |
| semifl | round_robin | fedavgm | 0.5 | Tiempo total (s) | 80.89 | 20.20 | 3 |
| semifl | round_robin | fedavgm | 0.5 | Tiempo de comunicación (s) | 54.74 | 11.03 | 3 |
| semifl | round_robin | fedavgm | 0.5 | Traspasos | 19.00 | 0.00 | 3 |
| semifl | round_robin | fedavgm | 0.5 | Aportes válidos por MiB | 3.65 | 0.00 | 3 |
| semifl | round_robin | fedavgm | 0.5 | Índice de Jain | 1.0000 | 0.0000 | 3 |
| semifl | round_robin | fedavgm | 0.5 | Rondas hasta el 90 % | 3.00 | 1.00 | 3 |
| semifl | round_robin | fedavgm | 1 | Precisión de prueba | 93.17 % | 1.24 % | 3 |
| semifl | round_robin | fedavgm | 1 | F1 macro | 93.11 % | 1.24 % | 3 |
| semifl | round_robin | fedavgm | 1 | Pérdida de prueba | 0.6919 | 0.1017 | 3 |
| semifl | round_robin | fedavgm | 1 | Bytes totales | 22,978,256 | 0 | 3 |
| semifl | round_robin | fedavgm | 1 | Bytes por ronda | 1,148,913 | 0 | 3 |
| semifl | round_robin | fedavgm | 1 | Bytes de estado | 290,864 | 0 | 3 |
| semifl | round_robin | fedavgm | 1 | Tiempo total (s) | 81.62 | 12.35 | 3 |
| semifl | round_robin | fedavgm | 1 | Tiempo de comunicación (s) | 54.74 | 11.03 | 3 |
| semifl | round_robin | fedavgm | 1 | Traspasos | 19.00 | 0.00 | 3 |
| semifl | round_robin | fedavgm | 1 | Aportes válidos por MiB | 3.65 | 0.00 | 3 |
| semifl | round_robin | fedavgm | 1 | Índice de Jain | 1.0000 | 0.0000 | 3 |
| semifl | round_robin | fedavgm | 1 | Rondas hasta el 90 % | 2.67 | 0.58 | 3 |
| semifl | round_robin | fedavgm | 10 | Precisión de prueba | 92.79 % | 1.15 % | 3 |
| semifl | round_robin | fedavgm | 10 | F1 macro | 92.74 % | 1.16 % | 3 |
| semifl | round_robin | fedavgm | 10 | Pérdida de prueba | 0.8458 | 0.2303 | 3 |
| semifl | round_robin | fedavgm | 10 | Bytes totales | 22,978,256 | 0 | 3 |
| semifl | round_robin | fedavgm | 10 | Bytes por ronda | 1,148,913 | 0 | 3 |
| semifl | round_robin | fedavgm | 10 | Bytes de estado | 290,864 | 0 | 3 |
| semifl | round_robin | fedavgm | 10 | Tiempo total (s) | 80.61 | 11.18 | 3 |
| semifl | round_robin | fedavgm | 10 | Tiempo de comunicación (s) | 54.74 | 11.03 | 3 |
| semifl | round_robin | fedavgm | 10 | Traspasos | 19.00 | 0.00 | 3 |
| semifl | round_robin | fedavgm | 10 | Aportes válidos por MiB | 3.65 | 0.00 | 3 |
| semifl | round_robin | fedavgm | 10 | Índice de Jain | 1.0000 | 0.0000 | 3 |
| semifl | round_robin | fedavgm | 10 | Rondas hasta el 90 % | 2.33 | 0.58 | 3 |
| semifl | round_robin | fedadam | 0.1 | Precisión de prueba | 91.82 % | 1.34 % | 3 |
| semifl | round_robin | fedadam | 0.1 | F1 macro | 91.58 % | 1.57 % | 3 |
| semifl | round_robin | fedadam | 0.1 | Pérdida de prueba | 0.2964 | 0.0351 | 3 |
| semifl | round_robin | fedadam | 0.1 | Bytes totales | 25,741,464 | 0 | 3 |
| semifl | round_robin | fedadam | 0.1 | Bytes por ronda | 1,287,073 | 0 | 3 |
| semifl | round_robin | fedadam | 0.1 | Bytes de estado | 436,296 | 0 | 3 |
| semifl | round_robin | fedadam | 0.1 | Tiempo total (s) | 95.48 | 23.05 | 3 |
| semifl | round_robin | fedadam | 0.1 | Tiempo de comunicación (s) | 62.21 | 12.45 | 3 |
| semifl | round_robin | fedadam | 0.1 | Traspasos | 19.00 | 0.00 | 3 |
| semifl | round_robin | fedadam | 0.1 | Aportes válidos por MiB | 3.26 | 0.00 | 3 |
| semifl | round_robin | fedadam | 0.1 | Índice de Jain | 1.0000 | 0.0000 | 3 |
| semifl | round_robin | fedadam | 0.1 | Rondas hasta el 90 % | 7.67 | 0.58 | 3 |
| semifl | round_robin | fedadam | 0.5 | Precisión de prueba | 93.62 % | 0.24 % | 3 |
| semifl | round_robin | fedadam | 0.5 | F1 macro | 93.58 % | 0.25 % | 3 |
| semifl | round_robin | fedadam | 0.5 | Pérdida de prueba | 0.2605 | 0.0213 | 3 |
| semifl | round_robin | fedadam | 0.5 | Bytes totales | 25,741,464 | 0 | 3 |
| semifl | round_robin | fedadam | 0.5 | Bytes por ronda | 1,287,073 | 0 | 3 |
| semifl | round_robin | fedadam | 0.5 | Bytes de estado | 436,296 | 0 | 3 |
| semifl | round_robin | fedadam | 0.5 | Tiempo total (s) | 88.36 | 21.62 | 3 |
| semifl | round_robin | fedadam | 0.5 | Tiempo de comunicación (s) | 62.21 | 12.45 | 3 |
| semifl | round_robin | fedadam | 0.5 | Traspasos | 19.00 | 0.00 | 3 |
| semifl | round_robin | fedadam | 0.5 | Aportes válidos por MiB | 3.26 | 0.00 | 3 |
| semifl | round_robin | fedadam | 0.5 | Índice de Jain | 1.0000 | 0.0000 | 3 |
| semifl | round_robin | fedadam | 0.5 | Rondas hasta el 90 % | 4.33 | 1.53 | 3 |
| semifl | round_robin | fedadam | 1 | Precisión de prueba | 93.67 % | 0.25 % | 3 |
| semifl | round_robin | fedadam | 1 | F1 macro | 93.58 % | 0.22 % | 3 |
| semifl | round_robin | fedadam | 1 | Pérdida de prueba | 0.2677 | 0.0139 | 3 |
| semifl | round_robin | fedadam | 1 | Bytes totales | 25,741,464 | 0 | 3 |
| semifl | round_robin | fedadam | 1 | Bytes por ronda | 1,287,073 | 0 | 3 |
| semifl | round_robin | fedadam | 1 | Bytes de estado | 436,296 | 0 | 3 |
| semifl | round_robin | fedadam | 1 | Tiempo total (s) | 89.09 | 13.78 | 3 |
| semifl | round_robin | fedadam | 1 | Tiempo de comunicación (s) | 62.21 | 12.45 | 3 |
| semifl | round_robin | fedadam | 1 | Traspasos | 19.00 | 0.00 | 3 |
| semifl | round_robin | fedadam | 1 | Aportes válidos por MiB | 3.26 | 0.00 | 3 |
| semifl | round_robin | fedadam | 1 | Índice de Jain | 1.0000 | 0.0000 | 3 |
| semifl | round_robin | fedadam | 1 | Rondas hasta el 90 % | 5.00 | 1.73 | 3 |
| semifl | round_robin | fedadam | 10 | Precisión de prueba | 93.26 % | 1.22 % | 3 |
| semifl | round_robin | fedadam | 10 | F1 macro | 93.17 % | 1.28 % | 3 |
| semifl | round_robin | fedadam | 10 | Pérdida de prueba | 0.2759 | 0.0543 | 3 |
| semifl | round_robin | fedadam | 10 | Bytes totales | 25,741,464 | 0 | 3 |
| semifl | round_robin | fedadam | 10 | Bytes por ronda | 1,287,073 | 0 | 3 |
| semifl | round_robin | fedadam | 10 | Bytes de estado | 436,296 | 0 | 3 |
| semifl | round_robin | fedadam | 10 | Tiempo total (s) | 88.09 | 12.61 | 3 |
| semifl | round_robin | fedadam | 10 | Tiempo de comunicación (s) | 62.21 | 12.45 | 3 |
| semifl | round_robin | fedadam | 10 | Traspasos | 19.00 | 0.00 | 3 |
| semifl | round_robin | fedadam | 10 | Aportes válidos por MiB | 3.26 | 0.00 | 3 |
| semifl | round_robin | fedadam | 10 | Índice de Jain | 1.0000 | 0.0000 | 3 |
| semifl | round_robin | fedadam | 10 | Rondas hasta el 90 % | 4.00 | 1.73 | 3 |
| semifl | lottery | fedavg | 0.1 | Precisión de prueba | 92.04 % | 1.77 % | 3 |
| semifl | lottery | fedavg | 0.1 | F1 macro | 91.81 % | 1.99 % | 3 |
| semifl | lottery | fedavg | 0.1 | Pérdida de prueba | 0.1957 | 0.0433 | 3 |
| semifl | lottery | fedavg | 0.1 | Bytes totales | 19,148,547 | 222,151 | 3 |
| semifl | lottery | fedavg | 0.1 | Bytes por ronda | 957,427 | 11,108 | 3 |
| semifl | lottery | fedavg | 0.1 | Bytes de estado | 145,432 | 0 | 3 |
| semifl | lottery | fedavg | 0.1 | Tiempo total (s) | 72.41 | 21.75 | 3 |
| semifl | lottery | fedavg | 0.1 | Tiempo de comunicación (s) | 39.14 | 8.67 | 3 |
| semifl | lottery | fedavg | 0.1 | Traspasos | 11.67 | 1.53 | 3 |
| semifl | lottery | fedavg | 0.1 | Aportes válidos por MiB | 4.38 | 0.05 | 3 |
| semifl | lottery | fedavg | 0.1 | Índice de Jain | 0.9123 | 0.0665 | 3 |
| semifl | lottery | fedavg | 0.1 | Rondas hasta el 90 % | 5.67 | 0.58 | 3 |
| semifl | lottery | fedavg | 0.5 | Precisión de prueba | 93.59 % | 0.77 % | 3 |
| semifl | lottery | fedavg | 0.5 | F1 macro | 93.57 % | 0.74 % | 3 |
| semifl | lottery | fedavg | 0.5 | Pérdida de prueba | 0.1663 | 0.0167 | 3 |
| semifl | lottery | fedavg | 0.5 | Bytes totales | 19,148,547 | 222,151 | 3 |
| semifl | lottery | fedavg | 0.5 | Bytes por ronda | 957,427 | 11,108 | 3 |
| semifl | lottery | fedavg | 0.5 | Bytes de estado | 145,432 | 0 | 3 |
| semifl | lottery | fedavg | 0.5 | Tiempo total (s) | 65.29 | 17.27 | 3 |
| semifl | lottery | fedavg | 0.5 | Tiempo de comunicación (s) | 39.14 | 8.67 | 3 |
| semifl | lottery | fedavg | 0.5 | Traspasos | 11.67 | 1.53 | 3 |
| semifl | lottery | fedavg | 0.5 | Aportes válidos por MiB | 4.38 | 0.05 | 3 |
| semifl | lottery | fedavg | 0.5 | Índice de Jain | 0.9123 | 0.0665 | 3 |
| semifl | lottery | fedavg | 0.5 | Rondas hasta el 90 % | 2.67 | 0.58 | 3 |
| semifl | lottery | fedavg | 1 | Precisión de prueba | 93.78 % | 0.40 % | 3 |
| semifl | lottery | fedavg | 1 | F1 macro | 93.72 % | 0.37 % | 3 |
| semifl | lottery | fedavg | 1 | Pérdida de prueba | 0.1592 | 0.0117 | 3 |
| semifl | lottery | fedavg | 1 | Bytes totales | 19,148,547 | 222,151 | 3 |
| semifl | lottery | fedavg | 1 | Bytes por ronda | 957,427 | 11,108 | 3 |
| semifl | lottery | fedavg | 1 | Bytes de estado | 145,432 | 0 | 3 |
| semifl | lottery | fedavg | 1 | Tiempo total (s) | 66.02 | 9.41 | 3 |
| semifl | lottery | fedavg | 1 | Tiempo de comunicación (s) | 39.14 | 8.67 | 3 |
| semifl | lottery | fedavg | 1 | Traspasos | 11.67 | 1.53 | 3 |
| semifl | lottery | fedavg | 1 | Aportes válidos por MiB | 4.38 | 0.05 | 3 |
| semifl | lottery | fedavg | 1 | Índice de Jain | 0.9123 | 0.0665 | 3 |
| semifl | lottery | fedavg | 1 | Rondas hasta el 90 % | 2.33 | 0.58 | 3 |
| semifl | lottery | fedavg | 10 | Precisión de prueba | 94.49 % | 0.29 % | 3 |
| semifl | lottery | fedavg | 10 | F1 macro | 94.47 % | 0.31 % | 3 |
| semifl | lottery | fedavg | 10 | Pérdida de prueba | 0.1499 | 0.0029 | 3 |
| semifl | lottery | fedavg | 10 | Bytes totales | 19,148,547 | 222,151 | 3 |
| semifl | lottery | fedavg | 10 | Bytes por ronda | 957,427 | 11,108 | 3 |
| semifl | lottery | fedavg | 10 | Bytes de estado | 145,432 | 0 | 3 |
| semifl | lottery | fedavg | 10 | Tiempo total (s) | 65.02 | 8.56 | 3 |
| semifl | lottery | fedavg | 10 | Tiempo de comunicación (s) | 39.14 | 8.67 | 3 |
| semifl | lottery | fedavg | 10 | Traspasos | 11.67 | 1.53 | 3 |
| semifl | lottery | fedavg | 10 | Aportes válidos por MiB | 4.38 | 0.05 | 3 |
| semifl | lottery | fedavg | 10 | Índice de Jain | 0.9123 | 0.0665 | 3 |
| semifl | lottery | fedavg | 10 | Rondas hasta el 90 % | 2.00 | 0.00 | 3 |
| semifl | lottery | fedavgm | 0.1 | Precisión de prueba | 91.14 % | 1.24 % | 3 |
| semifl | lottery | fedavgm | 0.1 | F1 macro | 90.99 % | 1.33 % | 3 |
| semifl | lottery | fedavgm | 0.1 | Pérdida de prueba | 0.6296 | 0.0455 | 3 |
| semifl | lottery | fedavgm | 0.1 | Bytes totales | 20,845,253 | 444,302 | 3 |
| semifl | lottery | fedavgm | 0.1 | Bytes por ronda | 1,042,263 | 22,215 | 3 |
| semifl | lottery | fedavgm | 0.1 | Bytes de estado | 290,864 | 0 | 3 |
| semifl | lottery | fedavgm | 0.1 | Tiempo total (s) | 75.69 | 21.39 | 3 |
| semifl | lottery | fedavgm | 0.1 | Tiempo de comunicación (s) | 42.43 | 8.12 | 3 |
| semifl | lottery | fedavgm | 0.1 | Traspasos | 11.67 | 1.53 | 3 |
| semifl | lottery | fedavgm | 0.1 | Aportes válidos por MiB | 4.03 | 0.09 | 3 |
| semifl | lottery | fedavgm | 0.1 | Índice de Jain | 0.9123 | 0.0665 | 3 |
| semifl | lottery | fedavgm | 0.1 | Rondas hasta el 90 % | 4.33 | 0.58 | 3 |
| semifl | lottery | fedavgm | 0.5 | Precisión de prueba | 93.50 % | 0.56 % | 3 |
| semifl | lottery | fedavgm | 0.5 | F1 macro | 93.49 % | 0.56 % | 3 |
| semifl | lottery | fedavgm | 0.5 | Pérdida de prueba | 0.6793 | 0.0595 | 3 |
| semifl | lottery | fedavgm | 0.5 | Bytes totales | 20,845,253 | 444,302 | 3 |
| semifl | lottery | fedavgm | 0.5 | Bytes por ronda | 1,042,263 | 22,215 | 3 |
| semifl | lottery | fedavgm | 0.5 | Bytes de estado | 290,864 | 0 | 3 |
| semifl | lottery | fedavgm | 0.5 | Tiempo total (s) | 68.57 | 16.68 | 3 |
| semifl | lottery | fedavgm | 0.5 | Tiempo de comunicación (s) | 42.43 | 8.12 | 3 |
| semifl | lottery | fedavgm | 0.5 | Traspasos | 11.67 | 1.53 | 3 |
| semifl | lottery | fedavgm | 0.5 | Aportes válidos por MiB | 4.03 | 0.09 | 3 |
| semifl | lottery | fedavgm | 0.5 | Índice de Jain | 0.9123 | 0.0665 | 3 |
| semifl | lottery | fedavgm | 0.5 | Rondas hasta el 90 % | 3.00 | 1.00 | 3 |
| semifl | lottery | fedavgm | 1 | Precisión de prueba | 93.17 % | 1.24 % | 3 |
| semifl | lottery | fedavgm | 1 | F1 macro | 93.11 % | 1.24 % | 3 |
| semifl | lottery | fedavgm | 1 | Pérdida de prueba | 0.6919 | 0.1017 | 3 |
| semifl | lottery | fedavgm | 1 | Bytes totales | 20,845,253 | 444,302 | 3 |
| semifl | lottery | fedavgm | 1 | Bytes por ronda | 1,042,263 | 22,215 | 3 |
| semifl | lottery | fedavgm | 1 | Bytes de estado | 290,864 | 0 | 3 |
| semifl | lottery | fedavgm | 1 | Tiempo total (s) | 69.30 | 8.81 | 3 |
| semifl | lottery | fedavgm | 1 | Tiempo de comunicación (s) | 42.43 | 8.12 | 3 |
| semifl | lottery | fedavgm | 1 | Traspasos | 11.67 | 1.53 | 3 |
| semifl | lottery | fedavgm | 1 | Aportes válidos por MiB | 4.03 | 0.09 | 3 |
| semifl | lottery | fedavgm | 1 | Índice de Jain | 0.9123 | 0.0665 | 3 |
| semifl | lottery | fedavgm | 1 | Rondas hasta el 90 % | 2.67 | 0.58 | 3 |
| semifl | lottery | fedavgm | 10 | Precisión de prueba | 92.79 % | 1.15 % | 3 |
| semifl | lottery | fedavgm | 10 | F1 macro | 92.74 % | 1.16 % | 3 |
| semifl | lottery | fedavgm | 10 | Pérdida de prueba | 0.8458 | 0.2303 | 3 |
| semifl | lottery | fedavgm | 10 | Bytes totales | 20,845,253 | 444,302 | 3 |
| semifl | lottery | fedavgm | 10 | Bytes por ronda | 1,042,263 | 22,215 | 3 |
| semifl | lottery | fedavgm | 10 | Bytes de estado | 290,864 | 0 | 3 |
| semifl | lottery | fedavgm | 10 | Tiempo total (s) | 68.30 | 7.98 | 3 |
| semifl | lottery | fedavgm | 10 | Tiempo de comunicación (s) | 42.43 | 8.12 | 3 |
| semifl | lottery | fedavgm | 10 | Traspasos | 11.67 | 1.53 | 3 |
| semifl | lottery | fedavgm | 10 | Aportes válidos por MiB | 4.03 | 0.09 | 3 |
| semifl | lottery | fedavgm | 10 | Índice de Jain | 0.9123 | 0.0665 | 3 |
| semifl | lottery | fedavgm | 10 | Rondas hasta el 90 % | 2.33 | 0.58 | 3 |
| semifl | lottery | fedadam | 0.1 | Precisión de prueba | 91.82 % | 1.34 % | 3 |
| semifl | lottery | fedadam | 0.1 | F1 macro | 91.58 % | 1.57 % | 3 |
| semifl | lottery | fedadam | 0.1 | Pérdida de prueba | 0.2964 | 0.0351 | 3 |
| semifl | lottery | fedadam | 0.1 | Bytes totales | 22,541,960 | 666,453 | 3 |
| semifl | lottery | fedadam | 0.1 | Bytes por ronda | 1,127,098 | 33,323 | 3 |
| semifl | lottery | fedadam | 0.1 | Bytes de estado | 436,296 | 0 | 3 |
| semifl | lottery | fedadam | 0.1 | Tiempo total (s) | 78.97 | 21.04 | 3 |
| semifl | lottery | fedadam | 0.1 | Tiempo de comunicación (s) | 45.71 | 7.58 | 3 |
| semifl | lottery | fedadam | 0.1 | Traspasos | 11.67 | 1.53 | 3 |
| semifl | lottery | fedadam | 0.1 | Aportes válidos por MiB | 3.72 | 0.11 | 3 |
| semifl | lottery | fedadam | 0.1 | Índice de Jain | 0.9123 | 0.0665 | 3 |
| semifl | lottery | fedadam | 0.1 | Rondas hasta el 90 % | 7.67 | 0.58 | 3 |
| semifl | lottery | fedadam | 0.5 | Precisión de prueba | 93.62 % | 0.24 % | 3 |
| semifl | lottery | fedadam | 0.5 | F1 macro | 93.58 % | 0.25 % | 3 |
| semifl | lottery | fedadam | 0.5 | Pérdida de prueba | 0.2605 | 0.0213 | 3 |
| semifl | lottery | fedadam | 0.5 | Bytes totales | 22,541,960 | 666,453 | 3 |
| semifl | lottery | fedadam | 0.5 | Bytes por ronda | 1,127,098 | 33,323 | 3 |
| semifl | lottery | fedadam | 0.5 | Bytes de estado | 436,296 | 0 | 3 |
| semifl | lottery | fedadam | 0.5 | Tiempo total (s) | 71.86 | 16.08 | 3 |
| semifl | lottery | fedadam | 0.5 | Tiempo de comunicación (s) | 45.71 | 7.58 | 3 |
| semifl | lottery | fedadam | 0.5 | Traspasos | 11.67 | 1.53 | 3 |
| semifl | lottery | fedadam | 0.5 | Aportes válidos por MiB | 3.72 | 0.11 | 3 |
| semifl | lottery | fedadam | 0.5 | Índice de Jain | 0.9123 | 0.0665 | 3 |
| semifl | lottery | fedadam | 0.5 | Rondas hasta el 90 % | 4.33 | 1.53 | 3 |
| semifl | lottery | fedadam | 1 | Precisión de prueba | 93.67 % | 0.25 % | 3 |
| semifl | lottery | fedadam | 1 | F1 macro | 93.58 % | 0.22 % | 3 |
| semifl | lottery | fedadam | 1 | Pérdida de prueba | 0.2677 | 0.0139 | 3 |
| semifl | lottery | fedadam | 1 | Bytes totales | 22,541,960 | 666,453 | 3 |
| semifl | lottery | fedadam | 1 | Bytes por ronda | 1,127,098 | 33,323 | 3 |
| semifl | lottery | fedadam | 1 | Bytes de estado | 436,296 | 0 | 3 |
| semifl | lottery | fedadam | 1 | Tiempo total (s) | 72.58 | 8.22 | 3 |
| semifl | lottery | fedadam | 1 | Tiempo de comunicación (s) | 45.71 | 7.58 | 3 |
| semifl | lottery | fedadam | 1 | Traspasos | 11.67 | 1.53 | 3 |
| semifl | lottery | fedadam | 1 | Aportes válidos por MiB | 3.72 | 0.11 | 3 |
| semifl | lottery | fedadam | 1 | Índice de Jain | 0.9123 | 0.0665 | 3 |
| semifl | lottery | fedadam | 1 | Rondas hasta el 90 % | 5.00 | 1.73 | 3 |
| semifl | lottery | fedadam | 10 | Precisión de prueba | 93.26 % | 1.22 % | 3 |
| semifl | lottery | fedadam | 10 | F1 macro | 93.17 % | 1.28 % | 3 |
| semifl | lottery | fedadam | 10 | Pérdida de prueba | 0.2759 | 0.0543 | 3 |
| semifl | lottery | fedadam | 10 | Bytes totales | 22,541,960 | 666,453 | 3 |
| semifl | lottery | fedadam | 10 | Bytes por ronda | 1,127,098 | 33,323 | 3 |
| semifl | lottery | fedadam | 10 | Bytes de estado | 436,296 | 0 | 3 |
| semifl | lottery | fedadam | 10 | Tiempo total (s) | 71.58 | 7.41 | 3 |
| semifl | lottery | fedadam | 10 | Tiempo de comunicación (s) | 45.71 | 7.58 | 3 |
| semifl | lottery | fedadam | 10 | Traspasos | 11.67 | 1.53 | 3 |
| semifl | lottery | fedadam | 10 | Aportes válidos por MiB | 3.72 | 0.11 | 3 |
| semifl | lottery | fedadam | 10 | Índice de Jain | 0.9123 | 0.0665 | 3 |
| semifl | lottery | fedadam | 10 | Rondas hasta el 90 % | 4.00 | 1.73 | 3 |
| semifl | hysteresis | fedavg | 0.1 | Precisión de prueba | 92.04 % | 1.77 % | 3 |
| semifl | hysteresis | fedavg | 0.1 | F1 macro | 91.81 % | 1.99 % | 3 |
| semifl | hysteresis | fedavg | 0.1 | Pérdida de prueba | 0.1957 | 0.0433 | 3 |
| semifl | hysteresis | fedavg | 0.1 | Bytes totales | 18,663,773 | 83,965 | 3 |
| semifl | hysteresis | fedavg | 0.1 | Bytes por ronda | 933,189 | 4,198 | 3 |
| semifl | hysteresis | fedavg | 0.1 | Bytes de estado | 145,432 | 0 | 3 |
| semifl | hysteresis | fedavg | 0.1 | Tiempo total (s) | 59.68 | 18.75 | 3 |
| semifl | hysteresis | fedavg | 0.1 | Tiempo de comunicación (s) | 26.42 | 6.87 | 3 |
| semifl | hysteresis | fedavg | 0.1 | Traspasos | 8.33 | 0.58 | 3 |
| semifl | hysteresis | fedavg | 0.1 | Aportes válidos por MiB | 4.49 | 0.02 | 3 |
| semifl | hysteresis | fedavg | 0.1 | Índice de Jain | 0.4299 | 0.0294 | 3 |
| semifl | hysteresis | fedavg | 0.1 | Rondas hasta el 90 % | 5.67 | 0.58 | 3 |
| semifl | hysteresis | fedavg | 0.5 | Precisión de prueba | 93.59 % | 0.77 % | 3 |
| semifl | hysteresis | fedavg | 0.5 | F1 macro | 93.57 % | 0.74 % | 3 |
| semifl | hysteresis | fedavg | 0.5 | Pérdida de prueba | 0.1663 | 0.0167 | 3 |
| semifl | hysteresis | fedavg | 0.5 | Bytes totales | 18,663,773 | 83,965 | 3 |
| semifl | hysteresis | fedavg | 0.5 | Bytes por ronda | 933,189 | 4,198 | 3 |
| semifl | hysteresis | fedavg | 0.5 | Bytes de estado | 145,432 | 0 | 3 |
| semifl | hysteresis | fedavg | 0.5 | Tiempo total (s) | 52.56 | 16.11 | 3 |
| semifl | hysteresis | fedavg | 0.5 | Tiempo de comunicación (s) | 26.42 | 6.87 | 3 |
| semifl | hysteresis | fedavg | 0.5 | Traspasos | 8.33 | 0.58 | 3 |
| semifl | hysteresis | fedavg | 0.5 | Aportes válidos por MiB | 4.49 | 0.02 | 3 |
| semifl | hysteresis | fedavg | 0.5 | Índice de Jain | 0.4299 | 0.0294 | 3 |
| semifl | hysteresis | fedavg | 0.5 | Rondas hasta el 90 % | 2.67 | 0.58 | 3 |
| semifl | hysteresis | fedavg | 1 | Precisión de prueba | 93.78 % | 0.40 % | 3 |
| semifl | hysteresis | fedavg | 1 | F1 macro | 93.72 % | 0.37 % | 3 |
| semifl | hysteresis | fedavg | 1 | Pérdida de prueba | 0.1592 | 0.0117 | 3 |
| semifl | hysteresis | fedavg | 1 | Bytes totales | 18,663,773 | 83,965 | 3 |
| semifl | hysteresis | fedavg | 1 | Bytes por ronda | 933,189 | 4,198 | 3 |
| semifl | hysteresis | fedavg | 1 | Bytes de estado | 145,432 | 0 | 3 |
| semifl | hysteresis | fedavg | 1 | Tiempo total (s) | 53.29 | 8.34 | 3 |
| semifl | hysteresis | fedavg | 1 | Tiempo de comunicación (s) | 26.42 | 6.87 | 3 |
| semifl | hysteresis | fedavg | 1 | Traspasos | 8.33 | 0.58 | 3 |
| semifl | hysteresis | fedavg | 1 | Aportes válidos por MiB | 4.49 | 0.02 | 3 |
| semifl | hysteresis | fedavg | 1 | Índice de Jain | 0.4299 | 0.0294 | 3 |
| semifl | hysteresis | fedavg | 1 | Rondas hasta el 90 % | 2.33 | 0.58 | 3 |
| semifl | hysteresis | fedavg | 10 | Precisión de prueba | 94.49 % | 0.29 % | 3 |
| semifl | hysteresis | fedavg | 10 | F1 macro | 94.47 % | 0.31 % | 3 |
| semifl | hysteresis | fedavg | 10 | Pérdida de prueba | 0.1499 | 0.0029 | 3 |
| semifl | hysteresis | fedavg | 10 | Bytes totales | 18,663,773 | 83,965 | 3 |
| semifl | hysteresis | fedavg | 10 | Bytes por ronda | 933,189 | 4,198 | 3 |
| semifl | hysteresis | fedavg | 10 | Bytes de estado | 145,432 | 0 | 3 |
| semifl | hysteresis | fedavg | 10 | Tiempo total (s) | 52.29 | 7.07 | 3 |
| semifl | hysteresis | fedavg | 10 | Tiempo de comunicación (s) | 26.42 | 6.87 | 3 |
| semifl | hysteresis | fedavg | 10 | Traspasos | 8.33 | 0.58 | 3 |
| semifl | hysteresis | fedavg | 10 | Aportes válidos por MiB | 4.49 | 0.02 | 3 |
| semifl | hysteresis | fedavg | 10 | Índice de Jain | 0.4299 | 0.0294 | 3 |
| semifl | hysteresis | fedavg | 10 | Rondas hasta el 90 % | 2.00 | 0.00 | 3 |
| semifl | hysteresis | fedavgm | 0.1 | Precisión de prueba | 91.14 % | 1.24 % | 3 |
| semifl | hysteresis | fedavgm | 0.1 | F1 macro | 90.99 % | 1.33 % | 3 |
| semifl | hysteresis | fedavgm | 0.1 | Pérdida de prueba | 0.6296 | 0.0455 | 3 |
| semifl | hysteresis | fedavgm | 0.1 | Bytes totales | 19,487,888 | 0 | 3 |
| semifl | hysteresis | fedavgm | 0.1 | Bytes por ronda | 974,394 | 0 | 3 |
| semifl | hysteresis | fedavgm | 0.1 | Bytes de estado | 290,864 | 0 | 3 |
| semifl | hysteresis | fedavgm | 0.1 | Tiempo total (s) | 60.20 | 18.76 | 3 |
| semifl | hysteresis | fedavgm | 0.1 | Tiempo de comunicación (s) | 26.95 | 6.86 | 3 |
| semifl | hysteresis | fedavgm | 0.1 | Traspasos | 7.00 | 0.00 | 3 |
| semifl | hysteresis | fedavgm | 0.1 | Aportes válidos por MiB | 4.30 | 0.00 | 3 |
| semifl | hysteresis | fedavgm | 0.1 | Índice de Jain | 0.4808 | 0.0000 | 3 |
| semifl | hysteresis | fedavgm | 0.1 | Rondas hasta el 90 % | 4.33 | 0.58 | 3 |
| semifl | hysteresis | fedavgm | 0.5 | Precisión de prueba | 93.50 % | 0.56 % | 3 |
| semifl | hysteresis | fedavgm | 0.5 | F1 macro | 93.49 % | 0.56 % | 3 |
| semifl | hysteresis | fedavgm | 0.5 | Pérdida de prueba | 0.6793 | 0.0595 | 3 |
| semifl | hysteresis | fedavgm | 0.5 | Bytes totales | 19,487,888 | 0 | 3 |
| semifl | hysteresis | fedavgm | 0.5 | Bytes por ronda | 974,394 | 0 | 3 |
| semifl | hysteresis | fedavgm | 0.5 | Bytes de estado | 290,864 | 0 | 3 |
| semifl | hysteresis | fedavgm | 0.5 | Tiempo total (s) | 53.09 | 16.09 | 3 |
| semifl | hysteresis | fedavgm | 0.5 | Tiempo de comunicación (s) | 26.95 | 6.86 | 3 |
| semifl | hysteresis | fedavgm | 0.5 | Traspasos | 7.00 | 0.00 | 3 |
| semifl | hysteresis | fedavgm | 0.5 | Aportes válidos por MiB | 4.30 | 0.00 | 3 |
| semifl | hysteresis | fedavgm | 0.5 | Índice de Jain | 0.4808 | 0.0000 | 3 |
| semifl | hysteresis | fedavgm | 0.5 | Rondas hasta el 90 % | 3.00 | 1.00 | 3 |
| semifl | hysteresis | fedavgm | 1 | Precisión de prueba | 93.17 % | 1.24 % | 3 |
| semifl | hysteresis | fedavgm | 1 | F1 macro | 93.11 % | 1.24 % | 3 |
| semifl | hysteresis | fedavgm | 1 | Pérdida de prueba | 0.6919 | 0.1017 | 3 |
| semifl | hysteresis | fedavgm | 1 | Bytes totales | 19,487,888 | 0 | 3 |
| semifl | hysteresis | fedavgm | 1 | Bytes por ronda | 974,394 | 0 | 3 |
| semifl | hysteresis | fedavgm | 1 | Bytes de estado | 290,864 | 0 | 3 |
| semifl | hysteresis | fedavgm | 1 | Tiempo total (s) | 53.81 | 8.32 | 3 |
| semifl | hysteresis | fedavgm | 1 | Tiempo de comunicación (s) | 26.95 | 6.86 | 3 |
| semifl | hysteresis | fedavgm | 1 | Traspasos | 7.00 | 0.00 | 3 |
| semifl | hysteresis | fedavgm | 1 | Aportes válidos por MiB | 4.30 | 0.00 | 3 |
| semifl | hysteresis | fedavgm | 1 | Índice de Jain | 0.4808 | 0.0000 | 3 |
| semifl | hysteresis | fedavgm | 1 | Rondas hasta el 90 % | 2.67 | 0.58 | 3 |
| semifl | hysteresis | fedavgm | 10 | Precisión de prueba | 92.79 % | 1.15 % | 3 |
| semifl | hysteresis | fedavgm | 10 | F1 macro | 92.74 % | 1.16 % | 3 |
| semifl | hysteresis | fedavgm | 10 | Pérdida de prueba | 0.8458 | 0.2303 | 3 |
| semifl | hysteresis | fedavgm | 10 | Bytes totales | 19,487,888 | 0 | 3 |
| semifl | hysteresis | fedavgm | 10 | Bytes por ronda | 974,394 | 0 | 3 |
| semifl | hysteresis | fedavgm | 10 | Bytes de estado | 290,864 | 0 | 3 |
| semifl | hysteresis | fedavgm | 10 | Tiempo total (s) | 52.81 | 7.06 | 3 |
| semifl | hysteresis | fedavgm | 10 | Tiempo de comunicación (s) | 26.95 | 6.86 | 3 |
| semifl | hysteresis | fedavgm | 10 | Traspasos | 7.00 | 0.00 | 3 |
| semifl | hysteresis | fedavgm | 10 | Aportes válidos por MiB | 4.30 | 0.00 | 3 |
| semifl | hysteresis | fedavgm | 10 | Índice de Jain | 0.4808 | 0.0000 | 3 |
| semifl | hysteresis | fedavgm | 10 | Rondas hasta el 90 % | 2.33 | 0.58 | 3 |
| semifl | hysteresis | fedadam | 0.1 | Precisión de prueba | 91.82 % | 1.34 % | 3 |
| semifl | hysteresis | fedadam | 0.1 | F1 macro | 91.58 % | 1.57 % | 3 |
| semifl | hysteresis | fedadam | 0.1 | Pérdida de prueba | 0.2964 | 0.0351 | 3 |
| semifl | hysteresis | fedadam | 0.1 | Bytes totales | 20,360,480 | 251,896 | 3 |
| semifl | hysteresis | fedadam | 0.1 | Bytes por ronda | 1,018,024 | 12,595 | 3 |
| semifl | hysteresis | fedadam | 0.1 | Bytes de estado | 436,296 | 0 | 3 |
| semifl | hysteresis | fedadam | 0.1 | Tiempo total (s) | 60.88 | 18.88 | 3 |
| semifl | hysteresis | fedadam | 0.1 | Tiempo de comunicación (s) | 27.63 | 7.08 | 3 |
| semifl | hysteresis | fedadam | 0.1 | Traspasos | 6.67 | 0.58 | 3 |
| semifl | hysteresis | fedadam | 0.1 | Aportes válidos por MiB | 4.12 | 0.05 | 3 |
| semifl | hysteresis | fedadam | 0.1 | Índice de Jain | 0.4808 | 0.0000 | 3 |
| semifl | hysteresis | fedadam | 0.1 | Rondas hasta el 90 % | 7.67 | 0.58 | 3 |
| semifl | hysteresis | fedadam | 0.5 | Precisión de prueba | 93.62 % | 0.24 % | 3 |
| semifl | hysteresis | fedadam | 0.5 | F1 macro | 93.58 % | 0.25 % | 3 |
| semifl | hysteresis | fedadam | 0.5 | Pérdida de prueba | 0.2605 | 0.0213 | 3 |
| semifl | hysteresis | fedadam | 0.5 | Bytes totales | 20,360,480 | 251,896 | 3 |
| semifl | hysteresis | fedadam | 0.5 | Bytes por ronda | 1,018,024 | 12,595 | 3 |
| semifl | hysteresis | fedadam | 0.5 | Bytes de estado | 436,296 | 0 | 3 |
| semifl | hysteresis | fedadam | 0.5 | Tiempo total (s) | 53.76 | 16.32 | 3 |
| semifl | hysteresis | fedadam | 0.5 | Tiempo de comunicación (s) | 27.63 | 7.08 | 3 |
| semifl | hysteresis | fedadam | 0.5 | Traspasos | 6.67 | 0.58 | 3 |
| semifl | hysteresis | fedadam | 0.5 | Aportes válidos por MiB | 4.12 | 0.05 | 3 |
| semifl | hysteresis | fedadam | 0.5 | Índice de Jain | 0.4808 | 0.0000 | 3 |
| semifl | hysteresis | fedadam | 0.5 | Rondas hasta el 90 % | 4.33 | 1.53 | 3 |
| semifl | hysteresis | fedadam | 1 | Precisión de prueba | 93.67 % | 0.25 % | 3 |
| semifl | hysteresis | fedadam | 1 | F1 macro | 93.58 % | 0.22 % | 3 |
| semifl | hysteresis | fedadam | 1 | Pérdida de prueba | 0.2677 | 0.0139 | 3 |
| semifl | hysteresis | fedadam | 1 | Bytes totales | 20,360,480 | 251,896 | 3 |
| semifl | hysteresis | fedadam | 1 | Bytes por ronda | 1,018,024 | 12,595 | 3 |
| semifl | hysteresis | fedadam | 1 | Bytes de estado | 436,296 | 0 | 3 |
| semifl | hysteresis | fedadam | 1 | Tiempo total (s) | 54.49 | 8.55 | 3 |
| semifl | hysteresis | fedadam | 1 | Tiempo de comunicación (s) | 27.63 | 7.08 | 3 |
| semifl | hysteresis | fedadam | 1 | Traspasos | 6.67 | 0.58 | 3 |
| semifl | hysteresis | fedadam | 1 | Aportes válidos por MiB | 4.12 | 0.05 | 3 |
| semifl | hysteresis | fedadam | 1 | Índice de Jain | 0.4808 | 0.0000 | 3 |
| semifl | hysteresis | fedadam | 1 | Rondas hasta el 90 % | 5.00 | 1.73 | 3 |
| semifl | hysteresis | fedadam | 10 | Precisión de prueba | 93.26 % | 1.22 % | 3 |
| semifl | hysteresis | fedadam | 10 | F1 macro | 93.17 % | 1.28 % | 3 |
| semifl | hysteresis | fedadam | 10 | Pérdida de prueba | 0.2759 | 0.0543 | 3 |
| semifl | hysteresis | fedadam | 10 | Bytes totales | 20,360,480 | 251,896 | 3 |
| semifl | hysteresis | fedadam | 10 | Bytes por ronda | 1,018,024 | 12,595 | 3 |
| semifl | hysteresis | fedadam | 10 | Bytes de estado | 436,296 | 0 | 3 |
| semifl | hysteresis | fedadam | 10 | Tiempo total (s) | 53.49 | 7.28 | 3 |
| semifl | hysteresis | fedadam | 10 | Tiempo de comunicación (s) | 27.63 | 7.08 | 3 |
| semifl | hysteresis | fedadam | 10 | Traspasos | 6.67 | 0.58 | 3 |
| semifl | hysteresis | fedadam | 10 | Aportes válidos por MiB | 4.12 | 0.05 | 3 |
| semifl | hysteresis | fedadam | 10 | Índice de Jain | 0.4808 | 0.0000 | 3 |
| semifl | hysteresis | fedadam | 10 | Rondas hasta el 90 % | 4.00 | 1.73 | 3 |
| semifl | adaptive | fedavg | 0.1 | Precisión de prueba | 92.04 % | 1.77 % | 3 |
| semifl | adaptive | fedavg | 0.1 | F1 macro | 91.81 % | 1.99 % | 3 |
| semifl | adaptive | fedavg | 0.1 | Pérdida de prueba | 0.1957 | 0.0433 | 3 |
| semifl | adaptive | fedavg | 0.1 | Bytes totales | 17,839,659 | 167,930 | 3 |
| semifl | adaptive | fedavg | 0.1 | Bytes por ronda | 891,983 | 8,397 | 3 |
| semifl | adaptive | fedavg | 0.1 | Bytes de estado | 145,432 | 0 | 3 |
| semifl | adaptive | fedavg | 0.1 | Tiempo total (s) | 59.12 | 18.19 | 3 |
| semifl | adaptive | fedavg | 0.1 | Tiempo de comunicación (s) | 25.86 | 6.57 | 3 |
| semifl | adaptive | fedavg | 0.1 | Traspasos | 2.67 | 1.15 | 3 |
| semifl | adaptive | fedavg | 0.1 | Aportes válidos por MiB | 4.70 | 0.04 | 3 |
| semifl | adaptive | fedavg | 0.1 | Índice de Jain | 0.2975 | 0.0369 | 3 |
| semifl | adaptive | fedavg | 0.1 | Rondas hasta el 90 % | 5.67 | 0.58 | 3 |
| semifl | adaptive | fedavg | 0.5 | Precisión de prueba | 93.59 % | 0.77 % | 3 |
| semifl | adaptive | fedavg | 0.5 | F1 macro | 93.57 % | 0.74 % | 3 |
| semifl | adaptive | fedavg | 0.5 | Pérdida de prueba | 0.1663 | 0.0167 | 3 |
| semifl | adaptive | fedavg | 0.5 | Bytes totales | 17,839,659 | 167,930 | 3 |
| semifl | adaptive | fedavg | 0.5 | Bytes por ronda | 891,983 | 8,397 | 3 |
| semifl | adaptive | fedavg | 0.5 | Bytes de estado | 145,432 | 0 | 3 |
| semifl | adaptive | fedavg | 0.5 | Tiempo total (s) | 52.00 | 15.87 | 3 |
| semifl | adaptive | fedavg | 0.5 | Tiempo de comunicación (s) | 25.86 | 6.57 | 3 |
| semifl | adaptive | fedavg | 0.5 | Traspasos | 2.67 | 1.15 | 3 |
| semifl | adaptive | fedavg | 0.5 | Aportes válidos por MiB | 4.70 | 0.04 | 3 |
| semifl | adaptive | fedavg | 0.5 | Índice de Jain | 0.2975 | 0.0369 | 3 |
| semifl | adaptive | fedavg | 0.5 | Rondas hasta el 90 % | 2.67 | 0.58 | 3 |
| semifl | adaptive | fedavg | 1 | Precisión de prueba | 93.78 % | 0.40 % | 3 |
| semifl | adaptive | fedavg | 1 | F1 macro | 93.72 % | 0.37 % | 3 |
| semifl | adaptive | fedavg | 1 | Pérdida de prueba | 0.1592 | 0.0117 | 3 |
| semifl | adaptive | fedavg | 1 | Bytes totales | 17,839,659 | 167,930 | 3 |
| semifl | adaptive | fedavg | 1 | Bytes por ronda | 891,983 | 8,397 | 3 |
| semifl | adaptive | fedavg | 1 | Bytes de estado | 145,432 | 0 | 3 |
| semifl | adaptive | fedavg | 1 | Tiempo total (s) | 52.73 | 8.17 | 3 |
| semifl | adaptive | fedavg | 1 | Tiempo de comunicación (s) | 25.86 | 6.57 | 3 |
| semifl | adaptive | fedavg | 1 | Traspasos | 2.67 | 1.15 | 3 |
| semifl | adaptive | fedavg | 1 | Aportes válidos por MiB | 4.70 | 0.04 | 3 |
| semifl | adaptive | fedavg | 1 | Índice de Jain | 0.2975 | 0.0369 | 3 |
| semifl | adaptive | fedavg | 1 | Rondas hasta el 90 % | 2.33 | 0.58 | 3 |
| semifl | adaptive | fedavg | 10 | Precisión de prueba | 94.49 % | 0.29 % | 3 |
| semifl | adaptive | fedavg | 10 | F1 macro | 94.47 % | 0.31 % | 3 |
| semifl | adaptive | fedavg | 10 | Pérdida de prueba | 0.1499 | 0.0029 | 3 |
| semifl | adaptive | fedavg | 10 | Bytes totales | 17,839,659 | 167,930 | 3 |
| semifl | adaptive | fedavg | 10 | Bytes por ronda | 891,983 | 8,397 | 3 |
| semifl | adaptive | fedavg | 10 | Bytes de estado | 145,432 | 0 | 3 |
| semifl | adaptive | fedavg | 10 | Tiempo total (s) | 51.72 | 6.83 | 3 |
| semifl | adaptive | fedavg | 10 | Tiempo de comunicación (s) | 25.86 | 6.57 | 3 |
| semifl | adaptive | fedavg | 10 | Traspasos | 2.67 | 1.15 | 3 |
| semifl | adaptive | fedavg | 10 | Aportes válidos por MiB | 4.70 | 0.04 | 3 |
| semifl | adaptive | fedavg | 10 | Índice de Jain | 0.2975 | 0.0369 | 3 |
| semifl | adaptive | fedavg | 10 | Rondas hasta el 90 % | 2.00 | 0.00 | 3 |
| semifl | adaptive | fedavgm | 0.1 | Precisión de prueba | 91.14 % | 1.24 % | 3 |
| semifl | adaptive | fedavgm | 0.1 | F1 macro | 90.99 % | 1.33 % | 3 |
| semifl | adaptive | fedavgm | 0.1 | Pérdida de prueba | 0.6296 | 0.0455 | 3 |
| semifl | adaptive | fedavgm | 0.1 | Bytes totales | 18,227,477 | 335,861 | 3 |
| semifl | adaptive | fedavgm | 0.1 | Bytes por ronda | 911,374 | 16,793 | 3 |
| semifl | adaptive | fedavgm | 0.1 | Bytes de estado | 290,864 | 0 | 3 |
| semifl | adaptive | fedavgm | 0.1 | Tiempo total (s) | 59.45 | 17.99 | 3 |
| semifl | adaptive | fedavgm | 0.1 | Tiempo de comunicación (s) | 26.20 | 6.51 | 3 |
| semifl | adaptive | fedavgm | 0.1 | Traspasos | 2.67 | 1.15 | 3 |
| semifl | adaptive | fedavgm | 0.1 | Aportes válidos por MiB | 4.60 | 0.08 | 3 |
| semifl | adaptive | fedavgm | 0.1 | Índice de Jain | 0.2975 | 0.0369 | 3 |
| semifl | adaptive | fedavgm | 0.1 | Rondas hasta el 90 % | 4.33 | 0.58 | 3 |
| semifl | adaptive | fedavgm | 0.5 | Precisión de prueba | 93.50 % | 0.56 % | 3 |
| semifl | adaptive | fedavgm | 0.5 | F1 macro | 93.49 % | 0.56 % | 3 |
| semifl | adaptive | fedavgm | 0.5 | Pérdida de prueba | 0.6793 | 0.0595 | 3 |
| semifl | adaptive | fedavgm | 0.5 | Bytes totales | 18,227,477 | 335,861 | 3 |
| semifl | adaptive | fedavgm | 0.5 | Bytes por ronda | 911,374 | 16,793 | 3 |
| semifl | adaptive | fedavgm | 0.5 | Bytes de estado | 290,864 | 0 | 3 |
| semifl | adaptive | fedavgm | 0.5 | Tiempo total (s) | 52.33 | 15.83 | 3 |
| semifl | adaptive | fedavgm | 0.5 | Tiempo de comunicación (s) | 26.20 | 6.51 | 3 |
| semifl | adaptive | fedavgm | 0.5 | Traspasos | 2.67 | 1.15 | 3 |
| semifl | adaptive | fedavgm | 0.5 | Aportes válidos por MiB | 4.60 | 0.08 | 3 |
| semifl | adaptive | fedavgm | 0.5 | Índice de Jain | 0.2975 | 0.0369 | 3 |
| semifl | adaptive | fedavgm | 0.5 | Rondas hasta el 90 % | 3.00 | 1.00 | 3 |
| semifl | adaptive | fedavgm | 1 | Precisión de prueba | 93.17 % | 1.24 % | 3 |
| semifl | adaptive | fedavgm | 1 | F1 macro | 93.11 % | 1.24 % | 3 |
| semifl | adaptive | fedavgm | 1 | Pérdida de prueba | 0.6919 | 0.1017 | 3 |
| semifl | adaptive | fedavgm | 1 | Bytes totales | 18,227,477 | 335,861 | 3 |
| semifl | adaptive | fedavgm | 1 | Bytes por ronda | 911,374 | 16,793 | 3 |
| semifl | adaptive | fedavgm | 1 | Bytes de estado | 290,864 | 0 | 3 |
| semifl | adaptive | fedavgm | 1 | Tiempo total (s) | 53.06 | 8.17 | 3 |
| semifl | adaptive | fedavgm | 1 | Tiempo de comunicación (s) | 26.20 | 6.51 | 3 |
| semifl | adaptive | fedavgm | 1 | Traspasos | 2.67 | 1.15 | 3 |
| semifl | adaptive | fedavgm | 1 | Aportes válidos por MiB | 4.60 | 0.08 | 3 |
| semifl | adaptive | fedavgm | 1 | Índice de Jain | 0.2975 | 0.0369 | 3 |
| semifl | adaptive | fedavgm | 1 | Rondas hasta el 90 % | 2.67 | 0.58 | 3 |
| semifl | adaptive | fedavgm | 10 | Precisión de prueba | 92.79 % | 1.15 % | 3 |
| semifl | adaptive | fedavgm | 10 | F1 macro | 92.74 % | 1.16 % | 3 |
| semifl | adaptive | fedavgm | 10 | Pérdida de prueba | 0.8458 | 0.2303 | 3 |
| semifl | adaptive | fedavgm | 10 | Bytes totales | 18,227,477 | 335,861 | 3 |
| semifl | adaptive | fedavgm | 10 | Bytes por ronda | 911,374 | 16,793 | 3 |
| semifl | adaptive | fedavgm | 10 | Bytes de estado | 290,864 | 0 | 3 |
| semifl | adaptive | fedavgm | 10 | Tiempo total (s) | 52.06 | 6.80 | 3 |
| semifl | adaptive | fedavgm | 10 | Tiempo de comunicación (s) | 26.20 | 6.51 | 3 |
| semifl | adaptive | fedavgm | 10 | Traspasos | 2.67 | 1.15 | 3 |
| semifl | adaptive | fedavgm | 10 | Aportes válidos por MiB | 4.60 | 0.08 | 3 |
| semifl | adaptive | fedavgm | 10 | Índice de Jain | 0.2975 | 0.0369 | 3 |
| semifl | adaptive | fedavgm | 10 | Rondas hasta el 90 % | 2.33 | 0.58 | 3 |
| semifl | adaptive | fedadam | 0.1 | Precisión de prueba | 91.82 % | 1.34 % | 3 |
| semifl | adaptive | fedadam | 0.1 | F1 macro | 91.58 % | 1.57 % | 3 |
| semifl | adaptive | fedadam | 0.1 | Pérdida de prueba | 0.2964 | 0.0351 | 3 |
| semifl | adaptive | fedadam | 0.1 | Bytes totales | 18,615,296 | 503,791 | 3 |
| semifl | adaptive | fedadam | 0.1 | Bytes por ronda | 930,765 | 25,190 | 3 |
| semifl | adaptive | fedadam | 0.1 | Bytes de estado | 436,296 | 0 | 3 |
| semifl | adaptive | fedadam | 0.1 | Tiempo total (s) | 59.78 | 17.78 | 3 |
| semifl | adaptive | fedadam | 0.1 | Tiempo de comunicación (s) | 26.53 | 6.46 | 3 |
| semifl | adaptive | fedadam | 0.1 | Traspasos | 2.67 | 1.15 | 3 |
| semifl | adaptive | fedadam | 0.1 | Aportes válidos por MiB | 4.51 | 0.12 | 3 |
| semifl | adaptive | fedadam | 0.1 | Índice de Jain | 0.2975 | 0.0369 | 3 |
| semifl | adaptive | fedadam | 0.1 | Rondas hasta el 90 % | 7.67 | 0.58 | 3 |
| semifl | adaptive | fedadam | 0.5 | Precisión de prueba | 93.62 % | 0.24 % | 3 |
| semifl | adaptive | fedadam | 0.5 | F1 macro | 93.58 % | 0.25 % | 3 |
| semifl | adaptive | fedadam | 0.5 | Pérdida de prueba | 0.2605 | 0.0213 | 3 |
| semifl | adaptive | fedadam | 0.5 | Bytes totales | 18,615,296 | 503,791 | 3 |
| semifl | adaptive | fedadam | 0.5 | Bytes por ronda | 930,765 | 25,190 | 3 |
| semifl | adaptive | fedadam | 0.5 | Bytes de estado | 436,296 | 0 | 3 |
| semifl | adaptive | fedadam | 0.5 | Tiempo total (s) | 52.67 | 15.80 | 3 |
| semifl | adaptive | fedadam | 0.5 | Tiempo de comunicación (s) | 26.53 | 6.46 | 3 |
| semifl | adaptive | fedadam | 0.5 | Traspasos | 2.67 | 1.15 | 3 |
| semifl | adaptive | fedadam | 0.5 | Aportes válidos por MiB | 4.51 | 0.12 | 3 |
| semifl | adaptive | fedadam | 0.5 | Índice de Jain | 0.2975 | 0.0369 | 3 |
| semifl | adaptive | fedadam | 0.5 | Rondas hasta el 90 % | 4.33 | 1.53 | 3 |
| semifl | adaptive | fedadam | 1 | Precisión de prueba | 93.67 % | 0.25 % | 3 |
| semifl | adaptive | fedadam | 1 | F1 macro | 93.58 % | 0.22 % | 3 |
| semifl | adaptive | fedadam | 1 | Pérdida de prueba | 0.2677 | 0.0139 | 3 |
| semifl | adaptive | fedadam | 1 | Bytes totales | 18,615,296 | 503,791 | 3 |
| semifl | adaptive | fedadam | 1 | Bytes por ronda | 930,765 | 25,190 | 3 |
| semifl | adaptive | fedadam | 1 | Bytes de estado | 436,296 | 0 | 3 |
| semifl | adaptive | fedadam | 1 | Tiempo total (s) | 53.39 | 8.17 | 3 |
| semifl | adaptive | fedadam | 1 | Tiempo de comunicación (s) | 26.53 | 6.46 | 3 |
| semifl | adaptive | fedadam | 1 | Traspasos | 2.67 | 1.15 | 3 |
| semifl | adaptive | fedadam | 1 | Aportes válidos por MiB | 4.51 | 0.12 | 3 |
| semifl | adaptive | fedadam | 1 | Índice de Jain | 0.2975 | 0.0369 | 3 |
| semifl | adaptive | fedadam | 1 | Rondas hasta el 90 % | 5.00 | 1.73 | 3 |
| semifl | adaptive | fedadam | 10 | Precisión de prueba | 93.26 % | 1.22 % | 3 |
| semifl | adaptive | fedadam | 10 | F1 macro | 93.17 % | 1.28 % | 3 |
| semifl | adaptive | fedadam | 10 | Pérdida de prueba | 0.2759 | 0.0543 | 3 |
| semifl | adaptive | fedadam | 10 | Bytes totales | 18,615,296 | 503,791 | 3 |
| semifl | adaptive | fedadam | 10 | Bytes por ronda | 930,765 | 25,190 | 3 |
| semifl | adaptive | fedadam | 10 | Bytes de estado | 436,296 | 0 | 3 |
| semifl | adaptive | fedadam | 10 | Tiempo total (s) | 52.39 | 6.78 | 3 |
| semifl | adaptive | fedadam | 10 | Tiempo de comunicación (s) | 26.53 | 6.46 | 3 |
| semifl | adaptive | fedadam | 10 | Traspasos | 2.67 | 1.15 | 3 |
| semifl | adaptive | fedadam | 10 | Aportes válidos por MiB | 4.51 | 0.12 | 3 |
| semifl | adaptive | fedadam | 10 | Índice de Jain | 0.2975 | 0.0369 | 3 |
| semifl | adaptive | fedadam | 10 | Rondas hasta el 90 % | 4.00 | 1.73 | 3 |

## Ejecuciones omitidas

Ninguno.
