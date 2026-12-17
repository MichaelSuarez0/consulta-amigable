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

Te muestro un caso típico:

### Descargar datos de muchos territorios y años

Imagina que necesitas los datos de las municipalidades de todo el Perú para una investigación. Tienes dos opciones:
- **Recorrer los 25 departamentos a mano:** esto supone al menos 50 clics por año
(entrar y regresar en cada departamento), además de copiar y pegar cada tabla en
Excel. Es un trabajo mecánico y tedioso que no desarrolla habilidades ni produce
conocimiento.
- **Descargar los Datos Abiertos del MEF:** los archivos pesan alrededor de 8 GB.
No solo pueden tardar hasta una hora en descargarse, sino que abrirlos,
filtrarlos y manipularlos también es lento.

Con `consulta-amigable`, tienes una tercera opción mucho más asequible:  escribir en Python los pasos para la navegación:

```python
from consulta_amigable import BTN, ClickBtn, MEFScraper, Rows

steps = [
    Rows("total"),
    ClickBtn(BTN.NIVEL_GOBIERNO),
    Rows("locales"),
    ClickBtn(BTN.GOB_LOCALES_MANCOMUNIDADES),
    Rows("municipalidades"),
    ClickBtn(BTN.DEPARTAMENTO),
    Rows(),
    ClickBtn(BTN.MUNICIPALIDAD),
]

df = MEFScraper(steps, backend="pandas").run(range(2020, 2026)).df
print(df.head())
```

Cada par de pasos indica *"filtra la tabla actual y luego haz clic en este
botón"*. El scraper se encarga de las peticiones HTTP, el análisis del HTML y la
paginación.

### Asegurar que tu investigación sea reproducible

Este flujo declarativo no solo te permite descargar los datos de las
municipalidades, sino que también deja registrado cómo los obtuviste. Cualquier
persona puede ejecutar el mismo código y repetir la extracción, sin volver a
tocar la interfaz.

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
