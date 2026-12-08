import pytest


def test_dgw_joint_distribution_preserves_marginals_and_pmf_invariants():
    from fpl_skill.forecasting.dgw import build_dgw_joint_distribution

    result = build_dgw_joint_distribution(
        {0: 0.25, 1: 0.75},
        {0: 0.5, 2: 0.5},
        correlation_params={"rho": 0.35},
    )

    assert result.correlation_params == {"rho": 0.35}
    assert sum(result.joint_pmf.values()) == pytest.approx(1.0)
    assert all(probability >= 0 for probability in result.joint_pmf.values())
    assert sum(result.joint_pmf.values()) == pytest.approx(1.0)
    assert sum(result.joint_pmf[(0, second)] for second in (0, 2)) == pytest.approx(0.25)
    assert sum(result.joint_pmf[(1, second)] for second in (0, 2)) == pytest.approx(0.75)
    assert sum(result.joint_pmf[(first, 0)] for first in (0, 1)) == pytest.approx(0.5)
    assert sum(result.joint_pmf[(first, 2)] for first in (0, 1)) == pytest.approx(0.5)
    assert sum(result.total_pmf.values()) == pytest.approx(1.0)


def test_dgw_rejects_invalid_or_nonfinite_correlation_parameters():
    from fpl_skill.forecasting.dgw import build_dgw_joint_distribution

    with pytest.raises(ValueError, match="rho"):
        build_dgw_joint_distribution({0: 1.0}, {0: 1.0}, correlation_params={"rho": 1.1})
    with pytest.raises(ValueError, match="PMF"):
        build_dgw_joint_distribution({0: 0.2, 1: 0.2}, {0: 1.0})


def test_calibration_record_is_immutable_and_round_trips_all_audit_fields():
    from fpl_skill.forecast_scorecard import CalibrationRecord

    record = CalibrationRecord(
        gw=3,
        player_id=17,
        forecast_type="expected_points",
        predicted_expected_points=6.5,
        predicted_distribution={"P10": 2.0, "P50": 6.0, "P90": 11.0},
        actual_points=5.0,
        absolute_error=1.5,
        signed_error=1.5,
        predicted_probabilities={"start": 0.9, "goal": 0.2},
        actual_events={"minutes": 90, "goals": 1},
        within_P10_P90=True,
        calibration_bucket="P10_P90",
        provenance="synthetic structural validation; not a track record",
    )

    with pytest.raises((AttributeError, TypeError)):
        record.actual_points = 6.0
    with pytest.raises(TypeError):
        record.predicted_probabilities["goal"] = 0.3

    restored = CalibrationRecord.from_dict(record.to_dict())
    assert restored.to_dict() == record.to_dict()
    assert restored.provenance == "synthetic structural validation; not a track record"


def test_malformed_scorecard_json_raises_corruption_error(tmp_path):
    from fpl_skill.forecast_scorecard import ForecastScorecard, ScorecardCorruptionError

    malformed = tmp_path / "malformed.json"
    malformed.write_text("{not-json", encoding="utf-8")
    with pytest.raises(ScorecardCorruptionError):
        ForecastScorecard.load(malformed)

    wrong_shape = tmp_path / "wrong-shape.json"
    wrong_shape.write_text('{"records": []}', encoding="utf-8")
    with pytest.raises(ScorecardCorruptionError):
        ForecastScorecard.load(wrong_shape)


def test_forecast_actual_reconciliation_is_keyed_deterministically_and_withholds_claims():
    from fpl_skill.forecasting.reconciliation import reconcile_forecasts_actuals

    forecasts = [
        {"gw": 2, "player_id": 9, "predicted_expected_points": 4.0, "provenance": "forecast-b"},
        {"gw": 1, "player_id": 3, "predicted_expected_points": 6.0, "provenance": "forecast-a"},
    ]
    actuals = [
        {"gw": 2, "player_id": 9, "actual_points": 5.0, "provenance": "official-live-b"},
        {"gw": 1, "player_id": 3, "actual_points": 7.0, "provenance": "official-live-a"},
    ]

    result = reconcile_forecasts_actuals(forecasts, actuals)

    assert result["status"] == "RECONCILED"
    assert [(row["gw"], row["player_id"]) for row in result["rows"]] == [(1, 3), (2, 9)]
    assert result["rows"][0]["provenance"] == {
        "forecast": "forecast-a",
        "actual": "official-live-a",
    }
    assert result["track_record_status"] == "STRUCTURAL_JOIN_ONLY"
    assert result["claims"] == []

    missing = reconcile_forecasts_actuals(forecasts, [])
    assert missing["status"] == "NO_TRACK_RECORD_YET"
    assert missing["rows"] == []
    assert missing["track_record_status"] == "NO_TRACK_RECORD_YET"
    assert missing["claims"] == []


def test_retrieval_state_rejects_naive_retrieved_at_and_now_with_controlled_error():
    from datetime import datetime, timezone
    from fpl_skill.live_state import RetrievalRecord, retrieval_state

    record = RetrievalRecord(
        event_id=1,
        team_id=1,
        endpoint="/api/fixtures/",
        retrieved_at=datetime(2026, 8, 1, 10, 0),
        observed_at=None,
        payload=b"{}",
        source="official-fpl",
    )
    with pytest.raises(ValueError, match="timezone-aware"):
        retrieval_state(record, now=datetime(2026, 8, 1, 10, 1, tzinfo=timezone.utc), live_gameweek=True)

    aware_record = RetrievalRecord(
        event_id=1,
        team_id=1,
        endpoint="/api/fixtures/",
        retrieved_at=datetime(2026, 8, 1, 10, 0, tzinfo=timezone.utc),
        observed_at=None,
        payload=b"{}",
        source="official-fpl",
    )
    with pytest.raises(ValueError, match="timezone-aware"):
        retrieval_state(aware_record, now=datetime(2026, 8, 1, 10, 1), live_gameweek=True)
