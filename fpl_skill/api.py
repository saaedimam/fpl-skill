"""Public API compatibility surface with the Phase-2 canonical EP engine."""
from __future__ import annotations
from typing import Any, Dict, Optional

from . import api_legacy as _legacy
from .probabilistic_ep1 import DistributionModelInputs, ProbabilisticEPEngine, normalize_player_state, normalize_position
from .rate_normalization import gw_expected_contributions, normalize_player_rates, PlayerRates


def calculate_player_gw_ep(player: Dict[str, Any], gw: int, fixture_map: Optional[Dict[int, Dict[str, Any]]] = None, fixture_schedules=None) -> float:
    fm = fixture_map if fixture_map is not None else player.get("fixture_map", {})
    fixtures = fm.get(gw, {}).get(player.get("team"), [])
    if isinstance(fixtures, dict): fixtures = [fixtures]
    if not fixtures:
        from .current_data import require_team_event_schedule
        status = require_team_event_schedule(
            fm, player.get("team"), gw, fixture_schedules
        )
        if status == "BLANK":
            return 0.0
        schedule = None
        if isinstance(fixture_schedules, dict):
            try:
                team_key = int(player.get("team"))
            except (TypeError, ValueError):
                team_key = player.get("team")
            schedule = fixture_schedules.get((int(gw), team_key))
            if schedule is None:
                schedule = fixture_schedules.get(team_key)
        if schedule is None or not getattr(schedule, "fixtures", None):
            from .current_data import CurrentDataError
            raise CurrentDataError(
                "INSUFFICIENT_DATA: verified playing schedule has no usable fixture rows."
            )
        fixtures = []
        for raw in schedule.fixtures:
            home, away = raw.get("team_h"), raw.get("team_a")
            if home is None or away is None:
                from .current_data import CurrentDataError
                raise CurrentDataError(
                    "INSUFFICIENT_DATA: playing schedule fixture row is incomplete."
                )
            is_home = str(home) == str(schedule.team_id)
            if not is_home and str(away) != str(schedule.team_id):
                from .current_data import CurrentDataError
                raise CurrentDataError(
                    "INSUFFICIENT_DATA: fixture row does not match scheduled team."
                )
            fixtures.append({
                "opp": away if is_home else home,
                "is_home": is_home,
                "fdr": raw.get(
                    "team_h_difficulty" if is_home else "team_a_difficulty", 3
                ),
            })
    engine = ProbabilisticEPEngine()
    rates = normalize_player_rates(player)
    total = 0.0
    for idx, fix in enumerate(fixtures):
        expected_minutes = rates.expected_minutes * (0.90 if idx > 0 else 1.0)
        gx, ga, _ = gw_expected_contributions(player, expected_minutes)
        raw_fdr = fix.get("fdr")
        fixture_difficulty = 3 if raw_fdr is None else int(raw_fdr)
        inp = DistributionModelInputs(
            player_id=int(player["player_id"]), position=normalize_position(player.get("position", "MID")),
            status=normalize_player_state(player.get("status", "available")), team=str(player.get("team", "")),
            opponent=str(fix.get("opp", "")), gw=gw, minutes_played_last_3=float(player.get("minutes", 0) or 0),
            chance_of_playing_next_round=player.get("chance_of_playing_next_round"), expected_minutes=expected_minutes,
            form=float(player.get("form", 0) or 0), selected_by_percent=float(player.get("selected_by_percent", 0) or 0),
            fixture_difficulty=fixture_difficulty, is_home=bool(fix.get("is_home", True)),
            opponent_strength_attack=float(player.get("opponent_strength_attack", 1000) or 1000),
            opponent_strength_defence=float(player.get("opponent_strength_defence", 1000) or 1000),
            team_goals_per_gw=float(player.get("team_goals_per_gw", 1.5) or 1.5),
            team_conceded_per_gw=float(player.get("team_conceded_per_gw", 1.2) or 1.2),
            gw_xg=gx, gw_xa=ga, ict_index=float(player.get("ict_index", 0) or 0), is_double_gw=len(fixtures) > 1,
        )
        total += engine.generate_distribution(inp).mean
    return round(total, 2)

# Patch the legacy implementation's global symbol. Its existing XI/transfer/certification
# routines therefore consume the canonical Phase-2 function without a broad rewrite.
_legacy.calculate_player_gw_ep = calculate_player_gw_ep
for _name in dir(_legacy):
    if _name not in {"calculate_player_gw_ep"} and not _name.startswith("__"):
        globals().setdefault(_name, getattr(_legacy, _name))

__all__ = [n for n in globals() if not n.startswith("_")]