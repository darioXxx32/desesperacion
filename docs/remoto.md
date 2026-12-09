# Correr con varios equipos

En **TCP real** cada cliente es un proceso que entrena con su propio fragmento de datos. Por defecto los cuatro procesos
corren en la máquina del panel. Con el hub, cada integrante del equipo pone su computadora como uno de esos clientes.

## Cómo está armado

La máquina que corre el panel (la llamaremos *anfitrión*) abre un solo puerto, el 5000. Cada compañero ejecuta
`python -m semifl.remote`, que se conecta a ese puerto, se presenta con su identificador (`c2`, `c3`, `c4`) y se
queda esperando. Es la misma topología que en el proyecto anterior de cliente y servidor: solo el anfitrión acepta
conexiones; los demás salen hacia él.

Cuando se pulsa **Iniciar** con el entorno **TCP real**:

- Los identificadores que estén conectados al hub corren en el equipo de su dueño. Los que falten corren en el
  anfitrión, así que se puede hacer una corrida con uno, dos o tres compañeros.
- El hub envía a cada compañero la configuración de la corrida. Su equipo arma su fragmento Dirichlet con sus propios
  datos descargados; la semilla garantiza que sea el mismo fragmento que se habría armado en el anfitrión.
- Cuando un nodo remoto tiene que hablar con otro (bajar el modelo del agregador, subir su actualización, entregar el
  estado en un traspaso), el hub le hace de puente. Por eso los compañeros no abren puertos ni necesitan verse entre sí.
- Todo viaja cifrado con la clave compartida `secret.key`. Un equipo con otra clave no puede ni presentarse.

## Qué necesita cada uno

**Todos:**

```powershell
git clone https://github.com/JaherHT/Machine-Learning-Federated-Learning-Final.git
cd Machine-Learning-Federated-Learning-Final
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m experiments.prepare_data
```

`prepare_data` baja los tres datasets. Si solo se va a usar UCI HAR, basta con
`python -m experiments.prepare_data --dataset har`.

`requirements.txt` instala también `psutil`: con la política Score adaptativo, cada máquina informa su CPU y RAM en uso
y el anfitrión mide la latencia hasta ella. Sin `psutil` el nodo sigue funcionando, pero esa política no lo puede
puntuar.

**El anfitrión** genera la clave una vez y la pasa por un canal privado (nunca por el repositorio, que la ignora):

```powershell
python tools/gen_key.py
```

**Cada compañero** guarda esa `secret.key` en la raíz del repositorio y copia `remote.example.json` como `remote.json`:

```json
{
  "hub_host": "100.101.102.103",
  "hub_port": 5000,
  "client_id": "c2",
  "key_file": "secret.key",
  "retry_delay_s": 3
}
```

- `hub_host`: la dirección del anfitrión. En casa, su IP de Tailscale (`tailscale ip -4` en el anfitrión). En la
  universidad, su IP en la red compartida (`ipconfig`, línea IPv4).
- `client_id`: distinto para cada uno: `c2`, `c3` y `c4`. El anfitrión no corre `semifl.remote`; su `c1` lo lanza el
  panel.

## Comandos el día de la demostración

**Anfitrión:**

```powershell
python -m dashboard.server --hub-port 5000
```

La consola muestra `hub listening on 0.0.0.0:5000` y, a medida que llegan los compañeros, `hub: c2 connected from ...`.

**Cada compañero:**

```powershell
python -m semifl.remote --config remote.json
```

Debe mostrar `[c2] connected to hub ...; waiting for a run`. Si el hub todavía no está arriba, el proceso reintenta
cada 3 segundos; no hace falta relanzarlo.

**En el panel** (anfitrión): abra **Configurar**, elija el preset **TCP real** y verifique la nota debajo de *Entorno*:
debe decir `Clientes remotos conectados: c2, c3, c4`. Pulse **Iniciar**. En la consola de cada compañero aparecerá
`setting up for a run` y luego `ready`; la primera vez tarda unos segundos mientras carga sus datos.

## Desconexiones

Hay tres formas, y las tres sirven para la demostración:

1. **Desde el panel.** En **En vivo**, marque un cliente como caído y luego como activo. Si es remoto, su equipo
   descarta el estado y lo vuelve a armar al reactivarlo; su consola lo muestra.
2. **Programada.** En **Configurar → Fallos programados**, por ejemplo `aggregator`, caída, ronda 3, al agregar.
3. **Real.** Un compañero pulsa Ctrl+C o apaga el Wi-Fi a mitad de la corrida. El panel registra la caída en la ronda
   en curso y la corrida sigue con los demás. Al volver a ejecutar `python -m semifl.remote`, el nodo se reconecta al
   hub; para que vuelva a participar en la misma corrida, márquelo como activo en **En vivo**.

## Red

**En casa (Tailscale).** El anfitrión comparte su máquina con cada compañero desde la consola de Tailscale (*Share*).
Cada compañero instala Tailscale, inicia sesión con su propia cuenta y acepta la invitación. Basta con que vean al
anfitrión; no necesitan verse entre ellos. Prueba rápida desde un compañero:

```powershell
Test-NetConnection 100.101.102.103 -Port 5000
```

Debe decir `TcpTestSucceeded : True`.

**En la universidad.** Si la red del campus no permite VPN, apaguen Tailscale (`tailscale down`) y conéctense todos a
la misma red: el Wi-Fi del laboratorio o, mejor, un hotspot del celular, porque algunas redes de invitados bloquean el
tráfico entre equipos. Usen como `hub_host` la IP del anfitrión en esa red.

**Firewall del anfitrión.** Windows debe aceptar conexiones entrantes al puerto 5000. Si la regla no existe, créela
una vez en una consola de administrador:

```powershell
New-NetFirewallRule -DisplayName "FL hub 5000" -Direction Inbound -Protocol TCP -LocalPort 5000 -Action Allow -RemoteAddress 100.64.0.0/10,192.168.0.0/16,172.16.0.0/12,10.0.0.0/8
```

Los rangos cubren Tailscale, redes domésticas, hotspots y redes de campus.

## Problemas frecuentes

- **`cannot reach the hub`.** Dirección equivocada, panel sin `--hub-port`, o firewall. Pruebe primero
  `Test-NetConnection`.
- **El compañero se conecta y se cae enseguida.** Las claves no coinciden: copie de nuevo `secret.key`.
- **La nota del panel no muestra a un compañero.** Su proceso no está conectado o usa un `client_id` repetido; el
  último en conectarse con un mismo identificador reemplaza al anterior.
- **`setup failed`** al iniciar. Al compañero le falta el dataset: `python -m experiments.prepare_data`.
- **La corrida es lenta.** Cada transferencia pasa por el hub y por Internet. UCI HAR es el dataset más liviano para la
  demostración; CIFAR-10 mueve modelos mucho más grandes.
