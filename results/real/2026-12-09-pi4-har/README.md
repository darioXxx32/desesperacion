# Pruebas de hardware

Validación: PASS. 64/64 corridas leídas.

Configuración exacta: `plan.json`. Equipo, versiones y hashes: `environment.json`. Ejecutadas por el operador mediante SSH. Los procesos de clientes y servidor son roles lógicos. La topología y los equipos adicionales figuran en `session.json`.

| Corrida | Accuracy | F1 macro | MiB de payload | Tiempo de fases (s) | Wall (s) | Relevos |
|---|---:|---:|---:|---:|---:|---:|
| cenfl-har-fedavg-a0.5-s11 | 0.9026 | 0.9013 | 8.876 | 7.076 | 26.333 | 0 |
| semifl-har-fedavg-round_robin-a0.5-s11 | 0.9026 | 0.9013 | 7.628 | 10.155 | 27.859 | 7 |
| semifl-har-fedavg-lottery-a0.5-s11 | 0.9026 | 0.9013 | 7.212 | 10.014 | 27.441 | 4 |
| semifl-har-fedavg-hysteresis-a0.5-s11 | 0.9026 | 0.9013 | 6.935 | 9.904 | 27.455 | 2 |
| semifl-har-fedavg-adaptive-a0.5-s11 | 0.9026 | 0.9013 | 7.628 | 9.487 | 31.479 | 7 |
| cenfl-har-fedavg-a0.5-s22 | 0.8904 | 0.8882 | 8.876 | 7.292 | 26.545 | 0 |
| semifl-har-fedavg-round_robin-a0.5-s22 | 0.8904 | 0.8882 | 7.628 | 10.257 | 28.316 | 7 |
| semifl-har-fedavg-lottery-a0.5-s22 | 0.8904 | 0.8882 | 7.628 | 10.139 | 27.901 | 7 |
| semifl-har-fedavg-hysteresis-a0.5-s22 | 0.8904 | 0.8882 | 6.935 | 9.885 | 27.493 | 2 |
| semifl-har-fedavg-adaptive-a0.5-s22 | 0.8904 | 0.8882 | 7.490 | 9.536 | 31.380 | 6 |
| cenfl-har-fedavg-a0.5-s33 | 0.8371 | 0.8220 | 8.876 | 7.147 | 26.519 | 0 |
| semifl-har-fedavg-round_robin-a0.5-s33 | 0.8371 | 0.8220 | 7.628 | 9.953 | 27.965 | 7 |
| semifl-har-fedavg-lottery-a0.5-s33 | 0.8371 | 0.8220 | 7.490 | 9.971 | 28.190 | 6 |
| semifl-har-fedavg-hysteresis-a0.5-s33 | 0.8371 | 0.8220 | 6.935 | 9.860 | 27.318 | 2 |
| semifl-har-fedavg-adaptive-a0.5-s33 | 0.8371 | 0.8220 | 7.490 | 9.453 | 31.086 | 6 |
| cenfl-har-fedavgm-a0.5-s11 | 0.8371 | 0.8195 | 8.876 | 6.992 | 26.066 | 0 |
| semifl-har-fedavgm-round_robin-a0.5-s11 | 0.8371 | 0.8195 | 8.599 | 10.361 | 28.436 | 7 |
| semifl-har-fedavgm-lottery-a0.5-s11 | 0.8371 | 0.8195 | 7.767 | 10.299 | 28.203 | 4 |
| semifl-har-fedavgm-hysteresis-a0.5-s11 | 0.8371 | 0.8195 | 7.212 | 9.942 | 27.779 | 2 |
| semifl-har-fedavgm-adaptive-a0.5-s11 | 0.8371 | 0.8195 | 8.599 | 9.868 | 32.145 | 7 |
| cenfl-har-fedavgm-a0.5-s22 | 0.8890 | 0.8880 | 8.876 | 7.629 | 26.821 | 0 |
| semifl-har-fedavgm-round_robin-a0.5-s22 | 0.8890 | 0.8880 | 8.599 | 10.417 | 28.513 | 7 |
| semifl-har-fedavgm-lottery-a0.5-s22 | 0.8890 | 0.8880 | 8.599 | 10.421 | 28.663 | 7 |
| semifl-har-fedavgm-hysteresis-a0.5-s22 | 0.8890 | 0.8880 | 7.212 | 10.240 | 27.999 | 2 |
| semifl-har-fedavgm-adaptive-a0.5-s22 | 0.8890 | 0.8880 | 8.599 | 9.904 | 32.144 | 7 |
| cenfl-har-fedavgm-a0.5-s33 | 0.8249 | 0.8071 | 8.876 | 6.996 | 26.273 | 0 |
| semifl-har-fedavgm-round_robin-a0.5-s33 | 0.8249 | 0.8071 | 8.599 | 10.281 | 28.583 | 7 |
| semifl-har-fedavgm-lottery-a0.5-s33 | 0.8249 | 0.8071 | 8.322 | 10.160 | 28.230 | 6 |
| semifl-har-fedavgm-hysteresis-a0.5-s33 | 0.8249 | 0.8071 | 7.212 | 9.945 | 27.724 | 2 |
| semifl-har-fedavgm-adaptive-a0.5-s33 | 0.8249 | 0.8071 | 8.599 | 9.696 | 32.017 | 7 |
| cenfl-har-fedadam-a0.5-s11 | 0.7967 | 0.7658 | 8.876 | 7.207 | 26.809 | 0 |
| semifl-har-fedadam-round_robin-a0.5-s11 | 0.7967 | 0.7658 | 9.570 | 10.522 | 29.065 | 7 |
| semifl-har-fedadam-lottery-a0.5-s11 | 0.7967 | 0.7658 | 8.322 | 10.278 | 28.673 | 4 |
| semifl-har-fedadam-hysteresis-a0.5-s11 | 0.7967 | 0.7658 | 7.490 | 10.259 | 28.465 | 2 |
| semifl-har-fedadam-adaptive-a0.5-s11 | 0.7967 | 0.7658 | 9.154 | 9.924 | 32.659 | 6 |
| cenfl-har-fedadam-a0.5-s22 | 0.8337 | 0.8259 | 8.876 | 7.323 | 27.051 | 0 |
| semifl-har-fedadam-round_robin-a0.5-s22 | 0.8337 | 0.8259 | 9.570 | 10.686 | 29.576 | 7 |
| semifl-har-fedadam-lottery-a0.5-s22 | 0.8337 | 0.8259 | 9.570 | 10.609 | 29.468 | 7 |
| semifl-har-fedadam-hysteresis-a0.5-s22 | 0.8337 | 0.8259 | 7.490 | 10.082 | 28.531 | 2 |
| semifl-har-fedadam-adaptive-a0.5-s22 | 0.8337 | 0.8259 | 9.570 | 10.048 | 32.992 | 7 |
| cenfl-har-fedadam-a0.5-s33 | 0.8324 | 0.8172 | 8.876 | 7.256 | 27.222 | 0 |
| semifl-har-fedadam-round_robin-a0.5-s33 | 0.8324 | 0.8172 | 9.570 | 10.468 | 29.439 | 7 |
| semifl-har-fedadam-lottery-a0.5-s33 | 0.8324 | 0.8172 | 9.154 | 10.413 | 29.328 | 6 |
| semifl-har-fedadam-hysteresis-a0.5-s33 | 0.8324 | 0.8172 | 7.490 | 10.051 | 28.485 | 2 |
| semifl-har-fedadam-adaptive-a0.5-s33 | 0.8324 | 0.8172 | 9.570 | 9.986 | 33.023 | 7 |
| cenfl-har-fedavg-a0.1-s11 | 0.8914 | 0.8918 | 8.876 | 7.801 | 27.258 | 0 |
| semifl-har-fedavg-round_robin-a0.1-s11 | 0.8914 | 0.8918 | 7.628 | 10.216 | 28.824 | 7 |
| semifl-har-fedavg-lottery-a0.1-s11 | 0.8914 | 0.8918 | 7.212 | 10.197 | 28.910 | 4 |
| semifl-har-fedavg-hysteresis-a0.1-s11 | 0.8914 | 0.8918 | 6.935 | 10.069 | 29.029 | 2 |
| semifl-har-fedavg-adaptive-a0.1-s11 | 0.8914 | 0.8918 | 7.490 | 9.689 | 32.378 | 6 |
| cenfl-har-fedavg-a10-s11 | 0.8347 | 0.8183 | 8.876 | 7.714 | 28.023 | 0 |
| semifl-har-fedavg-round_robin-a10-s11 | 0.8347 | 0.8183 | 7.628 | 10.252 | 29.455 | 7 |
| semifl-har-fedavg-lottery-a10-s11 | 0.8347 | 0.8183 | 7.212 | 10.149 | 29.038 | 4 |
| semifl-har-fedavg-hysteresis-a10-s11 | 0.8347 | 0.8183 | 6.935 | 10.452 | 29.328 | 2 |
| semifl-har-fedavg-adaptive-a10-s11 | 0.8347 | 0.8183 | 7.628 | 10.047 | 35.710 | 7 |
| traditional-har-s11 | 0.9131 | 0.9116 | 0.000 | 0.960 | 8.689 | 0 |
| traditional-har-s22 | 0.9416 | 0.9416 | 0.000 | 0.960 | 5.451 | 0 |
| traditional-har-s33 | 0.9233 | 0.9192 | 0.000 | 0.960 | 5.455 | 0 |
| fault-cenfl-har-fedavg-a0.5-s11 | 0.8921 | 0.8902 | 7.767 | 7.324 | 32.175 | 0 |
| fault-semifl-har-fedavg-round_robin-a0.5-s11 | 0.7822 | 0.7560 | 6.935 | 10.687 | 30.121 | 8 |
| fault-semifl-har-fedavg-lottery-a0.5-s11 | 0.8867 | 0.8837 | 6.241 | 10.178 | 29.528 | 3 |
| fault-semifl-har-fedavg-hysteresis-a0.5-s11 | 0.7995 | 0.7647 | 5.964 | 10.154 | 29.697 | 1 |
| fault-semifl-har-fedavg-adaptive-a0.5-s11 | 0.8629 | 0.8601 | 6.796 | 9.754 | 33.315 | 7 |
| reconnect-semifl-har-fedavg-adaptive-a0.5-s11 | 0.9026 | 0.9012 | 7.073 | 13.477 | 45.559 | 7 |

Los bytes son tensores del protocolo, excluyen inicialización, cifrado, framing, sondas y control; no son tráfico de interfaz. El tiempo de fases suma máximos por fase; no es duración de pared y omite arranque, evaluación y trabajo de intentos fallidos. `wall_seconds` mide la corrida completa. Tradicional conserva tiempos de fases modelados; no compararlos con TCP. Alpha 10 aproxima IID; no es una partición IID exacta. Una sola semilla es un piloto, no una estimación de variabilidad. CPU y RAM son del host compartido; RTT incluye procesamiento y la ventana de muestreo de 100 ms. La paridad comprueba métricas, no identidad bit a bit de pesos.
