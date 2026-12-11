"metodos que simulan la iteraccion con la tabla presente y botones presentes en la UI del MEF"

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Literal


class OnMissing(str, Enum):
    SKIP = "skip"
    RECORD = "record"  # ← default recomendado
    RAISE = "raise"


@dataclass
class Rows:
    """Filtra las filas de la tabla de resultados del MEF antes de hacer clic.

    Cada fila visible se conserva si su texto contiene al menos uno de los
    fragmentos indicados. La comparación se hace sobre el texto en minúsculas
    y los fragmentos se tratan como texto literal, por lo que conviene
    escribirlos en minúsculas (``"lima"`` y no ``"Lima"``). Un filtro vacío
    recorre todas las filas disponibles.

    Attributes:
        rows: Fragmentos de texto usados como filtro. Acepta una lista
            (``Rows(["ica", "junin"])``) o un único string
            (``Rows("total")``), que se normaliza internamente a
            ``["total"]``. Una lista vacía (``Rows()``) recorre todas las
            filas.
        on_missing: Comportamiento a seguir cuando el filtro no encuentra
            filas. Es un atributo de clase con valor ``OnMissing.RECORD``, no
            forma parte del constructor y todavía no se aplica durante el
            scraping.

    Example:
        >>> Rows("total").rows
        ['total']
        >>> Rows(["ica", "junin"]).rows
        ['ica', 'junin']
        >>> Rows().rows
        []
    """

    rows: list[str] = field(default_factory=list)
    on_missing = OnMissing.RECORD

    def __init__(self, rows: list[str] | str | None = None) -> None:
        if rows is None:
            self.rows = []
        elif isinstance(rows, str):
            self.rows = [rows]
        else:
            self.rows = list(rows)


@dataclass
class ClickBtn:
    """Representa un clic sobre un botón de la interfaz de Consulta Amigable.

    Junto con ``Rows`` forma un bloque del workflow: primero se filtran las
    filas y luego se hace clic en el botón indicado para avanzar al siguiente
    nivel de la navegación.

    Attributes:
        button: Identificador del botón, tomado de la propiedad ``name`` de la
            etiqueta al inspeccionar la página (F12). Normalmente es una de
            las constantes de ``BTN``, por ejemplo
            ``BTN.NIVEL_GOBIERNO`` (``"ctl00$CPH1$BtnTipoGobierno"``).
        as_column: Si es ``True`` (por defecto), el valor de la fila
            seleccionada en este paso se guarda como columna adicional con el
            nombre del botón del paso anterior, para reconstruir la ruta
            seguida en el resultado.
        name: Nombre de esa columna, generado automáticamente a partir de
            ``button`` como el texto posterior a ``"Btn"`` (por ejemplo
            ``"TipoGobierno"``). No se pasa por el constructor.

    Example:
        >>> ClickBtn(BTN.NIVEL_GOBIERNO)
        >>> ClickBtn(BTN.DEPARTAMENTO_META)
    """

    button: str
    as_column: bool = True
    name: str = field(init=False)

    def __post_init__(self):
        if "Btn" in self.button:
            self.name = self.button.split("Btn")[-1]
        else:
            self.name = self.button

    def __repr__(self):
        return f"ClickBtn(name={self.name})"


@dataclass
class SavePartial:
    """
    ---No implementado aun
    filename_prefix: si es diferente a None, entonces desde ese punto guardara progresivamente por las iteracciones de las filas (util cuando se cae la pagina del mef)
    """

    filename_prefix: str | None = None


@dataclass
class Search:
    """
    Cuando la data es inmensa (supere las 400 filas) la UI de consulta amigable permite buscar mediante descripcion o codigo
    query: lo que se pondria en el recuadro de busqueda
    method: por defectto description, si se dara click a descripcion o codigo
    """

    query: str = None
    method: Literal["description", "code"] = "description"
