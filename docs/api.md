# API reference

Referencia generada automáticamente desde los docstrings con
[mkdocstrings](https://mkdocstrings.github.io/).

Importa la API pública de la siguiente forma:

```python
from consulta_amigable import BTN, ClickBtn, MEFScraper, Rows, Search
```

## Resumen

| Objeto | Descripción |
|---|---|
| [`MEFScraper`][consulta_amigable.MEFScraper] | Orquesta la navegación y devuelve el DataFrame. |
| [`Rows`][consulta_amigable.Rows] | Filtra las filas de la tabla antes de hacer clic. |
| [`ClickBtn`][consulta_amigable.ClickBtn] | Representa un clic sobre un botón del portal. |
| [`Search`][consulta_amigable.Search] | Usa el panel de búsqueda para tablas grandes. |
| `BTN` | Constantes con los identificadores de los botones. |

## Cliente

::: consulta_amigable.MEFScraper
    options:
      heading_level: 3

## Pasos del workflow

Un workflow es una lista plana que alterna `Rows` con `ClickBtn`. Cada bloque
puede incluir además un `Search` y un `SavePartial`.

::: consulta_amigable.Rows
    options:
      heading_level: 3

::: consulta_amigable.ClickBtn
    options:
      heading_level: 3

::: consulta_amigable.Search
    options:
      heading_level: 3

## Constantes de botones

`BTN` agrupa los identificadores `name` de los botones del portal. Estos son
algunos de los más usados:

| Constante | Uso |
|---|---|
| `BTN.NIVEL_GOBIERNO` | Nivel de gobierno (nacional, regional, local). |
| `BTN.SECTOR` | Sector del presupuesto. |
| `BTN.PLIEGO` | Pliego presupuestal. |
| `BTN.GENERICA` | Genérica de gasto. |
| `BTN.DEPARTAMENTO` | Departamento. |
| `BTN.DEPARTAMENTO_META` | Departamento (nivel meta). |
| `BTN.MUNICIPALIDAD` | Municipalidad. |
| `BTN.PROVINCIA` | Provincia. |

La lista completa está en
[`src/consulta_amigable/constants/buttons.py`](https://github.com/MichaelSuarez0/consulta-amigable/blob/main/src/consulta_amigable/constants/buttons.py).
