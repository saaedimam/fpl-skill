"""Deterministic offline forecast/actual identity reconciliation."""

from collections.abc import Mapping, Sequence
import math
from typing import Any


def _mapping(record: Any) -> Mapping[str, Any]:
    if isinstance(record, Mapping):
        return record
    if hasattr(record, "to_dict"):
        value = record.to_dict()
        if isinstance(value, Mapping):
            return value
    raise ValueError("forecast and actual records must be mappings")


def _index(records: Sequence[Any], value_field: str, label: str) -> dict[tuple[int, int], Mapping[str, Any]]:
    indexed: dict[tuple[int, int], Mapping[str, Any]] = {}
    for raw_record in records:
        record = _mapping(raw_record)
        try:
            gw = int(record["gw"])
            player_id = int(record["player_id"])
            provenance = record["provenance"]
            value = float(record[value_field])
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(f"{label} records require gw, player_id, {value_field}, and provenance") from exc
        if gw < 1 or player_id < 1 or not isinstance(provenance, str) or not provenance.strip():
            raise ValueError(f"{label} records have invalid identity or provenance")
        if not math.isfinite(value):
            raise ValueError(f"{label} values must be finite")
        key = (gw, player_id)
        if key in indexed:
            raise ValueError(f"duplicate {label} record for (gw, player_id)={key}")
        indexed[key] = record
    return indexed


def reconcile_forecasts_actuals(
    forecasts: Sequence[Any],
    actuals: Sequence[Any],
) -> dict[str, Any]:
    """Join forecasts and actuals by ``(gw, player_id)`` in stable order.

    Unmatched rows are withheld.  This function reports structural joins only;
    it never promotes a join to a calibration or predictive track-record claim.
    """

    forecast_index = _index(forecasts, "predicted_expected_points", "forecast")
    actual_index = _index(actuals, "actual_points", "actual")
    rows: list[dict[str, Any]] = []
    for key in sorted(forecast_index.keys() & actual_index.keys()):
        forecast = forecast_index[key]
        actual = actual_index[key]
        rows.append({
            "gw": key[0],
            "player_id": key[1],
            "predicted_expected_points": float(forecast["predicted_expected_points"]),
            "actual_points": float(actual["actual_points"]),
            "provenance": {
                "forecast": forecast["provenance"],
                "actual": actual["provenance"],
            },
        })
    has_join = bool(rows)
    status = "RECONCILED" if has_join else "NO_TRACK_RECORD_YET"
    return {
        "status": status,
        "rows": rows,
        "matched_count": len(rows),
        "withheld_forecast_count": len(forecast_index) - len(rows),
        "withheld_actual_count": len(actual_index) - len(rows),
        "track_record_status": "STRUCTURAL_JOIN_ONLY" if has_join else "NO_TRACK_RECORD_YET",
        "evidence_boundary": "joined outcomes are not a predictive track record",
        "claims": [],
    }


def reconcile_forecast_actuals(*args: Any, **kwargs: Any) -> dict[str, Any]:
    """Singular-name compatibility alias."""

    return reconcile_forecasts_actuals(*args, **kwargs)
