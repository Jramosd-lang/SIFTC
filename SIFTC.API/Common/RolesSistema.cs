namespace SIFTC.Api.Common;

public static class RolesSistema
{
    public const string Administrador = "Administrador";
    public const string DataSteward = "Data Steward";
    public const string AnalistaFinanciero = "Analista financiero";
    public const string Gerente = "Gerente / Directivo";
    public const string Auditor = "Auditor";
    public const string UsuarioMovil = "Usuario móvil";

    public const string Consulta =
        Administrador + "," +
        DataSteward + "," +
        AnalistaFinanciero + "," +
        Gerente + "," +
        Auditor + "," +
        UsuarioMovil;

    public const string Ranking =
        Administrador + "," +
        DataSteward + "," +
        AnalistaFinanciero + "," +
        Gerente + "," +
        Auditor;

    public const string CargaMatriz = AnalistaFinanciero + "," + Administrador;

    public const string AprobacionesLectura =
        Administrador + "," +
        DataSteward + "," +
        AnalistaFinanciero + "," +
        Auditor;

    public const string AprobacionesDecision = AnalistaFinanciero;

    public const string Parametros = AnalistaFinanciero + "," + Administrador;

    public const string ParametrosLectura = Parametros + "," + Auditor;

    public const string AuditoriaLectura = Administrador + "," + Auditor;

    // HU-DD-08: carga del diccionario (Administrador y Data Steward).
    public const string DiccionarioCarga = Administrador + "," + DataSteward;

    // HU-AD-10: ingreso de eventos que disparan notificaciones (ETL/backend).
    public const string NotificacionesEvento = Administrador + "," + AnalistaFinanciero;

    // Matriz financiera cruda (Confidencial). Según la matriz: Data Steward y Auditor leen.
    public const string MatrizCrudaLectura = DataSteward + "," + Auditor;

    // HU-BE-10: consulta de linaje. Auditor, Admin, Data Steward y Analista.
    public const string LinajeConsulta =
        Administrador + "," +
        DataSteward + "," +
        AnalistaFinanciero + "," +
        Auditor;
}
