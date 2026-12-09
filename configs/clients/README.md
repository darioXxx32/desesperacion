# Configuraciones de los cuatro clientes

Estos archivos son plantillas para la demostración entre cuatro computadoras.
Edita la IP del coordinador y copia `secret.key` de forma privada antes de ejecutar.

| Archivo | Uso | Comando |
|---|---|---|
| `client_c1.json` | Cliente local del coordinador | Lo inicia automáticamente el dashboard; no ejecutar `semifl.remote` |
| `client_c2.json` | Computadora 2 | `python -m semifl.remote --config configs/clients/client_c2.json` |
| `client_c3.json` | Computadora 3 | `python -m semifl.remote --config configs/clients/client_c3.json` |
| `client_c4.json` | Computadora 4 | `python -m semifl.remote --config configs/clients/client_c4.json` |

En `client_c2.json`, `client_c3.json` y `client_c4.json`, sustituye `IP_DEL_COORDINADOR` por la IPv4 real del equipo que ejecuta el dashboard. Copia `secret.key` a la raíz del repositorio de cada computadora. Estos JSON no contienen la clave.

El coordinador se inicia con:

```powershell
python -m dashboard.server --port 8765 --runs runs --results results --hub-port 5000 --key secret.key
```

Los clientes remotos se inician con:

```powershell
python -m semifl.remote --config configs/clients/client_c2.json
python -m semifl.remote --config configs/clients/client_c3.json
python -m semifl.remote --config configs/clients/client_c4.json
```
