# Tradicional, CenFL y federado semidescentralizado

Para ejecutar las pruebas de hardware, consultar [Raspberry Pi](docs/raspberry.md).
El [mapa de lectura](docs/mapa.md) explica el recorrido por las carpetas y módulos.

Este repositorio entrena y compara tres paradigmas de aprendizaje automático sobre los mismos datos: el entrenamiento
tradicional con los datos reunidos en una sola máquina, CenFL con un servidor fijo y el federado semidescentralizado,
donde el papel de agregador rota entre los clientes. La comparación cubre tres métodos de agregación, cuatro políticas
para elegir al agregador, tres datasets, cuatro valores de alpha y tres semillas. Todo se puede lanzar desde una consola
o desde un panel local que muestra las rondas en vivo.

La idea que ordena el proyecto es simple: sin fallos, la política no cambia la calidad del modelo. Cambia quién agrega,
cuántos bytes se mueven, cuánto se tarda y cómo se reparte el papel. Por eso los resultados se leen en dos planos:
calidad (precisión y F1 macro) y coste (bytes, segundos, traspasos, aportes válidos por MiB y reparto del rol).

Antes de cambiar algo, lean [`AGENTS.md`](AGENTS.md): dice dónde va cada cosa, cómo se integran los aportes y qué
comprobar antes de subir. Vale para las personas y para sus agentes de código.

## Qué compara

| Eje | Valores |
|---|---|
| Paradigmas | Tradicional, CenFL (servidor fijo), semidescentralizado (el agregador es un cliente y el rol rota) |
| Métodos de agregación | FedAvg, FedAvgM, FedAdam |
| Políticas de selección | Round-Robin, Lotería, Score adaptativo, HR (histéresis con relevo) |
| Datasets | Fashion-MNIST, CIFAR-10, UCI HAR |
| Alpha de Dirichlet | 10, 1, 0.5, 0.1 |
| Semillas | 11, 22, 33 |

Las corridas federadas usan 4 clientes y 20 rondas. Cada dataset conserva su modelo: una CNN para las imágenes y un
MLP para HAR. La partición de los datos se genera con Dirichlet y la misma semilla para todas las variantes de una
celda, de modo que las comparaciones sean justas.

La cuadrícula completa tiene 549 corridas: 3 datasets x 4 alphas x 3 métodos x (CenFL + 4 políticas) x 3 semillas,
más 9 corridas tradicionales. El perfil `preliminary` reduce el trabajo a 309 corridas y el perfil `smoke` a 10 corridas
sintéticas para comprobar que todo arranca.

El score adaptativo es el método de puntuación del equipo: elige al cliente con más CPU y RAM libres, mejor latencia,
mejor historial como agregador y menos turnos previos, con pesos 0.30, 0.20, 0.25, 0.15 y 0.10. En TCP real cada nodo
mide su CPU y RAM con `psutil` y la latencia es el tiempo de ida y vuelta de esa consulta; en simulación la carga es
modelada a partir de la velocidad de cada cliente. Junto a él se reporta la métrica del equipo, aportes válidos por MiB
(AV/MiB): actualizaciones aceptadas multiplicadas por 2^20 y divididas por los bytes totales de la corrida.

## Instalar en Windows

Se usa Python 3.12 y un entorno virtual dentro del repositorio.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt matplotlib pandas
pip install torch --index-url https://download.pytorch.org/whl/cpu
```

La última línea apunta al índice de CPU de PyTorch, que es suficiente y pesa menos. Si PowerShell bloquea la
activación por la política de ejecución, use `.venv\Scripts\python` en lugar de `python` en los comandos siguientes.

## Descargar los datos

```powershell
python -m experiments.prepare_data
```

El comando descarga a `data/raw/` los archivos que falten: Fashion-MNIST (unos 30 MB), CIFAR-10 (unos 163 MB) y UCI
HAR (unos 58 MB). Para cada archivo imprime el origen, el tamaño y su SHA-256. También se puede pedir un dataset
concreto con `--dataset fashion`, `--dataset cifar10` o `--dataset har`.

## El panel

```powershell
python -m dashboard.server
```

Abra `http://127.0.0.1:8765`. El panel escucha solo en loopback y atiende una ejecución cada vez; las demás quedan en
cola. Tiene tres vistas:

- **En vivo**: el gráfico de relevo con una calle por nodo, las curvas de validación (exactitud, F1 macro y pérdida),
  bytes y tiempo por ronda, la lista de puntajes de la política con el motivo de la elección, los nodos con su botón
  de conexión, el registro de eventos y el botón de detener. El tamaño del escalón del relevo es el estado que se mueve.
- **Configurar**: todos los campos de la ejecución, presets, un barrido con selección múltiple que indica cuántas
  corridas encola (máximo 50), la vista previa de la partición y los fallos programados. Los tres parámetros de HR
  están aquí: margen, turnos máximos y enfriamiento.
- **Resultados**: tabla filtrable de media ± desviación típica, gráficos de F1 macro frente a alpha, comunicación,
  reparto del rol (Jain) y carga, y comparación de hasta cuatro corridas anteriores. Esta vista lee `results/`, no
  las corridas sueltas de `runs/`; hay que ejecutar `experiments.analyze` antes.

Hay dos entornos. **Simulado** usa la red modelada del proyecto: ancho de banda y tiempos deterministas para una
semilla, sin procesos hijos, y marca los tiempos como modelados. **TCP real** arranca un proceso por nodo en loopback,
cifra las conexiones con Fernet y mueve los pesos de nodo a nodo, sin que el panel haga de intermediario en una ronda.
Los tiempos son medidos. En TCP, desconectar un nodo termina su proceso; en simulado solo lo marca como caído. Los
eventos y las vistas son los mismos.

## Una corrida por consola

```powershell
python -m semifl.runner --set dataset=har --set method=fedadam --set policy=hysteresis --set alpha=0.1 --run-id har-fedadam-hr
```

La corrida escribe `runs/har-fedadam-hr/` con `config.json`, `events.jsonl`, `rounds.csv` y `summary.json`, y al
terminar imprime el resumen en la consola. `--set` acepta valores JSON; los textos se escriben sin comillas. Si se
omite `--run-id`, se genera un identificador con la fecha.

## Reproducir los experimentos

El orden natural es lanzar la rejilla, analizarla y después ejecutar los dos experimentos específicos.

```powershell
python -m experiments.grid --profile full --jobs 3
python -m experiments.analyze
python -m experiments.hr_sweep
python -m experiments.faults
```

`experiments.grid` ejecuta una corrida por configuración en un subproceso, con un hilo de PyTorch por worker. Es
reanudable: si se interrumpe, al volver a lanzarlo se saltan las configuraciones cuyo `summary.json` ya está completo.
`--jobs 3` es un punto de partida razonable en un portátil; con más workers el equipo compite por CPU y la ganancia se
estanca.

`experiments.analyze` lee `results/raw/` y escribe en `results/`:

- `summary.md`: tablas en español con media, desviación típica muestral y n por celda.
- `summary.csv` y `runs.csv`: los mismos datos en formato largo y una fila por corrida.
- `paired.csv`: diferencias pareadas de HR contra Round-Robin y Lotería, semilla a semilla.
- `quality_vs_alpha.png`, `curves.png`, `payload.png`, `time_per_policy.png`, `jain.png` y `partitions.png`.

Las corridas que falten no rompen el análisis: se listan como omitidas y las celdas con menos de tres semillas se
marcan. `experiments.hr_sweep` barre el margen en `{0, 0.25, 1}` y los turnos en `{1, 3, 10}` con semillas de ajuste
101, 202 y 303, separadas de las semillas del examen; escribe `results/hr_sweep.csv` y `results/hr_sweep.png`.
`experiments.faults` ejecuta 18 corridas en el entorno simulado: Fashion-MNIST, alpha 0.5, FedAvg y FedAdam, las tres
políticas y las semillas 11, 22 y 33. El cliente c1 cae en la ronda 5, en la fase de agregación, y vuelve en la ronda 9;
escribe `results/faults.csv` y `results/faults.md`.

## Pruebas

```powershell
python -m unittest discover -s tests -t .
node --test tests/web/*.test.mjs
```

Las pruebas de Python no descargan datos: usan archivos temporales o sintéticos y, como mucho, loopback. Las de web
comprueban las piezas puras del panel y no necesitan un navegador. Para la segunda línea hace falta Node.js.

## Mapa del repositorio

| Ruta | Contenido |
|---|---|
| `contracts/` | Los contratos que fijan el comportamiento del sistema y de esta entrega |
| `semifl/types.py` | Interfaces compartidas: configuración, estados, eventos y métricas |
| `semifl/data.py` | Carga de datasets, división train/validación/test y partición Dirichlet |
| `semifl/aggregators.py` | FedAvg, FedAvgM y FedAdam |
| `semifl/policies.py` | Round-Robin, Lotería, score adaptativo y HR |
| `semifl/resources.py` | CPU y RAM del equipo para el score adaptativo |
| `semifl/models.py`, `semifl/training.py` | Modelos, inicialización, entrenamiento local y evaluación |
| `semifl/network.py`, `semifl/node.py`, `semifl/engine.py` | Red simulada, nodos y motor de rondas con fallos |
| `semifl/tcp.py` | Nodos reales por TCP cifrado y clúster local |
| `semifl/runner.py` | De una configuración a una carpeta de resultados |
| `experiments/` | Descarga de datos, rejilla, análisis, barrido de HR y fallos programados |
| `dashboard/` | Servidor del panel y vistas en HTML, CSS y JavaScript sin dependencias externas |
| `common/` | Protocolo y CNN que se reutilizan del sistema CenFL de la materia |
| `tests/` | Pruebas de Python y de las piezas web |
| `data/` | Archivos crudos y metadatos de las particiones |
| `runs/` | Una carpeta por corrida, con eventos y resumen |
| `results/` | Salida de `experiments.analyze` y de los experimentos específicos; `results/real/` guarda las pruebas en máquinas reales |
| `paper/` | El artículo y sus fuentes |
| `tools/` | Utilidades de apoyo, como la generación de claves |

## El artículo

El artículo vive en `paper/`: `article.tex` usa la plantilla MDPI de Engineering Proceedings (carpeta
`paper/Definitions/`) y `article.pdf` es la versión compilada. Las tablas (`paper/tables/`) y las cifras del texto
(`paper/numbers.tex`) salen de los CSV de `results/`; nada se copia a mano. Antes de entregar, cambien los nombres
`Author One`... `Author Four` y el correo de correspondencia por los del equipo.

Para regenerarlo después de una nueva corrida:

```powershell
python paper/make_assets.py --results results --out paper
Copy-Item results/*.png paper/figures/
cd paper; pdflatex article.tex; pdflatex article.tex
```

Hace falta una distribución de LaTeX (MiKTeX o TeX Live) con TikZ. Los contratos de `contracts/` siguen siendo la
referencia exacta del comportamiento del código; el artículo explica las decisiones y los resultados.

Lo que muestran los resultados, en pocas líneas:

- La política no cambia la precisión: para la misma semilla, método y alpha, CenFL, Round-Robin, Lotería y HR dan el
  mismo modelo.
- La heterogeneidad sí: de alpha 10 a alpha 0.1 se pierden entre 2 y 10 puntos según el dataset. Ningún método de
  agregación gana en los tres datasets.
- HR es la política semidescentralizada más barata en todos los casos (por ejemplo, CIFAR-10 con FedAdam a alpha 0.5:
  122.6 s frente a 207.3 s de Round-Robin), a cambio de un reparto del rol menos parejo (Jain 0.48 frente a 1.00).
- CenFL es el más rápido porque su servidor se modela con un enlace de 100 Mbps.

## Cómo leer los resultados

Empiece por `results/summary.md`: cada fila es una celda (dataset, paradigma, política, método y alpha) y una métrica,
con media, desviación típica y número de semillas. Después mire `results/paired.csv` para las diferencias
pareadas de HR contra las dos políticas base, y las figuras para la forma de las curvas y el reparto del rol.

Hay una regla que evita muchas confusiones: sin fallos, CenFL y las cuatro políticas de semifl producen los mismos pesos
para la misma configuración. La calidad debe coincidir; las diferencias que importan entre políticas son bytes,
tiempo, traspasos y Jain. `results/faults.md` es el sitio para mirar qué pasa cuando algo se cae, y
`results/hr_sweep.png` para el compromiso entre reparto del rol y tiempo de comunicación.

Para que cada integrante del equipo ponga su computadora como un cliente (en casa con Tailscale o en la misma red de la universidad), siga [docs/remoto.md](docs/remoto.md).

La guía de conceptos, con ejemplos numéricos, está en [docs/conceptos.md](docs/conceptos.md). El guion de la
demostración en vivo está en [docs/demo.md](docs/demo.md).
