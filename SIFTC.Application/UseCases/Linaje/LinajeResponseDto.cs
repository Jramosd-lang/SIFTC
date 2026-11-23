namespace SIFTC.Application.UseCases.Linaje;

/// <summary>
/// Cadena de trazabilidad de un valor publicado.
/// Espeja el schema LinajeResponse del microservicio FastAPI (HU-BE-10).
/// </summary>
/// <param name="ValorId">Identificador único del valor publicado consultado.</param>
/// <param name="Linaje">Los 6 nodos obligatorios: Fuente → Staging → Modelo → Métrica → Índice → Publicación.</param>
public sealed record LinajeResponseDto(
    string ValorId,
    IReadOnlyList<NodoLinajeDto> Linaje
);

/// <summary>
/// Un eslabón dentro de la cadena de trazabilidad.
/// </summary>
/// <param name="Identificador">Identificador único del registro, lote o valor en esta fase.</param>
/// <param name="Tipo">Categoría de la etapa: Fuente, Staging, Modelo, Métrica, Índice o Publicación.</param>
/// <param name="Fecha">Marca de tiempo UTC exacta en que ocurrió el proceso en esta fase.</param>
/// <param name="Proceso">Detalle del proceso, script, archivo o fórmula responsable.</param>
public sealed record NodoLinajeDto(
    string Identificador,
    string Tipo,
    DateTimeOffset Fecha,
    string Proceso
);
