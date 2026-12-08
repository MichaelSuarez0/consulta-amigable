import narwhals as nw
import pandas as pd
import polars as pl
import pytest

from consulta_amigable.utils.df_cleaner import CCleaner

COLUMNAS_ESPERADAS = [
    "UBI_DPTO",
    "Departamento",
    "COD_SEC",
    "Sector",
    "pia",
    "pim",
    "certificacion",
    "compromiso_anual",
    "atencion_de_compromiso_mensual",
    "devengado",
    "girado",
    "avance_p",
    "year",
    "TipoGobierno",
]

NUMERICAS = [
    "pia",
    "pim",
    "certificacion",
    "compromiso_anual",
    "atencion_de_compromiso_mensual",
    "devengado",
    "girado",
    "avance_p",
]


DEPARTAMENTOS = {
    "01": "Amazonas",
    "02": "Áncash",
    "03": "Apurímac",
    "04": "Arequipa",
    "05": "Ayacucho",
    "06": "Cajamarca",
    "07": "Provincia constitucional del callao",
    "08": "Cusco",
    "09": "Huancavelica",
    "10": "Huánuco",
    "11": "Ica",
    "12": "Junín",
    "13": "La Libertad",
    "14": "Lambayeque",
    "15": "Lima",
    "16": "Loreto",
    "17": "Madre de Dios",
    "18": "Moquegua",
    "19": "Pasco",
    "20": "Piura",
    "21": "Puno",
    "22": "San Martín",
    "23": "Tacna",
    "24": "Tumbes",
    "25": "Ucayali",
    "98": "Exterior",
}


# ----------------------------------------------------------------- fixtures
@pytest.fixture(params=["pandas", "polars"])
def backend(request):
    return request.param


@pytest.fixture
def raw(backend, data_dir):
    ruta = data_dir / "sector_salud_raw.csv"
    return pd.read_csv(ruta) if backend == "pandas" else pl.read_csv(ruta)


@pytest.fixture
def limpio(raw):
    return CCleaner(nw.from_native(raw)).clean()


@pytest.fixture
def esperado(backend, data_dir):
    ruta = data_dir / "sector_salud.csv"
    # UBI_DPTO y COD_SEC deben leerse como texto para conservar el cero inicial ("01")
    if backend == "pandas":
        df = pd.read_csv(ruta, dtype={"UBI_DPTO": str, "COD_SEC": str})
    else:
        df = pl.read_csv(
            ruta, schema_overrides={"UBI_DPTO": pl.String, "COD_SEC": pl.String}
        )
    return nw.from_native(df)


# -------------------------------------------------------------- estructura
def test_columnas_y_orden(limpio):
    assert set(limpio.columns) == set(COLUMNAS_ESPERADAS)
    assert limpio.columns[:3] == ["UBI_DPTO", "Departamento", "year"]
    assert limpio.columns[-2:] == ["COD_SEC", "Sector"]


def test_no_pierde_ni_reordena_filas(raw, limpio):
    raw_nw = nw.from_native(raw)
    assert limpio.shape[0] == raw_nw.shape[0]
    assert limpio["year"].to_list() == raw_nw["year"].to_list()


# ------------------------------------------------------------------ splits
def test_codigos_de_departamento(limpio):
    codigos = limpio["UBI_DPTO"].to_list()
    assert all(isinstance(c, str) and len(c) == 2 for c in codigos)
    assert set(codigos) == {f"{i:02d}" for i in range(1, 26)} | {"98"}


def test_sector_separado(limpio):
    assert set(limpio["COD_SEC"].to_list()) == {"11"}
    assert set(limpio["Sector"].to_list()) == {"SALUD"}


def test_sin_nulos_ni_nan_textual(limpio):
    for col in ["UBI_DPTO", "Departamento", "COD_SEC", "Sector"]:
        valores = limpio[col].to_list()
        assert None not in valores, col
        assert "nan" not in valores, col


# ------------------------------------------------------------------- tipos
def test_tipos(limpio):
    esquema = limpio.schema
    assert esquema["year"] == nw.Int16
    for col in NUMERICAS:
        assert esquema[col].is_numeric(), col


def test_no_altera_valores_numericos(raw, limpio):
    raw_nw = nw.from_native(raw)
    for col in NUMERICAS:
        assert limpio[col].sum() == raw_nw[col].sum(), col


# ------------------------------------------------------------------- validación
def test_validacion_departamentos_un_anio(raw):
    df = nw.from_native(raw).filter(nw.col("year") == 2025)
    limpio = CCleaner(df).clean()

    assert limpio.shape[0] == len(DEPARTAMENTOS)
    obtenido = dict(zip(limpio["UBI_DPTO"].to_list(), limpio["Departamento"].to_list()))
    assert obtenido == DEPARTAMENTOS
