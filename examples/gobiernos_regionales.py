from pathlib import Path

from consulta_amigable import BTN, ClickBtn, MEFScraper, Rows

ROOT = Path.cwd()
years = range(2015, 2026)


def ruta_gobiernos_regionales():
    steps = [
        Rows(["total"]),
        ClickBtn(BTN.NIVEL_GOBIERNO),
        Rows(["regionales"]),
        ClickBtn(BTN.SECTOR),
        Rows(["gobiernos regionales"]),
        ClickBtn(BTN.DEPARTAMENTO_META),
    ]

    result = MEFScraper(steps, backend="polars").run(years)
    result.df.write_csv(ROOT / "gobiernos_regionales.csv")
    return result.df


result = ruta_gobiernos_regionales()
