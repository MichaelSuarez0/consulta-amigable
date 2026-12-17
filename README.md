<div align="center">

# 🏦 MEF — Consulta Amigable del Presupuesto Público

*API de Python no oficial para automatizar la extracción de datos del portal [**Consulta Amigable**](https://apps5.mineco.gob.pe/transparencia/Navegador/default.aspx) del Ministerio de Economía y Finanzas (MEF) del Perú.*

[![Python Version](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/)
[![Package Manager](https://img.shields.io/badge/uv-managed-purple.svg)](https://github.com/astral-sh/uv)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![PyPI downloads](https://img.shields.io/pypi/dm/consulta-amigable.svg)](https://pypi.org/project/consulta-amigable/)
[![PyPI version](https://img.shields.io/pypi/v/consulta-amigable.svg)](https://pypi.org/project/consulta-amigable/)
[![Documentation](https://img.shields.io/badge/docs-GitHub%20Pages-2ea44f.svg)](https://michaelsuarez0.github.io/consulta-amigable/)

</div>


## ¿Qué es la Consulta Amigable?

[Consulta Amigable](https://apps5.mineco.gob.pe/transparencia/Navegador/Navegar_7.aspx) es el portal de transparencia pública del MEF, donde ciudadanos e investigadores pueden explorar la ejecución presupuestal del Perú. Expone una interfaz jerárquica que permite navegar por niveles de gobierno, regiones geográficas, categorías presupuestales y más.

La librería `consulta_amigable` reemplaza la navegación manual de clics con una **API declarativa basada en pasos** que refleja el flujo de interacción humana. Escribe tu ruta en Python, escoge los años, y obtén `DataFrame` limpio, listo para tus análisis. Sin clics manuales, y reproducible cada vez que lo corras. 


## Características principales

- ✅ **Flujo de trabajo declarativo**: describe los pasos de navegación en Python simple; el scraper se encarga de las peticiones HTTP, el parseo de HTML y la paginación.
- ✅ **Gasto e ingreso**: consulta ambos conjuntos de datos.
- ✅ **Soporte multianual**: datos desde 2009 hasta el presente, con detección automática de la versión de la plataforma (v4 → v7). Varios años en una sola llamada, en paralelo.
- ✅ **Limpieza automática de datos**: separa códigos y descripciones, normaliza nombres de departamentos, provincias y distritos, y convierte las cifras a numérico. Se puede desactivar con `clean=False`.
- ✅ **Filtrado difuso de filas**: usa fragmentos de texto para coincidir filas sin necesitar el texto exacto.
- ✅ **Soporte del panel de búsqueda**: maneja tablas grandes (400+ filas) mediante la API de búsqueda integrada del MEF.
- ✅ **Salida compatible con pandas y polars**: `.df` devuelve un DataFrame nativo de pandas o polars (internamente se usa narwhals).
- ✅ **Barras de progreso**: retroalimentación visual para flujos largos, con una barra por año.


## Instalación

```bash
pip install consulta-amigable[pandas]

# si utilizas polars:
pip install consulta-amigable[polars]
```


## Ejemplo rápido

```python
"""
Consulta de Ejecución del Gasto de Gobiernos Regionales
"""
from consulta_amigable import BTN, ClickBtn, MEFScraper, Rows

steps = [
    Rows("total"),
    ClickBtn(BTN.NIVEL_GOBIERNO),
    Rows("regionales"),
    ClickBtn(BTN.SECTOR),
    Rows("regionales"),
    ClickBtn(BTN.PLIEGO),
]

df = MEFScraper(steps, backend="pandas").run(2026).df
df.to_csv(data_dir / "gobiernos_regionales_2026.csv", index=False)
print(df.head())
```

> Por defecto, `.df` devuelve los datos **ya limpios**. Consulta [Limpieza de datos](#limpieza-de-datos) para ver qué cambia y cómo obtener los datos tal como los entrega el MEF.


## Estructura del módulo

```
consulta_amigable/
├── __init__.py          # API pública
├── scraper.py           # MEFScraper — orquesta el flujo completo
├── constants/
│   ├── buttons.py       # Constantes de ID de botones (BTN.*)
│   ├── config.py        # URLs y configuración de columnas por versión
│   ├── reference.py     # Plantillas de URL y cabeceras HTTP
│   └── tables.py        # Listas de nombres de columnas por versión
├── steps/
│   ├── click.py         # Primitivas Rows, ClickBtn, Search y SavePartial
│   └── workflow.py      # Parser de Workflow — convierte listas planas en Step
└── utils/
    ├── df_cleaner.py    # CCleaner — limpieza del DataFrame (usado por run(clean=True))
    └── ...              # Helpers internos de HTTP, HTML y parseo (no API pública)
```


## Navegación

- [Guía rápida](#guía-rápida): guía paso a paso para tu primera consulta.
- [Concepto básico: pasos](#concepto-básico-pasos): cómo se modela la navegación del MEF.
- [Tu primera consulta](#tu-primera-consulta): ejemplo completo desde cero.
- [Elegir gasto o ingreso](#elegir-gasto-o-ingreso): cambia entre gasto e ingreso.
- [Varios años](#varios-años): consulta varios años en una sola llamada.
- [Limpieza de datos](#limpieza-de-datos): qué hace `clean=True` y cómo desactivarlo.
- [Filtrar filas](#filtrar-filas): filtrado difuso con `Rows`.
- [La bandera `as_column`](#la-bandera-as_column): controla las columnas de metadata.
- [Manejar tablas grandes con `Search`](#manejar-tablas-grandes-con-search): usa el buscador del MEF.
- [Seleccionar `act_proy`](#seleccionar-act_proy): actividades y proyectos.
- [Ejemplo completo](#ejemplo-completo): receta real de scraping.
- [Próximos pasos](#próximos-pasos): recursos adicionales.


## Guía rápida

Esta guía te acompaña en la instalación de `consulta-amigable` y en la ejecución de tu primera consulta al MEF en menos de cinco minutos.

Las dependencias principales (`httpx2`, `beautifulsoup4`, `narwhals`, `rich` y `ubigeos_peru`) se instalan automáticamente. Para trabajar con los DataFrames, instala el backend que prefieras, por ejemplo `pandas` o `polars`.


### Concepto básico: pasos

El portal del MEF funciona como un navegador de tipo drill-down: haces clic en un botón para cargar una nueva tabla, seleccionas una fila, haces clic en otro botón, y así sucesivamente. `consulta_amigable` modela esto como una **lista plana de pares alternados `Rows` → `ClickBtn`**, convertidos internamente en objetos `Step`.

```
[Rows(filtro), ClickBtn(botón), Rows(filtro), ClickBtn(botón), ...]
```

Cada par significa: *"filtra la tabla actual a las filas que coincidan con estas palabras clave y luego haz clic en este botón."*


### Tu primera consulta

#### 1. Importa las piezas

```python
from consulta_amigable import BTN, ClickBtn, MEFScraper, Rows
```

#### 2. Define tus pasos de navegación

```python
steps = [
    Rows("total"),                # empieza en la fila "Total"
    ClickBtn(BTN.NIVEL_GOBIERNO), # clic en "Nivel de Gobierno"
    Rows("locales"),              # selecciona "Gobiernos Locales"
    ClickBtn(BTN.GENERICA),       # clic en "Genérica de Gasto"
    Rows("bienes y servicios"),   # filtra a "Bienes y Servicios"
    ClickBtn(BTN.DEPARTAMENTO),   # último nivel: por departamento
]
```

#### 3. Ejecuta el scraper

```python
scraper = MEFScraper(steps)
result = scraper.run(2023)

print(result.df)
```

`result.df` es un DataFrame con las columnas de ejecución presupuestal para cada departamento.


### Elegir gasto o ingreso

Por defecto, `MEFScraper` consulta **gasto**. Para consultar **ingreso**:

```python
scraper = MEFScraper(steps, tipo="ingreso")
```


### Varios años

`run` acepta un año o cualquier iterable de años (lista, tupla, `range`, ...). Con varios años, cada año se ejecuta en su propia sesión y en paralelo, con una barra de progreso por año. El resultado es un único DataFrame con todos los años concatenados:

```python
scraper = MEFScraper(steps).run([2023, 2024, 2025], max_workers=4)

df = scraper.df         # todos los años en un solo DataFrame
scraper.runs            # {año: MEFScraper} con el resultado de cada año
scraper.errors          # {año: excepción} de los años que fallaron
```

| Parámetro | Por defecto | Descripción |
|---|---|---|
| `max_workers` | `4` | Máximo de hilos cuando se pasan varios años. Evita valores altos (más de 6) para no saturar el portal del MEF, lo que podría generar que falle la extracción de algunos años. |
| `raise_on_error` | `False` | Si es `True`, lanza un error al final cuando algún año falló. Si es `False`, los años que fallaron quedan en `errors` y el resto se devuelve igual. |


### Limpieza de datos

Los datos del MEF llegan con códigos y descripciones pegados en una misma celda (por ejemplo `"01: AMAZONAS"` o `"11: SALUD"`) y con nombres en mayúsculas y sin tildes. Por defecto, `run()` limpia el DataFrame final al terminar, una sola vez, aunque hayas pedido varios años.

```python
MEFScraper(steps).run(2025)                # limpio (por defecto)
MEFScraper(steps).run(2025, clean=False)   # tal como lo entrega el MEF
```

La limpieza hace lo siguiente:

1. **Separa código y descripción.** Las columnas con formato `"código: descripción"` se dividen en dos o más columnas, y la original desaparece:

   | Columna original | Columnas resultantes |
   |---|---|
   | `Departamento` | `UBI_DPTO`, `Departamento` |
   | `Provincia` | `UBI_PROV`, `Provincia` |
   | `Municipalidad` | `UBI_DIST`, `COD_SIAF`, `Municipalidad` |
   | `Sector` | `COD_SEC`, `Sector` |
   | `Pliego` | `COD_PLI`, `Pliego` |
   | `Unidad Ejecutora` | `UE`, `SEC_EJEC`, `Unidad Ejecutora` |

   Solo se dividen las columnas que existan en tu consulta. Los códigos quedan como texto, así que se conservan los ceros iniciales (`"01"`).

2. **Reordena las columnas.** Primero las columnas separadas, en el orden de la tabla anterior, y después el resto.

3. **Normaliza nombres geográficos.** Los departamentos, provincias y distritos se validan con [`ubigeos_peru`](https://github.com/MichaelSuarez0/ubigeos_peru) (`SAN MARTIN` → `San Martín`, `ANCASH` → `Áncash`). Los nombres que no están en el diccionario no generan error: se devuelven capitalizados (por ejemplo `Exterior`).

4. **Convierte las cifras a numérico.** Las últimas 8 columnas se convierten a decimal, quitando las comas de miles. Las que no se puedan convertir (por ejemplo `TipoGobierno`) se dejan sin cambios. La columna `year` se convierte directamente a entero de 16 bits (`Int16`).

#### Ejemplo: sin limpieza vs. con limpieza

**Sin limpieza** (`clean=False`):
 
| DepartamentoMeta | pia | pim | devengado | year | TipoGobierno | Sector |
|---|---|---|---|---|---|---|
| 01: AMAZONAS | 152246307.0 | 27604803.0 | 27602503.0 | 2025 | E: GOBIERNO NACIONAL | 11: SALUD |
| 02: ANCASH | 171409675.0 | 89760570.0 | 89680154.0 | 2025 | E: GOBIERNO NACIONAL | 11: SALUD |
| 03: APURIMAC | 200179296.0 | 159750886.0 | 159541667.0 | 2025 | E: GOBIERNO NACIONAL | 11: SALUD |
 
**Con limpieza** (`clean=True`, por defecto):
 
| UBI_DPTO | Departamento | COD_SEC | Sector | pia | pim | devengado | year | TipoGobierno |
|---|---|---|---|---|---|---|---|---|
| 01 | Amazonas | 11 | SALUD | 152246307.0 | 27604803.0 | 27602503.0 | 2025 | E: GOBIERNO NACIONAL |
| 02 | Áncash | 11 | SALUD | 171409675.0 | 89760570.0 | 89680154.0 | 2025 | E: GOBIERNO NACIONAL |
| 03 | Apurímac | 11 | SALUD | 200179296.0 | 159750886.0 | 159541667.0 | 2025 | E: GOBIERNO NACIONAL |
 
*(Se omiten algunas columnas para abreviar.)*

### Filtrar filas

`Rows` acepta un string o una lista de **fragmentos de texto que se buscan sin distinguir mayúsculas de minúsculas**. Se conserva toda fila cuyo texto contenga al menos uno de los fragmentos. Pasa una **lista vacía** (o simplemente `Rows()`) para recorrer *todas* las filas:

```python
Rows("total")                     # una sola coincidencia
Rows(["ica", "junin", "piura"])  # solo estos tres departamentos
Rows()                            # todas las filas de la tabla
```


### La bandera `as_column`

Por defecto, `ClickBtn` registra el valor de cada fila visitada como una columna adicional de metadata en el DataFrame final. Usa `as_column=False` cuando quieras navegar por un nivel sin registrarlo:

```python
ClickBtn(BTN.GOB_LOCALES_MANCOMUNIDADES, as_column=False)
```


### Manejar tablas grandes con `Search`

Cuando una tabla supera las ~400 filas, el portal del MEF oculta entradas y muestra un cuadro de búsqueda. Usa `Search` inmediatamente después de un `ClickBtn` para enviar una consulta al backend del MEF antes de que se ejecute el siguiente filtro `Rows`:

```python
steps = [
    ...
    Rows("locales"),
    ClickBtn(BTN.MUNICIPALIDAD),
    Search("provincial"),          # busca "provincial" en la descripción
    Rows("lima"),
    ClickBtn(BTN.GENERICA),
]
```


### Seleccionar `act_proy`

Para consultas de gasto, puedes alternar entre *Actividades/Proyectos*, *solo Actividades* o *solo Proyectos*:

```python
MEFScraper(steps, act_proy="Actividad")   # por defecto: "ActProy"
MEFScraper(steps, act_proy="Proyecto")
```


### Ejemplo completo

```python
from consulta_amigable import BTN, ClickBtn, MEFScraper, Rows

# Gasto en bienes y servicios de gobiernos locales, desagregado por departamento
steps = [
    Rows("total"),
    ClickBtn(BTN.NIVEL_GOBIERNO),
    Rows("locales"),
    ClickBtn(BTN.GOB_LOCALES_MANCOMUNIDADES, as_column=False),
    Rows("municipal"),
    ClickBtn(BTN.GENERICA),
    Rows(["bienes y servicios", "deuda publica"]),
    ClickBtn(BTN.DEPARTAMENTO),
    Rows(["ancash", "lima"]),
    ClickBtn(BTN.MUNICIPALIDAD),
]

df = MEFScraper(steps, convert_numeric=True).run(2022).df
print(df)
```

### Agradecimientos

- Gracias a [Jhon Flores](https://github.com/TJhon) y a su librería [PyPeruStats](https://github.com/TJhon/PyPeruStats),
cuya lógica fue la base para la creación de **consulta-amigable**.
- Gracias a [AlexEvanan](https://github.com/AlexEvanan) y a su proyecto (Web-Scraping-Consulta-Amigable-MEF)[https://github.com/AlexEvanan/Web-Scraping-Consulta-Amigable-MEF], que fue la motivación para el desarrollo de esta solución.


### Próximos pasos

- [Concepto básico: pasos](#concepto-básico-pasos): cómo se modela la navegación.
- [Varios años](#varios-años): consultas multianuales en paralelo.
- [Limpieza de datos](#limpieza-de-datos): qué hace `clean=True`.
- [Filtrar filas](#filtrar-filas): filtrado difuso con `Rows`.
- [Manejar tablas grandes con `Search`](#manejar-tablas-grandes-con-search): búsqueda en el servidor.
- [Ejemplo completo](#ejemplo-completo): receta real de scraping.
- [Constantes de botones](src/consulta_amigable/constants/buttons.py): IDs de botones disponibles.