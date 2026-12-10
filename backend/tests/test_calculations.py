
import pytest

from backend.app.calculations import calculate_electricity_bill


def test_50_units():
    assert calculate_electricity_bill(50) == 160


def test_100_units():
    assert calculate_electricity_bill(100) == 260


def test_200_units():
    assert calculate_electricity_bill(200) == 610


def test_260_units():
    assert calculate_electricity_bill(260) == 940


def test_zero_units():
    assert calculate_electricity_bill(0) == 60


def test_negative_units():
    with pytest.raises(ValueError):
        calculate_electricity_bill(-10)
from backend.app.calculations import split_electricity_bill


def test_equal_bill_split():
    result = split_electricity_bill(900, [
        {"member_id": "A", "days_stayed": 30},
        {"member_id": "B", "days_stayed": 30}
    ])

    assert result == {"A": 450, "B": 450}


def test_unequal_bill_split():
    result = split_electricity_bill(940, [
        {"member_id": "A", "days_stayed": 30},
        {"member_id": "B", "days_stayed": 20},
        {"member_id": "C", "days_stayed": 10}
    ])

    assert result == {
        "A": 470,
        "B": 313,
        "C": 157
    }


def test_split_total_matches_bill():
    result = split_electricity_bill(940, [
        {"member_id": "A", "days_stayed": 30},
        {"member_id": "B", "days_stayed": 20},
        {"member_id": "C", "days_stayed": 10}
    ])

    assert sum(result.values()) == 940