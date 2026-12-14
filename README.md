# Backtesting-Tool

Testet eine einfache Handelsstrategie an vergangenen Kursen: Wie viel hätte sie gebracht, wie oft lag sie richtig und wie tief ging es zwischendurch runter?

![Beispielergebnis](docs/beispiel_ergebnis.png)

## Strategie

**Kreuzung von zwei gleitenden Durchschnitten (SMA):**

- Kaufen, wenn der kurze Durchschnitt (Standard 20 Tage) den langen (Standard 50 Tage) von unten kreuzt
- Verkaufen, wenn er ihn von oben kreuzt
- **Positionsgröße**, zwei Modi:
  - `risiko` (Standard): Die Stückzahl wird so berechnet, dass beim Stop-Loss höchstens **1 % des Depots** verloren geht. Dieselbe Regel wie bei meinem [NAS-Bot](https://github.com/Luka925-Spide/nas-bot).
  - `einsatz`: Pro Trade wird ein fester Anteil des Depots investiert, zum Beispiel 5 %.
- **Stop-Loss:** Fällt der Kurs 8 % unter den Einstieg, wird verkauft.
- Kein Hebel, keine Leerverkäufe, 1 € Gebühr pro Kauf und Verkauf

## Kennzahlen

| Kennzahl | Bedeutung |
|---|---|
| Trefferquote | Anteil der Trades mit Gewinn |
| Profitfaktor | Summe der Gewinne geteilt durch Summe der Verluste, über 1 ist gut |
| Rendite | Strategie im Vergleich zu "einfach kaufen und halten" |
| Max. Drawdown | Größter Rückgang vom Höchststand des Depots |

## Benutzung

```bash
pip install -r requirements.txt

# mit erfundenen Beispielkursen
python -m backtest --beispiel

# mit eigenen Kursdaten
python -m backtest --daten meine_kurse.csv

# Positionsgröße nach festem Einsatz statt nach maximalem Verlust
python -m backtest --beispiel --modus einsatz --prozent 5

# andere Durchschnitte und Stop-Loss ausprobieren
python -m backtest --beispiel --kurz 10 --lang 30 --stop 5
```

Beispielausgabe:

```
Daten:             ERFUNDENE Beispielkurse, kein echter Index
Strategie:         SMA 20/50, max. Verlust 1 % pro Trade, Stop 8 %
Trades:            9
Trefferquote:      22.2 %
Profitfaktor:      1.26
Rendite Strategie: +1.2 %
Rendite Halten:    +23.9 %
Max. Drawdown:     6.8 %
```

| Positionsgröße | Rendite | Max. Drawdown |
|---|---|---|
| Max. Verlust 1 % pro Trade (Standard) | +1,2 % | 6,8 % |
| Max. Verlust 5 % pro Trade | +3,0 % | 28,7 % |
| Einsatz 5 % pro Trade | +0,3 % | 2,5 % |
| Einfach kaufen und halten | +23,9 % | |

Spannend daran: Bei diesen Daten schlägt einfaches Halten die Strategie deutlich. Und die Positionsgröße entscheidet über das Risiko: 5 % statt 1 % maximaler Verlust bringt kaum mehr Rendite, aber einen viermal so tiefen Absturz. Genau dafür ist ein Backtest da.

## Eigene Kursdaten

Eine CSV mit Datum und Schlusskurs reicht, Komma oder Semikolon als Trenner:

```
date,close
2025-01-02,100.00
2025-01-03,101.50
```

Erkannt werden die Spaltennamen `date`/`datum` und `close`/`schluss`. Nutze nur Daten aus Quellen, deren Bedingungen das erlauben, zum Beispiel einen Export aus deinem eigenen Depot.

## Wichtig

Die Beispielkurse sind **erfunden** (Zufallsbewegung mit leichtem Trend). Das Projekt ist ein Lernprojekt und **keine Anlageberatung**. Gute Ergebnisse in der Vergangenheit sagen nichts über die Zukunft.

## Tests

```bash
python -m pytest
```

## Aufbau

```
backtest/
  daten.py        CSV laden, Beispielkurse erzeugen
  strategie.py    gleitende Durchschnitte und Signale
  engine.py       Handel simulieren, Positionsgröße, Stop-Loss
  kennzahlen.py   Trefferquote, Rendite, Drawdown, Profitfaktor
  grafik.py       Kurs und Depotwert als Bild
  __main__.py     Kommandozeile
tests/            17 automatische Tests
```

## Entwicklung

Entwickelt von Luka Neumann als eigenes Lernprojekt. Bei der Umsetzung hat mich KI (Claude) unterstützt, die ich auch zum Programmierenlernen nutze.
