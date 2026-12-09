# Mapa de lectura del proyecto

Este es el repositorio final. `Federated_IID_vs_nonIID` es el prototipo anterior:
sirve como referencia de ideas y datos originales; sus configuraciones, modelos
y métricas no deben mezclarse automáticamente con los de este sistema.

| Carpeta | Función y recorrido |
|---|---|
| `semifl/` | Biblioteca ejecutable: `types` fija interfaces; `data` carga, normaliza y particiona; `models` y `training` entrenan y evalúan; `aggregators` actualiza el modelo; `policies` elige el agregador; `node` conserva estado y updates; `engine` conduce rondas y recuperación; `network` modela tiempos; `tcp` ejecuta procesos reales; `hub` y `remote` conectan otros equipos; `runner` registra cada corrida; `resources` mide CPU/RAM |
| `experiments/` | `prepare_data` descarga; `grid` construye comparaciones; `analyze` agrega resultados; `faults` y `hr_sweep` estudian fallos e histéresis modelados; `raspberry` valida hardware y decisiones medibles |
| `dashboard/` | Un único servidor HTTP con cola y SSE; módulos web de configuración, barridos, estado, en vivo, resultados, gráficos, etiquetas y formato; CSS y HTML sin compilación |
| `common/`, `tools/` | CNN y protocolo heredados; framing, JSON, arrays float32, compresión y Fernet; generación de claves. Se reutilizan sin modificar |
| `contracts/` | Contratos del sistema y de HR; consultar el contrato principal para la política adaptativa añadida posteriormente |
| `tests/` | Unitarias e integración de datos, aprendizaje, algoritmos, motor, TCP/hub, runner, experimentos, panel y artículo; `web/` comprueba funciones puras del navegador |
| `data/` | Datos crudos locales y metadatos de particiones. No versionar datasets ni shards |
| `runs/` | Espacio local de corridas; configuración, eventos JSONL, CSV por ronda, resumen y logs de nodos |
| `results/` | Rejilla, sensibilidad y fallos modelados; tablas y figuras. `real/` separa sesiones medidas y sus topologías |
| `paper/` | Fuente LaTeX, plantilla MDPI, PDF, tablas/figuras y macros generadas desde CSV |
| `docs/` | Conceptos, guion de demo, red remota y pruebas en Raspberry |

El flujo es: configuración → cargador/partición → nodos → selección y traspaso
→ entrenamiento local → agregación → validación → resumen y test final.
Un traspaso copia modelo y optimizador; no cambia la regla de aprendizaje.
Los fallos pueden cambiar participantes y perder estado, por lo que las corridas
con fallos no se usan para exigir paridad con una corrida limpia.

En modo simulado los nodos entrenan modelos, pero los costes de red/cómputo son
modelados. En TCP los clientes son procesos que transfieren pesos y reportan
tiempos. En un único host son clientes lógicos, no equipos independientes.
Con hub, el transporte entre equipos pasa por un relay.

Del prototipo se conserva la fórmula del score y el enfoque de registrar las
decisiones. El sistema final ya los había incorporado, con un historial de
fiabilidad distinto. Para esta validación se aprovecha además el archivo
original de UCI HAR; las particiones se crean de nuevo con el código final.
