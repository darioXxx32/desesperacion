# Pruebas de hardware

Validación: PASS. 11/11 corridas leídas.

Configuración exacta: `plan.json`. Equipo, versiones y hashes: `environment.json`. Ejecutadas por el operador mediante SSH. Los procesos de clientes y servidor son roles lógicos. La topología y los equipos adicionales figuran en `session.json`.

| Corrida | Accuracy | F1 macro | MiB de payload | Tiempo de fases (s) | Wall (s) | Relevos |
|---|---:|---:|---:|---:|---:|---:|
| cenfl-har-fedavg-a0.5-s11 | 0.9026 | 0.9013 | 8.876 | 8.739 | 31.334 | 0 |
| semifl-har-fedavg-round_robin-a0.5-s11 | 0.9026 | 0.9013 | 7.628 | 11.503 | 30.373 | 7 |
| semifl-har-fedavg-lottery-a0.5-s11 | 0.9026 | 0.9013 | 7.212 | 11.084 | 28.989 | 4 |
| semifl-har-fedavg-hysteresis-a0.5-s11 | 0.9026 | 0.9013 | 6.935 | 11.665 | 29.153 | 2 |
| semifl-har-fedavg-adaptive-a0.5-s11 | 0.9026 | 0.9013 | 7.490 | 11.228 | 32.433 | 6 |
| fault-cenfl-har-fedavg-a0.5-s11 | 0.8921 | 0.8902 | 7.767 | 8.969 | 33.911 | 0 |
| fault-semifl-har-fedavg-round_robin-a0.5-s11 | 0.7822 | 0.7560 | 6.935 | 14.633 | 33.999 | 8 |
| fault-semifl-har-fedavg-lottery-a0.5-s11 | 0.8867 | 0.8837 | 6.241 | 16.592 | 34.666 | 3 |
| fault-semifl-har-fedavg-hysteresis-a0.5-s11 | 0.7995 | 0.7647 | 5.964 | 11.707 | 29.386 | 1 |
| fault-semifl-har-fedavg-adaptive-a0.5-s11 | 0.7995 | 0.7647 | 6.380 | 12.292 | 35.077 | 4 |
| reconnect-semifl-har-fedavg-adaptive-a0.5-s11 | 0.9026 | 0.9012 | 7.073 | 10.229 | 33.435 | 7 |

Los bytes son tensores del protocolo, excluyen inicialización, cifrado, framing, sondas y control; no son tráfico de interfaz. El tiempo de fases suma máximos por fase; no es duración de pared y omite arranque, evaluación y trabajo de intentos fallidos. `wall_seconds` mide la corrida completa. Tradicional conserva tiempos de fases modelados; no compararlos con TCP. Alpha 10 aproxima IID; no es una partición IID exacta. Una sola semilla es un piloto, no una estimación de variabilidad. CPU y RAM son del host compartido; RTT incluye procesamiento y la ventana de muestreo de 100 ms. La paridad comprueba métricas, no identidad bit a bit de pesos.
