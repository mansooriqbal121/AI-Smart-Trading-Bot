import pytest

from risk_manager import RiskManager


def create_reserved_risk_manager():
    risk = RiskManager()
    risk.reserve_trade_risk(0.5)
    return risk


def get_state(risk):
    return {
        "trades_today": risk.trades_today,
        "daily_pnl_percent": risk.daily_pnl_percent,
        "consecutive_losses": risk.consecutive_losses,
        "reserved_risk_percent": risk.reserved_risk_percent,
        "daily_stop": risk.daily_stop,
    }


def test_atomic_close_records_result_and_releases_risk():
    risk = create_reserved_risk_manager()

    risk.record_trade_and_release_risk(
        pnl_percent=-0.25,
        planned_risk_percent=0.5
    )

    assert risk.trades_today == 1
    assert risk.daily_pnl_percent == -0.25
    assert risk.consecutive_losses == 1
    assert risk.reserved_risk_percent == 0.0


@pytest.mark.parametrize(
    "pnl_percent",
    [
        True,
        False,
        "invalid",
        float("nan"),
        float("inf"),
        float("-inf"),
        -101,
        101,
    ]
)
def test_invalid_pnl_does_not_change_state(pnl_percent):
    risk = create_reserved_risk_manager()
    before = get_state(risk)

    with pytest.raises(ValueError):
        risk.record_trade_and_release_risk(
            pnl_percent,
            0.5
        )

    assert get_state(risk) == before


@pytest.mark.parametrize(
    "planned_risk_percent",
    [
        True,
        False,
        "invalid",
        0,
        -0.5,
        float("nan"),
        float("inf"),
        float("-inf"),
    ]
)
def test_invalid_reserved_risk_does_not_change_state(
    planned_risk_percent
):
    risk = create_reserved_risk_manager()
    before = get_state(risk)

    with pytest.raises(ValueError):
        risk.record_trade_and_release_risk(
            0.25,
            planned_risk_percent
        )

    assert get_state(risk) == before


def test_insufficient_reserved_risk_does_not_change_state():
    risk = create_reserved_risk_manager()
    before = get_state(risk)

    with pytest.raises(ValueError):
        risk.record_trade_and_release_risk(
            -0.25,
            0.75
        )

    assert get_state(risk) == before


def test_daily_trade_limit_does_not_change_state():
    risk = create_reserved_risk_manager()
    risk.trades_today = risk.max_trades
    before = get_state(risk)

    with pytest.raises(RuntimeError):
        risk.record_trade_and_release_risk(
            -0.25,
            0.5
        )

    assert get_state(risk) == before


def test_existing_daily_stop_does_not_block_open_trade_close():
    risk = create_reserved_risk_manager()
    risk.daily_stop = True

    risk.record_trade_and_release_risk(
        -0.25,
        0.5
    )

    assert risk.trades_today == 1
    assert risk.daily_pnl_percent == -0.25
    assert risk.reserved_risk_percent == 0.0
    assert risk.daily_stop is True


def test_atomic_close_preserves_remaining_reserved_risk():
    risk = RiskManager()
    risk.reserve_trade_risk(0.5)
    risk.reserve_trade_risk(0.4)

    risk.record_trade_and_release_risk(
        0.25,
        0.5
    )

    assert risk.trades_today == 1
    assert risk.reserved_risk_percent == pytest.approx(0.4)
