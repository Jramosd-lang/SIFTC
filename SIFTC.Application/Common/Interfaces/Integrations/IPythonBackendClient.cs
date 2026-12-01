using SIFTC.Application.UseCases.Linaje;
using SIFTC.Application.UseCases.Matriz;
using SIFTC.Application.UseCases.Ranking;
using SIFTC.Domain.Common;

namespace SIFTC.Application.Common.Interfaces.Integrations;

public interface IPythonBackendClient
{
    Task<Result<RankingResponseDto>> GetRankingAsync(
        RankingQuery query,
        string? authorization,
        CancellationToken cancellationToken = default);

    Task<Result<ValidacionMatrizResponse>> ValidarMatrizAsync(
        Stream archivo,
        string nombreArchivo,
        string contentType,
        string? authorization,
        CancellationToken cancellationToken = default);

    /// <summary>
    /// Consulta la cadena de linaje de un valor publicado.
    /// Llama a GET /linaje/{id_valor} en el microservicio FastAPI (HU-BE-10).
    /// </summary>
    Task<Result<LinajeResponseDto>> GetLinajeAsync(
        Guid idValor,
        string? authorization,
        CancellationToken cancellationToken = default);
}
