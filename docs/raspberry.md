# Ejecutar y defender las pruebas en Raspberry Pi

El ejecutor es `python -m experiments.raspberry`. Guarda configuración, versiones,
hashes del código y datos, eventos, decisiones, CSV y comprobaciones bajo `results/real/`.
Los resultados obtenidos están en [las sesiones de hardware](../results/real/).

## Preparar el equipo

Desde la raíz de la copia del repositorio, en Raspberry Pi OS de 64 bits:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m experiments.prepare_data --dataset har
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 SEMIFL_THREADS=1
```

Para generar figuras y tablas del artículo y ejecutar la suite completa, instalar
también las dependencias de análisis que usa el repositorio:

```bash
.venv/bin/python -m pip install pandas matplotlib
.venv/bin/python -m unittest discover -s tests -t . -p 'test_*.py'
```

Instalar primero PyTorch CPU evita descargar CUDA en una Pi. HAR es la prueba
de aprendizaje de esta entrega: 561 características, seis actividades y separación
oficial de sujetos entre entrenamiento y test. Si ya se dispone del archivo
original, puede copiarse como `data/raw/har.zip`; su hash queda registrado.
No copiar particiones procesadas del prototipo: este repositorio las reconstruye
con su cargador y su semilla.

## Batería definida

```bash
.venv/bin/python -m experiments.raspberry --profile smoke --out results/real/FECHA-pi-smoke
.venv/bin/python -m experiments.raspberry --profile pi --out results/real/FECHA-pi-har
```

Cambiar FECHA por la fecha local de la sesión. Cada carpeta debe ser nueva; el
programa rechaza sobrescribir una sesión para preservar la evidencia.

| Perfil | Trabajo |
|---|---|
| `smoke` | Cinco corridas sintéticas TCP de dos rondas: CenFL y las cuatro políticas |
| `pi` | 64 corridas HAR, cuatro clientes lógicos, ocho rondas y 1200 muestras totales de entrenamiento |
| `lan` | Once corridas HAR con un cliente en otro equipo conectado al hub |

Las 64 corridas se dividen en 45 comparaciones limpias (FedAvg/FedAvgM/FedAdam,
CenFL/RR/Lotería/HR/Adaptativa, semillas 11/22/33, alpha 0.5), diez pilotos de
heterogeneidad (alpha 0.1 y 10, FedAvg, cinco variantes, semilla 11), tres
referencias tradicionales y seis casos con fallos. Los casos con fallos incluyen
caída del agregador al confirmar la ronda 3 en las cuatro políticas, caída del
servidor CenFL y regreso en ronda 5, y desconexión de c4 en ronda 3 con regreso
en ronda 5 bajo Adaptativa. En TCP local se termina y se reinicia el proceso.

Los datos de test se evalúan al finalizar. La validación se evalúa después de
cada ronda. No usar las ocho rondas y 1200 muestras para afirmar convergencia
completa ni trasladar sus resultados a Fashion-MNIST o CIFAR-10.

## Qué debe pasar

- Sin fallos: ocho commits, cuatro participantes por ronda y métricas de prueba
  iguales dentro de cada celda dataset/alpha/método/semilla (tolerancia 1e-6).
- Bytes sin fallos: CenFL `2*K*R*B`; semifl `2*(K-1)*R*B + handoffs*S`.
  `S` vale B, 2B o 3B según el método.
- Adaptativa: cada score y su ganador deben poder reconstruirse de CPU, RAM,
  RTT y el historial de elecciones y éxitos. El auditor exige mediciones.
- Caída del agregador: evento `failover`, bytes desperdiciados y continuación
  de las ocho rondas. No se debe confirmar dos veces una ronda.
- Caída del servidor: CenFL omite rondas mientras está caído. La recuperación
  puede emitir `state_lost`: no implica conservar el optimizador perdido.
- Regreso del cliente: c4 no participa en ronda 3 y vuelve a participar en 5.

La salida `validation.json` detalla cualquier condición incumplida. Se puede
reanalizar sin volver a entrenar:

```bash
.venv/bin/python -m experiments.raspberry --profile pi --out results/real/FECHA-pi-har --analyze-only
```

`runs.csv` conserva cada corrida, incluso las desfavorables. `summary.csv`
agrupa solo condiciones limpias idénticas y muestra media, desviación muestral
y n. Los fallos se inspeccionan por separado. Los pilotos con n=1 no tienen
desviación estimable.

En el equipo que tenga matplotlib, exportar figura, tabla LaTeX, ejemplo real
de score y CSV compatible con la vista Resultados del panel:

```bash
python -m experiments.hardware_assets --session results/real/FECHA-pi-har
```

La exportación exige `validation.json` aprobado. El artículo incluye la tabla
de la sesión `2026-12-09-pi4-har` cuando sus archivos están presentes. Los números
salen del CSV, no se introducen manualmente en el artículo.

## Prueba entre dos equipos

La Pi acepta conexiones al puerto del hub; el cliente de Windows sale hacia ella.
Compartir `secret.key` por el canal privado, como explica [remoto.md](remoto.md).

```bash
# Raspberry: generar la clave una vez y ejecutar la batería LAN
.venv/bin/python tools/gen_key.py
.venv/bin/python -m experiments.raspberry --profile lan --hub-port 5000 --require-remote c4 --out results/real/FECHA-pi-lan
```

En Windows, `remote.json` debe identificar `c4`, la IP actual de la Pi y la misma
clave; ejecutar `python -m semifl.remote --config remote.json` desde este repo,
con el mismo `data/raw/har.zip`. El ejecutor espera hasta 180 segundos y rechaza
comenzar una corrida si falta el remoto requerido. El hub registra sus peers.
El hub hace relay del transporte; no describir este caso como P2P directo.
La caída programada de un remoto descarta su estado; no apaga el equipo físico
ni su enlace Wi-Fi. Los otros clientes son procesos en la Pi.

## Los scores y los métodos

El score de selección del equipo es:

```text
0.30*(1-cpu/100) + 0.20*(1-ram/100) + 0.25/(1+rtt_ms/100)
+ 0.15*fiabilidad + 0.10/(1+elecciones_previas)
```

Se maximiza. Los pesos son una heurística, no un ajuste validado. La fiabilidad
es la fracción de intentos como agregador que terminaron en commit; al inicio
vale 1 por falta de historia. El prototipo anterior usaba historial de updates
válidos: esa diferencia de significado debe explicarse al defenderlo. CPU/RAM
son del host; cuatro procesos en una Pi comparten esos recursos. RTT es el de
una consulta de aplicación e incluye la ventana de muestreo de 100 ms: no es
latencia pura de red. `resources`, `terms` y `scores` quedan juntos en los eventos.

HR minimiza un coste estimado de comunicación más agregación, incorpora el
tamaño del modelo y el estado, conserva el rol dentro de un margen de 25 %,
fuerza relevo tras tres turnos y aplica dos selecciones de enfriamiento tras
fallo. Su score está en segundos estimados. No comparar numéricamente su score
con el de Adaptativa: tienen distinta escala y sentido.

FedAvg calcula la media ponderada por muestras. FedAvgM añade momento. FedAdam
usa dos momentos adaptativos. Median y geometric_median del prototipo son
otras reglas; no forman parte de esta batería y no se les atribuyen resultados.

Accuracy y F1 macro miden aprendizaje; Jain mide el reparto del rol;
AV/MiB son aportes aceptados por MiB de payload registrado. Los bytes excluyen
inicialización, framing, cifrado, sondas y control. Los segundos por fases
suman máximos, omiten arranque/evaluación y no contabilizan todo el trabajo de
intentos fallidos. Para duración observada completa usar `wall_seconds`.
La referencia tradicional mantiene tiempos de fases modelados: no mezclarlos
con los medidos de TCP. Las conclusiones de velocidad requieren repeticiones
y control de temperatura, alimentación, orden y carga externa.

## Panel y demostración

```bash
.venv/bin/python -m dashboard.server --runs results/real/FECHA-pi-har
```

El panel escucha en la Pi en `127.0.0.1:8765`. En Windows abrir un túnel:

```powershell
ssh -L 8765:127.0.0.1:8765 dario@IP_DE_LA_PI
```

Abrir `http://127.0.0.1:8765`. Para una demostración nueva, usar cuatro clientes,
HAR, TCP real, ocho rondas y 1200 muestras. Verificar primero RR, luego Adaptativa
y HR, y finalmente el fallo de agregador en ronda 3. Las sesiones guardadas
conservan los eventos para revisar lo que ocurrió aun después de apagar la Pi.
