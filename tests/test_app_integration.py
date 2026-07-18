import sqlite3
import sys
from pathlib import Path

import pandas as pd
import pytest


APP_DIR = Path(__file__).resolve().parents[1] / "app"
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

import api  # noqa: E402
import database  # noqa: E402


@pytest.fixture
def temporary_database(tmp_path, monkeypatch):
    db_path = tmp_path / "yms_test.db"
    monkeypatch.setattr(database, "DB_PATH", str(db_path))
    monkeypatch.setattr(api, "get_connection", database.get_connection)
    monkeypatch.setattr(api, "run_query", database.run_query)
    monkeypatch.setattr(api, "insert_query", database.insert_query)
    database.init_db()
    return db_path


def test_init_db_adds_yield_to_legacy_database_without_losing_rows(tmp_path, monkeypatch):
    db_path = tmp_path / "legacy.db"
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """CREATE TABLE Lots (
                   Lot_ID TEXT PRIMARY KEY,
                   Product_ID TEXT,
                   Start_Time TIMESTAMP,
                   End_Time TIMESTAMP,
                   Status TEXT DEFAULT 'In Progress'
               )"""
        )
        conn.execute(
            "INSERT INTO Lots (Lot_ID, Product_ID, Status) VALUES (?,?,?)",
            ("LOT-LEGACY", "DEVICE-A", "Completed"),
        )

    monkeypatch.setattr(database, "DB_PATH", str(db_path))
    database.init_db()

    columns = database.run_query("PRAGMA table_info(Lots)")["name"].tolist()
    lot = database.run_query("SELECT Lot_ID, Product_ID, Yield FROM Lots").iloc[0]
    assert "Yield" in columns
    assert lot["Lot_ID"] == "LOT-LEGACY"
    assert lot["Product_ID"] == "DEVICE-A"
    assert pd.isna(lot["Yield"])


def test_lot_import_and_correlation_use_real_yield_values(temporary_database):
    lots = pd.DataFrame(
        {
            "Lot_ID": ["LOT-1", "LOT-2", "LOT-3", "LOT-4"],
            "Product_ID": ["A", "A", "A", "A"],
            "Status": ["Completed"] * 4,
            "Yield": [0.90, 0.92, 0.95, 0.97],
        }
    )
    measurements = pd.DataFrame(
        {
            "Lot_ID": ["LOT-1", "LOT-2", "LOT-3", "LOT-4"] * 2,
            "Parameter_Name": ["CD"] * 4 + ["Pressure"] * 4,
            "Value": [50.0, 48.0, 46.0, 44.0, 10.0, 11.0, 12.0, 13.0],
            "Recipe": ["R1"] * 8,
        }
    )

    assert api._import_dataframe(lots, "Lots") == 4
    assert api._import_dataframe(measurements, "Measurements") == 8

    result = api.correlation_analysis(method="spearman")
    assert "error" not in result
    assert result["yield_column"] == "Yield"
    assert result["n_lots"] == 4
    assert result["n_parameters"] == 2


def test_yield_validation_rejects_percent_instead_of_fraction():
    with pytest.raises(ValueError, match="between 0 and 1"):
        api._optional_yield(95)
