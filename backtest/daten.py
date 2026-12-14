"""Kursdaten laden oder Beispielkurse erzeugen."""

import csv
import math
import random
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path


@dataclass
class Tag:
    datum: date
    schluss: float  # Schlusskurs des Tages


def lade_csv(pfad: str | Path) -> list[Tag]:
    """Liest eine CSV mit Datum und Schlusskurs.

    Erkannt werden die Spaltennamen date/datum und close/schluss/schlusskurs
    (Groß- und Kleinschreibung egal). Trenner Komma oder Semikolon.
    """
    text = Path(pfad).read_text(encoding="utf-8-sig")
    trenner = ";" if text.splitlines()[0].count(";") > text.splitlines()[0].count(",") else ","
    zeilen = list(csv.DictReader(text.splitlines(), delimiter=trenner))
    spalten = {name.lower().strip(): name for name in zeilen[0]}
    datum_spalte = spalten.get("date") or spalten.get("datum")
    kurs_spalte = spalten.get("close") or spalten.get("schluss") or spalten.get("schlusskurs")
    if not datum_spalte or not kurs_spalte:
        raise ValueError("CSV braucht eine Datums- und eine Schlusskurs-Spalte")

    tage = [Tag(date.fromisoformat(z[datum_spalte].strip()),
                float(z[kurs_spalte].replace(",", ".")))
            for z in zeilen if z[kurs_spalte].strip()]
    return sorted(tage, key=lambda t: t.datum)


def speichere_csv(pfad: str | Path, tage: list[Tag]):
    with Path(pfad).open("w", encoding="utf-8", newline="") as datei:
        schreiber = csv.writer(datei)
        schreiber.writerow(["date", "close"])
        for t in tage:
            schreiber.writerow([t.datum.isoformat(), f"{t.schluss:.2f}"])


def erzeuge_beispielkurse(anzahl_tage: int = 750, start: float = 100.0, seed: int = 42,
                          trend_pro_jahr: float = 0.08, schwankung_pro_jahr: float = 0.22) -> list[Tag]:
    """Erfundene Kurse als Zufallsbewegung mit leichtem Aufwärtstrend.

    Das ist KEIN echter Index. Die Daten sind nur zum Ausprobieren da.
    """
    zufall = random.Random(seed)
    drift = trend_pro_jahr / 252
    sigma = schwankung_pro_jahr / math.sqrt(252)
    kurs, tag, tage = start, date(2024, 1, 2), []
    while len(tage) < anzahl_tage:
        if tag.weekday() < 5:  # nur Montag bis Freitag ist Börse
            tage.append(Tag(tag, round(kurs, 2)))
            kurs *= math.exp(drift - sigma ** 2 / 2 + sigma * zufall.gauss(0, 1))
        tag += timedelta(days=1)
    return tage
