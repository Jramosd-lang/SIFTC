using SIFTC.Domain.Common;
namespace SIFTC.Domain.Entities;

public sealed class Usuario
{
    public Guid IdUsuario { get; private set; }
    public string Email { get; private set; } = null!;
    public string PrimerNombre { get; private set; } = null!;
    public string? SegundoNombre { get; private set; }
    public string PrimerApellido { get; private set; } = null!;
    public string? SegundoApellido { get; private set; }
    public string PasswordHash { get; private set; } = null!;
    public string Estado { get; private set; } = null!;
    public Guid IdRol { get; private set; }
    public RolSistema Rol { get; private set; } = null!;

    private Usuario() { }

    private Usuario(Guid idUsuario, string email, string passwordHash, string primerNombre, string primerApellido, Guid idRol)
    {
        IdUsuario = idUsuario;
        Email = email;
        PrimerNombre = primerNombre;
        PrimerApellido = primerApellido;
        PasswordHash = passwordHash;
        IdRol = idRol;
        Estado = "activo";
    }

    // 4. Factory Method: La única puerta de entrada válida para tu Handler
    public static Result<Usuario> Create(
        string email,
        string passwordHash,
        string primerNombre,
        string primerApellido,
        Guid idRol)
    {
        if (string.IsNullOrWhiteSpace(email))
            return Result.Failure<Usuario>(new Error("usuario.email.required", "El correo electrónico es obligatorio.", ErrorType.Validation));

        if (string.IsNullOrWhiteSpace(passwordHash))
            return Result.Failure<Usuario>(new Error("usuario.password.required", "El hash de la contraseña es obligatorio.", ErrorType.Validation));

        if (string.IsNullOrWhiteSpace(primerNombre) || string.IsNullOrWhiteSpace(primerApellido))
            return Result.Failure<Usuario>(new Error("usuario.nombre.required", "El primer nombre y el primer apellido son obligatorios.", ErrorType.Validation));
        if (idRol == Guid.Empty)
            return Result.Failure<Usuario>(new Error("usuario.rol.required", "El rol es obligatorio.", ErrorType.Validation));

        var longitud = MensajeLongitud(email, primerNombre, null, primerApellido, null);
        if (longitud is not null)
            return Result.Failure<Usuario>(new Error("usuario.longitud.invalid", longitud, ErrorType.Validation));

        return Result.Success(new Usuario(
            Guid.CreateVersion7(),
            email.Trim().ToLowerInvariant(),
            passwordHash,
            primerNombre.Trim(),
            primerApellido.Trim(),
            idRol
        ));
    }

    /// <summary>
    /// Actualiza los datos editables del usuario (no toca la contraseña ni el
    /// estado; para eso están <see cref="SetPasswordHash"/>, <see cref="Activate"/>
    /// y <see cref="Deactivate"/>). Mantiene las mismas validaciones del alta.
    /// </summary>
    public Result ActualizarDatos(
        string email,
        string primerNombre,
        string? segundoNombre,
        string primerApellido,
        string? segundoApellido,
        Guid idRol)
    {
        if (string.IsNullOrWhiteSpace(email))
            return Result.Failure(new Error("usuario.email.required", "El correo electrónico es obligatorio.", ErrorType.Validation));

        if (string.IsNullOrWhiteSpace(primerNombre) || string.IsNullOrWhiteSpace(primerApellido))
            return Result.Failure(new Error("usuario.nombre.required", "El primer nombre y el primer apellido son obligatorios.", ErrorType.Validation));

        if (idRol == Guid.Empty)
            return Result.Failure(new Error("usuario.rol.required", "El rol es obligatorio.", ErrorType.Validation));

        var longitud = MensajeLongitud(email, primerNombre, segundoNombre, primerApellido, segundoApellido);
        if (longitud is not null)
            return Result.Failure(new Error("usuario.longitud.invalid", longitud, ErrorType.Validation));

        Email = email.Trim().ToLowerInvariant();
        PrimerNombre = primerNombre.Trim();
        SegundoNombre = string.IsNullOrWhiteSpace(segundoNombre) ? null : segundoNombre.Trim();
        PrimerApellido = primerApellido.Trim();
        SegundoApellido = string.IsNullOrWhiteSpace(segundoApellido) ? null : segundoApellido.Trim();
        IdRol = idRol;

        return Result.Success();
    }

    // Longitudes de la base (diccionario: seguridad.usuarios): correo 120; nombres y apellidos 30.
    // Sin esta validación un valor largo llega a PostgreSQL y la API responde 500.
    public const int MaxCorreo = 120;
    public const int MaxNombre = 30;

    private static string? MensajeLongitud(
        string email,
        string primerNombre,
        string? segundoNombre,
        string primerApellido,
        string? segundoApellido)
    {
        if (email.Trim().Length > MaxCorreo)
            return $"El correo admite máximo {MaxCorreo} caracteres.";

        if (primerNombre.Trim().Length > MaxNombre
            || (segundoNombre?.Trim().Length ?? 0) > MaxNombre
            || primerApellido.Trim().Length > MaxNombre
            || (segundoApellido?.Trim().Length ?? 0) > MaxNombre)
            return $"Los nombres y apellidos admiten máximo {MaxNombre} caracteres cada uno.";

        return null;
    }

    public void SetPasswordHash(string passwordHash) => PasswordHash = passwordHash;
    public void Activate() => Estado = "activo";
    public void Deactivate() => Estado = "inactivo";
    public void Block() => Estado = "bloqueado";
}
