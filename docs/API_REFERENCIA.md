# SIFTC API - Referencia completa

Version del documento: 1.0  
API: v1  
Base URL: `https://siftc.onrender.com`  
Documentacion interactiva: `https://siftc.onrender.com/docs`  
OpenAPI: `https://siftc.onrender.com/openapi/v1.json`

Este documento define el contrato publico de la API. No se debe asumir ningun comportamiento que no este descrito aqui.

---

## 1. Convenciones generales

### 1.1 Formato

- Todas las rutas usan el prefijo `/api/v1`, excepto `/health`, `/docs` y `/openapi`.
- Los cuerpos de solicitud y respuesta son JSON UTF-8.
- Las cargas de matriz usan `multipart/form-data`.
- Los errores usan `application/problem+json`.
- Los identificadores son UUID.
- Las fechas usan `yyyy-MM-dd`.
- Las fechas con hora usan ISO 8601 con zona, por ejemplo `2026-09-01T12:00:00+00:00`.
- Los valores monetarios y ratios se envian como numeros JSON, no como texto.
- No se aceptan valores `null` donde el contrato indica obligatorio.

### 1.2 Autenticacion

Todos los endpoints, excepto los publicos, requieren:

```http
Authorization: Bearer <token>
```

El token se obtiene en `POST /api/v1/auth/login` y contiene:

- `sub`: UUID del usuario.
- `email`: correo.
- `name`: nombre.
- rol del sistema.
- `jti`, `iss`, `aud`, `exp`.

Si el token falta, esta vencido o es invalido:

```json
{
  "type": "about:blank",
  "title": "Unauthorized",
  "status": 401,
  "detail": "Token invalido o vencido",
  "instance": "/api/v1/..."
}
```

### 1.3 Roles

| Valor exacto | Uso |
|---|---|
| `Administrador` | Administracion, usuarios, parametros del IC. |
| `Data Steward` | Diccionario, calidad, lectura de matriz cruda y datos detallados. |
| `Analista financiero` | Cargas, analisis, aprobacion y rechazo de calculos. |
| `Gerente / Directivo` | Consulta del mercado y ranking sin posicion. |
| `Auditor` | Consulta, linaje, aprobaciones y auditoria. |
| `Usuario movil` | Consulta y watchlist personal. |

### 1.4 Paginacion

Los listados paginados usan:

- `page`: entero `>= 1`. Por defecto `1`.
- `size`: entero entre `1` y `100`. Por defecto `100`.

La cantidad total viaja en la cabecera:

```http
X-Total-Count: 288
```

El cuerpo es un arreglo, no un objeto con `items`.

### 1.5 Ordenamiento

Los parametros de ordenamiento son:

- `sort`: campo permitido por endpoint.
- `dir`: `asc` o `desc`.

Los valores se comparan sin distinguir mayusculas.

### 1.6 Enums

#### Frecuencia

| Valor canonico | Alias aceptados | Significado |
|---|---|---|
| `Diaria` | `diaria`, `diario` | Frecuencia diaria. |
| `Mensual` | `mensual` | Frecuencia mensual. |
| `Trimestral` | `trimestral` | Frecuencia trimestral. |

La respuesta siempre usa el valor canonico: `Diaria`, `Mensual` o `Trimestral`.

#### Dimension

- `Rentabilidad`
- `Liquidez`
- `Solvencia`
- `Crecimiento`
- `Mercado`
- `Trazabilidad`

`Ranking` solo admite las cuatro primeras.

#### CampoOrdenEntidad

- `codigo`
- `nombre`
- `sector`
- `ic`
- `variacionPct`

#### CampoOrdenMetrica

- `fecha`
- `codigo`
- `nombre`
- `sector`
- `dimension`
- `codigoMetrica`
- `valor`
- `valorNormalizado`

#### DireccionOrden

- `asc`
- `desc`

#### Estado de publicacion

- `pendiente`
- `publicado`
- `rechazado`

#### Estado de carga

- `Exitoso`
- `Fallido`

#### Severidad de umbral

- `Informativa`
- `Advertencia`
- `Critica`

### 1.7 Periodo y frecuencia

La API separa dos conceptos:

1. **Frecuencia de una metrica:** atributo del catalogo `dim_metrica`. Se usa en `GET /api/v1/metricas` con el parametro `periodo`.
2. **Periodo de consulta:** parametro de `GET /api/v1/ranking` y `GET /api/v1/entidades/{id}/ohlc`.

Reglas:

- Los valores canonicos son `Diaria`, `Mensual`, `Trimestral`.
- La comparacion no distingue mayusculas.
- Se aceptan `diario` y `diaria` como alias de `Diaria`.
- La respuesta siempre devuelve el valor canonico.
- La matriz actual es mensual. Por eso:
  - `Mensual` es el periodo con datos historicos completos.
  - `Trimestral` agrupa tres meses para OHLC.
  - `Diaria` devuelve los puntos disponibles; no inventa dias sin dato.
- `GET /api/v1/ranking` usa el ultimo periodo publicado. El parametro `periodo` se devuelve en la respuesta, pero hoy no reagrupa el ranking; la fuente es mensual.
- La frecuencia configurada para el IC se guarda en la version de configuracion. El ETL actual usa los pesos versionados; la frecuencia y los umbrales quedan registrados para las HUs de alertas y periodicidad.

### 1.8 Formato de error

Todos los errores usan Problem Details (RFC 9457):

```json
{
  "type": "https://siftc.local/problems/auth.forbidden",
  "title": "Forbidden",
  "status": 403,
  "detail": "No tiene permiso",
  "instance": "/api/v1/entidades",
  "code": "auth.forbidden"
}
```

Campos:

- `type`: URI del tipo de problema.
- `title`: titulo corto.
- `status`: codigo HTTP.
- `detail`: explicacion legible.
- `instance`: ruta solicitada.
- `code`: codigo estable para clientes.

### 1.9 Codigos HTTP

| Codigo | Significado |
|---|---|
| `200` | OK. |
| `201` | Recurso creado. |
| `204` | Sin contenido. |
| `400` | Query, body o binding invalido. |
| `401` | Token ausente, invalido o vencido. |
| `403` | Rol sin permiso. |
| `404` | Recurso inexistente. |
| `409` | Conflicto: duplicado, version ya decidida, etc. |
| `415` | Content-Type no soportado. |
| `422` | Regla de negocio incumplida. |
| `500` | Error interno. |
| `503` | Microservicio Python no disponible. |

Un rol sin permiso siempre recibe `403`, nunca `200` con arreglo vacio.

---

## 2. Catalogo de endpoints

| Metodo | Ruta | Roles | Descripcion |
|---|---|---|---|
| GET | `/health` | Publico | Estado de la API. |
| GET | `/docs` | Publico | Documentacion Scalar. |
| GET | `/openapi/v1.json` | Publico | Contrato OpenAPI. |
| POST | `/api/v1/auth/login` | Publico | Login JWT. |
| POST | `/api/v1/usuarios/registrar` | Administrador | Crear usuario. |
| GET | `/api/v1/usuarios` | Administrador | Listar usuarios **activos** (el front no ve inactivos). |
| PUT | `/api/v1/usuarios/{id}` | Administrador | Editar datos, rol y (opcional) contrasena. |
| DELETE | `/api/v1/usuarios/{id}` | Administrador | Baja logica: `estado` pasa a `inactivo` (no borra la fila). |
| GET | `/api/v1/entidades` | Todos | Listar entidades. |
| GET | `/api/v1/entidades/{id}` | Todos | Obtener entidad. |
| GET | `/api/v1/entidades/{id}/ohlc` | Todos | Serie OHLC. |
| GET | `/api/v1/metricas` | Todos | Listar metricas. |
| GET | `/api/v1/ranking` | Admin, Data Steward, Analista, Gerente, Auditor | Ranking. |
| GET | `/api/v1/watchlist` | Todos | Watchlist propia. |
| POST | `/api/v1/watchlist/{idEntidad}` | Usuario movil | Agregar. |
| DELETE | `/api/v1/watchlist/{idEntidad}` | Usuario movil | Quitar. |
| POST | `/api/v1/cargas` | Administrador, Analista | Cargar matriz. |
| POST | `/api/v1/parametros/actualizar-umbral` | Administrador, Analista | Placeholder de parametros. |
| GET | `/api/v1/aprobaciones` | Admin, Data Steward, Analista, Auditor | Bandeja pendiente. |
| POST | `/api/v1/aprobaciones/{idLote}/aprobar` | Analista | Aprobar lote. |
| POST | `/api/v1/aprobaciones/{idLote}/rechazar` | Analista | Rechazar lote. |
| GET | `/api/v1/ic/configuracion` | Administrador | Configuracion vigente del IC. |
| GET | `/api/v1/ic/configuracion/versiones` | Administrador | Historial de versiones. |
| POST | `/api/v1/ic/configuracion/versiones` | Administrador | Crear version. |
| GET | `/api/v1/exportar` | Admin, Data Steward, Analista, Gerente, Auditor (ranking); los seis (serie) | Exportar ranking o serie a CSV. |
| POST | `/api/v1/diccionario/cargar` | Administrador, Data Steward | Cargar `diccionario.csv` (reemplaza la tabla). |
| GET | `/api/v1/diccionario` | Todos (filtro por clasificacion) | Buscar terminos del diccionario. |
| GET | `/api/v1/diccionario/{codigo}` | Todos (filtro por clasificacion) | Ficha completa; `404` si no existe o no le corresponde. |
| GET | `/api/v1/notificaciones/reglas` | Todos | Reglas de notificacion propias (CA2). |
| POST | `/api/v1/notificaciones/reglas` | Todos | Crear regla propia (canal, entidad y umbral). |
| DELETE | `/api/v1/notificaciones/reglas/{idRegla}` | Todos (dueno) | Desactivar una regla propia. |
| POST | `/api/v1/notificaciones/tokens` | Todos | Registrar el token FCM del dispositivo. |
| DELETE | `/api/v1/notificaciones/tokens/{token}` | Todos (dueno) | Dar de baja un token FCM propio. |
| GET | `/api/v1/notificaciones/envios` | Todos (Admin ve todos) | Cola y log de envios (CA1/CA3). |
| POST | `/api/v1/notificaciones/eventos` | Administrador, Analista | Registrar evento relevante y encolar avisos (ETL). |
| WS | `/hubs/cotizaciones` | Todos | Hub SignalR del ticker en tiempo real (HU-BE-04). |
| POST | `/api/v1/tiempo-real/emisiones-prueba` | Administrador | Emision de prueba para la prueba de carga; apagada por defecto. |

---

## 3. Endpoints

### 3.1 GET /health

- Publico.
- Sin parametros.
- Respuesta `200`:

```json
{ "status": "ok" }
```

No valida base de datos ni microservicio Python. Solo indica que el proceso .NET responde.

### 3.2 GET /docs y GET /openapi/v1.json

- Publicos.
- `/docs` puede responder `302` hacia `/docs/`; es el comportamiento normal de Scalar.
- `/openapi/v1.json` devuelve el contrato OpenAPI.

### 3.3 POST /api/v1/auth/login

- Publico.
- Body:

```json
{
  "usuario": "admin@siftc.local",
  "password": "Admin123*"
}
```

`usuario` es el correo. No existe un campo `username` separado.

Respuesta `200`:

```json
{
  "token": "<jwt>",
  "expiraEn": 28800,
  "usuario": {
    "id": "98c097d9-a661-4c29-ae77-b7a41945548a",
    "nombre": "Admin SIFTC",
    "rol": "Administrador"
  }
}
```

Errores:

- `400`: body invalido.
- `401`: correo o contrasena incorrectos.

### 3.4 POST /api/v1/usuarios/registrar

- Rol: Administrador.
- Body:

```json
{
  "email": "usuario@siftc.local",
  "password": "ClaveSegura123*",
  "primerNombre": "Nombre",
  "primerApellido": "Apellido",
  "idRol": "179acd26-b52c-4e75-8c26-0b6b1b5737e4"
}
```

- `idRol` debe existir en `seguridad.roles`.
- Respuesta `200`: UUID del usuario creado.
- `409`: correo ya registrado.
- `403`: rol distinto de Administrador.
- `400/422`: body invalido o datos incompletos.
- Un usuario con `estado = inactivo` (baja logica) **no puede iniciar sesion**: recibe el
  mismo `401` generico y el intento queda en la auditoria como `login.fallido`.

### 3.5 GET /api/v1/entidades

- Roles: todos los seis.
- Query:

| Parametro | Tipo | Default | Descripcion |
|---|---|---|---|
| `sector` | string | vacio | Nombre exacto del sector. |
| `page` | int | 1 | Pagina, `>= 1`. |
| `size` | int | 100 | Tamano, `1..100`. |
| `sort` | string | `codigo` | `codigo`, `nombre`, `sector`, `ic`, `variacionPct`. |
| `dir` | string | `asc` | `asc`, `desc`. |

- Respuesta `200`: arreglo de entidades.
- Cabecera `X-Total-Count`.
- `400`: page/size/sort/dir invalido.

Entidad:

```json
{
  "id": "4ebbf629-0d2d-46ef-b233-93421e13eaee",
  "codigo": "ENT001",
  "nombre": "Andina Energia S.A.",
  "sector": "Energia",
  "ic": 55.042,
  "variacion": -0.531,
  "variacionPct": -0.9555
}
```

### 3.6 GET /api/v1/entidades/{id}

- Roles: todos.
- `id`: UUID.
- `200`: entidad.
- `404`: no existe.
- `400`: UUID invalido en ruta.

### 3.7 GET /api/v1/entidades/{id}/ohlc

- Roles: todos.
- Query:

| Parametro | Valores | Default |
|---|---|---|
| `periodo` | `Diaria`, `Mensual`, `Trimestral` | `Diaria` |

- `200`:

```json
{
  "entidadId": "4ebbf629-0d2d-46ef-b233-93421e13eaee",
  "entidad": "Andina Energia S.A.",
  "periodo": "Mensual",
  "serie": [
    {
      "fecha": "2026-09-01",
      "apertura": 55.042,
      "maximo": 55.042,
      "minimo": 55.042,
      "cierre": 55.042,
      "variacion": -0.531,
      "variacionPct": -0.9555
    }
  ]
}
```

- `400`: periodo invalido.
- `404`: entidad inexistente.

### 3.8 GET /api/v1/metricas

- Roles: todos.
- Query:

| Parametro | Valores | Default |
|---|---|---|
| `sector` | nombre exacto | vacio |
| `periodo` | `Diaria`, `Mensual`, `Trimestral` | todas |
| `fecha` | `yyyy-MM-dd` | todas |
| `dimension` | `Rentabilidad`, `Liquidez`, `Solvencia`, `Crecimiento`, `Mercado`, `Trazabilidad` | todas |
| `page` | `>= 1` | 1 |
| `size` | `1..100` | 100 |
| `sort` | `fecha`, `codigo`, `nombre`, `sector`, `dimension`, `codigoMetrica`, `valor`, `valorNormalizado` | `fecha` |
| `dir` | `asc`, `desc` | `desc` |

- `periodo` filtra por la frecuencia del catalogo de la metrica, no por la fecha del valor.
- La fecha de los datos actuales va del `2024-10-01` al `2026-09-01`; una fecha fuera de rango devuelve `200 []`.
- Respuesta `200`: arreglo de metricas.
- `X-Total-Count`.
- `400`: page, size, sort, dir, periodo, fecha o dimension invalidos.

Metrica:

```json
{
  "entidadId": "4ebbf629-0d2d-46ef-b233-93421e13eaee",
  "codigo": "ENT001",
  "nombre": "Andina Energia S.A.",
  "sector": "Energia",
  "fecha": "2026-09-01",
  "codigoMetrica": "RNT-01",
  "nombreMetrica": "ROE",
  "dimension": "Rentabilidad",
  "formula": "utilidad_neta / patrimonio",
  "frecuencia": "Mensual",
  "valor": 0.010896,
  "valorNormalizado": 0.6
}
```

### 3.9 GET /api/v1/ranking

- Roles: Administrador, Data Steward, Analista financiero, Gerente / Directivo, Auditor.
- Usuario movil: `403`.
- Query:

| Parametro | Valores | Default |
|---|---|---|
| `sector` | nombre exacto | vacio |
| `dimension` | `Rentabilidad`, `Liquidez`, `Solvencia`, `Crecimiento` | IC general |
| `periodo` | `Diaria`, `Mensual`, `Trimestral` | `Mensual` |
| `orden` | `posicion`, `entidad`, `sector`, `ic`, `variacionPct` | `ic` |
| `dir` | `asc`, `desc` | `desc` |
| `limit` | `1..200` | 50 |
| `offset` | `>= 0` | 0 |

- Para `Gerente / Directivo`, `posicion` y `cambioPosicion` se devuelven en `null`.
- Respuesta `200`:

```json
{
  "periodo": "Mensual",
  "total": 12,
  "items": [
    {
      "posicion": 1,
      "cambioPosicion": 0,
      "entidadId": "4ebbf629-0d2d-46ef-b233-93421e13eaee",
      "entidad": "Andina Energia S.A.",
      "sector": "Energia",
      "ic": 55.042,
      "variacionPct": -0.9555
    }
  ]
}
```

- `400`: dimension, periodo, orden, dir, limit u offset invalido.
- `503`: microservicio Python no disponible.

### 3.10 GET /api/v1/watchlist

- Roles: todos.
- Sin parametros.
- Devuelve solo la watchlist del usuario del token.
- Respuesta `200`: arreglo de entidades (mismo contrato de entidad).
- `401`: sin token; `403`: rol no permitido (no aplica en GET).
- Cada usuario solo ve su propia lista.

### 3.11 POST /api/v1/watchlist/{idEntidad}

- Rol: solo `Usuario movil`.
- Agrega la entidad.
- `204`: agregada o ya existia.
- `404`: entidad inexistente.
- `403`: rol distinto de Usuario movil.
- `401`: sin token.

### 3.12 DELETE /api/v1/watchlist/{idEntidad}

- Rol: solo `Usuario movil`.
- `204`: eliminada o no existia.
- `403`: rol distinto de Usuario movil.
- `401`: sin token.

### 3.13 POST /api/v1/cargas

- Roles: Administrador, Analista financiero.
- `multipart/form-data`, campo `file`.
- CSV:
  - Separador `;`.
  - Codificacion UTF-8.
  - 15 columnas: `codigo_entidad`, `nombre_entidad`, `sector`, `periodo`, `utilidad_neta`, `patrimonio`, `activos_totales`, `ebitda`, `ingresos`, `activo_corriente`, `pasivo_corriente`, `inventarios`, `pasivo_total`, `ebit`, `gastos_financieros`.
  - Periodo `YYYY-MM`.
- Respuesta `200`:

```json
{
  "mensaje": "CSV procesado correctamente",
  "lote": "268d23a8-44f2-48fd-8c35-b04cf1aa3005",
  "nombre_archivo": "matriz.csv",
  "ruta": "src/Csv/Crudos/268d23a8-44f2-48fd-8c35-b04cf1aa3005.csv",
  "total_filas": 288,
  "columnas_detectadas": ["..."],
  "validacion": "correcta"
}
```

- `422`: archivo ausente, columnas faltantes, tipos invalidos o errores de validacion; la lista viaja en `errores`.
- `503`: Python no disponible.
- `403`: rol no autorizado.

### 3.14 POST /api/v1/parametros/actualizar-umbral

- Roles: Administrador, Analista financiero.
- Sin body.
- Hoy es un placeholder; responde `200`:

```json
{ "mensaje": "Umbral actualizado" }
```

No modifica la base. La configuracion real del IC se hace en `/api/v1/ic/configuracion`.

### 3.15 GET /api/v1/aprobaciones

- Roles: Administrador, Data Steward, Analista financiero, Auditor.
- Gerente y Usuario movil: `403`.
- Devuelve solo lotes `pendiente`.
- Respuesta `200`:

```json
[
  {
    "idLote": "b632cbfe-6226-41f3-a660-0a140e1f8913",
    "nombreArchivo": "matriz.csv",
    "fechaCarga": "2026-11-10T04:40:03.740214+00:00",
    "registrosTotales": 288,
    "registrosValidos": 288,
    "estadoCarga": "Exitoso",
    "estado": "pendiente",
    "idUsuarioEjecutor": "01a1bce8-569d-7a19-b657-1502d3016596",
    "idUsuarioDecision": null,
    "fechaDecision": null,
    "comentario": null
  }
]
```

### 3.16 POST /api/v1/aprobaciones/{idLote}/aprobar

- Rol: solo Analista financiero.
- Sin body.
- El aprobador se toma del JWT.
- `204`: aprobado y publicado. Ademas se difunde el estado nuevo por `/hubs/cotizaciones` con motivo `lote-publicado` (ver 3.22). Si la difusion falla, la aprobacion se mantiene y el error queda en el log.
- `403`: rol incorrecto o el mismo analista ejecuto el lote.
- `404`: lote inexistente.
- `409`: ya fue decidido o no admite la operacion.
- `422`: lote sin registros validos o sin pendientes.

### 3.17 POST /api/v1/aprobaciones/{idLote}/rechazar

- Rol: solo Analista financiero.
- Body obligatorio:

```json
{ "comentario": "Motivo del rechazo" }
```

- `204`: rechazado.
- `400`: body ausente o mal formado.
- `415`: sin `Content-Type: application/json`.
- `422`: comentario vacio o lote sin datos validos.
- `403`: rol incorrecto.
- `404`: lote inexistente.
- `409`: ya fue decidido.

### 3.18 GET /api/v1/ic/configuracion

- Rol: solo Administrador.
- Devuelve la version vigente.
- `200`:

```json
{
  "idVersion": "uuid",
  "numeroVersion": 1,
  "fechaVigencia": "2026-11-10T17:21:38+00:00",
  "motivo": "Version inicial",
  "idUsuario": "98c097d9-a661-4c29-ae77-b7a41945548a",
  "frecuenciaIc": "Mensual",
  "pesos": [
    { "dimension": "Rentabilidad", "peso": 0.35 }
  ],
  "umbrales": []
}
```

- `404`: no existe version.
- `403`: rol distinto de Administrador.

### 3.19 GET /api/v1/ic/configuracion/versiones

- Rol: solo Administrador.
- Devuelve hasta 100 versiones, de la mas reciente a la mas antigua.
- `200`: arreglo de configuraciones con el mismo contrato.

### 3.20 POST /api/v1/ic/configuracion/versiones

- Rol: solo Administrador.
- Body:

```json
{
  "motivo": "Ajuste de pesos",
  "frecuencia": "Mensual",
  "pesos": [
    { "dimension": "Rentabilidad", "peso": 0.35 },
    { "dimension": "Liquidez", "peso": 0.20 },
    { "dimension": "Solvencia", "peso": 0.20 },
    { "dimension": "Crecimiento", "peso": 0.25 }
  ],
  "umbrales": [
    {
      "codigoMetrica": "RNT-01",
      "limiteInferior": 0,
      "limiteSuperior": 1,
      "severidad": "Advertencia"
    }
  ]
}
```

Reglas:

- `motivo`: obligatorio, maximo 500.
- `frecuencia`: `Diaria`, `Mensual` o `Trimestral`.
- `pesos`: proporcion, no porcentaje. Suma `1.000000` con tolerancia `0.000001`.
- No se repiten dimensiones.
- Cada peso esta entre 0 y 1.
- `severidad`: `Informativa`, `Advertencia` o `Critica`.
- `limiteInferior <= limiteSuperior` si ambos vienen.
- `fechaVigencia` la asigna el servidor.
- La version es inmutable y aplica al siguiente calculo.

Respuesta `201`:

```json
{ "idVersion": "uuid" }
```

Errores:

- `403`: rol incorrecto.
- `422`: suma distinta, motivo vacio, dimension inexistente, metrica inexistente, severidad invalida o rango invertido.

### 3.21 GET /api/v1/exportar

- Autenticado. Los roles dependen del parametro `tipo` (Matriz de permisos v1.1 y HU-BE-02).
- Query:

| Parametro | Tipo | Default | Descripcion |
|---|---|---|---|
| `tipo` | `ranking`, `serie` | obligatorio | Recurso a exportar. `series` se acepta como alias de `serie`. |
| `formato` | `csv` | `csv` | Formato del archivo. Hoy solo `csv`; cualquier otro valor responde `400`. |
| `sector` | string | vacio | Solo `tipo=ranking`. Nombre exacto del sector. |
| `dimension` | `Rentabilidad`, `Liquidez`, `Solvencia`, `Crecimiento` | vacio | Solo `tipo=ranking`. |
| `periodo` | `Diaria`, `Mensual`, `Trimestral` | igual que la consulta original | `ranking` y `serie`. |
| `orden` | `posicion`, `entidad`, `sector`, `ic`, `variacionPct` | `ic` | Solo `tipo=ranking`. |
| `dir` | `asc`, `desc` | `desc` | Solo `tipo=ranking`. |
| `limit` | `1..200` | 50 | Solo `tipo=ranking`. |
| `offset` | `>= 0` | 0 | Solo `tipo=ranking`. |
| `idEntidad` | UUID | obligatorio en `tipo=serie` | Entidad de la serie OHLC. |

- CA1: el archivo refleja exactamente los filtros de la consulta original. `tipo=ranking` reutiliza
  `GET /api/v1/ranking`; `tipo=serie` reutiliza `GET /api/v1/entidades/{id}/ohlc`, con las mismas
  validaciones y los mismos errores (`400`, `404`, `503`).
- CA2, permisos:

| `tipo` | Roles con acceso | Sin acceso |
|---|---|---|
| `ranking` | Administrador, Data Steward, Analista financiero, Gerente / Directivo, Auditor | Usuario movil: `403` |
| `serie` | Los seis roles (series OHLC son de sensibilidad Publica) | ninguno |

  Para `Gerente / Directivo`, `posicion` y `cambioPosicion` se exportan vacios (HU-BE-02, decision D1).
- CA3, bitacora: cada exportacion exitosa registra un evento en `seguridad.auditorias` con
  `accion=exportacion` y un detalle `key=value` con `recurso`, `tipo`, `formato`, `filas`, `ip`,
  `estado` y `filtros`. Si el registro falla, la exportacion responde `503` y no se entrega el archivo.
- Respuesta `200`: `text/csv; charset=utf-8` con BOM UTF-8, separador `;` y decimales con coma
  (misma convencion que el CSV de carga de `POST /api/v1/cargas`). Cabecera `Content-Disposition`
  con nombre `ranking_aaaaMMdd_HHmmss.csv` o `serie_<entidad>_<periodo>_aaaaMMdd_HHmmss.csv`.
- Errores:
  - `400`: `tipo` invalido, `formato` distinto de `csv` o `idEntidad` ausente en `tipo=serie`.
  - `401`: sin token.
  - `403`: rol sin permiso para el `tipo` solicitado.
  - `503`: microservicio Python no disponible o fallo al registrar en la bitacora.

Ejemplo:

```bash
curl "https://siftc.onrender.com/api/v1/exportar?tipo=ranking&formato=csv&sector=Energia" \
  -H "Authorization: Bearer $TOKEN" \
  -o ranking.csv
```

### 3.22 POST /api/v1/diccionario/cargar

- HU-DD-08. Roles: **Administrador** y **Data Steward** (demas: `403`).
- `multipart/form-data` con el archivo en el campo `file`.
- Formato de `diccionario.csv` (seccion 2.1 de la HU): separador `;`, UTF-8, fila de
  encabezado con las 8 columnas `codigo`, `tipo`, `nombre`, `definicion`, `sinonimos`,
  `formula`, `unidad`, `clasificacion`. El orden no importa y las columnas de mas se ignoran.
- El cargue **reemplaza el contenido completo** de `analitica.diccionario`: la tabla queda
  igual al Excel de Frell. Si el archivo no es valido, se rechaza **sin modificar la tabla**.
- `database/diccionario.csv` es el snapshot vigente del Excel real
  (`Diccionario-SIFTC_Final.xlsx`): **123 filas** = 66 datos + 10 metricas + 47 terminos.
  Mapeo aplicado:
  - hoja **Diccionario** → `tipo=dato` (codigo = nombre tecnico, nombre = nombre de negocio,
    definicion = descripcion, unidad = unidad salvo "No aplica").
  - hoja **Glosario** → `tipo=metrica` cuando la formula trae codigo (`RNT-01`, `LIQ-01`,
    `END-01`, `CRE-01`, `CAL-01`, ...) y `tipo=termino` con codigo `GLO-<slug>` en el resto.
  - se excluye el termino marcado como **Reemplazado** y "Dato personal" queda
    `Restringido` (Ley 1581 / RNF05).
  - el Excel tiene 17 columnas fisicas (longitud, formato, nulabilidad, reglas, tabla y
    columna); el endpoint conserva solo las 8 del CSV, el resto sigue en el Excel.
- Valores admitidos: `tipo` = `dato`, `metrica`, `termino`; `clasificacion` = `Publico`,
  `Interno`, `Confidencial`, `Restringido` (se normaliza a la forma canonica).
- Respuesta `200`:

```json
{ "registros": 13 }
```

- Errores:
  - `401`: sin token. `403`: rol distinto de Administrador / Data Steward.
  - `422`: `diccionario.file.required` (sin archivo), `diccionario.csv.vacio`,
    `diccionario.columnas.faltan` (faltan columnas del encabezado, enumera cuáles),
    `diccionario.fila.invalida` (`Fila N: ...` con el motivo), `diccionario.codigo.duplicado`,
    `diccionario.csv.ilegible`.
  - `503`: `diccionario.carga.error` (fallo al reemplazar la tabla).

```bash
curl "https://siftc.onrender.com/api/v1/diccionario/cargar" \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@diccionario_prueba.csv;type=text/csv"
```

### 3.23 GET /api/v1/diccionario

- HU-DD-08. Cualquier usuario con sesion (los seis roles).
- Query:

| Parametro | Tipo | Default | Descripcion |
|---|---|---|---|
| `buscar` | string | obligatorio | Texto a buscar en nombre, codigo o sinonimo. |
| `tipo` | `dato`, `metrica`, `termino` | vacio | Filtro opcional por tipo. |

- Busqueda sin distinguir mayusculas (`ILIKE` en PostgreSQL) sobre `nombre`, `codigo` y
  `sinonimos`; devuelve como maximo **20** resultados ordenados por nombre.
- Filtro por clasificacion de sensibilidad (seccion 2.4 de la HU):

| Clasificacion | Roles que la ven |
|---|---|
| `Publico` | Los seis roles |
| `Interno` | Los seis roles (cualquier usuario con sesion) |
| `Confidencial` | Administrador, Data Steward, Analista financiero, Auditor |
| `Restringido` | **Nadie** desde la API (nunca aparece) |

- Respuesta `200` (arreglo):

```json
[
  { "codigo": "RNT-01", "tipo": "metrica", "nombre": "ROE",
    "definicion": "Rentabilidad sobre el patrimonio" },
  { "codigo": "RNT-02", "tipo": "metrica", "nombre": "ROA",
    "definicion": "Rentabilidad sobre los activos" }
]
```

- Errores: `401` sin token; `422` `diccionario.buscar.required` o `diccionario.tipo.invalid`.
- Rendimiento: menos de 2 s por busqueda (CA2; indice `ix_diccionario_nombre`).

```bash
curl "https://siftc.onrender.com/api/v1/diccionario?buscar=ROE&tipo=metrica" \
  -H "Authorization: Bearer $TOKEN"
```

### 3.24 GET /api/v1/diccionario/{codigo}

- HU-DD-08. Cualquier usuario con sesion; la ficha se filtra por la misma tabla de la 3.23.
- Respuesta `200` (`sinonimos` viaja como arreglo; `formula` y `unidad` en `null` si estan vacios):

```json
{
  "codigo": "RNT-01",
  "tipo": "metrica",
  "nombre": "ROE",
  "definicion": "Rentabilidad sobre el patrimonio",
  "formula": "utilidad_neta / patrimonio",
  "unidad": "%",
  "sinonimos": ["rentabilidad del patrimonio"],
  "clasificacion": "Interno"
}
```

- Respuesta `404` cuando el codigo no existe **y** cuando el rol no puede ver la
  clasificacion. Es el mismo `404` (mismo `code` `diccionario.no.encontrado` y mismo
  mensaje) en ambos casos a proposito: asi nadie puede enumerar los terminos
  Confidenciales o Restringidos que no le corresponden.

```bash
curl "https://siftc.onrender.com/api/v1/diccionario/RNT-01" \
  -H "Authorization: Bearer $TOKEN"
```

### 3.25 GET /api/v1/notificaciones/reglas

- HU-AD-10 / HU-MO-05 (CA2). Cualquier usuario con sesion.
- Devuelve **solo las reglas activas del usuario autenticado** (no hay endpoint para
  consultar las reglas de otro usuario).
- Respuesta `200` (arreglo):

```json
[
  { "idRegla": "0199...", "canal": "correo",
    "idEntidad": "4ebbf629-0d2d-46ef-b233-93421e13eaee",
    "umbral": 2.5, "activa": true, "fechaCreacion": "2026-11-16T23:10:00+00:00" },
  { "idRegla": "0199...", "canal": "ambos", "idEntidad": null,
    "umbral": null, "activa": true, "fechaCreacion": "2026-11-16T23:11:00+00:00" }
]
```

- `idEntidad: null` = todas las entidades. `umbral: null` = cualquier cambio.

### 3.26 POST /api/v1/notificaciones/reglas

- HU-AD-10 / HU-MO-05 (CA2). Cualquier usuario con sesion.
- Cuerpo:

```json
{ "canal": "ambos", "idEntidad": "4ebbf629-0d2d-46ef-b233-93421e13eaee", "umbral": 2.5 }
```

| Campo | Tipo | Obligatorio | Descripcion |
|---|---|---|---|
| `canal` | `correo`, `push`, `ambos` | si | Canal del aviso. `ambos` encola dos envios. |
| `idEntidad` | UUID o null | no | `null` = todas las entidades. |
| `umbral` | decimal o null | no | Variacion minima en % (valor absoluto). `null` = cualquier cambio. |

- Respuesta `200` con la regla creada (`NotificacionReglaDto`).
- Una regla repetida (mismo usuario, canal y entidad) devuelve `409`
  `notificacion.regla.duplicada`. Si la regla estaba **desactivada**, se reactiva con el
  umbral nuevo y devuelve `200`.
- Errores: `401`; `422` `notificacion.canal.invalid`, `notificacion.umbral.invalid`,
  `notificacion.entidad.no.existe`; `409` `notificacion.regla.duplicada`.

### 3.27 DELETE /api/v1/notificaciones/reglas/{idRegla}

- HU-AD-10 / HU-MO-05 (CA2). Desactiva (borrado logico) la regla propia.
- Respuesta `200` sin cuerpo. Regla inexistente o de otro usuario: `404`
  `notificacion.regla.no.encontrada` (no se filtra informacion).

### 3.28 POST /api/v1/notificaciones/tokens

- Registra el token FCM que entrega el frontend o la app movil.
- Cuerpo: `{ "plataforma": "web", "token": "<token FCM>" }` (`plataforma` = `web`,
  `android` o `ios`).
- El token es unico: si ya existia, se reasigna al usuario autenticado (cambio de sesion).
- Respuesta `200` con `NotificacionTokenDto`; **nunca devuelve el valor del token**.
- Errores: `401`; `422` `notificacion.token.plataforma.invalid`, `notificacion.token.required`.

### 3.29 DELETE /api/v1/notificaciones/tokens/{token}

- Da de baja (borrado fisico) un token propio.
- Respuesta `200`. Si no existe o es de otro usuario: `404` `notificacion.token.no.encontrado`.

### 3.30 GET /api/v1/notificaciones/envios

- HU-AD-10 / HU-MO-05 (CA1 y CA3). El **Administrador ve todos** los envios; los demas
  roles solo los propios.
- Query:

| Parametro | Tipo | Default | Descripcion |
|---|---|---|---|
| `estado` | `pendiente`, `enviado`, `fallido` | vacio | Filtro opcional. |
| `limite` | int 1..200 | 50 | Maximo de filas. |

- Respuesta `200` (arreglo de `NotificacionEnvioDto`, mas reciente primero). Con
  `fechaCreacion` y `fechaEnvio` se verifica el CA1 (envio en menos de 1 minuto).
- Errores: `401`; `422` `notificacion.envio.estado.invalid`,
  `notificacion.envio.limite.invalid`.

```bash
curl "https://siftc.onrender.com/api/v1/notificaciones/envios?estado=fallido&limite=20" \
  -H "Authorization: Bearer $TOKEN"
```

### 3.31 POST /api/v1/notificaciones/eventos

- HU-AD-10 / HU-MO-05 (CA1 y CA2). Roles: **Administrador** y **Analista financiero**.
  Es el punto de entrada para el ETL/backend cuando hay un evento relevante.
- Cuerpo: `{ "idEntidad": "uuid", "variacionPct": 3.5, "nombreEntidad": "opcional" }`.
- Evalua las reglas activas de todos los usuarios y encola los envios que cumplan
  entidad y umbral. Una regla `ambos` genera dos filas (correo y push).
- Respuesta `200`:

```json
{ "encolados": 2 }
```

- El worker en background envia la cola cada `Notificaciones:IntervaloSegundos`
  (10 s por defecto); si el envio falla, reintenta cada `ReintentoSegundos` (30 s) hasta
  3 intentos y deja el fallo en `seguridad.auditorias` (CA3).
- Errores: `401`; `403`; `422` `notificacion.evento.entidad.required`,
  `notificacion.entidad.no.existe`.

### 3.32 GET /api/v1/usuarios

- Roles: **Administrador**.
- Devuelve **solo los usuarios con `estado = activo`**, ordenados por primer apellido y
  nombre. Las bajas logicas (`inactivo`) no aparecen: el front nunca las recibe.
- Respuesta `200` (arreglo de `UsuarioDto`):

```json
[
  {
    "idUsuario": "01a1e716-87a8-739b-a9d8-1ff8b74d6b35",
    "email": "gerente@siftc.local",
    "primerNombre": "Ana",
    "segundoNombre": null,
    "primerApellido": "Perez",
    "segundoApellido": null,
    "idRol": "c43ddacf-b545-4190-b051-c8172e3026f0",
    "rol": "Gerente / Directivo",
    "estado": "activo"
  }
]
```

- Nunca incluye `passwordHash`.
- Errores: `401` sin token; `403` rol distinto de Administrador.

### 3.33 PUT /api/v1/usuarios/{id}

- Roles: **Administrador**.
- Edita los datos del usuario. El `id` va en la ruta; el cuerpo reemplaza los datos
  editables:
  
```json
{
  "email": "nuevo.correo@siftc.local",
  "primerNombre": "Ana",
  "segundoNombre": "Maria",
  "primerApellido": "Perez",
  "segundoApellido": "Gomez",
  "idRol": "c43ddacf-b545-4190-b051-c8172e3026f0",
  "password": "NuevaClave123*"
}
```

- `password` es **opcional**: si se omite o llega vacio, la contrasena actual se conserva.
- El correo se normaliza a minusculas y debe seguir siendo unico.
- `idRol` debe existir en `seguridad.roles`.
- Respuesta `200`: el `UsuarioDto` actualizado (sin `passwordHash`).
- Errores:
  - `404`: `usuario.no.encontrado`.
  - `409`: `usuario.duplicado` (el correo ya es de otro usuario).
  - `422`: datos invalidos, `usuario.rol.invalido`, `usuario.email.required`,
    `usuario.nombre.required`, `usuario.rol.required`.
- La edicion queda en auditoria como `usuario.actualizado`.

### 3.34 DELETE /api/v1/usuarios/{id}

- Roles: **Administrador**.
- **Baja logica**: no borra la fila. Cambia `estado` a `inactivo`, de modo que el usuario
  desaparece de `GET /api/v1/usuarios`, no puede iniciar sesion, pero conserva sus reglas,
  tokens, envios y auditoria.
- Es **idempotente**: repetir la baja de un usuario ya inactivo responde `200`.
- Respuesta `200`: sin cuerpo.
- Errores:
  - `404`: `usuario.no.encontrado`.
  - `409`: `usuario.ultimo.administrador` (no se puede dejar el sistema sin administradores
    activos).
  - `422`: `usuario.autoeliminar` (un administrador no puede desactivarse a si mismo).
- La baja queda en auditoria como `usuario.desactivado`.
### 3.35 Hub SignalR /hubs/cotizaciones

- HU-BE-04. Guia completa para el frontend: [TIEMPO_REAL_COTIZACIONES.md](TIEMPO_REAL_COTIZACIONES.md).
- Autenticado, los seis roles. El JWT va en `?access_token=` (el cliente SignalR lo agrega con `accessTokenFactory`).
- Solo el servidor envia. Evento unico: `cotizaciones`, con `ActualizacionCotizacionesDto`.
- Al conectar o reconectar, el cliente recibe el estado completo con motivo `estado-inicial`.
- Cada aprobacion de lote envia el estado completo a todos con motivo `lote-publicado`.
- Sin token o con token invalido el handshake responde `401`.

### 3.36 POST /api/v1/tiempo-real/emisiones-prueba

- Rol: Administrador.
- Solo responde si `TiempoReal:EmisionPruebaHabilitada` es `true` (por defecto `false`; `true` en Development). Si esta apagada: `404`.
- Envia el estado actual a todos los clientes del hub con motivo `prueba`; no modifica datos ni la `secuencia`.
- `202`: `{ "secuencia": 1794771796150, "generadoEn": "...", "entidades": 12 }`.
- La usa `SIFTC.LoadTests`. Procedimiento: [PRUEBA_CARGA_TIEMPO_REAL.md](PRUEBA_CARGA_TIEMPO_REAL.md).

---

## 4. DTOs

### AuthResponseDto

| Campo | Tipo | Descripcion |
|---|---|---|
| `token` | string | JWT. |
| `expiraEn` | int | Segundos de vigencia. |
| `usuario` | object | `id`, `nombre`, `rol`. |

### EntidadDto

| Campo | Tipo | Descripcion |
|---|---|---|
| `id` | UUID | Identificador. |
| `codigo` | string | Ticker. |
| `nombre` | string | Nombre. |
| `sector` | string | Sector. |
| `ic` | decimal? | Ultimo IC. |
| `variacion` | decimal? | Variacion absoluta. |
| `variacionPct` | decimal? | Variacion porcentual. |

### ActualizacionCotizacionesDto

| Campo | Tipo | Descripcion |
|---|---|---|
| `secuencia` | long | Version de los datos: milisegundos Unix de la ultima publicacion aprobada (0 si no hay). Solo crece cuando cambian los datos. |
| `motivo` | string | `estado-inicial`, `lote-publicado` o `prueba`. |
| `generadoEn` | string ISO 8601 | Momento UTC en que el servidor armo el mensaje. |
| `entidades` | `EntidadDto[]` | Estado completo del ticker, ordenado por codigo. |

### MetricaDto

| Campo | Tipo | Descripcion |
|---|---|---|
| `entidadId` | UUID | Entidad. |
| `codigo` | string | Ticker. |
| `nombre` | string | Entidad. |
| `sector` | string | Sector. |
| `fecha` | date | Periodo. |
| `codigoMetrica` | string | Codigo de metrica. |
| `nombreMetrica` | string | Nombre. |
| `dimension` | string | Dimension. |
| `formula` | string | Formula. |
| `frecuencia` | string | `Diaria`, `Mensual`, `Trimestral`. |
| `valor` | decimal? | Valor. |
| `valorNormalizado` | decimal? | Valor normalizado 0..1. |

### RankingItemDto

| Campo | Tipo | Descripcion |
|---|---|---|
| `posicion` | int? | Posicion; `null` para Gerente. |
| `cambioPosicion` | int? | Cambio; `null` para Gerente. |
| `entidadId` | UUID | Entidad. |
| `entidad` | string | Nombre. |
| `sector` | string | Sector. |
| `ic` | decimal | IC. |
| `variacionPct` | decimal | Variacion. |

### PublicacionPendienteDto

Ver ejemplo de `/api/v1/aprobaciones`.

### ConfiguracionIcDto

Ver ejemplo de `/api/v1/ic/configuracion`.

### DiccionarioResultadoDto (item de GET /api/v1/diccionario)

| Campo | Tipo | Descripcion |
|---|---|---|
| `codigo` | string | `RNT-01`, `utilidad_neta`, `GLO-IC-INDICE-DE-COMPETITIVIDAD`. |
| `tipo` | `dato`, `metrica`, `termino` | Tipo de fila. |
| `nombre` | string | Nombre o termino. |
| `definicion` | string | Definicion corta. |

### DiccionarioFichaDto (GET /api/v1/diccionario/{codigo})

| Campo | Tipo | Descripcion |
|---|---|---|
| `codigo` | string | Llave primaria de la ficha. |
| `tipo` | `dato`, `metrica`, `termino` | Tipo de fila. |
| `nombre` | string | Nombre o termino. |
| `definicion` | string | Definicion completa. |
| `formula` | string o null | Solo metricas. |
| `unidad` | string o null | Solo metricas. |
| `sinonimos` | string[] | Sinonimos partidos por coma (vacio si no hay). |
| `clasificacion` | `Publico`, `Interno`, `Confidencial`, `Restringido` | Sensibilidad (HU-DD-06). |

### CargaDiccionarioResponseDto (POST /api/v1/diccionario/cargar)

| Campo | Tipo | Descripcion |
|---|---|---|
| `registros` | int | Filas insertadas (el total del archivo valido). |

Ejemplos de CSV: `database/diccionario.csv` (snapshot real del Excel, 123 filas),
`docs/ejemplos/diccionario_prueba.csv` (13 filas, formato exacto) y
`docs/ejemplos/diccionario_columnas_faltantes.csv` (rechazado con `422`).

### UsuarioDto (GET /api/v1/usuarios y PUT /api/v1/usuarios/{id})

| Campo | Tipo | Descripcion |
|---|---|---|
| `idUsuario` | UUID | Identificador del usuario. |
| `email` | string | Correo de login (minusculas). |
| `primerNombre` | string | Primer nombre. |
| `segundoNombre` | string o null | Segundo nombre. |
| `primerApellido` | string | Primer apellido. |
| `segundoApellido` | string o null | Segundo apellido. |
| `idRol` | UUID | Rol asignado. |
| `rol` | string | Nombre del rol (`Administrador`, `Gerente / Directivo`, ...). |
| `estado` | `activo` o `inactivo` | En el listado siempre es `activo`. |

### NotificacionReglaDto (GET/POST /api/v1/notificaciones/reglas)

| Campo | Tipo | Descripcion |
|---|---|---|
| `idRegla` | UUID | Identificador de la regla. |
| `canal` | `correo`, `push`, `ambos` | Canal del aviso. |
| `idEntidad` | UUID o null | `null` = todas las entidades. |
| `umbral` | decimal o null | Variacion minima en %; `null` = cualquier cambio. |
| `activa` | bool | Las desactivadas no se devuelven. |
| `fechaCreacion` | datetime | Alta de la regla. |

### NotificacionTokenDto (POST /api/v1/notificaciones/tokens)

| Campo | Tipo | Descripcion |
|---|---|---|
| `idToken` | UUID | Identificador interno. |
| `plataforma` | `web`, `android`, `ios` | Origen del token. |
| `activo` | bool | Estado del token. |
| `fechaRegistro` | datetime | Alta del token. |

El valor del token FCM nunca se devuelve.

### NotificacionEnvioDto (GET /api/v1/notificaciones/envios)

| Campo | Tipo | Descripcion |
|---|---|---|
| `idEnvio` | UUID | Identificador del envio. |
| `idRegla` | UUID o null | Regla que lo genero. |
| `canal` | `correo`, `push` | Canal concreto del envio. |
| `asunto` | string | Asunto del correo o titulo del push. |
| `estado` | `pendiente`, `enviado`, `fallido` | Estado en la cola. |
| `intentos` | int | Intentos realizados. |
| `maxIntentos` | int | Tope de reintentos (3). |
| `ultimoError` | string o null | Ultimo error registrado (CA3). |
| `fechaCreacion` | datetime | Cuando entro a la cola. |
| `fechaUltimoIntento` | datetime o null | Ultimo intento de envio. |
| `fechaEnvio` | datetime o null | Cuando se envio correctamente. |
| `idEntidad` | UUID o null | Entidad que origino el aviso (la misma que viaja en el push). |

### RegistrarEventoResponseDto (POST /api/v1/notificaciones/eventos)

| Campo | Tipo | Descripcion |
|---|---|---|
| `encolados` | int | Filas de envio creadas por el evento. |

---

## 5. Estado actual y limitaciones conocidas

Estas limitaciones son parte del contrato actual y deben considerarse antes de consumir la API:

- `GET /api/v1/metricas` con `periodo=Diaria` solo devuelve metricas cuya frecuencia de catalogo sea diaria; no convierte datos mensuales en diarios.
- `GET /api/v1/entidades/{id}/ohlc` con `periodo=Diaria` devuelve los puntos disponibles de la fuente mensual; no inventa dias.
- `GET /api/v1/ranking` devuelve el ultimo periodo publicado; el parametro `periodo` se devuelve en la respuesta, pero no reagrupa el ranking.
- La frecuencia y los umbrales de la configuracion del IC se guardan versionados; los pesos ya los usa el ETL. La frecuencia y los umbrales se usaran en las HUs de periodicidad y alertas.
- `POST /api/v1/parametros/actualizar-umbral` es un placeholder y no persiste cambios.
- La lectura de matriz cruda y datos financieros detallados para Data Steward y Auditor no tiene endpoint implementado.
- La auditoria minima esta en curso: `GET /api/v1/exportar` ya registra cada exportacion en `seguridad.auditorias` (Script-22); la consulta de auditoria y sus endpoints siguen pendientes.
- El filtrado por sensibilidad campo a campo esta pendiente.
- Las notificaciones (HU-AD-10 / HU-MO-05) arrancan sin credenciales: si no se definen
  `Smtp__*` y `Firebase__CredentialsJson`, los envios quedan en la cola como `fallido`
  con el error correspondiente (CA3), no se simula el exito. La entrega real se valida
  cuando el equipo aporta las credenciales (ver `docs/NOTIFICACIONES.md`).
- El hub `/hubs/cotizaciones` guarda las conexiones en memoria: funciona con una sola instancia de la API (el despliegue actual en Render). Escalar a varias instancias exige un backplane (Redis o Azure SignalR).
- Las pruebas automatizadas actuales cubren validacion del IC; las pruebas por perfil de todos los endpoints deben integrarse en el repositorio de pruebas acordado.

---

## 6. Matriz de permisos

La fuente oficial es `docs/Matriz_Permisos_SIFTC_v1.1.pdf`. La fila de configuracion del IC es:

| Recurso | Admin | Data Steward | Analista | Gerente | Auditor | Usuario movil |
|---|---|---|---|---|---|---|
| Configuracion del IC: pesos, umbrales y periodos | E | SA | SA | SA | SA | SA |

`E` = escritura; `SA` = sin acceso.

---

## 7. Ejemplos cURL

### Login

```bash
curl -X POST "https://siftc.onrender.com/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"usuario":"admin@siftc.local","password":"Admin123*"}'
```

### Listar entidades

```bash
curl "https://siftc.onrender.com/api/v1/entidades?page=1&size=20&sort=ic&dir=desc" \
  -H "Authorization: Bearer $TOKEN"
```

### Configuracion del IC

```bash
curl "https://siftc.onrender.com/api/v1/ic/configuracion" \
  -H "Authorization: Bearer $TOKEN"
```

### Crear version del IC

```bash
curl -X POST "https://siftc.onrender.com/api/v1/ic/configuracion/versiones" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "motivo": "Ajuste de pesos",
    "frecuencia": "Mensual",
    "pesos": [
      {"dimension":"Rentabilidad","peso":0.35},
      {"dimension":"Liquidez","peso":0.20},
      {"dimension":"Solvencia","peso":0.20},
      {"dimension":"Crecimiento","peso":0.25}
    ],
    "umbrales": []
  }'
```
