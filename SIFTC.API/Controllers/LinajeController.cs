using MediatR;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using SIFTC.Api.Common;
using SIFTC.Application.UseCases.Linaje.Queries.ConsultarLinaje;

namespace SIFTC.Api.Controllers;

/// <summary>
/// Expone la cadena de trazabilidad (linaje) de un valor publicado.
/// El cálculo vive en el microservicio FastAPI; este controller actúa como proxy autenticado.
/// HU-BE-10 – Consultar linaje por API.
/// </summary>
[Authorize(Roles = RolesSistema.LinajeConsulta)]
[ApiController]
[Route("api/v1/linaje")]
public sealed class LinajeController(IMediator mediator) : BaseApiController
{
    [HttpGet("{idValor:guid}")]
    [EndpointSummary("Consulta el linaje de un valor publicado")]
    [EndpointDescription("""
        Roles admitidos: Administrador, Data Steward, Analista financiero y Auditor.
        Usuario móvil y Gerente / Directivo reciben 403 Forbidden.

        Devuelve la cadena de trazabilidad completa del valor indicado con los 6 nodos obligatorios:
        Fuente → Staging → Modelo → Métrica → Índice → Publicación.

        Cada nodo incluye:
        - identificador: UUID del registro en esa fase.
        - tipo: etapa de la cadena (Fuente, Staging, Modelo, Métrica, Índice, Publicación).
        - fecha: marca de tiempo UTC del proceso.
        - proceso: nombre del script, archivo o fórmula responsable.

        Respuestas:
        - 200: cadena de linaje completa.
        - 404: el valor no existe o aún no tiene linaje registrado.
        - 503: el microservicio de trazabilidad no está disponible.
        """)]
    [ProducesResponseType(typeof(SIFTC.Application.UseCases.Linaje.LinajeResponseDto), StatusCodes.Status200OK)]
    [ProducesResponseType<ProblemDetails>(StatusCodes.Status401Unauthorized, "application/problem+json")]
    [ProducesResponseType<ProblemDetails>(StatusCodes.Status403Forbidden, "application/problem+json")]
    [ProducesResponseType<ProblemDetails>(StatusCodes.Status404NotFound, "application/problem+json")]
    [ProducesResponseType<ProblemDetails>(StatusCodes.Status503ServiceUnavailable, "application/problem+json")]
    public async Task<IActionResult> Obtener(
        Guid idValor,
        CancellationToken cancellationToken)
    {
        var result = await mediator.Send(
            new ConsultarLinajeQuery(idValor, Request.Headers.Authorization.ToString()),
            cancellationToken);

        return HandleResult(result);
    }
}
