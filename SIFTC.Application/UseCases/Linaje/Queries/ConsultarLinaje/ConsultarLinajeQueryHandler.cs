using MediatR;
using SIFTC.Application.Common.Interfaces.Integrations;
using SIFTC.Domain.Common;

namespace SIFTC.Application.UseCases.Linaje.Queries.ConsultarLinaje;

/// <summary>
/// Delega la consulta de linaje al microservicio FastAPI a través de IPythonBackendClient.
/// No tiene lógica de negocio propia: valida el ID y pasa la llamada al cliente HTTP.
/// </summary>
public sealed class ConsultarLinajeQueryHandler(IPythonBackendClient pythonBackendClient)
    : IRequestHandler<ConsultarLinajeQuery, Result<LinajeResponseDto>>
{
    public async Task<Result<LinajeResponseDto>> Handle(
        ConsultarLinajeQuery request,
        CancellationToken cancellationToken)
    {
        if (request.IdValor == Guid.Empty)
        {
            return Result.Failure<LinajeResponseDto>(
                new Error("linaje.id.invalid", "El identificador del valor no puede ser vacío.", ErrorType.Validation));
        }

        return await pythonBackendClient.GetLinajeAsync(
            request.IdValor,
            request.Authorization,
            cancellationToken);
    }
}
