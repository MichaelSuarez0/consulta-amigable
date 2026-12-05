import re
from pathlib import Path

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

    def __init__(self, input: nw.DataFrame, output_path: Path):
        self.input = input
        self.df = self.input
        self.output_path = output_path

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
        """
        df = df.select(
            nw.all()
            .cast(nw.String)
            .str.replace_all(",", "", literal=True)
            .cast(nw.Float64)
        )
        return df

    def normalize_dep_column(self):
        for col in self.df.columns:
            if col.lower() in "departamento" or "departamento" in col.lower():
                s = self.df[col].cast(nw.String).str.strip_chars()
                self.df = self.df.with_columns(
                    ubg.validate_departamento(s, on_error="capitalize")
                )

            elif col.lower() in "provincia" or "provincia" in col.lower():
                s = self.df[col].cast(nw.String).str.strip_chars()
                self.df = self.df.with_columns(
                    ubg.validate_provincia(s, on_error="capitalize")
                )

            elif col.lower() in "distrito" or "distrito" in col.lower():
                s = self.df[col].cast(nw.String).str.strip_chars()
                self.df = self.df.with_columns(
                    ubg.validate_distrito(s, on_error="capitalize")
                )

    def save_data(self):
        """
        Guarda los datos extraídos en un archivo Excel.
        """
        guardado = False
        while not guardado:
            try:
                self.df.to_pandas().to_excel(self.output_path, index=False)
                guardado = True
            except PermissionError:
                print(
                    f"No se puede guardar el archivo porque está abierto: {self.output_path}"
                )
                input(
                    "-> Presiona enter en la terminal cuando hayas cerrado el archivo para intentar de nuevo: "
                )

        print(f"Datos guardados correctamente como {self.output_path}")

    def clean(self):
        """
        Función principal para procesar los archivos extraídos de Consulta Amigable.
        - Convierte las últimas 8 columnas a numéricas.
        - Normaliza los nombres de departamentos, provincias o distritos si existen (SAN MARTIN -> San Martín)
        - Guarda los datos procesados en un nuevo archivo.
        """

        if "Departamento (Meta)" in list(self.df.columns):
            self.df = self.df.rename({"Departamento (Meta)": "Departamento"})

        empty_cols = [col for col in self.df.columns if col == ""]
        if empty_cols:
            self.df = self.df.drop(*empty_cols)

        # Aplicar split de columnas y mantener el orden
        columnas_nuevas = []
        primera_columna = [self.df.columns[0]]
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
        self.df = self.df.with_columns(*[numericas[c] for c in numericas.columns])

        # Guardar archivo procesado
        self.save_data()
        return self.output_path
