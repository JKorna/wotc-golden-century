"""Multi-instance WOTC:GC Game Engine with SQLite persistence, turn stacking, and drag-and-drop inventory."""

import json
import os
import random
import sqlite3
import threading
import time
import uuid
from typing import Dict, List, Any, Optional

from rules_data import (
    CLANS, CLAN_LIST, STARTING_RELATIONSHIPS, TERRAINS, RAW_RESOURCES,
    RESOURCE_QUALITY_YIELD, MATERIAL_RECIPES, TAX_LEVELS, GROWTH_THRESHOLDS,
    WARRIOR_SUBCASTES, LOWER_CASTES, ALL_CASTES, CASTE_UPGRADE_COSTS,
    CASTE_MORALE_LEVELS, ENCLAVE_MORALE_LEVELS, TRINARY_TYPES, NAVAL_TYPES,
    CREW_LEVELS, STRUCTURES, STARTING_NON_MIL_TECHS, STARTING_MIL_TECHS,
    TECH_TREE, PLANETS, RANDOM_EVENTS, CUSTOM_SETUP_OPTIONS, travel_time,
    GROUND_TACTICS, SPACE_TACTICS, CHAR_ADVANTAGES, CHAR_DISADVANTAGES,
    CLAN_GLOSSARY,
)
from combat import resolve_battle
from ai import generate_ai_orders, LORE_PROFILES

DB_PATH = os.path.join(os.path.dirname(__file__), "wotc_games.db")


def _rel_key(a: str, b: str) -> str:
    x, y = sorted([a, b])
    return f"{x}|{y}"


def _uid(prefix: str = "u") -> str:
    return f"{prefix}_{uuid.uuid4().hex[:8]}"


def _default_relationships() -> Dict[str, Dict[str, Any]]:
    rels: Dict[str, Dict[str, Any]] = {}
    for i, a in enumerate(CLAN_LIST):
        for b in CLAN_LIST[i + 1:]:
            rels[_rel_key(a, b)] = {"status": "Neutral", "points": 0}
    for a, b, status, pts in STARTING_RELATIONSHIPS:
        rels[_rel_key(a, b)] = {"status": status, "points": pts}
    return rels


def _create_default_clan(clan_name: str, is_human: bool = False, player_name: str = "", custom_setup: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    meta = CLANS[clan_name]
    cs = custom_setup or {}

    # Characters (Appendix 10 Step 1)
    khan_cfg = cs.get("khan") or {}
    sakhan_cfg = cs.get("sakhan") or {}
    spec_cfg = cs.get("specialist") or {}

    khan = {
        "id": _uid("chr"),
        "name": khan_cfg.get("name") or f"Khan {clan_name.split()[0]}",
        "rank": "Khan",
        "level": 10,
        "xp": 50,
        "warrior_type": khan_cfg.get("warrior_type", "Mechwarrior"),
        "gt": int(khan_cfg.get("gt", 6)),
        "st": int(khan_cfg.get("st", 5)),
        "ch": int(khan_cfg.get("ch", 5)),
        "pa": int(khan_cfg.get("pa", 5)),
        "ba": int(khan_cfg.get("ba", 4)),
        "df": int(khan_cfg.get("df", 5)),
        "advantage": khan_cfg.get("advantage", "Tactician"),
        "disadvantage": khan_cfg.get("disadvantage", "Honour Bound"),
        "assigned_to": None,
        "assigned_kind": "unassigned",
    }
    sakhan = {
        "id": _uid("chr"),
        "name": sakhan_cfg.get("name") or f"saKhan {clan_name.split()[0]}",
        "rank": "saKhan",
        "level": 7,
        "xp": 30,
        "warrior_type": sakhan_cfg.get("warrior_type", "Mechwarrior"),
        "gt": int(sakhan_cfg.get("gt", 5)),
        "st": int(sakhan_cfg.get("st", 4)),
        "ch": int(sakhan_cfg.get("ch", 4)),
        "pa": int(sakhan_cfg.get("pa", 4)),
        "ba": int(sakhan_cfg.get("ba", 4)),
        "df": int(sakhan_cfg.get("df", 4)),
        "advantage": sakhan_cfg.get("advantage", "Manager"),
        "disadvantage": sakhan_cfg.get("disadvantage", "Risk Taker"),
        "assigned_to": None,
        "assigned_kind": "unassigned",
    }
    specialist = {
        "id": _uid("chr"),
        "name": spec_cfg.get("name") or f"Star Colonel {meta['spec_mil']['name']}",
        "rank": spec_cfg.get("rank", meta["spec_mil"]["name"]),
        "level": 3,
        "xp": 10,
        "warrior_type": spec_cfg.get("warrior_type", "Mechwarrior"),
        "gt": int(spec_cfg.get("gt", 5)),
        "st": int(spec_cfg.get("st", 3)),
        "ch": int(spec_cfg.get("ch", 3)),
        "pa": int(spec_cfg.get("pa", 2)),
        "ba": int(spec_cfg.get("ba", 2)),
        "df": int(spec_cfg.get("df", 4)),
        "advantage": "Clan Specific",
        "disadvantage": "None",
        "assigned_to": None,
        "assigned_kind": "unassigned",
        "is_clan_specific": True,
    }

    # Enclaves (Appendix 10 Step 2)
    strana_terrain = cs.get("strana_terrain") or "Mountain"
    if strana_terrain not in TERRAINS:
        strana_terrain = "Mountain"
    pent_terrain = cs.get("pentagon_terrain") or "Plains"
    if pent_terrain not in TERRAINS:
        pent_terrain = "Plains"

    s_res = cs.get("strana_resources") or TERRAINS[strana_terrain]["resources"][:2]
    p_res = cs.get("pentagon_resources") or TERRAINS[pent_terrain]["resources"][:2]

    def _struct_for_res(rname: str) -> str:
        return RAW_RESOURCES.get(rname, {"structure": "Mine"})["structure"]

    strana_structs = [
        {"id": _uid("str"), "type": "Clan HQ", "hp": 100},
        {"id": _uid("str"), "type": "Factory", "hp": 100},
        {"id": _uid("str"), "type": "Laboratory", "hp": 100},
        {"id": _uid("str"), "type": "Industrial Complex", "hp": 100},
    ]
    for rn in s_res[:2]:
        strana_structs.append({"id": _uid("str"), "type": _struct_for_res(rn), "hp": 100})

    pent_structs = [
        {"id": _uid("str"), "type": "Enclave HQ", "hp": 100},
        {"id": _uid("str"), "type": "Shipyard", "hp": 100},
    ]
    for rn in p_res[:2]:
        pent_structs.append({"id": _uid("str"), "type": _struct_for_res(rn), "hp": 100})

    strana_id = f"Strana Mechty-{meta['strana_enclave']}"
    pent_id = f"{meta['home_planet']}-{meta['home_enclave']}"

    enclaves = [
        {
            "id": strana_id,
            "planet": "Strana Mechty",
            "index": meta["strana_enclave"],
            "terrain": strana_terrain,
            "level": 3,
            "growth": 75,
            "morale": "Normal",
            "morale_mod": 0,
            "tax": "Normal",
            "classification": "Clan Capital",
            "resources": [{"name": rn, "quality": "Normal"} for rn in s_res[:2]],
            "structures": strana_structs,
        },
        {
            "id": pent_id,
            "planet": meta["home_planet"],
            "index": meta["home_enclave"],
            "terrain": pent_terrain,
            "level": 2,
            "growth": 25,
            "morale": "Normal",
            "morale_mod": 0,
            "tax": "Normal",
            "classification": "Planetary Capital",
            "resources": [{"name": rn, "quality": "Normal"} for rn in p_res[:2]],
            "structures": pent_structs,
        },
    ]

    # Starting Touman (Appendix 10 Step 5)
    units: List[Dict[str, Any]] = []
    warships: List[Dict[str, Any]] = []
    clusters: List[Dict[str, Any]] = [
        {"id": _uid("cls"), "galaxy": "Alpha Galaxy", "name": f"1st {clan_name} Assault Cluster", "location": pent_id, "kindraa": "Alpha"},
        {"id": _uid("cls"), "galaxy": "Alpha Galaxy", "name": f"2nd {clan_name} Striker Cluster", "location": pent_id, "kindraa": "Alpha"},
        {"id": _uid("cls"), "galaxy": "Alpha Galaxy", "name": f"3rd {clan_name} Garrison Cluster", "location": strana_id, "kindraa": "Beta"},
    ]

    custom_touman = cs.get("touman")
    if custom_touman and isinstance(custom_touman, list) and len(custom_touman) >= 1:
        for idx, u in enumerate(custom_touman[:30]):
            utype = u.get("type", "SMM")
            if utype in TRINARY_TYPES:
                spec = TRINARY_TYPES[utype]
                crew = u.get("crew", "EL" if idx < len(custom_touman) // 4 else ("VE" if idx < (len(custom_touman) * 3) // 4 else "RE"))
                cl_id = clusters[idx % len(clusters)]["id"]
                units.append({
                    "id": _uid("tri"),
                    "name": u.get("name") or f"{idx + 1}st {utype}",
                    "type": utype,
                    "crew": crew,
                    "xp": CREW_LEVELS.get(crew, CREW_LEVELS["RE"])["xp"],
                    "health": 100.0,
                    "might": spec["might"],
                    "omni_config": u.get("omni_config", "C"),
                    "trueborn": False,
                    "location": clusters[idx % len(clusters)]["location"],
                    "container_type": "cluster",  # cluster | reserve | dropship
                    "container_id": cl_id,
                    "techs": [],
                })
    else:
        prof = LORE_PROFILES.get(clan_name, LORE_PROFILES["Wolf"])
        pref = prof["preferred_units"]
        roster = [
            pref[0], pref[min(1, len(pref) - 1)], "SHM", "SMM", "ARW",
            "SMM", "SLM", "ARM", "INF", "SMM",
            "SHM", "SLM", "ARW",
        ]
        for idx, utype in enumerate(roster):
            if utype not in TRINARY_TYPES:
                utype = "SMM"
            spec = TRINARY_TYPES[utype]
            crew = "EL" if idx < 3 else ("VE" if idx < 9 else "RE")
            cl = clusters[0] if idx < 5 else (clusters[1] if idx < 10 else clusters[2])
            units.append({
                "id": _uid("tri"),
                "name": f"{idx + 1}{'st' if idx == 0 else 'nd' if idx == 1 else 'rd' if idx == 2 else 'th'} {clan_name} {utype}",
                "type": utype,
                "crew": crew,
                "xp": CREW_LEVELS[crew]["xp"],
                "health": 100.0,
                "might": spec["might"],
                "omni_config": "C",
                "trueborn": False,
                "location": cl["location"],
                "container_type": "cluster",
                "container_id": cl["id"],
                "techs": [],
            })

    # Starting Warships (min 2) + 10 Jumpships + 25 Dropships (compact pooled view: 6 jumpships/dropships shown individually for DnD!)
    custom_ws = cs.get("warships")
    if custom_ws and isinstance(custom_ws, list) and len(custom_ws) >= 2:
        for i, ws in enumerate(custom_ws[:8]):
            wtype = ws.get("type", "Essex")
            if wtype not in NAVAL_TYPES:
                wtype = "Essex"
            spec = NAVAL_TYPES[wtype]
            crew = ws.get("crew", "VE")
            warships.append({
                "id": _uid("ws"),
                "name": ws.get("name") or f"CS {clan_name} {wtype} {i+1}",
                "type": wtype,
                "crew": crew,
                "xp": CREW_LEVELS.get(crew, CREW_LEVELS["VE"])["xp"],
                "health": 100.0,
                "might": spec["might"],
                "collars": spec["collars"],
                "location": pent_id,
                "transit": None,
                "techs": [],
            })
    else:
        default_ws = ["Sovetskii Soyuz", "Essex"] if clan_name != "Snow Raven" else ["Black Lion", "Cameron", "Essex"]
        for i, wtype in enumerate(default_ws):
            spec = NAVAL_TYPES[wtype]
            crew = "EL" if i == 0 else "VE"
            warships.append({
                "id": _uid("ws"),
                "name": f"CS {clan_name} {wtype}",
                "type": wtype,
                "crew": crew,
                "xp": CREW_LEVELS[crew]["xp"],
                "health": 100.0,
                "might": spec["might"],
                "collars": spec["collars"],
                "location": pent_id,
                "transit": None,
                "techs": [],
            })

    jumpships = [
        {
            "id": _uid("js"),
            "name": f"JS-{clan_name[:3].upper()}-{i+1:02d}",
            "collars": 5,
            "location": pent_id if i < 6 else strana_id,
            "transit": None,
        }
        for i in range(6)
    ]
    dropships = [
        {
            "id": _uid("ds"),
            "name": f"DS-{clan_name[:3].upper()}-{i+1:02d}",
            "location": pent_id if i < 6 else strana_id,
            "docked_on": None,  # jumpship or warship id
            "cargo_units": [],
            "cargo_res": {},
        }
        for i in range(10)
    ]

    # Assign specialist & Khan to first clusters
    specialist["assigned_to"] = clusters[0]["id"]
    specialist["assigned_kind"] = "cluster"
    khan["assigned_to"] = clusters[0]["id"]
    khan["assigned_kind"] = "cluster"
    sakhan["assigned_to"] = clusters[1]["id"]
    sakhan["assigned_kind"] = "cluster"

    # Random starting bonus techs (1 Non-Mil, 1 Mil)
    techs = list(STARTING_NON_MIL_TECHS) + list(STARTING_MIL_TECHS)
    nm_bonus = random.choice(["1.1", "2.1", "3.1", "4.4", "5.1", "6.1", "7.1"])
    m_bonus = random.choice(["23.1", "23.2", "24.1", "24.2", "25.0", "26.1"])
    techs.extend([nm_bonus, m_bonus])

    # Apply Custom Setup 35-pt extras
    extras = cs.get("setup_points", {})
    col_pts = int(extras.get("col_pts", 0)) * 20
    extra_cbills = int(extras.get("extra_cbills", 0)) * 10
    bonus_cm = int(extras.get("cm_pack", 0)) * 2
    bonus_hm = int(extras.get("hm_pack", 0)) * 2
    bonus_lim = int(extras.get("lim_pack", 0)) * 2
    bonus_con = int(extras.get("consumer_pack", 0))
    bonus_raw = int(extras.get("raw_res", 0)) * 2
    bonus_rare = int(extras.get("rare_res", 0))

    for _ in range(min(3, int(extras.get("pop_up", 0)))):
        enclaves[1]["level"] += 1
    if int(extras.get("basic_struct", 0)) > 0:
        enclaves[1]["structures"].append({"id": _uid("str"), "type": "Factory", "hp": 100})
        enclaves[1]["structures"].append({"id": _uid("str"), "type": "Market, Small", "hp": 100})

    warrior_subcastes = {k: 1 for k in WARRIOR_SUBCASTES}
    lower_castes = {k: 1 for k in LOWER_CASTES}
    if int(extras.get("caste_lvl2", 0)) > 0:
        warrior_subcastes["Mechwarrior"] = 2

    su_count = min(5, int(extras.get("su_upgrade", 0)))
    for u in units:
        if su_count > 0 and u["crew"] == "EL":
            u["crew"] = "SU"
            u["xp"] = 14
            su_count -= 1

    # Starting inventory resources & materials
    resources = {
        "Minerals": 12 + bonus_raw,
        "Gas": 10 + bonus_raw,
        "Gemstones": 8,
        "Fibre": 8,
        "Industrial Chemicals": 6,
        "Grain": 8,
        "Meat": 6,
        "Fruit & Vegetables": 6,
        "Light Metals": bonus_rare,
        "Rare Minerals": 0,
        "Rare Gases": 0,
        "Radioactive Materials": 0,
        "Exotic Foods": 0,
    }
    materials = {
        "Construction": 12 + bonus_cm,
        "Light Industrial": 8 + bonus_lim,
        "Heavy Industrial": 6 + bonus_hm,
        "Consumer": 2 + bonus_con,
    }

    clan_obj = {
        "id": clan_name,
        "name": clan_name,
        "color": meta["color"],
        "is_human": is_human,
        "player_name": player_name if is_human else f"AI ({meta['doctrine'].replace('_', ' ').title()})",
        "cbills": 110 + extra_cbills,
        "honour": 50,
        "political_pts": 20 + (20 if clan_name == "Mongoose" else 0),
        "rd_pts": 0,
        "colonization_pts": col_pts,
        "colonization_units": 0,
        "recruits": 16,
        "techs": list(set(techs)),
        "active_research": None,  # {"id": "4.4", "progress": 0, "required": 200}
        "caste_morale": {c: "Neutral" for c in ALL_CASTES},
        "warrior_subcastes": warrior_subcastes,
        "lower_castes": lower_castes,
        "enclaves": enclaves,
        "clusters": clusters,
        "units": units,
        "warships": warships,
        "jumpships": jumpships,
        "dropships": dropships,
        "characters": [khan, sakhan, specialist],
        "resources": resources,
        "materials": materials,
        "trade_routes": [],
        "build_queue": [],
        "might_mil": 0.0,
        "might_eco": 0.0,
        "might_total": 0.0,
        "submitted_turn": None,
        "stacked_orders": {},  # {"2": {...orders...}, "3": {...orders...}}
        "last_report": [],
        "nova_cat_mod": 0,
    }
    recompute_might(clan_obj)
    return clan_obj


def recompute_might(clan: Dict[str, Any]) -> None:
    mil = 0.0
    for u in clan.get("units", []):
        if u.get("health", 0) > 0:
            c_mod = CREW_LEVELS.get(u.get("crew", "RE"), CREW_LEVELS["RE"])["might_mod"]
            t_mod = len(u.get("techs", [])) * 5
            mil += u.get("might", 5.0) * (1 + (c_mod + t_mod) / 100.0)
    for w in clan.get("warships", []):
        if w.get("health", 0) > 0:
            c_mod = CREW_LEVELS.get(w.get("crew", "RE"), CREW_LEVELS["RE"])["might_mod"]
            mil += w.get("might", 5.0) * (1 + c_mod / 100.0)
    for enc in clan.get("enclaves", []):
        for s in enc.get("structures", []):
            spec = STRUCTURES.get(s["type"], {})
            if spec.get("mil_might"):
                mil += spec.get("might", 0)
    for c in clan.get("characters", []):
        lvl = c.get("level", 1)
        if c.get("is_clan_specific"):
            mil += 3.0
        elif lvl >= 10:
            mil += 4.0
        elif lvl >= 7:
            mil += 3.0
        elif lvl >= 5:
            mil += 2.0
        elif lvl >= 3:
            mil += 1.0
        else:
            mil += 0.5
    mil += sum(max(0, v - 1) * 3 for v in clan.get("warrior_subcastes", {}).values())
    mil += max(0, len([t for t in clan.get("techs", []) if t.startswith("2")]) - len(STARTING_MIL_TECHS)) * 3

    eco = 0.0
    for enc in clan.get("enclaves", []):
        eco += enc.get("level", 1) * 3
        for s in enc.get("structures", []):
            spec = STRUCTURES.get(s["type"], {})
            if not spec.get("mil_might"):
                eco += spec.get("might", 0)
    for tr in clan.get("trade_routes", []):
        eco += (10 if tr.get("kind") == "Space" else 5) * tr.get("level", 1)
    eco += sum(max(0, v - 1) * 3 for v in clan.get("lower_castes", {}).values())
    eco += len(clan.get("jumpships", [])) * 5
    eco += len(clan.get("dropships", [])) * 2

    clan["might_mil"] = round(mil, 1)
    clan["might_eco"] = round(eco, 1)
    clan["might_total"] = round(mil + eco, 1)


def _create_game_instance(name: str, tick_rate: int = 120, host_clan: Optional[str] = None, player_name: str = "Host", custom_setup: Optional[Dict[str, Any]] = None, seed_sample: bool = False) -> Dict[str, Any]:
    inst_id = _uid("gc")
    now = time.time()
    clans: Dict[str, Dict[str, Any]] = {}
    for cn in CLAN_LIST:
        is_h = (cn == host_clan)
        clans[cn] = _create_default_clan(cn, is_human=is_h, player_name=player_name if is_h else "", custom_setup=custom_setup if is_h else None)

    # Seed trade routes so map & economics feel alive immediately
    clans["Sea Fox"]["trade_routes"].append({
        "id": _uid("tr"), "partner": "Coyote", "kind": "Space", "level": 1, "status": "Open", "income": 28
    })
    clans["Coyote"]["trade_routes"].append({
        "id": _uid("tr"), "partner": "Sea Fox", "kind": "Space", "level": 1, "status": "Open", "income": 25
    })
    clans["Sea Fox"]["trade_routes"].append({
        "id": _uid("tr"), "partner": "Nova Cat", "kind": "Space", "level": 1, "status": "Closed", "income": 22
    })
    clans["Nova Cat"]["trade_routes"].append({
        "id": _uid("tr"), "partner": "Sea Fox", "kind": "Space", "level": 1, "status": "Closed", "income": 20
    })

    # Seed outer exploration planets with Brian Caches (hidden until explored)
    outer_planets = {}
    for pname, pinfo in PLANETS.items():
        if pinfo["cluster"] == "Kerensky" and pname != "Strana Mechty":
            encs = []
            for idx in range(1, 5):
                terr = random.choice(list(TERRAINS.keys()))
                rpool = TERRAINS[terr]["resources"]
                encs.append({
                    "index": idx,
                    "terrain": terr,
                    "owner": None,
                    "resources": [{"name": r, "quality": random.choice(["Poor", "Minor", "Normal", "Major"])} for r in random.sample(rpool, 2)],
                    "brian_cache": random.random() < 0.25,
                })
            outer_planets[pname] = {"explored_by": [], "enclaves": encs}

    battles: List[Dict[str, Any]] = []
    chat_messages: List[Dict[str, Any]] = [
        {
            "id": _uid("msg"), "channel": "IC Council", "sender_clan": "Wolf",
            "sender_name": "Khan Wolf", "text": "The Pentagon Worlds settle beneath our banner. Let every Khan honor the Founder's Way in this new century. Seyla.",
            "timestamp": now - 180, "recipient_clan": None,
        },
        {
            "id": _uid("msg"), "channel": "IC Council", "sender_clan": "Jade Falcon",
            "sender_name": "Khan Jade Falcon", "text": "Words cost nothing, Wolf. When your Clusters face our Falcons on Eden, we shall measure who truly holds Kerensky's legacy, quiaff?",
            "timestamp": now - 120, "recipient_clan": None,
        },
        {
            "id": _uid("msg"), "channel": "IC Council", "sender_clan": "Sea Fox",
            "sender_name": "Khan Sea Fox", "text": "Our Jumpships have opened routes between Babylon and Circe. Any Clan seeking construction materials may negotiate terms here.",
            "timestamp": now - 60, "recipient_clan": None,
        },
    ]

    if seed_sample:
        # Run one authentic Trial of Possession skirmish on Eden so the Battle Viewer has an instant replay
        b = resolve_battle(
            battle_id=_uid("btl"),
            turn=0,
            planet="Eden",
            enclave_idx=2,
            terrain="Mountain",
            battle_type="ground",
            trial_type="Normal",
            objective="Eden-2 Border Ridge",
            attacker_clan="Jade Falcon",
            defender_clan="Wolf",
            attacker_units=clans["Jade Falcon"]["units"][:3],
            defender_units=clans["Wolf"]["units"][:3],
            attacker_char=clans["Jade Falcon"]["characters"][0],
            defender_char=clans["Wolf"]["characters"][0],
            attacker_tactic="Frontal Assault",
            defender_tactic="Defence in Depth",
            attacker_subcastes=clans["Jade Falcon"]["warrior_subcastes"],
            defender_subcastes=clans["Wolf"]["warrior_subcastes"],
        )
        battles.append(b)
        chat_messages.append({
            "id": _uid("msg"), "channel": "Batchall", "sender_clan": "Jade Falcon",
            "sender_name": "Khan Jade Falcon", "text": f"Recorded Trial on Eden-2 resolved in {b['rounds']} rounds. Victor: {b['winner']} (Isorla +{b['salvage_pct']}%).",
            "timestamp": now - 20, "recipient_clan": None,
        })

    return {
        "id": inst_id,
        "name": name,
        "turn": 1,
        "year": 2834,
        "quarter": 1,
        "phase": "Economic Turn",  # Odd = Economic, Even = Expansion & R&D
        "tick_rate_seconds": int(tick_rate),  # 0 = manual / all-humans-ready only
        "next_tick_at": (now + int(tick_rate)) if int(tick_rate) > 0 else None,
        "spirit_of_kerensky": "Wolf",
        "il_khan_clan": "Wolf",
        "clans": clans,
        "relationships": _default_relationships(),
        "outer_planets": outer_planets,
        "council_motions": [
            {
                "id": _uid("mot"),
                "title": "Trade Regulation Motion on Babylon",
                "type": "Sanction Debate",
                "proposer": "Sea Fox",
                "target": "Smoke Jaguar",
                "votes_for": ["Sea Fox", "Coyote", "Nova Cat"],
                "votes_against": ["Smoke Jaguar", "Steel Viper"],
                "status": "Open",
                "turn_created": 1,
            }
        ],
        "battles": battles,
        "chat": chat_messages,
        "pending_batchalls": [],
        "events_log": [
            {"turn": 1, "text": "Year 2834 — Golden Century begins. 19 Clans hold enclaves on Strana Mechty and the Pentagon Worlds."}
        ],
        "created_at": now,
        "updated_at": now,
    }


class GameManager:
    """Thread-safe SQLite-persisted manager for multiple WOTC:GC game instances."""

    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self.lock = threading.RLock()
        self.instances: Dict[str, Dict[str, Any]] = {}
        self._init_db()
        self._load_all()
        if not self.instances:
            demo = _create_game_instance(
                name="Golden Century Alpha",
                tick_rate=0,
                host_clan=None,
                seed_sample=True,
            )
            self.instances[demo["id"]] = demo
            self._save_instance(demo)

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS instances (
                    id TEXT PRIMARY KEY,
                    state_json TEXT NOT NULL,
                    updated_at REAL NOT NULL
                )
            """)
            conn.commit()

    def _load_all(self):
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute("SELECT id, state_json FROM instances").fetchall()
            for iid, raw in rows:
                try:
                    self.instances[iid] = json.loads(raw)
                except Exception:
                    pass

    def _save_instance(self, inst: Dict[str, Any]):
        inst["updated_at"] = time.time()
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT OR REPLACE INTO instances (id, state_json, updated_at) VALUES (?, ?, ?)",
                (inst["id"], json.dumps(inst), inst["updated_at"]),
            )
            conn.commit()

    def list_instances(self) -> List[Dict[str, Any]]:
        with self.lock:
            out = []
            for inst in sorted(self.instances.values(), key=lambda x: x["created_at"], reverse=True):
                humans = [c["id"] for c in inst["clans"].values() if c["is_human"]]
                ready = [c["id"] for c in inst["clans"].values() if c["is_human"] and c.get("submitted_turn") == inst["turn"]]
                out.append({
                    "id": inst["id"],
                    "name": inst["name"],
                    "turn": inst["turn"],
                    "year": inst["year"],
                    "quarter": inst["quarter"],
                    "phase": inst["phase"],
                    "tick_rate_seconds": inst["tick_rate_seconds"],
                    "next_tick_at": inst["next_tick_at"],
                    "human_clans": humans,
                    "ready_clans": ready,
                    "battle_count": len(inst["battles"]),
                    "spirit_of_kerensky": inst["spirit_of_kerensky"],
                })
            return out

    def create_instance(self, name: str, tick_rate_seconds: int = 120, host_clan: Optional[str] = None, player_name: str = "Khan", custom_setup: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        with self.lock:
            valid_clan = host_clan if host_clan in CLANS else None
            inst = _create_game_instance(name=name or "New Campaign", tick_rate=max(0, int(tick_rate_seconds)), host_clan=valid_clan, player_name=player_name, custom_setup=custom_setup, seed_sample=True)
            self.instances[inst["id"]] = inst
            self._save_instance(inst)
            return inst

    def delete_instance(self, inst_id: str) -> bool:
        with self.lock:
            if inst_id not in self.instances:
                return False
            del self.instances[inst_id]
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("DELETE FROM instances WHERE id = ?", (inst_id,))
                conn.commit()
            return True

    def get_instance(self, inst_id: str) -> Optional[Dict[str, Any]]:
        with self.lock:
            return self.instances.get(inst_id)

    def join_instance(self, inst_id: str, clan_name: str, player_name: str, custom_setup: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        with self.lock:
            inst = self.instances.get(inst_id)
            if not inst:
                raise ValueError("Instance not found")
            if clan_name not in CLANS:
                raise ValueError("Invalid Clan name")
            if custom_setup:
                inst["clans"][clan_name] = _create_default_clan(clan_name, is_human=True, player_name=player_name, custom_setup=custom_setup)
            else:
                c = inst["clans"][clan_name]
                c["is_human"] = True
                c["player_name"] = player_name
            inst["chat"].append({
                "id": _uid("msg"), "channel": "OOC", "sender_clan": clan_name,
                "sender_name": player_name, "text": f"{player_name} assumed command of Clan {clan_name}.",
                "timestamp": time.time(), "recipient_clan": None,
            })
            self._save_instance(inst)
            return inst

    def update_tick_rate(self, inst_id: str, tick_rate_seconds: int) -> Dict[str, Any]:
        with self.lock:
            inst = self.instances.get(inst_id)
            if not inst:
                raise ValueError("Instance not found")
            tr = max(0, int(tick_rate_seconds))
            inst["tick_rate_seconds"] = tr
            inst["next_tick_at"] = (time.time() + tr) if tr > 0 else None
            self._save_instance(inst)
            return inst

    def submit_orders(self, inst_id: str, clan_name: str, orders: Dict[str, Any], target_turn: Optional[int] = None) -> Dict[str, Any]:
        """Submit current turn orders OR stack future turn orders. Auto-runs turn when all human players submit."""
        with self.lock:
            inst = self.instances.get(inst_id)
            if not inst:
                raise ValueError("Instance not found")
            clan = inst["clans"].get(clan_name)
            if not clan:
                raise ValueError("Clan not found")
            cur_turn = inst["turn"]
            t_num = int(target_turn) if target_turn is not None else cur_turn
            if t_num < cur_turn:
                t_num = cur_turn

            clan["stacked_orders"][str(t_num)] = orders
            turn_advanced = False
            if t_num == cur_turn:
                clan["submitted_turn"] = cur_turn
                # Check if ALL human players have submitted this turn
                humans = [c for c in inst["clans"].values() if c["is_human"]]
                if humans and all(c.get("submitted_turn") == cur_turn for c in humans):
                    self._process_turn_locked(inst)
                    turn_advanced = True
            self._save_instance(inst)
            return {"instance": inst, "turn_advanced": turn_advanced, "stacked_turn": t_num}

    def delete_stacked_order(self, inst_id: str, clan_name: str, target_turn: int) -> Dict[str, Any]:
        with self.lock:
            inst = self.instances.get(inst_id)
            if not inst:
                raise ValueError("Instance not found")
            clan = inst["clans"].get(clan_name)
            if not clan:
                raise ValueError("Clan not found")
            clan["stacked_orders"].pop(str(target_turn), None)
            if target_turn == inst["turn"]:
                clan["submitted_turn"] = None
            self._save_instance(inst)
            return inst

    def force_advance_turn(self, inst_id: str) -> Dict[str, Any]:
        with self.lock:
            inst = self.instances.get(inst_id)
            if not inst:
                raise ValueError("Instance not found")
            self._process_turn_locked(inst)
            self._save_instance(inst)
            return inst

    def check_ticks(self) -> List[str]:
        """Advance any instances whose custom tick timer has expired. Returns IDs advanced."""
        advanced = []
        now = time.time()
        with self.lock:
            for iid, inst in self.instances.items():
                nt = inst.get("next_tick_at")
                if inst["tick_rate_seconds"] > 0 and nt and now >= nt:
                    self._process_turn_locked(inst)
                    self._save_instance(inst)
                    advanced.append(iid)
        return advanced

    # ------------------------------------------------------------------
    # Drag-and-Drop Inventory Mutations (Server-Authoritative)
    # ------------------------------------------------------------------
    def move_inventory_item(self, inst_id: str, clan_name: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        with self.lock:
            inst = self.instances.get(inst_id)
            if not inst:
                raise ValueError("Instance not found")
            clan = inst["clans"].get(clan_name)
            if not clan:
                raise ValueError("Clan not found")

            item_kind = payload.get("item_kind")  # trinary | dropship | character | consumer_material | convert_material
            item_id = payload.get("item_id")
            target_kind = payload.get("target_kind")  # cluster | reserve | dropship | jumpship | warship | enclave | unassigned | growth | colonization | caste_morale | enclave_morale | material
            target_id = payload.get("target_id")

            if item_kind == "trinary":
                unit = next((u for u in clan["units"] if u["id"] == item_id), None)
                if not unit:
                    raise ValueError("Trinary not found")
                # Remove from previous dropship cargo if docked
                for ds in clan["dropships"]:
                    if item_id in ds["cargo_units"]:
                        ds["cargo_units"].remove(item_id)
                if target_kind == "cluster":
                    cl = next((c for c in clan["clusters"] if c["id"] == target_id), None)
                    if not cl:
                        raise ValueError("Target cluster not found")
                    if clan_name == "Fire Mandrill" and unit["container_type"] == "cluster":
                        prev = next((c for c in clan["clusters"] if c["id"] == unit["container_id"]), None)
                        if prev and prev.get("kindraa") != cl.get("kindraa"):
                            raise ValueError("Fire Mandrill cannot transfer trinaries across different Kindraa!")
                    unit["container_type"] = "cluster"
                    unit["container_id"] = cl["id"]
                    unit["location"] = cl["location"]
                elif target_kind == "reserve":
                    unit["container_type"] = "reserve"
                    unit["container_id"] = None
                    unit["location"] = clan["enclaves"][0]["id"]
                elif target_kind == "dropship":
                    ds = next((d for d in clan["dropships"] if d["id"] == target_id), None)
                    if not ds:
                        raise ValueError("Target dropship not found")
                    cap = 2 if "7.2" in clan["techs"] else 1
                    if len(ds["cargo_units"]) >= cap:
                        raise ValueError(f"Dropship cargo full (max {cap} trinaries)")
                    ds["cargo_units"].append(unit["id"])
                    unit["container_type"] = "dropship"
                    unit["container_id"] = ds["id"]
                    unit["location"] = ds["location"]

            elif item_kind == "dropship":
                ds = next((d for d in clan["dropships"] if d["id"] == item_id), None)
                if not ds:
                    raise ValueError("Dropship not found")
                if target_kind in ("jumpship", "warship"):
                    vessels = clan["jumpships"] if target_kind == "jumpship" else clan["warships"]
                    vessel = next((v for v in vessels if v["id"] == target_id), None)
                    if not vessel:
                        raise ValueError("Target vessel not found")
                    cap = vessel.get("collars", 5) + (2 if target_kind == "jumpship" and "7.5" in clan["techs"] else 0)
                    current = sum(1 for d in clan["dropships"] if d.get("docked_on") == vessel["id"])
                    if current >= cap and ds.get("docked_on") != vessel["id"]:
                        raise ValueError(f"{vessel['name']} docking collars full ({current}/{cap})")
                    ds["docked_on"] = vessel["id"]
                    ds["location"] = vessel["location"]
                elif target_kind == "unassigned":
                    ds["docked_on"] = None

            elif item_kind == "character":
                ch = next((c for c in clan["characters"] if c["id"] == item_id), None)
                if not ch:
                    raise ValueError("Character not found")
                ch["assigned_kind"] = target_kind
                ch["assigned_to"] = None if target_kind == "unassigned" else target_id

            elif item_kind == "consumer_material":
                if clan["materials"].get("Consumer", 0) < 1:
                    raise ValueError("No Consumer Materials available")
                clan["materials"]["Consumer"] -= 1
                if target_kind == "growth" and clan["enclaves"]:
                    enc = next((e for e in clan["enclaves"] if e["id"] == target_id), clan["enclaves"][0])
                    enc["growth"] += 50
                elif target_kind == "colonization":
                    clan["colonization_pts"] += 50
                elif target_kind == "caste_morale":
                    c_name = target_id if target_id in ALL_CASTES else "Warrior"
                    idx = CASTE_MORALE_LEVELS.index(clan["caste_morale"].get(c_name, "Neutral"))
                    clan["caste_morale"][c_name] = CASTE_MORALE_LEVELS[min(len(CASTE_MORALE_LEVELS) - 1, idx + 1)]
                elif target_kind == "enclave_morale" and clan["enclaves"]:
                    enc = next((e for e in clan["enclaves"] if e["id"] == target_id), clan["enclaves"][0])
                    idx = ENCLAVE_MORALE_LEVELS.index(enc.get("morale", "Normal"))
                    enc["morale"] = ENCLAVE_MORALE_LEVELS[min(len(ENCLAVE_MORALE_LEVELS) - 1, idx + 1)]

            elif item_kind == "convert_material":
                self._convert_material(clan, target_id)

            recompute_might(clan)
            self._save_instance(inst)
            return inst

    def _convert_material(self, clan: Dict[str, Any], mat_type: str) -> bool:
        res = clan["resources"]
        tech_bonus = max(0, clan["lower_castes"].get("Technician", 1) - 1)
        if mat_type == "Construction":
            if res.get("Minerals", 0) >= 2 and res.get("Fibre", 0) >= 2:
                if res.get("Gas", 0) >= 2:
                    res["Gas"] -= 2
                elif res.get("Industrial Chemicals", 0) >= 2:
                    res["Industrial Chemicals"] -= 2
                else:
                    return False
                res["Minerals"] -= 2
                res["Fibre"] -= 2
                clan["materials"]["Construction"] += 1 + tech_bonus
                return True
        elif mat_type == "Heavy Industrial":
            if res.get("Minerals", 0) >= 3 and res.get("Gemstones", 0) >= 3:
                if res.get("Gas", 0) >= 3:
                    res["Gas"] -= 3
                elif res.get("Industrial Chemicals", 0) >= 3:
                    res["Industrial Chemicals"] -= 3
                else:
                    return False
                res["Minerals"] -= 3
                res["Gemstones"] -= 3
                clan["materials"]["Heavy Industrial"] += 1 + tech_bonus
                return True
        elif mat_type == "Light Industrial":
            if res.get("Minerals", 0) >= 2 and res.get("Gemstones", 0) >= 2:
                if res.get("Gas", 0) >= 2:
                    res["Gas"] -= 2
                elif res.get("Industrial Chemicals", 0) >= 2:
                    res["Industrial Chemicals"] -= 2
                else:
                    return False
                res["Minerals"] -= 2
                res["Gemstones"] -= 2
                clan["materials"]["Light Industrial"] += 1 + tech_bonus
                return True
        elif mat_type == "Consumer":
            if res.get("Gas", 0) >= 5 and res.get("Grain", 0) >= 5 and res.get("Meat", 0) >= 5:
                res["Gas"] -= 5
                res["Grain"] -= 5
                res["Meat"] -= 5
                clan["materials"]["Consumer"] += 1 + tech_bonus
                return True
        return False

    # ------------------------------------------------------------------
    # Instant Battle Launch (Batchall Trial Viewer)
    # ------------------------------------------------------------------
    def launch_battle(self, inst_id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        with self.lock:
            inst = self.instances.get(inst_id)
            if not inst:
                raise ValueError("Instance not found")
            atk_id = payload.get("attacker_clan")
            def_id = payload.get("defender_clan")
            if atk_id not in inst["clans"] or def_id not in inst["clans"] or atk_id == def_id:
                raise ValueError("Select two distinct Clans")

            atk = inst["clans"][atk_id]
            dfn = inst["clans"][def_id]
            btype = payload.get("battle_type", "ground")
            ttype = payload.get("trial_type", "Normal")
            terrain = payload.get("terrain", dfn["enclaves"][0]["terrain"])
            planet = payload.get("planet", dfn["enclaves"][0]["planet"])
            enc_idx = int(payload.get("enclave_idx", dfn["enclaves"][0]["index"]))

            if btype == "space":
                a_ids = payload.get("attacker_unit_ids") or [w["id"] for w in atk["warships"][:2]]
                d_ids = payload.get("defender_unit_ids") or [w["id"] for w in dfn["warships"][:2]]
                a_units = [w for w in atk["warships"] if w["id"] in a_ids and w["health"] > 0]
                d_units = [w for w in dfn["warships"] if w["id"] in d_ids and w["health"] > 0]
            else:
                a_ids = payload.get("attacker_unit_ids") or [u["id"] for u in atk["units"][:3]]
                d_ids = payload.get("defender_unit_ids") or [u["id"] for u in dfn["units"][:3]]
                a_units = [u for u in atk["units"] if u["id"] in a_ids and u["health"] > 0]
                d_units = [u for u in dfn["units"] if u["id"] in d_ids and u["health"] > 0]

            if not a_units or not d_units:
                raise ValueError("Both sides must field at least 1 active unit")

            battle = resolve_battle(
                battle_id=_uid("btl"),
                turn=inst["turn"],
                planet=planet,
                enclave_idx=enc_idx,
                terrain=terrain,
                battle_type=btype,
                trial_type=ttype,
                objective=payload.get("objective") or f"{planet}-{enc_idx} Enclave Rights",
                attacker_clan=atk_id,
                defender_clan=def_id,
                attacker_units=a_units,
                defender_units=d_units,
                attacker_char=atk["characters"][0] if atk["characters"] else None,
                defender_char=dfn["characters"][0] if dfn["characters"] else None,
                attacker_retreat_pct=int(payload.get("attacker_retreat_pct", 15)),
                defender_retreat_pct=int(payload.get("defender_retreat_pct", 15)),
                safcon=bool(payload.get("safcon", True)),
                hegira=bool(payload.get("hegira", True)),
                attacker_tactic=payload.get("attacker_tactic"),
                defender_tactic=payload.get("defender_tactic"),
                attacker_subcastes=atk["warrior_subcastes"],
                defender_subcastes=dfn["warrior_subcastes"],
                nova_cat_mod_atk=atk.get("nova_cat_mod", 0),
                nova_cat_mod_def=dfn.get("nova_cat_mod", 0),
            )

            # Persist unit health & award XP
            a_map = {u["id"]: u for u in battle["attacker_results"]}
            d_map = {u["id"]: u for u in battle["defender_results"]}
            target_a = atk["warships"] if btype == "space" else atk["units"]
            target_d = dfn["warships"] if btype == "space" else dfn["units"]
            for u in target_a:
                if u["id"] in a_map:
                    u["health"] = max(0.0, a_map[u["id"]]["health"])
                    if u["health"] > 0:
                        u["xp"] = u.get("xp", 0) + (2 if u.get("trueborn") else 1)
                        self._update_crew_tier(u)
            for u in target_d:
                if u["id"] in d_map:
                    u["health"] = max(0.0, d_map[u["id"]]["health"])
                    if u["health"] > 0:
                        u["xp"] = u.get("xp", 0) + (2 if u.get("trueborn") else 1)
                        self._update_crew_tier(u)

            winner_clan = inst["clans"][battle["winner"]]
            winner_clan["honour"] += battle["honour_gain"]
            recompute_might(atk)
            recompute_might(dfn)

            # Update diplomacy
            rk = _rel_key(atk_id, def_id)
            rel = inst["relationships"].setdefault(rk, {"status": "Neutral", "points": 0})
            pen = {"Lesser": -1, "Minor": -2, "Normal": -4, "Greater": -6, "Major": -10}.get(ttype, -2)
            rel["points"] += pen
            self._sync_rel_status(rel)

            inst["battles"].insert(0, battle)
            inst["battles"] = inst["battles"][:30]
            inst["events_log"].insert(0, {
                "turn": inst["turn"],
                "text": f"Trial ({ttype}) on {planet}-{enc_idx}: {battle['winner']} defeated {battle['loser']} in {battle['rounds']} rounds.",
            })
            inst["chat"].append({
                "id": _uid("msg"), "channel": "Batchall", "sender_clan": atk_id,
                "sender_name": atk["player_name"] or f"Khan {atk_id}",
                "text": f"{ttype} Trial on {planet}-{enc_idx} ({terrain}) resolved! Victor: {battle['winner']} in {battle['rounds']} rounds. Isorla +{battle['salvage_pct']}%.",
                "timestamp": time.time(), "recipient_clan": None,
            })
            self._save_instance(inst)
            return {"instance": inst, "battle": battle}

    def _update_crew_tier(self, unit: Dict[str, Any]):
        xp = unit.get("xp", 0)
        if xp >= 14:
            unit["crew"] = "SU"
        elif xp >= 9:
            unit["crew"] = "EL"
        elif xp >= 5:
            unit["crew"] = "VE"
        elif xp >= 2:
            unit["crew"] = "RE"

    def _sync_rel_status(self, rel: Dict[str, Any]):
        p = rel["points"]
        if p <= -30:
            rel["status"] = "Blood Feud"
        elif p <= -15:
            rel["status"] = "Hostile"
        elif p >= 40:
            rel["status"] = "Allied"
        elif p >= 20:
            rel["status"] = "Friendly"
        else:
            rel["status"] = "Neutral"

    # ------------------------------------------------------------------
    # Chat & Grand Council
    # ------------------------------------------------------------------
    def post_chat(self, inst_id: str, sender_clan: str, sender_name: str, channel: str, text: str, recipient_clan: Optional[str] = None) -> Dict[str, Any]:
        with self.lock:
            inst = self.instances.get(inst_id)
            if not inst:
                raise ValueError("Instance not found")
            msg = {
                "id": _uid("msg"),
                "channel": channel if channel in ("IC Council", "OOC", "Batchall", "Whisper") else "IC Council",
                "sender_clan": sender_clan,
                "sender_name": sender_name or f"Khan {sender_clan}",
                "text": text[:600].strip(),
                "timestamp": time.time(),
                "recipient_clan": recipient_clan if channel == "Whisper" else None,
            }
            if not msg["text"]:
                raise ValueError("Message cannot be empty")
            inst["chat"].append(msg)
            inst["chat"] = inst["chat"][-200:]
            self._save_instance(inst)
            return msg

    def create_motion(self, inst_id: str, clan_name: str, title: str, mtype: str, target_clan: str) -> Dict[str, Any]:
        with self.lock:
            inst = self.instances.get(inst_id)
            if not inst:
                raise ValueError("Instance not found")
            mot = {
                "id": _uid("mot"),
                "title": title[:120],
                "type": mtype,
                "proposer": clan_name,
                "target": target_clan,
                "votes_for": [clan_name],
                "votes_against": [],
                "status": "Open",
                "turn_created": inst["turn"],
            }
            inst["council_motions"].insert(0, mot)
            inst["chat"].append({
                "id": _uid("msg"), "channel": "IC Council", "sender_clan": clan_name,
                "sender_name": inst["clans"][clan_name]["player_name"] or f"Khan {clan_name}",
                "text": f"Grand Council Motion raised: {mot['title']} ({mtype} targeting {target_clan}). Cast your votes, Khans!",
                "timestamp": time.time(), "recipient_clan": None,
            })
            self._save_instance(inst)
            return inst

    def vote_motion(self, inst_id: str, motion_id: str, clan_name: str, vote: str) -> Dict[str, Any]:
        with self.lock:
            inst = self.instances.get(inst_id)
            if not inst:
                raise ValueError("Instance not found")
            mot = next((m for m in inst["council_motions"] if m["id"] == motion_id), None)
            if not mot:
                raise ValueError("Motion not found")
            if clan_name in mot["votes_for"]:
                mot["votes_for"].remove(clan_name)
            if clan_name in mot["votes_against"]:
                mot["votes_against"].remove(clan_name)
            if vote == "for":
                mot["votes_for"].append(clan_name)
            else:
                mot["votes_against"].append(clan_name)
            self._save_instance(inst)
            return inst

    def set_tax(self, inst_id: str, clan_name: str, enclave_id: str, tax_level: str) -> Dict[str, Any]:
        with self.lock:
            inst = self.instances.get(inst_id)
            if not inst:
                raise ValueError("Instance not found")
            if tax_level not in TAX_LEVELS:
                raise ValueError("Invalid tax level")
            clan = inst["clans"][clan_name]
            enc = next((e for e in clan["enclaves"] if e["id"] == enclave_id), None)
            if not enc:
                raise ValueError("Enclave not found")
            enc["tax"] = tax_level
            self._save_instance(inst)
            return inst

    def upgrade_caste(self, inst_id: str, clan_name: str, caste_name: str, is_subcaste: bool = False) -> Dict[str, Any]:
        with self.lock:
            inst = self.instances.get(inst_id)
            if not inst:
                raise ValueError("Instance not found")
            clan = inst["clans"][clan_name]
            bucket = clan["warrior_subcastes"] if is_subcaste else clan["lower_castes"]
            if caste_name not in bucket:
                raise ValueError("Caste not found")
            cur = bucket[caste_name]
            if cur >= 5:
                raise ValueError("Already at maximum level 5")
            cost = CASTE_UPGRADE_COSTS[cur]
            if clan_name == "Ghost Bear":
                cost -= 5
            if clan_name == "Smoke Jaguar" and not is_subcaste:
                cost += 15
            if clan["cbills"] < cost:
                raise ValueError(f"Requires {cost} c-bills")
            clan["cbills"] -= cost
            bucket[caste_name] = cur + 1
            recompute_might(clan)
            self._save_instance(inst)
            return inst

    # ------------------------------------------------------------------
    # Full 15-step WOTC:GC Turn Processing Engine (Section 1.3.1)
    # ------------------------------------------------------------------
    def _process_turn_locked(self, inst: Dict[str, Any]):
        turn = inst["turn"]
        is_odd = (turn % 2 == 1)  # Odd = Economic Turn, Even = Expansion & R&D Turn
        turn_summary_events: List[str] = []

        # Collect orders (human stacked orders or AI lore-generated orders)
        all_orders: Dict[str, Dict[str, Any]] = {}
        for cid, clan in inst["clans"].items():
            clan["last_report"] = []
            # Nova Cat Spirit World combat modifier (-20% to +20%)
            if cid == "Nova Cat":
                clan["nova_cat_mod"] = random.choice([-20, -10, 0, 10, 20])
            stacked = clan["stacked_orders"].pop(str(turn), None)
            if stacked is not None:
                all_orders[cid] = stacked
            elif not clan["is_human"]:
                all_orders[cid] = generate_ai_orders(clan, inst)
            else:
                all_orders[cid] = {}

        # Steps 3 & 4: Build queue countdowns + Enclave resource harvesting
        for cid, clan in inst["clans"].items():
            remaining_q = []
            for item in clan.get("build_queue", []):
                item["turns_left"] -= 1
                if item["turns_left"] <= 0:
                    if item["kind"] == "structure":
                        enc = next((e for e in clan["enclaves"] if e["id"] == item["enclave_id"]), clan["enclaves"][0])
                        enc["structures"].append({"id": _uid("str"), "type": item["type"], "hp": 100})
                        clan["last_report"].append(f"Completed {item['type']} at {enc['id']}.")
                    elif item["kind"] == "trinary":
                        spec = TRINARY_TYPES[item["type"]]
                        crew = "RE" if cid == "Blood Spirit" else "GR"
                        cl = clan["clusters"][0]
                        clan["units"].append({
                            "id": _uid("tri"), "name": f"New {item['type']}", "type": item["type"],
                            "crew": crew, "xp": CREW_LEVELS[crew]["xp"], "health": 100.0,
                            "might": spec["might"], "omni_config": "C", "trueborn": False,
                            "location": cl["location"], "container_type": "cluster", "container_id": cl["id"], "techs": [],
                        })
                        clan["last_report"].append(f"Commissioned {item['type']} trinary ({crew} crew).")
                    elif item["kind"] == "warship":
                        spec = NAVAL_TYPES[item["type"]]
                        clan["warships"].append({
                            "id": _uid("ws"), "name": item.get("name", f"CS {item['type']}"),
                            "type": item["type"], "crew": "GR", "xp": 0, "health": 100.0,
                            "might": spec["might"], "collars": spec["collars"],
                            "location": clan["enclaves"][0]["id"], "transit": None, "techs": [],
                        })
                        clan["last_report"].append(f"Launched warship {item.get('name', item['type'])}.")
                else:
                    remaining_q.append(item)
            clan["build_queue"] = remaining_q

            # Extract raw resources from enclaves each turn
            lab_bonus = max(0, clan["lower_castes"].get("Labourer", 1) - 1)
            for enc in clan["enclaves"]:
                struct_types = {s["type"] for s in enc.get("structures", [])}
                for r in enc.get("resources", []):
                    req = RAW_RESOURCES.get(r["name"], {}).get("structure", "Mine")
                    if req in struct_types:
                        amt = RESOURCE_QUALITY_YIELD.get(r["quality"], 6) + lab_bonus
                        if enc.get("morale") == "Unhappy":
                            amt = max(1, amt // 2)
                        elif enc.get("morale") == "Hostile":
                            amt = 0
                        clan["resources"][r["name"]] = clan["resources"].get(r["name"], 0) + amt

            # Even Turn: Growth, Colonization, Recruits, R&D (Section 1.3)
            if not is_odd:
                rd_gain = 0
                for enc in clan["enclaves"]:
                    # Growth
                    g = 10 * enc["level"] + TERRAINS.get(enc["terrain"], {}).get("growth", 10)
                    col_g = enc["level"]
                    for s in enc.get("structures", []):
                        ss = STRUCTURES.get(s["type"], {})
                        g += ss.get("growth", 0)
                        col_g += ss.get("col", 0)
                        rd_gain += ss.get("rd", 0)
                        if cid == "Coyote" and s["type"] == "Laboratory":
                            rd_gain += 5
                        elif cid == "Coyote" and s["type"] == "Adv. Laboratory":
                            rd_gain += 15
                    enc["growth"] += g
                    next_lvl = enc["level"] + 1
                    max_pop = TERRAINS.get(enc["terrain"], {}).get("max_pop", 12) + 2
                    if next_lvl < len(GROWTH_THRESHOLDS) and enc["growth"] >= GROWTH_THRESHOLDS[next_lvl] and next_lvl <= max_pop:
                        enc["level"] = next_lvl
                        clan["last_report"].append(f"{enc['id']} grew to population level {next_lvl}!")
                    clan["colonization_pts"] += col_g
                    rec_add = enc["level"]
                    if cid == "Goliath Scorpion":
                        rec_add = max(1, rec_add // 2)
                    clan["recruits"] += rec_add

                if clan["colonization_pts"] >= 100:
                    clan["colonization_pts"] -= 100
                    clan["colonization_units"] += 1
                    clan["last_report"].append("New Colonization Unit ready at Clan Capital!")

                # Scientist caste level R&D bonuses
                sci_lvl = clan["lower_castes"].get("Scientific", 1)
                if sci_lvl >= 2: rd_gain += 10
                if sci_lvl >= 4: rd_gain += 10
                if clan.get("active_research"):
                    ar = clan["active_research"]
                    ar["progress"] += rd_gain
                    clan["last_report"].append(f"Research {ar['id']}: +{rd_gain} pts ({ar['progress']}/{ar['required']}).")
                    if ar["progress"] >= ar["required"]:
                        clan["techs"].append(ar["id"])
                        clan["last_report"].append(f"Breakthrough! Completed tech {ar['id']}.")
                        clan["active_research"] = None
                else:
                    clan["rd_pts"] += rd_gain

            # Odd Turn: Economic Income, Morale, Random Events
            else:
                income = 0
                for enc in clan["enclaves"]:
                    tax_mod = TAX_LEVELS.get(enc.get("tax", "Normal"), TAX_LEVELS["Normal"])["cbills_per_lvl"]
                    enc_inc = (10 + tax_mod) * enc["level"]
                    if enc.get("morale") == "Unhappy":
                        enc_inc = enc_inc // 2
                    elif enc.get("morale") == "Hostile":
                        enc_inc = 0
                    income += enc_inc
                tr_inc = sum(tr.get("income", 20) for tr in clan.get("trade_routes", []))
                if cid == "Sea Fox":
                    tr_inc = int(tr_inc * 1.1)
                clan["cbills"] += income + tr_inc
                clan["last_report"].append(f"Economic Turn: +{income} enclave c-bills, +{tr_inc} trade income.")

                # Political Points every turn (Khan + saKhan PA * 2 + structures)
                khan_pa = clan["characters"][0]["pa"] if len(clan["characters"]) > 0 else 5
                sakhan_pa = clan["characters"][1]["pa"] if len(clan["characters"]) > 1 else 4
                clan["political_pts"] += (khan_pa + sakhan_pa) * 2 + (20 if cid == "Mongoose" else 0) + 10

                # Random Event check (1d10==10 per Section 1.4)
                if random.randint(1, 10) == 10:
                    d100 = random.randint(1, 100)
                    for lo, hi, ev_name, ev_desc, code in RANDOM_EVENTS:
                        if lo <= d100 <= hi:
                            if code == "cm_plus_4":
                                clan["materials"]["Construction"] += 4
                            elif code == "minerals_plus_4":
                                clan["resources"]["Minerals"] += 4
                            elif code == "cbills_up":
                                clan["cbills"] += 50
                            elif code == "cbills_down":
                                clan["cbills"] = max(0, clan["cbills"] - 25)
                            elif code == "rd_up":
                                clan["rd_pts"] += 40
                            elif code == "recruits_plus":
                                clan["recruits"] += 6
                            clan["last_report"].append(f"Event ({ev_name}): {ev_desc}")
                            if clan["is_human"]:
                                turn_summary_events.append(f"{cid}: {ev_name} — {ev_desc}")
                            break

        # Apply Player & AI submitted orders
        for cid, orders in all_orders.items():
            clan = inst["clans"][cid]
            # Research selection
            rid = orders.get("research_id")
            if rid and not clan.get("active_research") and rid not in clan["techs"]:
                tspec = next((t for t in TECH_TREE if t["id"] == rid), None)
                if tspec:
                    req = (150 if tspec["root"] else 200) + (25 if cid == "Ghost Bear" else 0)
                    clan["active_research"] = {"id": rid, "name": tspec["name"], "progress": clan.get("rd_pts", 0), "required": req}
                    clan["rd_pts"] = 0
                    clan["last_report"].append(f"Started research: {rid} {tspec['name']}.")

            # Material conversion
            cm_req = orders.get("convert_material")
            if isinstance(cm_req, dict) and cm_req.get("type"):
                if self._convert_material(clan, cm_req["type"]):
                    clan["last_report"].append(f"Converted raw resources into {cm_req['type']} Material.")

            # Build structures
            for bs in orders.get("build_structures", []):
                stype = bs.get("type")
                sspec = STRUCTURES.get(stype)
                if sspec and clan["cbills"] >= sspec["cost"] and clan["materials"]["Construction"] >= sspec["cm"] and clan["materials"]["Heavy Industrial"] >= sspec["hm"]:
                    clan["cbills"] -= sspec["cost"]
                    clan["materials"]["Construction"] -= sspec["cm"]
                    clan["materials"]["Heavy Industrial"] -= sspec["hm"]
                    clan["build_queue"].append({
                        "kind": "structure", "type": stype, "enclave_id": bs.get("enclave_id") or clan["enclaves"][0]["id"],
                        "turns_left": sspec["time"],
                    })
                    clan["last_report"].append(f"Queued construction: {stype} ({sspec['time']}t).")

            # Build trinaries
            for bu in orders.get("build_units", []):
                utype = bu.get("type")
                uspec = TRINARY_TYPES.get(utype)
                if uspec:
                    cost = int(uspec["cost"] * (1.2 if cid == "Snow Raven" and utype not in ("ARW", "OARW") else 1.0))
                    if clan["cbills"] >= cost and clan["materials"]["Light Industrial"] >= uspec["lim"] and clan["recruits"] >= uspec["recruits"]:
                        clan["cbills"] -= cost
                        clan["materials"]["Light Industrial"] -= uspec["lim"]
                        clan["recruits"] -= uspec["recruits"]
                        clan["build_queue"].append({"kind": "trinary", "type": utype, "turns_left": uspec["time"]})
                        clan["last_report"].append(f"Queued trinary: {utype} ({uspec['time']}t).")

            # Build warships
            for bw in orders.get("build_warships", []):
                wtype = bw.get("type")
                wspec = NAVAL_TYPES.get(wtype)
                if wspec:
                    cost = int(wspec["cost"] * (0.8 if cid == "Snow Raven" else 1.0))
                    if clan["cbills"] >= cost and clan["materials"]["Heavy Industrial"] >= wspec["hm"] and clan["recruits"] >= wspec["recruits"]:
                        clan["cbills"] -= cost
                        clan["materials"]["Heavy Industrial"] -= wspec["hm"]
                        clan["recruits"] -= wspec["recruits"]
                        clan["build_queue"].append({"kind": "warship", "type": wtype, "name": bw.get("name", f"CS {wtype}"), "turns_left": wspec["time"]})
                        clan["last_report"].append(f"Queued warship: {wtype} ({wspec['time']}t).")

            # Lore AI Chat message
            if orders.get("chat_line"):
                inst["chat"].append({
                    "id": _uid("msg"), "channel": "IC Council", "sender_clan": cid,
                    "sender_name": f"Khan {cid}", "text": orders["chat_line"],
                    "timestamp": time.time(), "recipient_clan": None,
                })

            # Queued Batchall
            b_ord = orders.get("batchall")
            if isinstance(b_ord, dict) and b_ord.get("target_clan") in inst["clans"] and b_ord["target_clan"] != cid:
                dfn = inst["clans"][b_ord["target_clan"]]
                a_units = [u for u in clan["units"] if u["id"] in (b_ord.get("unit_ids") or []) and u["health"] > 0]
                if not a_units:
                    a_units = [u for u in clan["units"] if u["health"] > 40][:2]
                d_units = [u for u in dfn["units"] if u["health"] > 40][:max(1, len(a_units))]
                if a_units and d_units:
                    enc = dfn["enclaves"][0]
                    battle = resolve_battle(
                        battle_id=_uid("btl"),
                        turn=turn,
                        planet=enc["planet"],
                        enclave_idx=enc["index"],
                        terrain=enc["terrain"],
                        battle_type=b_ord.get("battle_type", "ground"),
                        trial_type=b_ord.get("trial_type", "Minor"),
                        objective=b_ord.get("objective", "Border Resource Rights"),
                        attacker_clan=cid,
                        defender_clan=dfn["id"],
                        attacker_units=a_units,
                        defender_units=d_units,
                        attacker_char=clan["characters"][0] if clan["characters"] else None,
                        defender_char=dfn["characters"][0] if dfn["characters"] else None,
                        safcon=bool(b_ord.get("safcon", True)),
                        hegira=bool(b_ord.get("hegira", True)),
                        attacker_tactic=b_ord.get("tactic"),
                        attacker_retreat_pct=int(b_ord.get("retreat_pct", 15)),
                    )
                    inst["battles"].insert(0, battle)
                    inst["battles"] = inst["battles"][:30]
                    inst["clans"][battle["winner"]]["honour"] += battle["honour_gain"]
                    turn_summary_events.append(f"Trial on {enc['id']}: {battle['winner']} defeated {battle['loser']} ({battle['trial_type']}).")
                    inst["chat"].append({
                        "id": _uid("msg"), "channel": "Batchall", "sender_clan": cid,
                        "sender_name": clan["player_name"] or f"Khan {cid}",
                        "text": f"Turn {turn} Trial on {enc['id']}: {battle['winner']} victorious over {battle['loser']} in {battle['rounds']} rounds!",
                        "timestamp": time.time(), "recipient_clan": None,
                    })

            recompute_might(clan)
            clan["submitted_turn"] = None

        # Step 15: Spirit of Kerensky on Odd Turns (Section 12.3)
        if is_odd:
            best_clan = max(
                inst["clans"].values(),
                key=lambda c: random.randint(1, 10) + c["might_total"] / 100.0 + c["honour"] / 10.0,
            )
            inst["spirit_of_kerensky"] = best_clan["id"]
            turn_summary_events.append(f"Spirit of Kerensky awarded to Clan {best_clan['id']}.")

        # Advance clock
        inst["turn"] += 1
        inst["quarter"] += 1
        if inst["quarter"] > 4:
            inst["quarter"] = 1
            inst["year"] += 1
        inst["phase"] = "Economic Turn" if inst["turn"] % 2 == 1 else "Expansion & R&D Turn"
        if inst["tick_rate_seconds"] > 0:
            inst["next_tick_at"] = time.time() + inst["tick_rate_seconds"]

        inst["events_log"].insert(0, {
            "turn": inst["turn"],
            "text": f"Turn {inst['turn']} ({inst['year']} Q{inst['quarter']}) — {inst['phase']}. " + (" ".join(turn_summary_events[:3]) if turn_summary_events else "All Clans report steady operations."),
        })
        inst["events_log"] = inst["events_log"][:60]
        inst["chat"] = inst["chat"][-200:]


GAME_MANAGER = GameManager()


def get_rules_bundle() -> Dict[str, Any]:
    return {
        "clans": CLANS,
        "clan_list": CLAN_LIST,
        "terrains": TERRAINS,
        "raw_resources": RAW_RESOURCES,
        "trinary_types": TRINARY_TYPES,
        "naval_types": NAVAL_TYPES,
        "structures": STRUCTURES,
        "tech_tree": TECH_TREE,
        "planets": PLANETS,
        "ground_tactics": GROUND_TACTICS,
        "space_tactics": SPACE_TACTICS,
        "char_advantages": CHAR_ADVANTAGES,
        "char_disadvantages": CHAR_DISADVANTAGES,
        "custom_setup_options": CUSTOM_SETUP_OPTIONS,
        "clan_glossary": CLAN_GLOSSARY,
        "tax_levels": TAX_LEVELS,
        "caste_upgrade_costs": CASTE_UPGRADE_COSTS,
        "material_recipes": MATERIAL_RECIPES,
    }
