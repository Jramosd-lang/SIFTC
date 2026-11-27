using SIFTC.Domain.Common;
using SIFTC.Domain.Enums;
namespace SIFTC.Domain.Entities;
public sealed class Metrica
{
    public Guid IdMetrica { get; private set; }
    public string Codigo { get; private set; } = null!;
    public string Nombre { get; private set; } = null!;
    public string Formula { get; private set; } = null!;
    public Frecuencia Frecuencia { get; private set; }
    public Guid IdDimension { get; private set; }
    public Dimension Dimension { get; private set; } = null!;
    private Metrica() { }
    private Metrica(string codigo, string nombre, string formula, Frecuencia frecuencia, Guid idDimension) { IdMetrica = Guid.CreateVersion7(); Codigo = codigo; Nombre = nombre; Formula = formula; Frecuencia = frecuencia; IdDimension = idDimension; }
    public static Result<Metrica> Create(string codigo, string nombre, string formula, Frecuencia frecuencia, Guid idDimension)
    {
        if (string.IsNullOrWhiteSpace(codigo) || string.IsNullOrWhiteSpace(nombre) || string.IsNullOrWhiteSpace(formula)) return Result.Failure<Metrica>(new Error("metrica.required", "Código, nombre y fórmula son obligatorios.", ErrorType.Validation));
        // Longitudes de la base (diccionario: analitica.dim_metrica): código 10, nombre 80, fórmula 200.
        if (codigo.Trim().Length > 10 || nombre.Trim().Length > 80 || formula.Trim().Length > 200) return Result.Failure<Metrica>(new Error("metrica.longitud.invalid", "El código admite máximo 10 caracteres, el nombre 80 y la fórmula 200.", ErrorType.Validation));
        if (!Enum.IsDefined(frecuencia)) return Result.Failure<Metrica>(new Error("metrica.frecuencia.invalid", "La frecuencia no es válida.", ErrorType.Validation));
        if (idDimension == Guid.Empty) return Result.Failure<Metrica>(new Error("metrica.dimension.required", "La dimensión es obligatoria.", ErrorType.Validation));
        return Result.Success(new Metrica(codigo.Trim().ToUpperInvariant(), nombre.Trim(), formula.Trim(), frecuencia, idDimension));
    }
}
