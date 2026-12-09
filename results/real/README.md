# Pruebas en hardware

Una carpeta por sesión, con configuración, eventos, resúmenes, equipo y topología.
La fecha de las sesiones corresponde a la zona local del operador. Los tiempos
TCP son medidos; las referencias tradicionales conservan tiempos de fases
modelados y duración de pared observada.

| Sesión | Alcance |
|---|---|
| [Pi 4: arranque TCP](2026-12-09-pi4-smoke/README.md) | Datos sintéticos, servidor y clientes lógicos en la Raspberry |
| [Pi 4: UCI HAR](2026-12-09-pi4-har/README.md) | Métodos, políticas, semillas, heterogeneidad y recuperación en un solo host |
| [Pi 4 y Windows](2026-12-09-pi4-lan/README.md) | Cliente c4 en Windows, resto de roles en la Pi; Wi-Fi y relay del hub |

La [guía de reproducción](../../docs/raspberry.md) define las pruebas y sus
criterios de aceptación. Cada `validation.json` contiene su resultado; `plan.json`
fija todas las condiciones y `environment.json` conserva versiones y hashes.
Las tablas no combinan fallos con ejecuciones limpias.

La sesión principal incluye [figura comparativa](2026-12-09-pi4-har/comparison.png),
[CSV de cada corrida](2026-12-09-pi4-har/runs.csv),
[media, desviación y n](2026-12-09-pi4-har/summary.csv) y
[un score reconstruible](2026-12-09-pi4-har/score_example.json).
`hardware.json` y `health.jsonl` registran el equipo y las observaciones de
temperatura/memoria; el muestreo comenzó después de las primeras corridas.
No se controlaron alimentación, refrigeración ni orden de ejecución: estos
tiempos describen la sesión y no establecen una clasificación universal.

El [diagnóstico previo del cargador HAR](../archive/raspberry-har-unfiltered/README.md)
está archivado. No usar sus tiempos como resultados actuales. El cargador vigente
evita descomprimir señales inerciales que el modelo no utiliza.
