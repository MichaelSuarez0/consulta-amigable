import rich

from consulta_amigable.constants import buttons as BTN
from consulta_amigable.steps.click import ClickBtn, Rows, Search

from .scraper import MEFScraper

rich.reconfigure(force_jupyter=False, force_terminal=True)

__all__ = ["BTN", "ClickBtn", "Rows", "Search", "MEFScraper"]
