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

    def __init__(self, df: nw.DataFrame):
        self.df = df
        self.df_clean: nw.DataFrame

    def _split_column(
        self, source_col: str, new_cols: list[str], delimiter: str, max_splits=None
    ):
        """
        Divide una columna en dos nuevas columnas eliminando la original.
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
            if col.lower() in "departamento" or "departamento" in col.lower():
                s = self.df[col].cast(nw.String).str.strip_chars()
                self.df = self.df.with_columns(
                    nw.from_native(
                        ubg.validate_departamento(s, on_error="capitalize"),
                        series_only=True,
                    )
                )

            elif col.lower() in "provincia" or "provincia" in col.lower():
                s = self.df[col].cast(nw.String).str.strip_chars()
                self.df = self.df.with_columns(
                    nw.from_native(
                        ubg.validate_provincia(s, on_error="capitalize"),
                        series_only=True,
                    )
                )

            elif col.lower() in "distrito" or "distrito" in col.lower():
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
        - Convierte las últimas 8 columnas a numéricas.
        - Normaliza los nombres de departamentos, provincias o distritos si existen (SAN MARTIN -> San Martín)
        - Guarda los datos procesados en un nuevo archivo.
        """

        if "DepartamentoMeta" in list(self.df.columns):
            self.df = self.df.rename({"DepartamentoMeta": "Departamento"})

        empty_cols = [col for col in self.df.columns if col == ""]
        if empty_cols:
            self.df = self.df.drop(*empty_cols)

        # Aplicar split de columnas y mantener el orden
        columnas_nuevas = []
        primera_columna = [
            c for c in [self.df.columns[0]] if c not in [e[0] for e in self.encabezados]
        ]
        for source_col, new_cols, delimiter in self.encabezados:
            if source_col in list(
                self.df.columns
            ):  # TODO: Verificar que los nombres de las columnas raw estén tal cual
                self.df = self._split_column(source_col, new_cols, delimiter)
                columnas_nuevas.extend(new_cols)

        # Obtener columnas restantes (las que no fueron afectadas por el split)
        columnas_restantes = [
            col
            for col in self.df.columns
            if col not in primera_columna + columnas_nuevas
        ]

        # Reordenar: Primera columna original → columnas del split → otras columnas
        self.df = self.df.select(primera_columna + columnas_nuevas + columnas_restantes)

        # 2. Normalizar nombres de departamentos y provincias
        self.normalize_dep_column()
        # 1. Convertir las últimas 8 columnas a numéricas
        numericas = self.convert_to_numeric(self.df.select(self.df.columns[-8:]))
        self.df_clean = self.df.with_columns(*[numericas[c] for c in numericas.columns])

        return self.df_clean
