using MediatR;
using SIFTC.Domain.Common;

namespace SIFTC.Application.UseCases.Linaje.Queries.ConsultarLinaje;

/// <summary>
/// Consulta el linaje completo de un valor publicado por su identificador.
/// El cálculo vive en el microservicio FastAPI (GET /linaje/{id_valor}).
/// </summary>
/// <param name="IdValor">Identificador UUID del valor publicado.</param>
/// <param name="Authorization">Encabezado Authorization del request original (se reenvía al microservicio).</param>
public sealed record ConsultarLinajeQuery(
    Guid IdValor,
    string? Authorization
) : IRequest<Result<LinajeResponseDto>>;
