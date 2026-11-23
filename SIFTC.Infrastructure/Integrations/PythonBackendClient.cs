using System.Net;
using System.Net.Http.Headers;
using Microsoft.Extensions.Configuration;
using System.Text.Json;
using SIFTC.Application.Common.Interfaces.Integrations;
using SIFTC.Application.UseCases.Linaje;
using SIFTC.Application.UseCases.Matriz;
using SIFTC.Application.UseCases.Ranking;
using SIFTC.Domain.Common;

namespace SIFTC.Infrastructure.Integrations;

public sealed class PythonBackendClient(HttpClient httpClient, IConfiguration configuration) : IPythonBackendClient
{
    private static readonly JsonSerializerOptions JsonOptions = new(JsonSerializerDefaults.Web);

    // Token de servicio para el microservicio de Python. Si está configurado, reemplaza el token del usuario.
    private readonly string? _tokenServicio = configuration["PythonBackend:ServiceToken"];

    public async Task<Result<RankingResponseDto>> GetRankingAsync(
        RankingQuery query,
        string? authorization,
        CancellationToken cancellationToken = default)
    {
        var url = ConstruirUrlRanking(query);

        try
        {
            using var request = new HttpRequestMessage(HttpMethod.Get, url);
            AgregarAutorizacion(request, authorization);
            using var response = await httpClient.SendAsync(request, cancellationToken);

            if (!response.IsSuccessStatusCode)
            {
                return FalloDependencia<RankingResponseDto>(
                    "ranking.upstream_error",
                    "El microservicio de ranking no está disponible.");
            }

            var body = await response.Content.ReadAsStringAsync(cancellationToken);
            var ranking = JsonSerializer.Deserialize<RankingResponseDto>(body, JsonOptions);

            return ranking is null
                ? FalloDependencia<RankingResponseDto>("ranking.invalid_response", "El microservicio de ranking devolvió una respuesta inválida.")
                : Result.Success(ranking);
        }
        catch (TaskCanceledException) when (!cancellationToken.IsCancellationRequested)
        {
            return FalloDependencia<RankingResponseDto>("ranking.timeout", "El microservicio de ranking no respondió a tiempo.");
        }
        catch (HttpRequestException)
        {
            return FalloDependencia<RankingResponseDto>("ranking.unreachable", "No fue posible comunicarse con el microservicio de ranking.");
        }
        catch (JsonException)
        {
            return FalloDependencia<RankingResponseDto>("ranking.invalid_response", "El microservicio de ranking devolvió una respuesta inválida.");
        }
    }

    public async Task<Result<ValidacionMatrizResponse>> ValidarMatrizAsync(
        Stream archivo,
        string nombreArchivo,
        string contentType,
        string? authorization,
        CancellationToken cancellationToken = default)
    {
        using var form = new MultipartFormDataContent();
        using var fileContent = new StreamContent(archivo);
        fileContent.Headers.ContentType = new MediaTypeHeaderValue(
            string.IsNullOrWhiteSpace(contentType) ? "text/csv" : contentType);
        form.Add(fileContent, "file", string.IsNullOrWhiteSpace(nombreArchivo) ? "matriz.csv" : nombreArchivo);

        try
        {
            using var request = new HttpRequestMessage(HttpMethod.Post, "v1/validar-matriz") { Content = form };
            AgregarAutorizacion(request, authorization);
            using var response = await httpClient.SendAsync(request, cancellationToken);
            var body = await response.Content.ReadAsStringAsync(cancellationToken);

            if (response.StatusCode == HttpStatusCode.UnprocessableEntity)
            {
                using var documento = JsonDocument.Parse(body);
                var (mensaje, errores) = ParsearErrores(documento.RootElement);
                return Result.Success(new ValidacionMatrizResponse(false, mensaje, errores, null));
            }

            if (!response.IsSuccessStatusCode)
            {
                return FalloDependencia<ValidacionMatrizResponse>(
                    "matriz.upstream_error",
                    "El microservicio de validación no está disponible.");
            }

            if (string.IsNullOrWhiteSpace(body))
            {
                return Result.Success(new ValidacionMatrizResponse(true, null, [], null));
            }

            using var documentoExitoso = JsonDocument.Parse(body);
            return Result.Success(new ValidacionMatrizResponse(
                true,
                null,
                [],
                documentoExitoso.RootElement.Clone()));
        }
        catch (TaskCanceledException) when (!cancellationToken.IsCancellationRequested)
        {
            return FalloDependencia<ValidacionMatrizResponse>("matriz.timeout", "El microservicio de validación no respondió a tiempo.");
        }
        catch (HttpRequestException)
        {
            return FalloDependencia<ValidacionMatrizResponse>("matriz.unreachable", "No fue posible comunicarse con el microservicio de validación.");
        }
        catch (JsonException)
        {
            return FalloDependencia<ValidacionMatrizResponse>("matriz.invalid_response", "El microservicio de validación devolvió una respuesta inválida.");
        }
    }

    public async Task<Result<LinajeResponseDto>> GetLinajeAsync(
        Guid idValor,
        string? authorization,
        CancellationToken cancellationToken = default)
    {
        var url = $"linaje/{idValor}";

        try
        {
            using var request = new HttpRequestMessage(HttpMethod.Get, url);
            AgregarAutorizacion(request, authorization);
            using var response = await httpClient.SendAsync(request, cancellationToken);

            if (response.StatusCode == HttpStatusCode.NotFound)
            {
                return Result.Failure<LinajeResponseDto>(
                    new Error("linaje.not_found", "No se encontró el linaje para el valor indicado.", ErrorType.NotFound));
            }

            if (!response.IsSuccessStatusCode)
            {
                return FalloDependencia<LinajeResponseDto>(
                    "linaje.upstream_error",
                    "El microservicio de linaje no está disponible.");
            }

            var body = await response.Content.ReadAsStringAsync(cancellationToken);
            var raw = JsonSerializer.Deserialize<LinajeRawResponse>(body, JsonOptions);

            if (raw is null)
            {
                return FalloDependencia<LinajeResponseDto>(
                    "linaje.invalid_response",
                    "El microservicio de linaje devolvió una respuesta inválida.");
            }

            var dto = new LinajeResponseDto(
                raw.ValorId,
                raw.Linaje.Select(n => new NodoLinajeDto(
                    n.Identificador,
                    n.Tipo,
                    n.Fecha,
                    n.Proceso)).ToList());

            return Result.Success(dto);
        }
        catch (TaskCanceledException) when (!cancellationToken.IsCancellationRequested)
        {
            return FalloDependencia<LinajeResponseDto>(
                "linaje.timeout",
                "El microservicio de linaje no respondió a tiempo.");
        }
        catch (HttpRequestException)
        {
            return FalloDependencia<LinajeResponseDto>(
                "linaje.unreachable",
                "No fue posible comunicarse con el microservicio de linaje.");
        }
        catch (JsonException)
        {
            return FalloDependencia<LinajeResponseDto>(
                "linaje.invalid_response",
                "El microservicio de linaje devolvió una respuesta inválida.");
        }
    }

    // Raw DTOs internos para deserializar la respuesta del FastAPI
    private sealed record LinajeRawResponse(
        [property: System.Text.Json.Serialization.JsonPropertyName("valor_id")] string ValorId,
        [property: System.Text.Json.Serialization.JsonPropertyName("linaje")] IReadOnlyList<NodoLinajeRaw> Linaje);

    private sealed record NodoLinajeRaw(
        [property: System.Text.Json.Serialization.JsonPropertyName("identificador")] string Identificador,
        [property: System.Text.Json.Serialization.JsonPropertyName("tipo")] string Tipo,
        [property: System.Text.Json.Serialization.JsonPropertyName("fecha")] DateTimeOffset Fecha,
        [property: System.Text.Json.Serialization.JsonPropertyName("proceso")] string Proceso);

    private static string ConstruirUrlRanking(RankingQuery query)
    {
        var parametros = new List<string>();

        if (!string.IsNullOrWhiteSpace(query.Sector))
        {
            parametros.Add($"sector={Uri.EscapeDataString(query.Sector)}");
        }

        if (!string.IsNullOrWhiteSpace(query.Dimension))
        {
            parametros.Add($"dimension={Uri.EscapeDataString(query.Dimension)}");
        }

        parametros.Add($"periodo={Uri.EscapeDataString(PeriodoPython(query.Periodo))}");
        parametros.Add($"orden={Uri.EscapeDataString(query.Orden)}");
        parametros.Add($"dir={Uri.EscapeDataString(query.Dir)}");
        parametros.Add($"limit={query.Limit}");
        parametros.Add($"offset={query.Offset}");

        return "api/v1/ranking?" + string.Join("&", parametros);
    }

    // El microservicio FastAPI exige los valores en minúsculas: diario, mensual, trimestral.
    private static string PeriodoPython(string periodo) => periodo.ToLowerInvariant() switch
    {
        "diaria" or "diario" => "diario",
        "mensual" => "mensual",
        "trimestral" => "trimestral",
        _ => periodo.ToLowerInvariant()
    };

    private static (string? Mensaje, IReadOnlyList<JsonElement> Errores) ParsearErrores(JsonElement root)
    {
        if (root.ValueKind != JsonValueKind.Object || !root.TryGetProperty("detail", out var detail))
        {
            return ("El CSV contiene errores de validación.", []);
        }

        if (detail.ValueKind == JsonValueKind.Object)
        {
            var mensaje = detail.TryGetProperty("mensaje", out var mensajeElement) && mensajeElement.ValueKind == JsonValueKind.String
                ? mensajeElement.GetString()
                : null;

            var errores = new List<JsonElement>();
            if (detail.TryGetProperty("errores", out var erroresElement) && erroresElement.ValueKind == JsonValueKind.Array)
            {
                foreach (var error in erroresElement.EnumerateArray())
                {
                    errores.Add(error.Clone());
                }
            }

            return (mensaje, errores);
        }

        if (detail.ValueKind == JsonValueKind.Array)
        {
            var errores = detail.EnumerateArray().Select(error => error.Clone()).ToList();
            return ("Error de validación del microservicio.", errores);
        }

        return ("El CSV contiene errores de validación.", []);
    }

    private void AgregarAutorizacion(HttpRequestMessage request, string? authorization)
    {
        if (!string.IsNullOrWhiteSpace(_tokenServicio))
        {
            request.Headers.Authorization = new AuthenticationHeaderValue("Bearer", _tokenServicio.Trim());
            return;
        }

        if (!string.IsNullOrWhiteSpace(authorization))
        {
            request.Headers.TryAddWithoutValidation("Authorization", authorization.Trim());
        }
    }

    private static Result<T> FalloDependencia<T>(string codigo, string mensaje) =>
        Result.Failure<T>(new Error(codigo, mensaje, ErrorType.Dependency));
}
