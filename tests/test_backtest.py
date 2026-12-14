from datetime import date, timedelta

import pytest

from backtest import kennzahlen as kz
from backtest.__main__ import main
from backtest.daten import Tag, erzeuge_beispielkurse, lade_csv, speichere_csv
from backtest.engine import backtest, positionsgroesse, stueck_nach_einsatz
from backtest.strategie import KAUFEN, VERKAUFEN, signale, sma


def als_tage(kurse):
    return [Tag(date(2025, 1, 1) + timedelta(days=i), k) for i, k in enumerate(kurse)]


def test_sma():
    assert sma([1, 2, 3, 4, 5], 3) == [None, None, 2.0, 3.0, 4.0]


def test_signale_kreuzung():
    kurse = [10, 10, 10, 10, 12, 14, 14, 10, 8, 8]
    sig = signale(kurse, kurz=2, lang=4)
    assert sig.index(KAUFEN) == 4
    assert sig.index(VERKAUFEN) == 7


def test_kurz_muss_kuerzer_sein():
    with pytest.raises(ValueError):
        signale([1, 2, 3], kurz=5, lang=3)


def test_stueck_nach_einsatz():
    # 5 % von 10.000 = 500 € Einsatz bei 100 € Kurs -> 5 Stück
    assert stueck_nach_einsatz(10_000, 100, 0.05) == 5


def test_unbekannter_modus():
    with pytest.raises(ValueError):
        backtest(als_tage([1, 2, 3]), modus="alles")


def test_positionsgroesse_nach_risiko():
    # 5 % von 10.000 = 500 € Risiko, 8 % Stop bei 100 € = 8 € pro Stück -> 62 Stück
    assert positionsgroesse(10_000, 100, 0.05, 0.08) == 62


def test_positionsgroesse_nicht_mehr_als_bargeld():
    # 5 % Risiko bei nur 2 % Stop wären 250 Stück, aber Geld reicht nur für 100
    assert positionsgroesse(10_000, 100, 0.05, 0.02) == 100


def test_max_drawdown():
    assert kz.max_drawdown([100, 120, 90, 130, 65]) == pytest.approx(50.0)
    assert kz.max_drawdown([100, 110, 120]) == 0.0


def test_trefferquote_und_profitfaktor():
    gewinne = [100, -50, 200, -50]
    assert kz.trefferquote(gewinne) == 50.0
    assert kz.profitfaktor(gewinne) == pytest.approx(3.0)


def test_gewinntrade_ohne_gebuehr():
    kurse = [10, 10, 10, 10, 12, 14, 16, 12, 8, 8]
    erg = backtest(als_tage(kurse), kurz=2, lang=4, prozent=0.05, stop=0.5,
                   startkapital=1000, gebuehr=0, modus="risiko")
    assert len(erg.trades) == 1
    trade = erg.trades[0]
    assert (trade.einstieg_kurs, trade.ausstieg_kurs, trade.grund) == (12, 8, "Signal")
    assert erg.depotwert[-1] == pytest.approx(1000 + trade.gewinn)


def test_stop_loss_greift():
    kurse = [10, 10, 10, 10, 12, 13, 13.5, 10.5, 10.4, 10.3]
    erg = backtest(als_tage(kurse), kurz=2, lang=4, prozent=0.05, stop=0.10,
                   startkapital=1000, gebuehr=0)
    assert erg.trades[0].grund == "Stop-Loss"
    assert erg.trades[0].ausstieg_kurs == 10.5


def test_beispielkurse_immer_gleich():
    a, b = erzeuge_beispielkurse(100), erzeuge_beispielkurse(100)
    assert [t.schluss for t in a] == [t.schluss for t in b]
    assert all(t.datum.weekday() < 5 for t in a)


def test_csv_mit_semikolon_und_deutschen_spalten(tmp_path):
    pfad = tmp_path / "k.csv"
    pfad.write_text("Datum;Schluss\n2025-01-03;101,5\n2025-01-02;100,0\n", encoding="utf-8")
    tage = lade_csv(pfad)
    assert [t.schluss for t in tage] == [100.0, 101.5]


def test_csv_speichern_und_laden(tmp_path):
    pfad = tmp_path / "k.csv"
    speichere_csv(pfad, erzeuge_beispielkurse(30))
    assert len(lade_csv(pfad)) == 30


def test_standard_ist_1_prozent_risiko():
    # 1 % von 10.000 = 100 € Risiko, 8 % Stop bei 100 € = 8 € pro Stück -> 12 Stück
    assert positionsgroesse(10_000, 100, 0.01, 0.08) == 12
    kurse = [10, 10, 10, 10, 12, 14, 16, 12, 8, 8]
    erg = backtest(als_tage(kurse), kurz=2, lang=4, stop=0.5, startkapital=1000, gebuehr=0)
    assert erg.trades[0].stueck == 1  # 1 % von 1000 = 10 € Risiko, 6 € Verlust pro Stück


def test_einsatz_modus_investiert_5_prozent():
    kurse = [10, 10, 10, 10, 12, 14, 16, 12, 8, 8]
    erg = backtest(als_tage(kurse), kurz=2, lang=4, prozent=0.05, startkapital=1000, gebuehr=0,
                   modus="einsatz")
    assert erg.trades[0].stueck == 4  # 5 % von 1000 = 50 € bei 12 € Kurs


def test_kommandozeile(tmp_path, capsys):
    main(["--beispiel", "--bild", str(tmp_path / "b.png")])
    ausgabe = capsys.readouterr().out
    assert "Trefferquote" in ausgabe and "ERFUNDENE" in ausgabe
    assert (tmp_path / "b.png").exists()
