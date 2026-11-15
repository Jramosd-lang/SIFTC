# Prueba de carga del tiempo real (HU-BE-04, CA 3)

Criterio: **con 1.000 clientes conectados, cada valor publicado llega en menos de 2 s.**

## 1. Dónde está

| Pieza | Ubicación | Qué hace |
|---|---|---|
| Herramienta de carga | `SIFTC.LoadTests/` (proyecto de consola .NET, incluido en `SIFTC.slnx`) | Simula los clientes, dispara la emisión y mide. |
| Endpoint de disparo | `POST /api/v1/tiempo-real/emisiones-prueba` (`SIFTC.API/Controllers/TiempoRealController.cs`) | Envía el estado actual a todos los clientes con motivo `prueba`. |
| Interruptor | `TiempoReal:EmisionPruebaHabilitada` (variable `TiempoReal__EmisionPruebaHabilitada`) | Si está en `false`, el endpoint responde `404`. Por defecto `false`; en Development `true`. |
| Hub | `SIFTC.API/Realtime/CotizacionesHub.cs` en `/hubs/cotizaciones` | El mismo canal que usa el frontend. |

La herramienta no forma parte del despliegue: `.dockerignore` la excluye y el `dockerfile` solo publica `SIFTC.API`.

## 2. Cómo funciona

1. **Login**: usa el token que se le pase (`--token`) o inicia sesión con un Administrador (`--usuario` / `--password`).
2. **Conexión**: abre N conexiones WebSocket a `/hubs/cotizaciones`, de 50 en 50, igual que lo haría el navegador (WebSocket directo, token en la URL).
3. **Estado inicial (CA 2)**: verifica que cada conexión recibió **una sola vez** el mensaje `estado-inicial`.
4. **Disparo**: anota la hora y llama a `POST /api/v1/tiempo-real/emisiones-prueba`. El servidor arma el mensaje con el mismo código que usa cuando se aprueba un lote (`EstadoCotizacionesLector` + `ICotizacionesNotificador`) y lo envía a todos.
5. **Medición**: para cada cliente mide el tiempo entre la hora anotada **antes** de llamar al endpoint y el momento en que recibió el mensaje `prueba`. Incluye la ida de la petición HTTP, así que la latencia real es igual o menor a la reportada.
6. **Duplicados**: espera medio segundo más y cuenta los clientes que recibieron el mensaje más de una vez.
7. **Veredicto**: `APROBADO` (código de salida 0) solo si todos se conectaron, todos recibieron el estado inicial una vez, todos recibieron la emisión, ninguno la recibió duplicada y ninguno superó el umbral.

¿Por qué un endpoint de prueba y no aprobar un lote real? Porque se puede repetir las veces que se quiera sin cargar ni aprobar CSV, y no modifica datos ni la `secuencia` (el frontend descarta el mensaje de prueba solo).

## 3. Cómo correrla

Requiere el SDK de .NET 10.

### Contra la API local

```bash
dotnet run --project SIFTC.API
```

En otra terminal (Development ya trae el interruptor encendido):

```bash
dotnet run --project SIFTC.LoadTests -c Release -- --url http://localhost:5057 --usuario <admin> --password <clave>
```

### Contra Render

1. En el servicio de Render agregar la variable `TiempoReal__EmisionPruebaHabilitada=true` y dejar que se redespliegue.
2. Despertar el servicio (abrir `https://siftc.onrender.com/health`) para no medir el arranque en frío.
3. Ejecutar:
   ```bash
   dotnet run --project SIFTC.LoadTests -c Release -- --url https://siftc.onrender.com --usuario <admin> --password <clave>
   ```
4. **Al terminar, quitar la variable** (o ponerla en `false`) para que el endpoint vuelva a responder `404`.

### Opciones

| Opción | Variable | Por defecto | Descripción |
|---|---|---|---|
| `--url` | `SIFTC_URL` | `http://localhost:5057` | URL base de la API. |
| `--token` | `SIFTC_TOKEN` | - | JWT de un Administrador (alternativa al login). |
| `--usuario` / `--password` | `SIFTC_USUARIO` / `SIFTC_PASSWORD` | - | Credenciales de un Administrador. |
| `--clientes` | `SIFTC_CLIENTES` | `1000` | Conexiones simultáneas. |
| `--umbral-ms` | `SIFTC_UMBRAL_MS` | `2000` | Latencia máxima aceptada. |
| `--lote-conexion` | `SIFTC_LOTE_CONEXION` | `50` | Conexiones que se abren a la vez. |
| `--espera-s` | `SIFTC_ESPERA_S` | `15` | Tiempo máximo esperando la emisión. |

## 4. Cómo leer el resultado

```
===== Resultado HU-BE-04 =====
Clientes solicitados:        1000
Clientes conectados:         1000 (fallos: 0)
Sin estado inicial:          0
Estado inicial repetido:     0
Recibieron la emisión:       1000
No la recibieron:            0
Con mensajes duplicados:     0
Latencia p50 / p95 / p99:    77 / 78 / 78 ms
Latencia máxima:             78 ms
Sobre el umbral (2000 ms):   0
RESULTADO: APROBADO
```

- **p50 / p95 / p99**: la mitad, el 95 % y el 99 % de los clientes recibieron el mensaje en ese tiempo o menos.
- **Latencia máxima**: el cliente más lento. Es la que debe quedar bajo 2.000 ms.
- Códigos de salida: `0` aprobado, `1` no aprobado, `2` error de configuración (faltan credenciales o el login falló).

El ejemplo es una corrida real del 15-11-2026 en un equipo de desarrollo: la API corriendo localmente con repositorios simulados (sin base de datos) y 1.000 clientes en la misma máquina. **Valida que la herramienta y el hub funcionan; falta la corrida contra Render**, que es la que cuenta para el criterio.

## 5. Errores frecuentes

| Mensaje | Causa | Solución |
|---|---|---|
| `HTTP 404` al emitir | El interruptor está apagado | `TiempoReal__EmisionPruebaHabilitada=true` y redesplegar. |
| `HTTP 403` al emitir | El usuario no es Administrador | Usar un Administrador. |
| `401` en las conexiones | Token vencido o de otro entorno | Volver a iniciar sesión. |
| Muchos fallos de conexión en Render | Límite de memoria o de conexiones del plan | Bajar `--clientes` para ubicar el límite y reportarlo. |

## 6. Limitaciones y decisiones

- **Una sola instancia**: las conexiones viven en la memoria del servidor. Es lo que hay hoy en Render y no requiere infraestructura extra. Si algún día hay varias instancias, se agrega un backplane (Redis o Azure SignalR) sin cambiar el contrato ni el frontend.
- **Planner vs. PDF**: Planner pide 50 conexiones y el PDF de historias de usuario 1.000. Se tomó 1.000, que es el más exigente; con `--clientes 50` se cubre también el de Planner.
- **Un solo equipo cliente**: los 1.000 clientes salen de la máquina que corre la prueba. Sirve para el criterio; una prueba distribuida necesitaría otra herramienta.
- **Plan de Render**: si es gratuito, la memoria y la CPU son limitadas. Si no alcanza para 1.000 conexiones, la herramienta lo va a mostrar y habrá que decidir entre subir de plan o ajustar el criterio.
