# Cotizaciones en tiempo real (HU-BE-04) - Guía para el frontend

El ticker del tablero se actualiza solo, sin recargar la página, usando **SignalR** (WebSocket) contra el backend .NET.
No se usa Firebase.

## 1. Resumen rápido

| Dato | Valor |
|---|---|
| URL producción | `https://siftc.onrender.com/hubs/cotizaciones` |
| URL local | `http://localhost:5057/hubs/cotizaciones` |
| Librería | `@microsoft/signalr` (npm) |
| Autenticación | El mismo JWT de `POST /api/v1/auth/login`, entregado con `accessTokenFactory` |
| Roles | Los seis roles del sistema |
| Evento que se escucha | `cotizaciones` |
| Métodos que el front invoca | Ninguno: solo el servidor envía |

## 2. Qué envía el servidor

Siempre el mismo evento, `cotizaciones`, con el **estado completo** del ticker:

```json
{
  "secuencia": 1794771796150,
  "motivo": "lote-publicado",
  "generadoEn": "2026-11-15T19:48:17.0723482+00:00",
  "entidades": [
    {
      "id": "4ebbf629-0d2d-46ef-b233-93421e13eaee",
      "codigo": "ENT001",
      "nombre": "Andina Energia S.A.",
      "sector": "Energia",
      "ic": 55.042,
      "variacion": -0.52,
      "variacionPct": -0.9555
    }
  ]
}
```

- `entidades` tiene exactamente los mismos campos que `GET /api/v1/entidades`, ordenada por `codigo`. Se puede reemplazar la lista del ticker completa.
- `motivo`:
  - `estado-inicial`: llega apenas se conecta o se reconecta el cliente (CA 2: recibe el último estado).
  - `lote-publicado`: un Analista financiero aprobó un lote y hay nuevos valores del IC (CA 1).
  - `prueba`: emisión manual de la prueba de carga. Trae la misma `secuencia` que el último estado, así que la regla de abajo la descarta sola.
- `secuencia`: versión de los datos. Solo aumenta cuando cambian los datos.

### Regla para no mostrar duplicados

Guardar la última `secuencia` aplicada y **aplicar un mensaje solo si su `secuencia` es mayor**:

```ts
let ultimaSecuencia = -1;

function alRecibir(mensaje: ActualizacionCotizaciones) {
  if (mensaje.secuencia <= ultimaSecuencia) return; // ya lo tengo
  ultimaSecuencia = mensaje.secuencia;
  setEntidades(mensaje.entidades);
}
```

Con esto, al reconectarse no se repinta nada si no hubo cambios, y si hubo cambios mientras estaba desconectado los recibe de inmediato en el `estado-inicial`.

## 3. Instalación

```bash
npm install @microsoft/signalr
```

## 4. Conexión (TypeScript)

```ts
import * as signalR from "@microsoft/signalr";

export interface EntidadDto {
  id: string;
  codigo: string;
  nombre: string;
  sector: string;
  ic: number | null;
  variacion: number | null;
  variacionPct: number | null;
}

export interface ActualizacionCotizaciones {
  secuencia: number;
  motivo: "estado-inicial" | "lote-publicado" | "prueba";
  generadoEn: string;
  entidades: EntidadDto[];
}

const API_URL = import.meta.env.VITE_API_URL; // ej. https://siftc.onrender.com

export function crearConexionCotizaciones(obtenerToken: () => string | null) {
  return new signalR.HubConnectionBuilder()
    .withUrl(`${API_URL}/hubs/cotizaciones`, {
      accessTokenFactory: () => obtenerToken() ?? "",
      // Recomendado: WebSocket directo. Evita la llamada /negotiate y con ello los problemas de CORS.
      transport: signalR.HttpTransportType.WebSockets,
      skipNegotiation: true,
    })
    // Reintenta a los 0, 2, 5, 10 y 30 segundos; después se maneja en onclose.
    .withAutomaticReconnect([0, 2000, 5000, 10000, 30000])
    .configureLogging(signalR.LogLevel.Warning)
    .build();
}
```

## 5. Ejemplo con React

```tsx
import { useEffect, useRef, useState } from "react";
import * as signalR from "@microsoft/signalr";
import { crearConexionCotizaciones, type ActualizacionCotizaciones, type EntidadDto } from "./cotizaciones";

export function useCotizacionesEnVivo(obtenerToken: () => string | null) {
  const [entidades, setEntidades] = useState<EntidadDto[]>([]);
  const [conectado, setConectado] = useState(false);
  const ultimaSecuencia = useRef(-1);

  useEffect(() => {
    const conexion = crearConexionCotizaciones(obtenerToken);
    let detenido = false;

    conexion.on("cotizaciones", (mensaje: ActualizacionCotizaciones) => {
      if (mensaje.secuencia <= ultimaSecuencia.current) return;
      ultimaSecuencia.current = mensaje.secuencia;
      setEntidades(mensaje.entidades);
    });

    conexion.onreconnecting(() => setConectado(false));
    // Al reconectar el servidor envía solo el "estado-inicial": no hay que pedir nada.
    conexion.onreconnected(() => setConectado(true));
    conexion.onclose(() => {
      setConectado(false);
      if (!detenido) setTimeout(iniciar, 5000); // se agotaron los reintentos automáticos
    });

    async function iniciar() {
      try {
        await conexion.start();
        setConectado(true);
      } catch (error) {
        // 401: token vencido o inválido. Enviar al login en lugar de reintentar.
        if (String(error).includes("401")) return;
        if (!detenido) setTimeout(iniciar, 5000);
      }
    }

    iniciar();
    return () => {
      detenido = true;
      conexion.stop();
    };
  }, [obtenerToken]);

  return { entidades, conectado };
}
```

Uso:

```tsx
const { entidades, conectado } = useCotizacionesEnVivo(() => localStorage.getItem("token"));
```

Sugerencias de interfaz:
- Mostrar un indicador "En vivo / Reconectando" con `conectado`.
- Cargar la tabla inicial con `GET /api/v1/entidades` si se necesita paginación o filtros; el hub siempre manda la lista completa.

## 6. CORS

- **Con `transport: WebSockets` y `skipNegotiation: true` (recomendado) no hay CORS de por medio**: el navegador abre el WebSocket directo y no hace la petición `POST /negotiate`.
- Si se usa la configuración por defecto de SignalR (con `/negotiate`), el navegador envía esa petición con credenciales. Hoy la API permite cualquier origen (`AllowAnyOrigin`), y el navegador **rechaza** esa combinación con un error de CORS. Hay dos salidas:
  1. En el front, agregar `withCredentials: false` en las opciones de `withUrl`.
  2. En el backend, configurar los orígenes reales del front:
     ```
     Cors__AllowAnyOrigin=false
     Cors__AllowedOrigins__0=https://<dominio-del-front>
     ```
     Con orígenes explícitos la API ya habilita credenciales para SignalR. Para esto hay que pasarle al equipo de backend el dominio del front en producción.

## 7. Token y sesión

- El token se valida al conectar. Si vence mientras la conexión está abierta, la conexión sigue viva hasta que se corte.
- En una reconexión con el token vencido, el servidor responde `401`: hay que mandar al usuario al login (el ejemplo deja de reintentar en ese caso).
- `accessTokenFactory` se llama en cada (re)conexión, así que siempre toma el token más reciente.

## 8. Render

- La API corre en **una sola instancia**, que es lo que soporta esta implementación (las conexiones viven en memoria del servidor).
- Si el plan de Render es gratuito, el servicio se duerme tras unos minutos sin tráfico y el primer arranque puede tardar cerca de un minuto. La reconexión automática lo cubre; conviene mostrar "Conectando..." mientras tanto.
- El servidor envía un ping cada 15 s para que el proxy de Render no cierre la conexión, y da por caído un cliente que no responde en 30 s.

## 9. Problemas comunes

| Síntoma | Causa probable | Qué hacer |
|---|---|---|
| `401` al conectar | Token ausente, vencido o de otro entorno | Volver a iniciar sesión; revisar `accessTokenFactory`. |
| Error de CORS en `/negotiate` | Se está usando negotiate con `AllowAnyOrigin` | Usar `skipNegotiation: true` + WebSockets (sección 6). |
| Conecta pero no llega nada | Se escucha otro nombre de evento | El evento es `cotizaciones`. |
| Llegan mensajes "repetidos" | No se aplica la regla de `secuencia` | Ver sección 2. |
| Tarda mucho la primera conexión | Render despertando el servicio | Esperar; la reconexión automática lo resuelve. |

## 10. Probar sin tocar el front

1. Iniciar sesión en `/docs` (Scalar) y copiar el token.
2. Conectar con el ejemplo de la sección 4: llega un mensaje `estado-inicial`.
3. Aprobar un lote con un Analista financiero (`POST /api/v1/aprobaciones/{idLote}/aprobar`): llega `lote-publicado`.
