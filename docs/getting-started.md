# Getting started

Tutorial para hacer tu primera consulta al portal **Consulta Amigable** del MEF
con `consulta-amigable`.

## Instalación

Instala la librería junto con el backend que vas a usar:

=== "pandas"

    ```shell
    pip install "consulta-amigable[pandas]"
    ```

=== "polars"

    ```shell
    pip install "consulta-amigable[polars]"
    ```

Si usas `uv`:

```shell
uv add "consulta-amigable[pandas]"
```

## Concepto básico: pasos

La navegación del portal se modela como una **lista plana de pares
`Rows` → `ClickBtn`**:

```python
[Rows(filtro), ClickBtn(botón), Rows(filtro), ClickBtn(botón), ...]
```

Cada par significa: *"filtra la tabla actual a las filas que coincidan con
estas palabras clave y luego haz clic en este botón"*.

## Tu primera consulta

### 1. Importa las piezas

```python
from consulta_amigable import BTN, ClickBtn, MEFScraper, Rows
```

### 2. Define tus pasos de navegación

```python
steps = [
    Rows("total"),                 # empieza en la fila "Total"
    ClickBtn(BTN.NIVEL_GOBIERNO),  # clic en "Nivel de Gobierno"
    Rows("locales"),               # selecciona "Gobiernos Locales"
    ClickBtn(BTN.GENERICA),        # clic en "Genérica de Gasto"
    Rows("bienes y servicios"),    # filtra a "Bienes y Servicios"
    ClickBtn(BTN.DEPARTAMENTO),    # último nivel: por departamento
]
```

`Rows` acepta un string o una lista de fragmentos. Usa una lista cuando
necesites varias coincidencias:

```python
Rows("total")                     # una sola coincidencia
Rows(["ica", "junin", "piura"])  # solo estos tres departamentos
Rows()                            # todas las filas de la tabla
```

La comparación no distingue mayúsculas de minúsculas y se hace sobre el texto
en minúsculas, así que conviene escribir los fragmentos en minúsculas.

### 3. Ejecuta el scraper

```python
scraper = MEFScraper(steps)
result = scraper.run(2023)

print(result.df)
```

`result.df` es un DataFrame con las columnas de ejecución presupuestal para
cada departamento.

## Elegir pandas o polars

El backend se elige al crear el scraper:

```python
df_pandas = MEFScraper(steps, backend="pandas").run(2024).df
df_polars = MEFScraper(steps, backend="polars").run(2024).df
```

Por defecto se usa `pandas`.

## Elegir gasto o ingreso

Por defecto, `MEFScraper` consulta **gasto**. Para consultar **ingreso**:

```python
scraper = MEFScraper(steps, tipo="ingreso")
```

## Varios años

`run` acepta un año o cualquier iterable de años (lista, tupla, `range`, ...).
Con varios años, cada año se ejecuta en su propia sesión y en paralelo, con una
barra de progreso por año. El resultado es un único DataFrame con todos los
años concatenados:

```python
scraper = MEFScraper(steps).run([2023, 2024, 2025], max_workers=4)

df = scraper.df         # todos los años en un solo DataFrame
scraper.runs            # {año: MEFScraper} con el resultado de cada año
scraper.errors          # {año: excepción} de los años que fallaron
```

| Parámetro | Por defecto | Descripción |
|---|---|---|
| `max_workers` | `4` | Máximo de hilos cuando se pasan varios años. Evita valores altos (más de 6) para no saturar el portal del MEF. |
| `raise_on_error` | `False` | Si es `True`, lanza un error al final cuando algún año falló. Si es `False`, los años que fallaron quedan en `errors` y el resto se devuelve igual. |

## Limpieza de datos

Los datos del MEF llegan con códigos y descripciones pegados en una misma celda
(por ejemplo `"01: AMAZONAS"` o `"11: SALUD"`) y con nombres en mayúsculas y sin
tildes. Por defecto, `run()` limpia el DataFrame final al terminar, una sola vez,
aunque hayas pedido varios años.

```python
MEFScraper(steps).run(2025)                # limpio (por defecto)
MEFScraper(steps).run(2025, clean=False)   # tal como lo entrega el MEF
```

La limpieza:

1. Separa código y descripción en columnas independientes.
2. Reordena las columnas resultantes.
3. Normaliza nombres de departamentos, provincias y distritos.
4. Convierte las cifras a numérico.

## Manejar tablas grandes con `Search`

Cuando una tabla supera las ~400 filas, el portal del MEF oculta entradas y
muestra un cuadro de búsqueda. Usa `Search` inmediatamente después de un
`ClickBtn` para enviar una consulta al backend del MEF antes de que se ejecute
el siguiente filtro `Rows`:

```python
steps = [
    Rows("locales"),
    ClickBtn(BTN.MUNICIPALIDAD),
    Search("provincial"),          # busca "provincial" en la descripción
    Rows("lima"),
    ClickBtn(BTN.GENERICA),
]
```

`Search` acepta `method="description"` (por defecto) o `method="code"`.

## La bandera `as_column`

Por defecto, `ClickBtn` registra el valor de cada fila visitada como una columna
adicional de metadata en el DataFrame final. Usa `as_column=False` cuando quieras
navegar por un nivel sin registrarlo:

```python
ClickBtn(BTN.GOB_LOCALES_MANCOMUNIDADES, as_column=False)
```

## Ejemplo completo

```python
from consulta_amigable import BTN, ClickBtn, MEFScraper, Rows

# Gasto en bienes y servicios de gobiernos locales, por departamento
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

## Siguientes pasos

- [API reference](api.md): clases públicas, parámetros y valores de retorno.
- [¿Qué es consulta-amigable?](que-es-consulta-amigable.md): contexto y
  características de la librería.
