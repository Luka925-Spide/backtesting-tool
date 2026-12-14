"""Der eigentliche Backtest: so tun, als hätte man in der Vergangenheit gehandelt.

Regeln:
- Nur Kaufen und später Verkaufen (long), kein Hebel, kein Leerverkauf.
- Zwei Arten, die Positionsgröße festzulegen (modus):
  "risiko" (Standard): Die Stückzahl wird so gewählt, dass beim Stop-Loss
             höchstens PROZENT des Depots verloren gehen (Standard 1 %,
             dieselbe Regel wie beim NAS-Bot).
  "einsatz": Pro Trade werden PROZENT des Depots investiert (z. B. 5 %).
- Stop-Loss: fällt der Schlusskurs unter Einstieg minus STOP-Prozent,
  wird verkauft.
"""

import math
from dataclasses import dataclass, field
from datetime import date

from .daten import Tag
from .strategie import KAUFEN, VERKAUFEN, signale


@dataclass
class Trade:
    einstieg_datum: date
    einstieg_kurs: float
    stueck: int
    ausstieg_datum: date | None = None
    ausstieg_kurs: float | None = None
    grund: str = ""

    @property
    def gewinn(self) -> float:
        return (self.ausstieg_kurs - self.einstieg_kurs) * self.stueck


@dataclass
class Ergebnis:
    trades: list[Trade] = field(default_factory=list)
    depotwert: list[float] = field(default_factory=list)  # Depotwert pro Tag
    signale: list[int] = field(default_factory=list)


def stueck_nach_einsatz(depot: float, kurs: float, anteil: float) -> int:
    """Modus "einsatz": anteil des Depots investieren.

    Beispiel: Depot 10.000 €, 5 % = 500 € Einsatz, Kurs 100 € -> 5 Stück.
    Fällt der Kurs um 8 % (Stop-Loss), sind 40 € weg, also 0,4 % des Depots.
    """
    return max(0, math.floor(depot * anteil / kurs))


def positionsgroesse(depot: float, kurs: float, risiko: float, stop: float) -> int:
    """Modus "risiko": so viele Stück, dass beim Stop-Loss höchstens risiko des Depots weg ist.

    Beispiel: Depot 10.000 €, Risiko 1 % = 100 €. Stop 8 % unter 100 € = 8 € Verlust
    pro Stück. 100 / 8 = 12,5, also 12 Stück. Mehr als das Bargeld reicht, geht nicht.
    """
    risiko_euro = depot * risiko
    verlust_pro_stueck = kurs * stop
    stueck = math.floor(risiko_euro / verlust_pro_stueck)
    return max(0, min(stueck, math.floor(depot / kurs)))


def backtest(tage: list[Tag], kurz: int = 20, lang: int = 50, prozent: float = 0.01,
             stop: float = 0.08, startkapital: float = 10_000.0, gebuehr: float = 1.0,
             modus: str = "risiko") -> Ergebnis:
    if modus not in ("einsatz", "risiko"):
        raise ValueError('modus muss "einsatz" oder "risiko" sein')
    kurse = [t.schluss for t in tage]
    sig = signale(kurse, kurz, lang)
    ergebnis = Ergebnis(signale=sig)
    bargeld, offen = startkapital, None

    for i, tag in enumerate(tage):
        kurs = tag.schluss

        # 1. Offene Position verkaufen? (Stop-Loss oder Verkaufsignal)
        if offen:
            grund = None
            if kurs <= offen.einstieg_kurs * (1 - stop):
                grund = "Stop-Loss"
            elif sig[i] == VERKAUFEN:
                grund = "Signal"
            if grund:
                offen.ausstieg_datum, offen.ausstieg_kurs, offen.grund = tag.datum, kurs, grund
                bargeld += offen.stueck * kurs - gebuehr
                ergebnis.trades.append(offen)
                offen = None

        # 2. Neue Position kaufen?
        elif sig[i] == KAUFEN:
            if modus == "einsatz":
                stueck = stueck_nach_einsatz(bargeld, kurs, prozent)
            else:
                stueck = positionsgroesse(bargeld, kurs, prozent, stop)
            if stueck > 0:
                offen = Trade(tag.datum, kurs, stueck)
                bargeld -= stueck * kurs + gebuehr

        ergebnis.depotwert.append(bargeld + (offen.stueck * kurs if offen else 0))

    # Am Ende noch offene Position zum letzten Kurs schließen
    if offen:
        offen.ausstieg_datum, offen.ausstieg_kurs, offen.grund = tage[-1].datum, tage[-1].schluss, "Ende"
        ergebnis.trades.append(offen)
    return ergebnis
