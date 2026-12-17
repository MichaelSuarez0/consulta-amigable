<div class="ca-hero" markdown>

<div class="ca-hero__head" markdown>

Open source · MIT · Python 3.11+
{: .ca-hero__badge }

# consulta-amigable { .ca-hero__title }

</div>

<div class="ca-hero__content" markdown>

Descarga y limpia datos del portal **Consulta Amigable** del MEF en
**DataFrames de pandas o polars** de manera reproducible
{: .ca-hero__lead }

<div class="ca-hero__actions" markdown>
[Empezar ahora](getting-started.md){ .md-button .md-button--primary }
[Ver la referencia](api.md){ .md-button }
</div>

</div>

</div>

<div class="ca-code" markdown>
<div class="ca-codebar" aria-hidden="true"><span></span><span></span><span></span></div>

```python
from consulta_amigable import BTN, ClickBtn, MEFScraper, Rows

steps = [
    Rows("total"),
    ClickBtn(BTN.NIVEL_GOBIERNO),
    Rows("regionales"),
    ClickBtn(BTN.SECTOR),
]

df = MEFScraper(steps, backend="pandas").run(2024).df
df.head()
```

</div>

<div class="ca-chips">
  <span class="ca-chip"><strong>pandas</strong> &amp; <strong>polars</strong></span>
  <span class="ca-chip"><strong>gasto</strong> &amp; <strong>ingreso</strong></span>
  <span class="ca-chip"><strong>clean=True</strong></span>
  <span class="ca-chip"><strong>multianual</strong></span>
</div>

## Explora la documentación

<div class="grid cards" markdown>

-   :material-database-search:{ .xl .middle } __¿Qué es consulta-amigable?__

    ---

    Conoce la librería, el problema que resuelve y cómo modela la navegación
    del portal del MEF.

    [:octicons-arrow-right-24: Leer la introducción](que-es-consulta-amigable.md)

-   :material-rocket-launch:{ .xl .middle } __Getting started__

    ---

    Aprende a hacer tu primera consulta y a filtrar filas con un flujo
    declarativo.

    [:octicons-arrow-right-24: Comenzar](getting-started.md)

-   :material-book-open-variant:{ .xl .middle } __API reference__

    ---

    Consulta la referencia de `MEFScraper`, `Rows`, `ClickBtn` y `Search`.

    [:octicons-arrow-right-24: Ver la referencia](api.md)

</div>

## Instalación

<div class="ca-install" markdown>

<div class="ca-install__text" markdown>

### Listo en un comando

Instala la librería desde PyPI junto con el backend de tu preferencia.
Compatible con **pandas** y **polars**.

</div>

```shell
pip install "consulta-amigable[pandas]"
```

</div>

<div class="ca-links" markdown>
[PyPI](https://pypi.org/project/consulta-amigable) ·
[Repositorio](https://github.com/MichaelSuarez0/consulta-amigable) ·
[Issues](https://github.com/MichaelSuarez0/consulta-amigable/issues) ·
[Changelog](https://github.com/MichaelSuarez0/consulta-amigable/blob/main/CHANGELOG.md)
</div>
