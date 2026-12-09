# Pruebas de hardware

Validación: PASS. 5/5 corridas leídas.

Configuración exacta: `plan.json`. Equipo, versiones y hashes: `environment.json`. Ejecutadas por el operador mediante SSH. Los procesos de clientes y servidor son roles lógicos. La topología y los equipos adicionales figuran en `session.json`.

| Corrida | Accuracy | F1 macro | MiB de payload | Tiempo de fases (s) | Wall (s) | Relevos |
|---|---:|---:|---:|---:|---:|---:|
| cenfl-synthetic-fedavg-a0.5-s11 | 0.6600 | 0.6286 | 0.340 | 5.788 | 15.431 | 0 |
| semifl-synthetic-fedavg-round_robin-a0.5-s11 | 0.6600 | 0.6286 | 0.276 | 8.454 | 15.921 | 1 |
| semifl-synthetic-fedavg-lottery-a0.5-s11 | 0.6600 | 0.6286 | 0.255 | 8.420 | 15.847 | 0 |
| semifl-synthetic-fedavg-hysteresis-a0.5-s11 | 0.6600 | 0.6286 | 0.255 | 8.489 | 15.819 | 0 |
| semifl-synthetic-fedavg-adaptive-a0.5-s11 | 0.6600 | 0.6286 | 0.276 | 7.991 | 17.006 | 1 |

Los bytes son tensores del protocolo, excluyen inicialización, cifrado, framing, sondas y control; no son tráfico de interfaz. El tiempo de fases suma máximos por fase; no es duración de pared y omite arranque, evaluación y trabajo de intentos fallidos. `wall_seconds` mide la corrida completa. Tradicional conserva tiempos de fases modelados; no compararlos con TCP. Alpha 10 aproxima IID; no es una partición IID exacta. Una sola semilla es un piloto, no una estimación de variabilidad. CPU y RAM son del host compartido; RTT incluye procesamiento y la ventana de muestreo de 100 ms. La paridad comprueba métricas, no identidad bit a bit de pesos.
