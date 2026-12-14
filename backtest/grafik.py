"""Ergebnis als Bild: oben der Kurs mit Signalen, unten der Depotwert."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from .daten import Tag  # noqa: E402
from .engine import Ergebnis  # noqa: E402
from .strategie import sma  # noqa: E402


def zeichne(tage: list[Tag], ergebnis: Ergebnis, kurz: int, lang: int,
            startkapital: float, pfad: str | Path):
    daten = [t.datum for t in tage]
    kurse = [t.schluss for t in tage]
    kaufen_und_halten = [startkapital * k / kurse[0] for k in kurse]

    fig, (oben, unten) = plt.subplots(2, 1, figsize=(10, 7), sharex=True,
                                      gridspec_kw={"height_ratios": [3, 2]})

    oben.plot(daten, kurse, color="#999999", linewidth=1, label="Kurs")
    oben.plot(daten, sma(kurse, kurz), color="#3b6ea5", linewidth=1.2, label=f"SMA {kurz}")
    oben.plot(daten, sma(kurse, lang), color="#e07b39", linewidth=1.2, label=f"SMA {lang}")
    for t in ergebnis.trades:
        oben.scatter(t.einstieg_datum, t.einstieg_kurs, marker="^", color="#2a9d55", s=50, zorder=3)
        farbe = "#c0392b" if t.grund == "Stop-Loss" else "#555555"
        oben.scatter(t.ausstieg_datum, t.ausstieg_kurs, marker="v", color=farbe, s=50, zorder=3)
    oben.set_title("Kurs, gleitende Durchschnitte, Käufe (grün) und Verkäufe (rot = Stop-Loss)")
    oben.legend(loc="upper left", frameon=False)

    unten.plot(daten, ergebnis.depotwert, color="#3b6ea5", label="Strategie")
    unten.plot(daten, kaufen_und_halten, color="#999999", linestyle="--", label="Kaufen und halten")
    unten.set_title("Depotwert in Euro")
    unten.legend(loc="upper left", frameon=False)

    for ax in (oben, unten):
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(pfad, dpi=150)
    plt.close(fig)
