# Conceptos

Esta guía explica las ideas que hay detrás del repositorio con ejemplos pequeños. Está pensada para quien va a
ejecutar los experimentos o defender el trabajo, no para quien busca una revisión exhaustiva de la literatura. Al
final hay una lista de artículos reales para profundizar.

## 1. Tres formas de entrenar

**Tradicional.** Todos los datos están en una sola máquina. Se entrenan `rounds * local_epochs` épocas sobre el
conjunto completo y no hay comunicación entre nodos. No hay agregador, ni traspasos, ni índice de Jain. Es la
referencia de calidad y de velocidad de convergencia.

**CenFL.** Los clientes tienen los datos y un servidor fijo recibe sus actualizaciones y las agrega. El servidor no
tiene datos: solo mantiene el modelo global. El rol no cambia nunca, así que no hay política de selección ni
traspasos. En cada ronda, cada cliente descarga el modelo y sube su actualización; con `K` clientes, `R` rondas y `B`
bytes de modelo, se mueven `2 * K * R * B` bytes.

**Semidescentralizado.** No hay servidor permanente. En cada ronda uno de los clientes hace de agregador, y el rol
puede rotar. El agregador recibe el modelo y el estado del optimizador del anterior, entrena con sus propios datos y
agrega las actualizaciones de todos, incluida la suya. Con `K` clientes y `h` traspasos después de la primera ronda se
mueven `2 * (K - 1) * R * B + h * S` bytes, donde `S` es el tamaño del estado. Se llama semidescentralizado y no
descentralizado puro porque en cada ronda alguien ocupa el centro; lo que no hay es un centro fijo.

La comparación es justa: con el mismo dataset, alpha, semilla y método, CenFL y las cuatro políticas de semifl producen
los mismos pesos cuando no hay fallos. La política decide quién agrega, no qué regla se aplica. Por eso, sin fallos,
la precisión y el F1 deben coincidir; las diferencias aparecen en bytes, tiempo, traspasos y reparto del rol.

## 2. Qué es una ronda

Una ronda es el ciclo completo que produce una versión nueva del modelo. En semifl sigue estos pasos:

1. Se aplican los fallos programados.
2. Se hace ping a los clientes; los que responden son los elegibles.
3. La política elige al agregador entre los elegibles.
4. Si el agregador cambió, hay un traspaso: el nuevo recibe el modelo y el estado del optimizador. En la ronda 1 se
   instala la versión 0 en todos los elegibles; esos bytes se cuentan como inicialización y no entran en los totales.
5. Cada cliente elegible entrena localmente desde el modelo del agregador, con sus datos, sus épocas locales y su
   tamaño de lote.
6. El agregador combina las actualizaciones y confirma una versión nueva.
7. Se evalúa el modelo en validación.

Una ronda exitosa produce exactamente una versión. Si un cliente se pierde mientras entrena, se emite `client_lost`,
se omite su actualización y la ronda sigue con los demás. Si no queda nadie, la ronda se omite. Si el agregador falla
antes de confirmar, se emite `failover`, se elige otro y se repite el entrenamiento de esa ronda; los bytes ya enviados
quedan contados como desperdiciados. El commit usa exactamente a los participantes de esa ronda.

En el modo tradicional, una ronda equivale a `local_epochs` épocas sobre los datos reunidos. No hay selección,
traspaso ni commit por red; el ciclo es solo entrenamiento y evaluación.

## 3. FedAvg

FedAvg promedia las actualizaciones con el peso de cada cliente:

```text
d = sum_k (n_k / N) * delta_k
w_new = w + d
```

`n_k` es el número de muestras del cliente `k`, `N` la suma de todas y `delta_k` la diferencia entre el modelo que
entrenó y el que recibió. El resultado es equivalente a promediar los modelos entrenados con esos mismos pesos. El
agregador no necesita los datos, solo las actualizaciones y el número de muestras.

Ejemplo con dos clientes y un solo parámetro:

```text
Modelo actual: w = 10
Cliente A: 300 muestras, entrena hasta 12 -> delta_A = +2
Cliente B: 100 muestras, entrena hasta 8  -> delta_B = -2

d = (300 / 400) * 2 + (100 / 400) * (-2)
  = 0.75 * 2 + 0.25 * (-2)
  = 1.5 - 0.5
  = 1

w_new = 10 + 1 = 11
```

El mismo resultado se obtiene con el promedio directo: `(300 * 12 + 100 * 8) / 400 = 11`. FedAvg no guarda estado
de optimizador en el servidor; su estado es solo el modelo.

## 4. FedAvgM

FedAvgM añade momento en el servidor. En vez de aplicar directamente el promedio de las actualizaciones, acumula una
dirección:

```text
m = beta * m + d
w_new = w + server_lr * m
```

Con `beta = 0.9` y `server_lr = 1.0`, que son los valores por defecto, el servidor recuerda el 90 % del impulso
anterior. Si las actualizaciones apuntan en la misma dirección, el paso se hace más estable y avanza más rápido. Si
alternan de signo, el momento las suaviza.

Un ejemplo corto: si `d` vale 1 en la primera ronda y 2 en la segunda, con `beta = 0.9`, entonces `m` vale 1 y luego
`0.9 * 1 + 2 = 2.9`; el modelo recibe un paso de 1 y después de 2.9, no de 2. El estado `m` tiene el mismo tamaño que
el modelo, así que el estado completo que se traspasa pasa a ser `2B`.

## 5. FedAdam

FedAdam usa dos momentos y un paso adaptativo por parámetro:

```text
m = 0.9 * m + 0.1 * d
v = 0.99 * v + 0.01 * d^2
w_new = w + adam_lr * m / (sqrt(v) + tau)
```

Los valores por defecto son `adam_lr = 0.01` y `tau = 0.001`. Al inicio `m = 0` y `v = tau^2`; no se aplica
corrección de sesgo. La idea es que `m` marca la dirección media y `v` mide la magnitud reciente de las
actualizaciones. Un parámetro con actualizaciones grandes recibe un paso efectivo menor; uno con actualizaciones
pequeñas recibe un paso mayor, limitado por `tau` para que no se dispare.

El estado del optimizador no es un detalle de implementación. `m` y `v` resumen la historia de las rondas anteriores
y determinan el paso siguiente. Si el rol cambia de nodo y el nuevo agregador empieza con `m = 0` y `v = tau^2`, el
entrenamiento sigue otra trayectoria aunque el modelo sea el mismo. Por eso el traspaso mueve el estado completo, no
solo los pesos. FedAdam guarda `m` y `v`, de modo que el estado que viaja ocupa `3B`: el modelo más dos momentos del
mismo tamaño.

Si ningún nodo vivo conserva la versión confirmada, el motor no reinicia el estado en silencio: emite `state_lost` e
instala el modelo más nuevo que encuentre con momentos nuevos. La diferencia se ve en la interfaz y queda registrada
en los eventos.

## 6. Particiones Dirichlet

La partición Dirichlet reparte las clases entre los clientes de forma controlada. Para cada clase se sortea un vector
`p ~ Dir(alpha * ones(K))` y se divide la lista de índices de esa clase según las proporciones de `p`. Cada muestra
queda exactamente en un cliente. Si algún cliente acaba con menos de 10 muestras, se sortea todo de nuevo, hasta 1000
intentos.

El parámetro `alpha` controla la concentración:

- `alpha` alto, como 10, produce proporciones cercanas a las uniformes. Cada cliente recibe una parte parecida de cada
  clase; la partición se acerca a IID.
- `alpha` bajo, como 0.1, produce proporciones muy desiguales. Un cliente puede quedarse con casi toda una clase y
  casi nada de otra; la partición es fuertemente no IID.

Ejemplo con una clase de 1000 muestras y dos clientes:

```text
alpha = 10  -> p aproximada (0.52, 0.48) -> 520 y 480 muestras
alpha = 0.1 -> p aproximada (0.95, 0.05) -> 950 y 50 muestras
```

Los sorteos son independientes por clase, así que un cliente puede tener muchas muestras de una clase y pocas de
otra. Esa es la parte que complica el entrenamiento federado: los modelos locales se especializan y el promedio
global tiene que reconciliarlos. El proyecto usa `alpha` 10, 1, 0.5 y 0.1; los valores altos son el caso fácil y los
bajos el difícil.

## 7. Las cuatro políticas

La política solo decide quién agrega en cada ronda. No cambia la regla de agregación ni los datos de los clientes.

### Round-Robin

Recorre los identificadores en orden cíclico `c1..cK`. Si el siguiente no está elegible, salta al que sigue. La
primera elección es `c1`. Es fácil de explicar y reparte los turnos por igual, pero ignora el coste de cada enlace y
la fiabilidad de cada nodo.

### Lotería

Sortea uniformemente entre los elegibles, con un generador propio sembrado con la semilla de la corrida. Es
reproducible, pero tiene varianza: un nodo puede repetir varias veces y otro puede tardar en salir. Tampoco mira el
coste ni los fallos.

### Score adaptativo

Es el método de puntuación del equipo, tomado del primer prototipo. Cada nodo elegible informa cuánta CPU y RAM tiene
en uso (`u_i`, `r_i`, en %) y se mide la latencia `l_i` de esa consulta en milisegundos. El puntaje es

```text
s_i = 0.30 (1 - u_i/100) + 0.20 (1 - r_i/100) + 0.25 / (1 + l_i/100) + 0.15 fiabilidad_i + 0.10 / (1 + veces_i)
```

- `fiabilidad_i` es la fracción de sus turnos como agregador que terminaron en commit; vale 1 antes del primer turno.
- `veces_i` cuenta cuántas veces fue elegido; el último término empuja el rol hacia quien menos lo ha tenido.
- Gana el puntaje más alto; un nodo sin medición de CPU o RAM no compite. Si nadie tiene medición, sale el menos usado.

En TCP real los valores salen de `psutil` en cada máquina. En simulación son modelados: la CPU en uso crece cuando la
velocidad del cliente baja (25 % el más rápido, 75 % el más lento), la RAM es un nivel propio de cada cliente y la
latencia es enviar 16 KiB por su enlace. A diferencia de HR, el puntaje no cobra el traspaso ni mira el tamaño del
modelo: premia la máquina más libre y cercana. En el panel, la barra de cada nodo se divide en los cinco términos.

### HR: histéresis con relevo

HR es la política propuesta. Calcula un coste estimado en segundos para cada nodo elegible:

```text
c_i = (2 * (K_e - 1) * model_bytes + (0 if i == previous else state_bytes)) * 8 / (b_i * 1e6) + g_i
```

- `K_e` es el número de nodos elegibles en esa ronda.
- `model_bytes` es el tamaño del modelo y `state_bytes` el del estado que se traspasa.
- `b_i` es el ancho de banda estimado del nodo, en Mbps, y `g_i` el tiempo estimado de agregación, en segundos.
- `8 / (b_i * 1e6)` convierte bytes a segundos: bytes por 8 da bits, y Mbps son millones de bits por segundo.
- El término `state_bytes` solo se suma si el nodo no es el agregador actual; si ya tiene el rol, no paga traspaso.
- `b_i` y `g_i` son medias exponenciales con peso 0.5 en el dato más reciente. Si no hay telemetría para un nodo, se
  usa la mediana de los valores conocidos o, si no hay ninguno, 10 Mbps y 0.05 s.

La intuición del coste es directa: el agregador tiene que repartir el modelo y recibir las actualizaciones de los
demás; si además recibe el rol, paga el estado. Un nodo rápido y barato tiende a salir; uno lento o caro tiende a
evitarse.

HR tiene tres reglas:

1. **Margen.** Mantiene al agregador actual mientras su coste no supere el mejor coste multiplicado por `1 + h`.
   Con `h = 0.25`, el actual puede ser hasta un 25 % más caro que el mejor y aun así se queda. Si el actual es el más
   barato, se queda salvo que haya llegado al límite de turnos y exista otro candidato.
2. **Turnos.** Después de `T` rondas consecutivas exitosas, el rol debe moverse si hay otro candidato. El contador
   sube con cada commit del mismo agregador y se reinicia si falla o si se cae.
3. **Enfriamiento.** Un nodo que falla como agregador, o que se cae mientras tiene el rol, queda excluido de las
   siguientes `R` selecciones. El contador baja en cada selección; si todos los elegibles están en espera, se usan
   todos para no bloquear la ronda.

Ejemplo de margen: el agregador actual cuesta 0.50 s y el mejor candidato 0.42 s. Como `0.50 <= 1.25 * 0.42 = 0.525`,
se queda. Si el mejor bajara a 0.38 s, entonces `0.50 > 1.25 * 0.38 = 0.475` y el rol se movería.

Ejemplo de tres rondas con `h = 0.25`, `T = 2`, `R = 2`, tres nodos, modelo de 200 000 bytes, estado de 100 000 bytes
y agregación de 0.05 s. Los costes ya están calculados con la fórmula; entre la ronda 1 y la 2 la telemetría mejora
el enlace de c2 y su coste baja.

| Ronda | c1 | c2 | c3 | Decisión |
|---|---:|---:|---:|---|
| 1 | 0.41 | 0.45 | 0.77 | No hay anterior; gana el más barato: c1. |
| 2 | 0.37 | 0.34 | 0.77 | c1 lleva 1 turno; 0.37 <= 1.25 * 0.34 = 0.425; se queda c1. |
| 3 | 0.37 | 0.34 | 0.77 | c1 llega a 2 turnos; se releva y gana c2. |

Al final de la ronda 1, c1 tiene 1 turno exitoso; al final de la 2, tiene 2. En la selección de la 3 ya alcanzó `T`
y, como hay más de un candidato, se le deja fuera del mínimo y se elige a c2. Si c2 fallara al agregar en la ronda 3,
HR le pondría un contador de 2 y no lo elegiría en las dos selecciones siguientes; la tercera podría volver.

La decisión incluye `scores` con el coste de cada candidato y un `reason` corto en español que dice qué regla decidió:
mantener por margen, relevar por turnos, elegir por menor coste o aplicar enfriamiento. En la interfaz los costes se
muestran en segundos y con la indicación de que menor es mejor.

## 8. Traspasos y tamaño del estado

Un traspaso es el movimiento del modelo y del estado del optimizador desde el nodo que tenía el rol hasta el nuevo
agregador. No es un simple cambio de nombre: el nuevo nodo necesita exactamente la versión confirmada para poder
continuar. El nodo anterior conserva una copia, así que si el nuevo falla se puede volver a él mientras siga vivo.

En la ronda 1 no hay un agregador anterior. El motor instala la versión 0 en todos los elegibles y cuenta esos bytes
como inicialización, no como traspaso. Los traspasos que aparecen en el resumen son los cambios de rol posteriores.

El tamaño del estado depende del método:

| Método | Qué guarda el servidor | Estado total `S` |
|---|---|---:|
| FedAvg | Solo el modelo | `B` |
| FedAvgM | Modelo y momento `m` | `2B` |
| FedAdam | Modelo, momento `m` y segundo momento `v` | `3B` |

Con `B` bytes de modelo, un traspaso de FedAdam mueve el triple que uno de FedAvg. Eso explica dos cosas. Primero, la
fórmula de bytes de semifl suma `h * S` por los traspasos. Segundo, la política HR cobra `state_bytes` solo a los
candidatos que no tienen el rol: cambiar de agregador tiene un coste que no se paga por quedarse. El límite de turnos
fuerza cierta rotación, así que HR tiene que equilibrar reparto del rol y coste de comunicación; ese es justamente el
compromiso que se estudia en `experiments.hr_sweep.py`.

Si el agregador se cae y ningún nodo vivo tiene la versión confirmada, el motor instala el modelo más nuevo que
encuentre y reinicia los momentos. Eso es `state_lost`. No se hace en silencio: el evento queda en el registro y la
interfaz lo avisa, porque un reinicio de optimizador cambia la trayectoria aunque el modelo parezca el mismo.

## 9. Métricas

**Exactitud (accuracy).** Fracción de ejemplos de prueba bien clasificados. Es fácil de leer, pero con clases
desbalanceadas puede ocultar que el modelo ignora las clases minoritarias.

**F1 macro.** Primero se calcula el F1 de cada clase:

```text
F1_c = 2 * precision_c * recall_c / (precision_c + recall_c)
```

Si el denominador es cero, `F1_c = 0`. Después se promedian las clases con el mismo peso:

```text
macro_F1 = (1 / C) * sum_c F1_c
```

Esto castiga que una clase pequeña vaya mal, aunque la exactitud global sea alta. Es la métrica de calidad principal
junto con la exactitud.

**Bytes.** El total transferido en la corrida. El resumen lo desglosa en `down`, `up`, `state` y `wasted`. Los bytes
desperdiciados son los de intentos que se repitieron por un fallo. Sin fallos, CenFL mueve `2 * K * R * B` y semifl
mueve `2 * (K - 1) * R * B + h * S`.

**Segundos modelados o medidos.** En el entorno simulado, el tiempo sale de la red modelada: ancho de banda, latencia,
tamaño de la transferencia y velocidad de entrenamiento y agregación. En TCP real se mide el tiempo de pared. En ambos
casos, el tiempo de comunicación excluye entrenamiento y agregación; el tiempo total sí los incluye. No compare
segundos absolutos entre simulado y TCP: son escalas distintas.

**Traspasos.** Número de cambios de rol después de la primera ronda. Es una medida directa de cuánto se mueve el
estado. No es lo mismo que el número de rondas: el agregador puede quedarse varios turnos.

**Índice de Jain del rol.** Mide cómo se reparten las rondas como agregador:

```text
J = (sum_i x_i)^2 / (K * sum_i x_i^2)
```

`x_i` es el número de rondas confirmadas en las que el cliente `i` fue agregador. Vale 1 si todos agregan lo mismo y
`1/K` si uno solo agrega siempre. Es nulo en CenFL y en tradicional porque no hay rol que repartir. Un Jain alto es
más justo, pero puede costar más traspasos; no es una métrica de calidad del modelo.

**Rondas hasta el 90 %.** Para cada dataset se toma el mejor valor de validación del modo tradicional, promediado
entre semillas, y se busca la primera ronda en la que la validación de una corrida alcanza el 90 % de ese valor. No es
el 90 % absoluto de exactitud: es el 90 % de la referencia tradicional. Sirve para comparar velocidad de convergencia.
Si una corrida nunca llega, la celda queda vacía.

**Media ± desviación típica con 3 semillas.** Los resúmenes usan la desviación típica muestral (`ddof = 1`) y muestran
`media ± sd (n = 3)`. La sd describe cuánto varía una corrida a otra; no es el error de la media ni un intervalo de
confianza. Con tres semillas es una estimación gruesa. Si dos medias se diferencian en poco y las sd se solapan, no hay
base para afirmar una superioridad clara. Para las políticas conviene mirar `paired.csv`, que resta HR menos la base
semilla a semilla, y no solo las medias por separado. Las celdas con `n < 3` se marcan porque no permiten calcular una
sd estable. Los datos que faltan se quedan vacíos; nunca se convierten en cero.

## Para profundizar

- McMahan, H. B., Moore, E., Ramage, D., Hampson, S. y Agüera y Arcas, B. (2017). *Communication-Efficient Learning
  of Deep Networks from Decentralized Data*. AISTATS. arXiv:1602.05629. Es el artículo de FedAvg.
- Hsu, T.-M. H., Qi, H. y Brown, M. (2019). *Measuring the Effects of Non-Identical Data Distribution for Federated
  Visual Classification*. arXiv:1909.06335. Introduce la partición Dirichlet y FedAvgM en este contexto.
- Reddi, S. J. et al. (2021). *Adaptive Federated Optimization*. ICLR. arXiv:2003.00295. Es el artículo de FedAdam y
  de la familia de optimizadores adaptativos en el servidor.
- Kairouz, P. et al. (2021). *Advances and Open Problems in Federated Learning*. Foundations and Trends in Machine
  Learning. arXiv:1912.04977. Un panorama amplio de problemas abiertos.
- Li, T., Sahu, A. K., Talwalkar, A. y Smith, V. (2020). *Federated Learning: Challenges, Methods, and Future
  Directions*. IEEE Signal Processing Magazine. arXiv:1908.07873. Una introducción corta a los retos prácticos.
