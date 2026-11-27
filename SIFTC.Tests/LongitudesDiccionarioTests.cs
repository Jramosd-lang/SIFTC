using SIFTC.Domain.Common;
using SIFTC.Domain.Entities;
using SIFTC.Domain.Enums;

namespace SIFTC.Tests;

/// <summary>
/// El backend respeta las longitudes del diccionario de datos (columna física):
/// usuarios (correo 120; nombres y apellidos 30) y métricas (código 10, nombre 80, fórmula 200).
/// Un valor más largo se rechaza con 422 en vez de llegar a la base y dar 500.
/// </summary>
public sealed class LongitudesDiccionarioTests
{
    private static readonly Guid Rol = Guid.NewGuid();

    private static Result<Usuario> CrearUsuario(string email = "ana@siftc.local", string nombre = "Ana", string apellido = "Pérez") =>
        Usuario.Create(email, "hash", nombre, apellido, Rol);

    [Fact]
    public void Usuario_con_longitudes_exactas_se_crea()
    {
        var correo = new string('a', 120 - "@x.co".Length) + "@x.co";

        var resultado = CrearUsuario(correo, new string('N', 30), new string('A', 30));

        Assert.True(resultado.IsSuccess);
    }

    [Fact]
    public void Usuario_con_correo_de_mas_de_120_caracteres_se_rechaza()
    {
        var correo = new string('a', 121 - "@x.co".Length) + "@x.co";

        var resultado = CrearUsuario(correo);

        Assert.True(resultado.IsFailure);
        Assert.Equal("usuario.longitud.invalid", resultado.Error.Code);
        Assert.Equal(ErrorType.Validation, resultado.Error.Type);
    }

    [Theory]
    [InlineData(31, 1)]
    [InlineData(1, 31)]
    public void Usuario_con_nombre_o_apellido_de_mas_de_30_caracteres_se_rechaza(int largoNombre, int largoApellido)
    {
        var resultado = CrearUsuario(nombre: new string('N', largoNombre), apellido: new string('A', largoApellido));

        Assert.True(resultado.IsFailure);
        Assert.Equal("usuario.longitud.invalid", resultado.Error.Code);
    }

    [Fact]
    public void Actualizar_usuario_rechaza_segundo_nombre_de_mas_de_30_caracteres()
    {
        var usuario = CrearUsuario().Value;

        var resultado = usuario.ActualizarDatos(
            "ana@siftc.local", "Ana", new string('S', 31), "Pérez", null, Rol);

        Assert.True(resultado.IsFailure);
        Assert.Equal("usuario.longitud.invalid", resultado.Error.Code);
        Assert.Null(usuario.SegundoNombre);
    }

    [Fact]
    public void Actualizar_usuario_acepta_segundos_nombres_dentro_del_limite()
    {
        var usuario = CrearUsuario().Value;

        var resultado = usuario.ActualizarDatos(
            "ana@siftc.local", "Ana", new string('S', 30), "Pérez", new string('P', 30), Rol);

        Assert.True(resultado.IsSuccess);
    }

    [Theory]
    [InlineData(11, 1, 1)]
    [InlineData(1, 81, 1)]
    [InlineData(1, 1, 201)]
    public void Metrica_con_texto_mas_largo_que_la_base_se_rechaza(int codigo, int nombre, int formula)
    {
        var resultado = Metrica.Create(
            new string('C', codigo),
            new string('N', nombre),
            new string('F', formula),
            Frecuencia.Mensual,
            Guid.NewGuid());

        Assert.True(resultado.IsFailure);
        Assert.Equal("metrica.longitud.invalid", resultado.Error.Code);
    }

    [Fact]
    public void Metrica_con_longitudes_exactas_se_crea()
    {
        var resultado = Metrica.Create(
            new string('C', 10),
            new string('N', 80),
            new string('F', 200),
            Frecuencia.Mensual,
            Guid.NewGuid());

        Assert.True(resultado.IsSuccess);
    }
}
