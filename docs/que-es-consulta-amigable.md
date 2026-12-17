# ¿Qué es consulta-amigable?

`consulta-amigable` es una librería de Python de código abierto (licencia MIT)
que automatiza la extracción de datos del portal **Consulta Amigable** del
Ministerio de Economía y Finanzas (MEF) del Perú.

El portal expone una interfaz jerárquica para navegar por niveles de gobierno,
sectores, pliegos, departamentos y categorías presupuestales. Esta librería
reemplaza los clics manuales por una **API declarativa basada en pasos**: describes
la ruta una vez y obtienes un `DataFrame` limpio, reproducible y listo para
analizar.

## ¿Por qué es necesario?

La información del MEF está disponible públicamente, pero llegar a ella requiere
navegar por varias pantallas, seleccionar filas y repetir el proceso para cada
año. Ese flujo es lento, difícil de documentar y propenso a errores.

Con `consulta-amigable` puedes expresar la misma navegación en Python:

```python
from consulta_amigable import BTN, ClickBtn, MEFScraper, Rows

steps = [
    Rows("total"),
    ClickBtn(BTN.NIVEL_GOBIERNO),
    Rows("regionales"),
    ClickBtn(BTN.SECTOR),
    Rows("salud"),
    ClickBtn(BTN.DEPARTAMENTO_META),
]

df = MEFScraper(steps, backend="pandas").run(2024).df
print(df.head())
```

Cada bloque indica *"filtra la tabla actual y luego haz clic en este botón"*.
El scraper se encarga de las peticiones HTTP, el parseo del HTML y la paginación.

## Características principales

- **Flujo de trabajo declarativo**: describe la navegación con `Rows` y
  `ClickBtn`; el scraper hace el resto.
- **Gasto e ingreso**: consulta ambos conjuntos de datos.
- **Soporte multianual**: datos desde 2009 hasta el presente, con detección
  automática de la versión de la plataforma. Puedes consultar varios años en
  paralelo.
- **Limpieza automática**: separa códigos y descripciones, normaliza nombres
  geográficos y convierte las cifras a numérico. Se puede desactivar con
  `clean=False`.
- **Filtrado difuso de filas**: encuentra filas con fragmentos de texto, sin
  necesidad de escribir el nombre exacto.
- **Panel de búsqueda**: maneja tablas grandes (más de 400 filas) mediante la
  búsqueda integrada del MEF.
- **Salida para pandas y polars**: `.df` devuelve un DataFrame nativo del
  backend elegido.
- **Barras de progreso**: retroalimentación visual para consultas largas, con
  una barra por año.

## Instalación

```shell
pip install "consulta-amigable[pandas]"
```

Si prefieres polars:

```shell
pip install "consulta-amigable[polars]"
```

Con `uv`:

```shell
uv add "consulta-amigable[pandas]"
```

## Siguientes pasos

<div class="grid cards" markdown>

-   :material-rocket-launch:{ .xl .middle } __Getting started__

    ---

    Tutorial paso a paso para hacer tu primera consulta.

    [:octicons-arrow-right-24: Comenzar](getting-started.md)

-   :material-book-open-variant:{ .xl .middle } __API reference__

    ---

    Clases públicas, parámetros y valores de retorno.

    [:octicons-arrow-right-24: Ver la referencia](api.md)

</div>
