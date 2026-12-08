import re

import narwhals as nw
import ubigeos_peru as ubg


class CCleaner:
    encabezados = [
        ("Departamento", ["UBI_DPTO", "Departamento"], ":"),
        ("Provincia", ["UBI_PROV", "Provincia"], ":"),
        ("Municipalidad", ["UBI_DIST", "COD_SIAF", "Municipalidad"], "-|:"),
        ("Sector", ["COD_SEC", "Sector"], ":"),
        ("Pliego", ["COD_PLI", "Pliego"], ":"),
        ("Unidad Ejecutora", ["UE", "SEC_EJEC", "Unidad Ejecutora"], "-|:"),
    ]

    # Columnas separadas que se quedan al inicio; el resto de separadas va al final
    SPLIT_AL_INICIO = {"Departamento", "Provincia", "Municipalidad"}

    def __init__(self, df: nw.DataFrame):
        self.df = df
        self.df_clean: nw.DataFrame

    def _split_column(
        self, source_col: str, new_cols: list[str], delimiter: str, max_splits=None
    ):
        """
        Divide una columna en dos o más columnas nuevas eliminando la original.
        """
        if max_splits is None:
            max_splits = len(new_cols) - 1

        # Dividir la columna y asignar a las nuevas columnas
        partes = [
            [str(p).strip() for p in re.split(delimiter, str(v), maxsplit=max_splits)]
            for v in self.df.get_column(source_col).to_list()
        ]
        self.df = self.df.drop(source_col)
        for i, nombre in enumerate(new_cols):
            valores = [p[i] if i < len(p) else "nan" for p in partes]
            self.df = self.df.with_columns(
                nw.new_series(
                    nombre, valores, nw.String, backend=self.df.implementation
                )
            )

        return self.df

    @staticmethod
    def convert_to_numeric(df: nw.DataFrame):
        """
        Limpia múltiples columnas numéricas eliminando comas y convierte a tipo numérico.
        Las columnas que no se pueden convertir se dejan sin cambios.
        """
        tipos_directos = {"year": nw.Int16}  # columnas que se castean directo a su tipo

        for col in df.columns:
            try:
                if col in tipos_directos:
                    expr = nw.col(col).cast(tipos_directos[col])
                else:
                    expr = (
                        nw.col(col)
                        .cast(nw.String)
                        .str.replace_all(",", "", literal=True)
                        .cast(nw.Float64)
                    )
                df = df.with_columns(expr)
            except (ValueError, nw.exceptions.InvalidOperationError):
                pass

        return df

    def normalize_dep_column(self):
        for col in self.df.columns:
            nombre = col.lower()

            if "departamento" in nombre:
                s = self.df[col].cast(nw.String).str.strip_chars()
                self.df = self.df.with_columns(
                    nw.from_native(
                        ubg.validate_departamento(s, on_error="capitalize"),
                        series_only=True,
                    )
                )

            elif "provincia" in nombre:
                s = self.df[col].cast(nw.String).str.strip_chars()
                self.df = self.df.with_columns(
                    nw.from_native(
                        ubg.validate_provincia(s, on_error="capitalize"),
                        series_only=True,
                    )
                )

            elif "distrito" in nombre:
                s = self.df[col].cast(nw.String).str.strip_chars()
                self.df = self.df.with_columns(
                    nw.from_native(
                        ubg.validate_distrito(s, on_error="capitalize"),
                        series_only=True,
                    )
                )

    def clean(self):
        """
        Función principal para procesar los archivos extraídos de Consulta Amigable.
        - Separa código y descripción de las columnas que lo requieran.
        - Departamento, Provincia y Municipalidad se quedan al inicio;
          Sector, Pliego y Unidad Ejecutora separados van al final.
        - Normaliza los nombres de departamentos, provincias o distritos si existen
          (SAN MARTIN -> San Martín).
        - Convierte las últimas 8 columnas "restantes" a numéricas.
        """

        if "DepartamentoMeta" in list(self.df.columns):
            self.df = self.df.rename({"DepartamentoMeta": "Departamento"})

        empty_cols = [col for col in self.df.columns if col == ""]
        if empty_cols:
            self.df = self.df.drop(*empty_cols)

        primera_columna = [
            c for c in [self.df.columns[0]] if c not in [e[0] for e in self.encabezados]
        ]

        # Aplicar split de columnas, separando las que van al inicio y al final
        columnas_inicio = []  # Departamento, Provincia, Municipalidad
        columnas_final = []  # Sector, Pliego, Unidad Ejecutora
        for source_col, new_cols, delimiter in self.encabezados:
            if source_col in list(self.df.columns):
                self.df = self._split_column(source_col, new_cols, delimiter)
                if source_col in self.SPLIT_AL_INICIO:
                    columnas_inicio.extend(new_cols)
                else:
                    columnas_final.extend(new_cols)

        # Columnas que no fueron afectadas por el split
        columnas_restantes = [
            col
            for col in self.df.columns
            if col not in primera_columna + columnas_inicio + columnas_final
        ]

        # Reordenar: primera columna -> split geográfico -> resto -> split al final
        orden = primera_columna + columnas_inicio + columnas_restantes + columnas_final

        # "year" siempre en la columna 3 (posición 2, contando desde 0)
        if "year" in orden:
            orden.remove("year")
            orden.insert(min(2, len(orden)), "year")

        self.df = self.df.select(orden)

        # Normalizar nombres de departamentos, provincias y distritos
        self.normalize_dep_column()

        # Las numéricas salen de las columnas "restantes", nunca de las separadas,
        # así se conservan los ceros iniciales de códigos como "01" o "05"
        cols_numericas = columnas_restantes[-8:]
        numericas = self.convert_to_numeric(self.df.select(cols_numericas))
        self.df_clean = self.df.with_columns(*[numericas[c] for c in numericas.columns])

        return self.df_clean
