"""Exact WOTC:GC Ground and Space combat resolution engine (Section 15.0)."""

import random
from typing import Dict, List, Any, Optional
from rules_data import (
    TRINARY_TYPES, NAVAL_TYPES, CREW_LEVELS, OMNI_CONFIGS,
    BATTLE_COLS, BATTLE_CHART, TERRAIN_COMBAT_MODS,
)


def _lookup_chart(odds_pct: float, roll: int) -> tuple:
    """Return (attacker_dmg, defender_dmg) from the exact WOTC:GC battle chart."""
    clamped_roll = max(-1, min(8, int(roll)))
    # Columns: -30, -20, -10, -9..+9 (0), +10, +20, +30
    if odds_pct <= -25:
        col_idx = 0
    elif odds_pct <= -15:
        col_idx = 1
    elif odds_pct <= -9.5:
        col_idx = 2
    elif odds_pct <= 9.5:
        col_idx = 3
    elif odds_pct <= 15:
        col_idx = 4
    elif odds_pct <= 25:
        col_idx = 5
    else:
        col_idx = 6
    return BATTLE_CHART[clamped_roll][col_idx]


def _terrain_key(unit_type: str) -> str:
    base = unit_type
    if base.startswith("O") and base not in ("OARW", "OARM"):
        base = "S" + base[1:]
    if base == "OARW":
        base = "ARW"
    if base == "OARM":
        base = "ARM"
    return base


def _unit_stats(
    unit: Dict[str, Any],
    clan_name: str,
    is_attacker: bool,
    is_space: bool,
    terrain: str,
    side_count: int,
    opp_count: int,
    side_might: float,
    opp_might: float,
    nova_cat_mod: int = 0,
    warrior_subcaste_lvls: Optional[Dict[str, int]] = None,
) -> Dict[str, float]:
    """Compute effective AF, DF, CAG, and damage reduction % for a single unit."""
    utype = unit["type"]
    crew = unit.get("crew", "RE")
    crew_cf = CREW_LEVELS.get(crew, CREW_LEVELS["RE"])["cf_mod"]
    trueborn_cf = 10 if unit.get("trueborn") else 0
    health = max(0.0, unit.get("health", 100.0))

    if is_space:
        spec = NAVAL_TYPES.get(utype, NAVAL_TYPES["Vincent MK42"])
        base_cf = spec["cf"]
        base_cag = spec["cag"]
        af_mod = crew_cf + trueborn_cf
        df_mod = crew_cf + trueborn_cf
        if clan_name == "Snow Raven":
            af_mod += 10
            df_mod += 10
        if clan_name == "Smoke Jaguar" and is_attacker:
            af_mod += 20
        if clan_name == "Widowmaker":
            af_mod += 10 if is_attacker else 0
            df_mod -= 10 if not is_attacker else 0
        if clan_name == "Wolf" and not is_attacker:
            df_mod += 20
        if clan_name == "Steel Viper":
            if opp_might > side_might * 1.05:
                af_mod += 20
                df_mod += 20
            elif abs(opp_might - side_might) <= side_might * 0.05:
                af_mod += 10
                df_mod += 10
            elif side_might > opp_might * 1.15:
                af_mod -= 20
                df_mod -= 20
        if clan_name == "Nova Cat":
            af_mod += nova_cat_mod
            df_mod += nova_cat_mod

        lvl = (warrior_subcaste_lvls or {}).get("Naval", 1)
        if lvl >= 3:
            af_mod += 5
        if lvl >= 4:
            df_mod += 5
        dmg_red = 10 if lvl >= 5 else 0

        scale = health / 100.0
        return {
            "af": max(0.1, base_cf * (1 + af_mod / 100.0) * scale),
            "df": max(0.1, base_cf * (1 + df_mod / 100.0) * scale),
            "cag": max(0.0, base_cag * scale),
            "dmg_red": dmg_red,
            "is_aero": False,
        }

    # Ground trinary
    spec = TRINARY_TYPES.get(utype, TRINARY_TYPES["SMM"])
    base_cf = spec["cf"]
    af_mod = crew_cf + trueborn_cf
    df_mod = crew_cf + trueborn_cf

    if spec.get("omni"):
        cfg = OMNI_CONFIGS.get(unit.get("omni_config", "C"), OMNI_CONFIGS["C"])
        af_mod += cfg["af_bonus"]
        df_mod += cfg["df_bonus"]

    # Terrain effects
    t_mods = TERRAIN_COMBAT_MODS.get(terrain, TERRAIN_COMBAT_MODS["Plains"])
    t_mod = t_mods.get(_terrain_key(utype), 0)
    af_mod += t_mod
    df_mod += t_mod

    # Clan advantages & disadvantages (Section 2.0)
    cat = spec["cat"]
    weight = spec["weight"]
    if clan_name == "Cloud Cobra":
        if cat == "aero":
            af_mod += 20; df_mod += 20
        else:
            af_mod -= 10; df_mod -= 10
    elif clan_name == "Hell's Horses":
        if cat in ("armour", "infantry", "elemental"):
            af_mod += 20; df_mod += 20
        elif cat == "aero":
            af_mod -= 20; df_mod -= 20
    elif clan_name == "Ice Hellion":
        if weight in ("light", "medium"):
            af_mod += 20; df_mod += 20
        elif weight in ("heavy", "assault"):
            af_mod -= 20; df_mod -= 20
    elif clan_name == "Jade Falcon":
        if cat == "mech":
            af_mod += 10; df_mod += 10
        else:
            af_mod -= 10; df_mod -= 10
    elif clan_name == "Goliath Scorpion" and side_count < opp_count:
        af_mod += 10; df_mod += 10
    elif clan_name == "Smoke Jaguar" and is_attacker:
        af_mod += 20
    elif clan_name == "Widowmaker":
        if is_attacker:
            af_mod += 10
        else:
            df_mod -= 10
    elif clan_name == "Wolf" and not is_attacker:
        df_mod += 20
    elif clan_name == "Steel Viper":
        if opp_might > side_might * 1.05:
            af_mod += 20; df_mod += 20
        elif abs(opp_might - side_might) <= side_might * 0.05:
            af_mod += 10; df_mod += 10
        elif side_might > opp_might * 1.15:
            af_mod -= 20; df_mod -= 20
    elif clan_name == "Nova Cat":
        af_mod += nova_cat_mod; df_mod += nova_cat_mod

    # Warrior subcaste level
    subcaste_map = {
        "mech": "Mechwarrior",
        "aero": "Pilot",
        "armour": "Infantry/Armour",
        "infantry": "Infantry/Armour",
        "elemental": "Elemental",
    }
    lvl = (warrior_subcaste_lvls or {}).get(subcaste_map.get(cat, "Mechwarrior"), 1)
    if lvl >= 3:
        af_mod += 5
    if lvl >= 4:
        df_mod += 5
    dmg_red = 10 if lvl >= 5 else 0

    # Fitted tech modifiers
    for t in unit.get("techs", []):
        if t in ("23.1", "23.2", "23.3", "25.1", "25.2", "25.3"):
            af_mod += 10
        if t in ("24.1", "24.2", "24.3", "24.5"):
            df_mod += 10
        if t == "24.4":
            af_mod += 10; df_mod += 10
        if t in ("24.6", "24.7", "24.10"):
            dmg_red += 10

    scale = max(0.2, health / 100.0)
    return {
        "af": max(0.5, base_cf * (1 + af_mod / 100.0) * scale),
        "df": max(0.5, base_cf * (1 + df_mod / 100.0) * scale),
        "cag": 0.0,
        "dmg_red": min(40, dmg_red),
        "is_aero": cat == "aero",
    }


def resolve_battle(
    battle_id: str,
    turn: int,
    planet: str,
    enclave_idx: int,
    terrain: str,
    battle_type: str,  # "ground" or "space"
    trial_type: str,
    objective: str,
    attacker_clan: str,
    defender_clan: str,
    attacker_units: List[Dict[str, Any]],
    defender_units: List[Dict[str, Any]],
    attacker_char: Optional[Dict[str, Any]] = None,
    defender_char: Optional[Dict[str, Any]] = None,
    attacker_retreat_pct: int = 15,
    defender_retreat_pct: int = 15,
    safcon: bool = True,
    hegira: bool = True,
    attacker_tactic: Optional[str] = None,
    defender_tactic: Optional[str] = None,
    attacker_tactic_round: int = 2,
    defender_tactic_round: int = 2,
    attacker_subcastes: Optional[Dict[str, int]] = None,
    defender_subcastes: Optional[Dict[str, int]] = None,
    attacker_might_total: float = 0.0,
    defender_might_total: float = 0.0,
    defender_static_df: int = 0,
    nova_cat_mod_atk: int = 0,
    nova_cat_mod_def: int = 0,
) -> Dict[str, Any]:
    """Run a full WOTC:GC battle and return structured round-by-round replay data."""
    is_space = battle_type == "space"

    atk_pool = [
        {
            "id": u["id"],
            "name": u.get("name", u["type"]),
            "type": u["type"],
            "crew": u.get("crew", "RE"),
            "trueborn": u.get("trueborn", False),
            "omni_config": u.get("omni_config", "C"),
            "health": float(u.get("health", 100.0)),
            "start_health": float(u.get("health", 100.0)),
            "might": float(u.get("might", 5.0)),
            "techs": list(u.get("techs", [])),
            "status": "active",  # active | retreated | routed | destroyed
        }
        for u in attacker_units
    ]
    def_pool = [
        {
            "id": u["id"],
            "name": u.get("name", u["type"]),
            "type": u["type"],
            "crew": u.get("crew", "RE"),
            "trueborn": u.get("trueborn", False),
            "omni_config": u.get("omni_config", "C"),
            "health": float(u.get("health", 100.0)),
            "start_health": float(u.get("health", 100.0)),
            "might": float(u.get("might", 5.0)),
            "techs": list(u.get("techs", [])),
            "status": "active",
        }
        for u in defender_units
    ]

    if attacker_might_total <= 0:
        attacker_might_total = sum(u["might"] for u in atk_pool)
    if defender_might_total <= 0:
        defender_might_total = sum(u["might"] for u in def_pool)

    frames: List[Dict[str, Any]] = []
    narrative: List[str] = []

    def snapshot(phase: str, round_num: int, summary: str, details: Dict[str, Any]):
        frames.append({
            "phase": phase,
            "round": round_num,
            "summary": summary,
            "details": details,
            "attacker_units": [dict(u) for u in atk_pool],
            "defender_units": [dict(u) for u in def_pool],
        })
        narrative.append(summary)

    # Opening frame
    snapshot(
        "Batchall & Deployment",
        0,
        f"{attacker_clan} issues {trial_type} against {defender_clan} for {objective} on {planet}-{enclave_idx} ({terrain}).",
        {
            "safcon": safcon,
            "hegira": hegira,
            "attacker_might": round(attacker_might_total, 1),
            "defender_might": round(defender_might_total, 1),
        },
    )

    # Safcon pre-battle fire (Section 15.10)
    if not safcon:
        def_arw = sum(1 for u in def_pool if u["type"] in ("ARW", "OARW"))
        atk_arw = sum(1 for u in atk_pool if u["type"] in ("ARW", "OARW"))
        def_non = len(def_pool) - def_arw
        t_pen = -3 if terrain == "Forested Mountain" else (-2 if terrain in ("Forest", "Jungle") else (-1 if terrain == "Mountain" else 0))
        saf_total = max(1, def_non + def_arw * 2 - atk_arw * 2 + t_pen)
        for u in atk_pool:
            u["health"] = max(0.0, round(u["health"] - saf_total, 1))
            if u["health"] <= 0:
                u["status"] = "destroyed"
        snapshot(
            "Safcon Denied",
            0,
            f"{defender_clan} denies Safcon! Defensive fire deals {saf_total}% pre-battle damage to {attacker_clan}.",
            {"safcon_damage": saf_total},
        )

    # Phase 1: Air Superiority
    air_dice_mod = 0
    air_dmg_mult_atk = 1.0
    air_dmg_mult_def = 1.0
    atk_aero = [u for u in atk_pool if u["status"] == "active" and (is_space or u["type"] in ("ARW", "OARW"))]
    def_aero = [u for u in def_pool if u["status"] == "active" and (is_space or u["type"] in ("ARW", "OARW"))]

    if is_space and (atk_aero or def_aero):
        atk_cag = sum(_unit_stats(u, attacker_clan, True, True, terrain, len(atk_pool), len(def_pool), attacker_might_total, defender_might_total, nova_cat_mod_atk, attacker_subcastes)["cag"] for u in atk_aero)
        def_cag = sum(_unit_stats(u, defender_clan, False, True, terrain, len(def_pool), len(atk_pool), defender_might_total, attacker_might_total, nova_cat_mod_def, defender_subcastes)["cag"] for u in def_aero)
        ratio = (atk_cag / max(0.5, def_cag)) if atk_cag >= def_cag else -(def_cag / max(0.5, atk_cag))
        mod = 3 if ratio >= 4 else (2 if ratio >= 3 else (1 if ratio >= 2 else (-3 if ratio <= -4 else (-2 if ratio <= -3 else (-1 if ratio <= -2 else 0)))))
        a_roll = random.randint(1, 4) + (mod if mod > 0 else 0) + (1 if attacker_char and attacker_char.get("warrior_type") in ("Pilot", "Naval") else 0)
        d_roll = random.randint(1, 4) + (-mod if mod < 0 else 0) + (1 if defender_char and defender_char.get("warrior_type") in ("Pilot", "Naval") else 0)
        diff = abs(a_roll - d_roll)
        if a_roll > d_roll:
            air_dice_mod = 2 if diff >= 4 else (1 if diff == 3 else 0)
            air_dmg_mult_def = 1.0 + (0.05 if diff == 1 else 0.10 if diff == 2 else 0.15 if diff == 3 else 0.20)
            msg = f"Space Air Superiority: {attacker_clan} dominates ({a_roll} vs {d_roll}, CAG {atk_cag:.1f}:{def_cag:.1f})."
        elif d_roll > a_roll:
            air_dice_mod = -2 if diff >= 4 else (-1 if diff == 3 else 0)
            air_dmg_mult_atk = 1.0 + (0.05 if diff == 1 else 0.10 if diff == 2 else 0.15 if diff == 3 else 0.20)
            msg = f"Space Air Superiority: {defender_clan} controls the fighters ({d_roll} vs {a_roll}, CAG {def_cag:.1f}:{atk_cag:.1f})."
        else:
            msg = f"Space Air Superiority: Fighters stalemate ({a_roll} vs {d_roll})."
        snapshot("Air Superiority", 0, msg, {"atk_roll": a_roll, "def_roll": d_roll, "atk_cag": round(atk_cag, 1), "def_cag": round(def_cag, 1), "dice_mod": air_dice_mod})
    elif not is_space:
        if atk_aero and not def_aero:
            r = random.randint(1, 4) + (1 if attacker_char and attacker_char.get("warrior_type") == "Pilot" else 0)
            dmg = r * 2
            for u in def_pool:
                u["health"] = max(0.0, round(u["health"] - dmg, 1))
                if u["health"] <= 0:
                    u["status"] = "destroyed"
            air_dice_mod = 1
            snapshot("Air Superiority", 0, f"{attacker_clan} holds uncontested skies! Strafing runs deal {dmg}% damage to {defender_clan}.", {"dmg": dmg, "roll": r})
        elif def_aero and not atk_aero:
            r = random.randint(1, 4) + (1 if defender_char and defender_char.get("warrior_type") == "Pilot" else 0)
            dmg = r * 2
            for u in atk_pool:
                u["health"] = max(0.0, round(u["health"] - dmg, 1))
                if u["health"] <= 0:
                    u["status"] = "destroyed"
            air_dice_mod = -1
            snapshot("Air Superiority", 0, f"{defender_clan} controls the skies! Airstrikes deal {dmg}% damage to {attacker_clan}.", {"dmg": dmg, "roll": r})
        elif atk_aero and def_aero:
            a_af = sum(_unit_stats(u, attacker_clan, True, False, terrain, len(atk_pool), len(def_pool), attacker_might_total, defender_might_total, nova_cat_mod_atk, attacker_subcastes)["af"] for u in atk_aero)
            d_df = sum(_unit_stats(u, defender_clan, False, False, terrain, len(def_pool), len(atk_pool), defender_might_total, attacker_might_total, nova_cat_mod_def, defender_subcastes)["df"] for u in def_aero)
            diff_af = a_af - d_df
            a_mod = 3 if diff_af >= 16 else (2 if diff_af >= 11 else (1 if diff_af >= 6 else 0))
            d_mod = 3 if diff_af <= -16 else (2 if diff_af <= -11 else (1 if diff_af <= -6 else 0))
            a_roll = random.randint(1, 4) + a_mod + (1 if attacker_char and attacker_char.get("warrior_type") == "Pilot" else 0)
            d_roll = random.randint(1, 4) + d_mod + (1 if defender_char and defender_char.get("warrior_type") == "Pilot" else 0)
            delta = abs(a_roll - d_roll)
            loser_dmg = delta * 5
            winner_dmg = loser_dmg // 2
            if a_roll >= d_roll:
                air_dice_mod = min(2, delta)
                for u in def_aero:
                    u["health"] = max(0.0, round(u["health"] - loser_dmg, 1))
                    if u["health"] <= 0: u["status"] = "destroyed"
                for u in atk_aero:
                    u["health"] = max(0.0, round(u["health"] - winner_dmg, 1))
                    if u["health"] <= 0: u["status"] = "destroyed"
                msg = f"Air Superiority: {attacker_clan} wins ({a_roll} vs {d_roll}), +{air_dice_mod} ground dice."
            else:
                air_dice_mod = -min(2, delta)
                for u in atk_aero:
                    u["health"] = max(0.0, round(u["health"] - loser_dmg, 1))
                    if u["health"] <= 0: u["status"] = "destroyed"
                for u in def_aero:
                    u["health"] = max(0.0, round(u["health"] - winner_dmg, 1))
                    if u["health"] <= 0: u["status"] = "destroyed"
                msg = f"Air Superiority: {defender_clan} wins ({d_roll} vs {a_roll}), {air_dice_mod} ground dice."
            snapshot("Air Superiority", 0, msg, {"atk_roll": a_roll, "def_roll": d_roll, "loser_dmg": loser_dmg, "winner_dmg": winner_dmg})

    # Phase 2: Iterative Combat Rounds (max 15 rounds safety cap)
    atk_has_init = True
    atk_init_bonus = 0
    def_init_bonus = 0
    ice_hellion_rash_atk = False
    ice_hellion_rash_def = False
    dezgra_triggered = False

    def _active(pool):
        return [u for u in pool if u["status"] == "active"]

    char_injuries: List[str] = []
    round_num = 0
    while round_num < 15 and _active(atk_pool) and _active(def_pool):
        round_num += 1
        a_act = _active(atk_pool)
        d_act = _active(def_pool)

        # Ice Hellion's Fury after round 5
        if round_num > 5:
            if attacker_clan == "Ice Hellion" and not ice_hellion_rash_atk and random.randint(1, 6) <= 2:
                ice_hellion_rash_atk = True
                narrative.append("Ice Hellion's Fury triggers! Rash decision penalizes Clan Ice Hellion -10% CF.")
            if defender_clan == "Ice Hellion" and not ice_hellion_rash_def and random.randint(1, 6) <= 2:
                ice_hellion_rash_def = True
                narrative.append("Ice Hellion's Fury triggers! Rash decision penalizes Clan Ice Hellion -10% CF.")

        # Compute totals
        a_stats = [_unit_stats(u, attacker_clan, atk_has_init, is_space, terrain, len(a_act), len(d_act), attacker_might_total, defender_might_total, nova_cat_mod_atk, attacker_subcastes) for u in a_act]
        d_stats = [_unit_stats(u, defender_clan, not atk_has_init, is_space, terrain, len(d_act), len(a_act), defender_might_total, attacker_might_total, nova_cat_mod_def, defender_subcastes) for u in d_act]

        a_af_total = sum(s["af"] for s in a_stats) * (0.9 if ice_hellion_rash_atk else 1.0)
        a_df_total = sum(s["df"] for s in a_stats) * (0.9 if ice_hellion_rash_atk else 1.0)
        d_af_total = sum(s["af"] for s in d_stats) * (0.9 if ice_hellion_rash_def else 1.0)
        d_df_total = sum(s["df"] for s in d_stats) * (0.9 if ice_hellion_rash_def else 1.0) * (1.0 + defender_static_df / 100.0)

        if atk_has_init:
            odds_pct = ((a_af_total - d_df_total) / max(1.0, d_df_total)) * 100.0
        else:
            odds_pct = ((d_af_total - a_df_total) / max(1.0, a_df_total)) * 100.0

        # Character skill dice bonus (1d4 + GT/ST; lowest side gets +1 or higher gets bonus)
        dice_mod = air_dice_mod
        if attacker_char:
            stat_val = attacker_char.get("st" if is_space else "gt", 5)
            if stat_val >= 8:
                dice_mod += 1
        if defender_char:
            stat_val = defender_char.get("st" if is_space else "gt", 5)
            if stat_val >= 8:
                dice_mod -= 1

        # Battle Tactics (Section 15.8)
        tac_notes = []
        atk_flat_dmg = 0.0
        def_flat_dmg = 0.0
        if attacker_tactic and round_num == attacker_tactic_round:
            if attacker_tactic == "Frontal Assault":
                def_flat_dmg += 5; tac_notes.append(f"{attacker_clan}: Frontal Assault (+5% dmg)")
            elif attacker_tactic == "Flanking Attack":
                dice_mod += 1; tac_notes.append(f"{attacker_clan}: Flanking Attack (+1 dice)")
            elif attacker_tactic == "Cautious Attack":
                atk_flat_dmg -= 5; tac_notes.append(f"{attacker_clan}: Cautious Attack (-5% self dmg)")
            elif attacker_tactic == "Break Through Attack":
                atk_init_bonus += 1; tac_notes.append(f"{attacker_clan}: Break Through (+1 init)")
            elif attacker_tactic == "Full Broadside":
                def_flat_dmg += 5; tac_notes.append(f"{attacker_clan}: Full Broadside (+5% dmg)")
            elif attacker_tactic == "Skilled Manoeuvre":
                dice_mod += 1; tac_notes.append(f"{attacker_clan}: Skilled Manoeuvre (+1 dice)")
            elif attacker_tactic == "Ramming Speed":
                def_flat_dmg += 10; atk_flat_dmg += 15; tac_notes.append(f"{attacker_clan}: Ramming Speed!")
        if defender_tactic and round_num == defender_tactic_round:
            if defender_tactic == "Defence in Depth":
                atk_flat_dmg += 5; tac_notes.append(f"{defender_clan}: Defence in Depth (+5% dmg)")
            elif defender_tactic == "Flanking Defence":
                dice_mod -= 1; tac_notes.append(f"{defender_clan}: Flanking Defence (-1 dice)")
            elif defender_tactic == "Fighting Retreat":
                def_flat_dmg -= 5; tac_notes.append(f"{defender_clan}: Fighting Retreat (-5% self dmg)")
            elif defender_tactic == "Counter Attack":
                def_init_bonus += 1; tac_notes.append(f"{defender_clan}: Counter Attack (+1 init)")
            elif defender_tactic == "Fighter Screen":
                atk_flat_dmg += 5; tac_notes.append(f"{defender_clan}: Fighter Screen (+5% dmg)")
            elif defender_tactic == "McKenna Roll":
                def_flat_dmg -= 10; def_init_bonus -= 2; tac_notes.append(f"{defender_clan}: McKenna Roll (-10% self dmg)")

        raw_d6 = random.randint(1, 6)
        eff_roll = raw_d6 + (dice_mod if atk_has_init else -dice_mod)
        chart_a, chart_d = _lookup_chart(odds_pct, eff_roll)

        if not atk_has_init:
            chart_a, chart_d = chart_d, chart_a

        # Apply air superiority multiplier & flat tactics
        a_dmg_base = chart_a * air_dmg_mult_atk
        d_dmg_base = chart_d * air_dmg_mult_def

        # Apply to each active unit
        events_round: List[str] = []
        for u, s in zip(a_act, a_stats):
            final_dmg = max(0.0, a_dmg_base * (1.0 - s["dmg_red"] / 100.0) + atk_flat_dmg)
            u["health"] = max(0.0, round(u["health"] - final_dmg, 1))
            if u["health"] <= 0:
                u["status"] = "destroyed"
                events_round.append(f"{attacker_clan} {u['name']} destroyed")
            elif u["health"] <= attacker_retreat_pct:
                if hegira or dezgra_triggered:
                    if not dezgra_triggered:
                        u["status"] = "retreated"
                        events_round.append(f"{attacker_clan} {u['name']} withdraws (Hegira)")
                else:
                    dezgra_triggered = True
                    events_round.append(f"{u['name']} denied Hegira (Dezgra!)")
            else:
                m_thresh = CREW_LEVELS.get(u["crew"], CREW_LEVELS["RE"])["morale"] + (10 if u["health"] < 50 else 0)
                if random.randint(1, 100) <= m_thresh and (hegira and not dezgra_triggered):
                    u["status"] = "routed"
                    events_round.append(f"{attacker_clan} {u['name']} breaks morale")

        for u, s in zip(d_act, d_stats):
            final_dmg = max(0.0, d_dmg_base * (1.0 - s["dmg_red"] / 100.0) + def_flat_dmg)
            u["health"] = max(0.0, round(u["health"] - final_dmg, 1))
            if u["health"] <= 0:
                u["status"] = "destroyed"
                events_round.append(f"{defender_clan} {u['name']} destroyed")
            elif u["health"] <= defender_retreat_pct:
                if hegira or dezgra_triggered:
                    if not dezgra_triggered:
                        u["status"] = "retreated"
                        events_round.append(f"{defender_clan} {u['name']} withdraws (Hegira)")
                else:
                    dezgra_triggered = True
                    events_round.append(f"{u['name']} denied Hegira (Dezgra!)")
            else:
                m_thresh = CREW_LEVELS.get(u["crew"], CREW_LEVELS["RE"])["morale"] + (10 if u["health"] < 50 else 0)
                if random.randint(1, 100) <= m_thresh and (hegira and not dezgra_triggered):
                    u["status"] = "routed"
                    events_round.append(f"{defender_clan} {u['name']} breaks morale")

        # Initiative shift on round 3, 5, 7...
        init_note = ""
        if round_num >= 3 and round_num % 2 == 1 and _active(atk_pool) and _active(def_pool):
            a_init = random.randint(1, 10) + atk_init_bonus + (2 if attacker_char else 0)
            d_init = random.randint(1, 10) + def_init_bonus + (2 if defender_char else 0)
            prev_init = atk_has_init
            atk_has_init = a_init >= d_init
            if atk_has_init != prev_init:
                init_note = f"Initiative seized by {attacker_clan if atk_has_init else defender_clan}!"

        # Character injury check (simplified Section 15.6)
        if attacker_char and random.randint(1, 6) == 6:
            char_injuries.append(f"{attacker_char.get('name', 'Commander')} ({attacker_clan}) suffers minor combat injury.")
        if defender_char and random.randint(1, 6) == 6:
            char_injuries.append(f"{defender_char.get('name', 'Commander')} ({defender_clan}) suffers minor combat injury.")

        summary_bits = [
            f"R{round_num}: Roll {raw_d6} ({'mod ' + str(eff_roll) if eff_roll != raw_d6 else 'raw'}), Odds {odds_pct:+.0f}%.",
            f"Base dmg {attacker_clan} {round(a_dmg_base,1)}% / {defender_clan} {round(d_dmg_base,1)}%.",
        ]
        if tac_notes:
            summary_bits.append(" ".join(tac_notes))
        if events_round:
            summary_bits.append("; ".join(events_round[:3]))
        if init_note:
            summary_bits.append(init_note)

        snapshot(
            "Space Combat" if is_space else "Ground Combat",
            round_num,
            " ".join(summary_bits),
            {
                "raw_d6": raw_d6,
                "effective_roll": eff_roll,
                "odds_pct": round(odds_pct, 1),
                "atk_power": round(a_af_total if atk_has_init else a_df_total, 1),
                "def_power": round(d_df_total if atk_has_init else d_af_total, 1),
                "atk_dmg": round(a_dmg_base, 1),
                "def_dmg": round(d_dmg_base, 1),
                "initiative_holder": attacker_clan if atk_has_init else defender_clan,
                "tactics": tac_notes,
                "events": events_round,
            },
        )

    # Determine outcome
    a_rem = _active(atk_pool)
    d_rem = _active(def_pool)
    if a_rem and not d_rem:
        winner, loser = attacker_clan, defender_clan
    elif d_rem and not a_rem:
        winner, loser = defender_clan, attacker_clan
    else:
        a_hp = sum(u["health"] for u in a_rem)
        d_hp = sum(u["health"] for u in d_rem)
        winner, loser = (attacker_clan, defender_clan) if a_hp >= d_hp else (defender_clan, attacker_clan)

    # Salvage / Isorla (Section 15.9: 1/8 to 1/6 of loser damage)
    loser_pool = def_pool if winner == attacker_clan else atk_pool
    winner_pool = atk_pool if winner == attacker_clan else def_pool
    loser_dmg_total = sum(max(0.0, u["start_health"] - u["health"]) for u in loser_pool)
    salvage_pct = round(loser_dmg_total * random.uniform(1 / 8, 1 / 6), 1)
    if winner_pool and salvage_pct > 0:
        per_unit = round(salvage_pct / len(winner_pool), 1)
        for u in winner_pool:
            if u["status"] != "destroyed":
                u["health"] = min(100.0, round(u["health"] + per_unit, 1))

    # Reverse Engineering chance (Section 10.5)
    rev_eng = False
    if loser_pool:
        avg_dmg = loser_dmg_total / len(loser_pool)
        if random.randint(1, 100) <= int(avg_dmg // 20) * 5:
            rev_eng = True

    honour_gain = {"Lesser": 5, "Minor": 10, "Normal": 15, "Greater": 25, "Major": 35}.get(trial_type, 10)
    if not hegira:
        honour_gain -= 4
    if not safcon:
        honour_gain -= 5

    snapshot(
        "Outcome & Isorla",
        round_num,
        f"Victory: {winner} prevails over {loser} in {round_num} rounds! Isorla salvage: +{salvage_pct}% health distributed. Honour: {honour_gain:+d}.",
        {
            "winner": winner,
            "loser": loser,
            "salvage_pct": salvage_pct,
            "reverse_engineered": rev_eng,
            "honour_gain": honour_gain,
            "injuries": char_injuries,
        },
    )

    return {
        "id": battle_id,
        "turn": turn,
        "planet": planet,
        "enclave_idx": enclave_idx,
        "terrain": terrain,
        "battle_type": battle_type,
        "trial_type": trial_type,
        "objective": objective,
        "attacker_clan": attacker_clan,
        "defender_clan": defender_clan,
        "winner": winner,
        "loser": loser,
        "rounds": round_num,
        "salvage_pct": salvage_pct,
        "reverse_engineered": rev_eng,
        "honour_gain": honour_gain,
        "injuries": char_injuries,
        "frames": frames,
        "attacker_results": atk_pool,
        "defender_results": def_pool,
    }
