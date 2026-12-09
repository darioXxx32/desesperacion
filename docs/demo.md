# Guion de la demostración

Demostración en vivo para la defensa. La idea es mostrar el panel, lanzar una corrida TCP real con HR, provocar dos
caídas, reconectar y comparar políticas. Duración orientativa: 15 a 20 minutos, con margen para preguntas.

## Antes de empezar

- Tener el entorno instalado y los datos descargados: `python -m experiments.prepare_data`.
- Tener `results/` generado con `python -m experiments.analyze` si se va a abrir la pestaña **Resultados**. Esa vista
  lee `results/summary.csv`; no lee las corridas sueltas de `runs/`.
- Cerrar programas que consuman CPU y dejar el navegador a 1280 px de ancho, con zoom al 100 %.
- Comprobar que el puerto 8765 está libre. Si no, el panel acepta `--port 8766`.
- No hace falta reiniciar el panel entre corridas: la cola es FIFO y cada corrida conserva su carpeta en `runs/`.

## Roles

| Rol | Qué hace durante la demo |
|---|---|
| Presentador | Maneja el teclado y el ratón, abre las vistas, lanza las corridas y lleva el hilo de la explicación. |
| Nodo 1 | Sigue la calle de c1 en el relevo. Avisa si el rol sale de c1 y comprueba que la primera ronda instala la versión 0. |
| Nodo 2 | Sigue las curvas de exactitud y F1 macro. Compara la forma de la curva con la referencia tradicional. |
| Nodo 3 | Sigue bytes, tiempo y la lista de costes. Señala el tamaño del escalón en cada traspaso. |
| Nodo 4 | Sigue el registro de eventos y los botones de conexión. Cronometra las caídas y las vueltas. |

Los nodos 1 a 4 son puestos de observación, no personas concretas. Si falta alguien, el presentador puede cubrir dos
puestos sin cambiar el guion.

## 1. Abrir el panel (1 minuto)

```powershell
python -m dashboard.server
```

Abra `http://127.0.0.1:8765`. Lo primero que debe verse es **Servidor conectado**. Si aparece **Sin conexión con el
servidor**, el proceso del panel no está corriendo o el puerto es otro.

Señale las tres vistas y qué hace cada una:

- **En vivo** muestra una corrida: relevo, curvas, costes, nodos y eventos.
- **Configurar** define la corrida o el barrido y permite programar fallos.
- **Resultados** lee los agregados de `results/` y compara corridas.

Tiempo esperado: 2 a 5 segundos hasta que el panel responde.

## 2. Preparar la corrida TCP real con HR (2 minutos)

En **Configurar**, elija el preset **TCP real**. Debe quedar así:

| Campo | Valor |
|---|---|
| Datos | UCI HAR |
| Paradigma | Semidescentralizado |
| Agregación | FedAvg |
| Selección del agregador | HR (histéresis con relevo) |
| Clientes | 4 |
| Rondas | 10 |
| Alpha | 0.5 |
| Semilla | 11 |
| Entorno | TCP real |

Compruebe los tres parámetros de HR: margen 0.25, turnos máximos 3 y enfriamiento 2. Explique en una frase qué hace
cada uno: el margen tolera que el agregador actual sea algo más caro, los turnos fuerzan el relevo y el enfriamiento
aparta temporalmente al que falla.

Si sus compañeros se van a conectar desde sus equipos, arranque el panel con `--hub-port 5000` y siga [remoto.md](remoto.md): la nota bajo *Entorno* debe listar `c2, c3, c4`.

Pulse **Iniciar**. En TCP real el panel arranca un proceso por nodo en loopback, cifra las conexiones y deja que los
pesos viajen de nodo a nodo. El panel no retransmite los pesos en una ronda. El arranque de los cuatro procesos suele
tardar entre 5 y 15 segundos; hasta entonces la corrida puede aparecer en cola.

Si quiere una caída garantizada, programe antes de empezar un fallo en la ronda 3, nodo `aggregator`, acción caída,
fase al agregar. Si prefiere hacerlo a mano, siga el paso 4.

## 3. Qué señalar en En vivo (3 minutos)

Cuando empiecen las rondas, vaya en este orden:

1. **El relevo.** Hay una calle por nodo y el tiempo avanza de izquierda a derecha. La línea que cambia de calle es el
   traspaso del rol; el escalón indica cuántos bytes se movieron. En la ronda 1 se instala la versión 0 en todos los
   elegibles y eso no cuenta como traspaso.
2. **Las curvas.** Exactitud de validación, F1 macro y pérdida. La prueba se evalúa una sola vez, al final; no use la
   curva de validación como si fuera la de prueba.
3. **Bytes y tiempo.** El panel separa descarga, subida, estado y bytes desperdiciados. El tiempo total incluye
   entrenamiento y agregación; el de comunicación no.
4. **Los costes de la política.** La lista muestra el coste estimado en segundos y el motivo de la elección. Menor es
   mejor. Si el agregador se queda, el motivo habla del margen o del turno; si cambia, puede hablar de relevo o de
   enfriamiento.
5. **Los nodos y el registro.** Cada nodo tiene su botón de conexión. El registro conserva los eventos: selección,
   traspaso, actualización, commit, caída, vuelta y fallo.

Nodo 1 confirma que c1 recibe la versión 0 y que el rol no salta sin motivo. Nodo 2 comenta la forma de la curva. Nodo
3 señala el tamaño del escalón y el reparto de bytes. Nodo 4 lee el registro en voz alta cuando haya un evento.

Frase para la defensa: la política no cambia el modelo, cambia el camino. Sin fallos, la calidad debe coincidir entre
políticas; lo que cambia es quién agrega, cuánto se mueve y cuánto se tarda.

## 4. Desconectar el agregador (2 minutos)

Cuando el relevo esté en la ronda 3 o 4, mire qué calle tiene la marca de agregador y pulse **Desconectar** en ese
nodo. En TCP real eso termina su proceso. La petición se aplica en el siguiente punto seguro, así que puede tardar
una fracción de ronda.

Lo que debe ocurrir:

- El nodo cae y se registra `client_down`.
- Si la caída lo alcanza en el traspaso, en el entrenamiento o en el commit, se emite `failover`. HR recibe el fallo,
  le pone un enfriamiento de 2 selecciones y el motor elige otro agregador.
- La ronda se repite con el nuevo agregador. Los bytes ya enviados quedan contados como desperdiciados.
- La versión se confirma una sola vez y las versiones siguen siendo consecutivas.
- El nodo anterior conserva una copia del estado confirmado, así que el nuevo agregador puede recibirlo de un nodo
  vivo. Si ninguno lo tuviera, aparecería `state_lost`; en este caso normal no debería aparecer.

Nodo 4 lee el evento `failover` y el motivo de la nueva selección. Nodo 3 señala los bytes desperdiciados. Nodo 1
comprueba que el rol no volvió al nodo caído: el enfriamiento lo impide durante dos selecciones.

Si la corrida va demasiado rápida, repita la demostración con el fallo programado del paso 2. El efecto es el mismo y
no depende de acertar con el ratón.

## 5. Desconectar un cliente y reconectar (2 minutos)

En la ronda 6, elija un nodo conectado que no tenga la marca de agregador y pulse **Desconectar**. Lo que debe ocurrir:

- Se registra `client_down`. Si el nodo estaba entrenando, se registra también `client_lost` y su actualización no se
  usa; la ronda sigue con los demás.
- El commit usa exactamente a los participantes que quedan. No se inventa una actualización para el nodo caído.
- La calidad puede moverse un poco esa ronda, porque se entrenó con menos datos; no es un fallo del motor.

Espere entre 10 y 30 segundos, una o dos rondas, y pulse **Conectar** en el mismo nodo. El proceso vuelve a arrancar y
responde al ping; se registra `client_up`. El nodo conserva su estado anterior, pero el motor no lo usa como si fuera
la versión actual: antes de entrenar recibe la versión vigente. Si el nodo había quedado en enfriamiento por haber
sido agregador, HR puede tardar dos selecciones en volver a elegirlo.

Contraste con CenFL: allí el servidor es fijo; si se cae, las rondas se omiten hasta que vuelve. En semifl el rol se
mueve y la corrida sigue. Esa es la diferencia práctica que hay que destacar.

## 6. Cambiar de política y comparar (3 minutos)

Cuando termine la corrida con fallos, lance dos corridas limpias para comparar. Use el entorno **Simulado** para que
sean rápidas y no mezclen fallos con la comparación:

| Campo | Corrida A | Corrida B |
|---|---|---|
| Datos | UCI HAR | UCI HAR |
| Paradigma | Semidescentralizado | Semidescentralizado |
| Agregación | FedAvg | FedAvg |
| Política | HR | Round-Robin |
| Clientes | 4 | 4 |
| Rondas | 10 | 10 |
| Alpha | 0.5 | 0.5 |
| Semilla | 11 | 11 |
| Fallos | Ninguno | Ninguno |
| Entorno | Simulado | Simulado |

Puede lanzarlas de una en una o usar el barrido de **Configurar** con las dos políticas seleccionadas. En simulado,
cada corrida tarda del orden de 30 a 90 segundos en un portátil normal.

Mientras se ejecutan, señale que las dos parten del mismo modelo, los mismos datos y la misma semilla. Al terminar,
compárelas en **En vivo** o en **Resultados**:

- La exactitud y el F1 deben coincidir, porque no hay fallos y la regla de agregación es la misma.
- Cambian los traspasos, los bytes, el tiempo y el Jain. HR puede quedarse más rondas en el mismo agregador; Round-Robin
  reparte los turnos de forma más regular. Lotería reparte en expectativa, pero con más varianza.
- No compare los segundos de una corrida TCP con los de una simulada. Son escalas distintas.
- No compare la corrida con fallos contra las limpias para sacar conclusiones de calidad. Cambie una cosa a la vez.

Frase para la defensa: con las mismas condiciones, la política no mejora la precisión; mejora o empeora el coste y el
reparto del rol. Esa es la pregunta que responde el proyecto.

## 7. Resultados (2 minutos)

Abra **Resultados**. Si `results/` está preparado, filtre por dataset UCI HAR, alpha 0.5 y método FedAvg. Muestre:

- La tabla de media ± desviación típica, con la columna `n`. Una celda con `n < 3` está marcada y no permite una sd
  estable.
- Las figuras de F1 macro frente a alpha, comunicación y Jain. La referencia tradicional aparece como línea de puntos.
- La comparación de hasta cuatro corridas. Añada HR y Round-Robin y mire la diferencia de bytes, tiempo y traspasos.
- La carga separada en modelo y traspaso del rol. Es la forma más directa de ver por qué el estado de FedAdam pesa
  más que el de FedAvg.

Si no hay resultados, abra `results/summary.md` como respaldo. Si la tabla está vacía, ejecute
`python -m experiments.analyze` y recargue.

## 8. Cierre (1 minuto)

Recapitule tres ideas:

1. El agregador es un rol, no un servidor permanente. La política decide quién lo ocupa.
2. El estado del optimizador forma parte del modelo entrenado. FedAdam mueve el triple de estado que FedAvg, y por eso
   el tamaño importa en cada traspaso.
3. Los fallos no se esconden: hay failover, enfriamiento, bytes desperdiciados y, si no queda estado, un `state_lost`
   visible.

Si sobra tiempo, abra `results/faults.md` y lea una fila de FedAdam con HR. Es el resumen de lo que se acaba de ver.

## Tiempos esperados

| Momento | Tiempo orientativo |
|---|---|
| Arranque del panel | 2 a 5 s |
| Arranque de los 4 procesos TCP | 5 a 15 s |
| 10 rondas TCP | 1 a 3 min |
| Cada corrida simulada de comparación | 30 a 90 s |
| Demo completa con preguntas | 15 a 20 min |

Los tiempos de TCP son medidos y dependen de la máquina. Los de simulado son modelados y dependen de la semilla. No
prometa un número exacto: dé el orden de magnitud y siga el reloj del panel.

## Problemas frecuentes

- **El puerto 8765 está ocupado.** Use `python -m dashboard.server --port 8766` y abra la URL con ese puerto.
- **«Datos no disponibles».** Falta el archivo crudo. Ejecute `python -m experiments.prepare_data` y recargue.
- **La corrida TCP no arranca o queda en cola.** Mire la consola del panel. Suele ser un puerto ocupado, un firewall o
  un proceso hijo que no respondió. Cierre el panel, compruebe que no queden nodos sueltos y vuelva a intentarlo.
- **«Sin conexión con el servidor» en el navegador.** El proceso del panel se cerró. Las corridas ya escritas siguen
  en `runs/`; reinicie el panel y vuelva a abrirlas.
- **Resultados está vacío.** Falta `results/summary.csv`. Ejecute `python -m experiments.analyze`; si no hay
  `results/raw/`, lance antes una rejilla o use una carpeta de resultados ya preparada.
- **Un nodo no reconecta.** Espere unos segundos y pulse **Conectar** otra vez. Si el proceso no vuelve, detenga la
  corrida y revise la consola del panel.
- **La caída del agregador tarda en surtir efecto.** La petición se aplica en el siguiente punto seguro; el panel puede
  tardar una fracción de ronda. No pulse varias veces.
- **El tiempo no coincide con lo esperado.** En TCP es tiempo medido y depende de la CPU; en simulado es modelado. No
  mezcle las dos escalas en la misma comparación.
- **Se desconectaron todos los nodos.** No queda nadie para agregar y la ronda se omite. Reconecte al menos uno antes
  de seguir.
- **Aparece `state_lost`.** Ningún nodo vivo tenía la versión confirmada. El modelo continúa desde la versión más nueva
  con momentos reiniciados; explíquelo como una recuperación visible, no como un reinicio silencioso.
