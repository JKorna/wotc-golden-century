"""BattleTech lore-driven AI engine for all 19 Golden Century Clans."""

import random
from typing import Dict, List, Any, Optional
from rules_data import CLANS, TRINARY_TYPES, NAVAL_TYPES, TECH_TREE


# Lore personalities shaping decisions and in-character comms
LORE_PROFILES: Dict[str, Dict[str, Any]] = {
    "Blood Spirit": {
        "aggression": 0.25, "trade_bias": 0.15, "tech_bias": 0.4, "navy_bias": 0.2,
        "preferred_units": ["SHM", "SMM", "SAM"],
        "preferred_techs": ["24.2", "24.6", "26.1"],
        "lines": [
            "We ask nothing of the other Clans, quiaff? Leave our enclaves to their blood and steel.",
            "Our warriors train until bone breaks so they need never ask for quarter.",
            "Speak plainly in the Grand Council; we have no patience for political games.",
        ],
    },
    "Burrock": {
        "aggression": 0.45, "trade_bias": 0.5, "tech_bias": 0.35, "navy_bias": 0.3,
        "preferred_units": ["SMM", "SHM", "ARM"],
        "preferred_techs": ["1.3", "4.3", "24.3"],
        "lines": [
            "The Watch sees more than the Council admits, trothkin.",
            "Information is worth twice its weight in heavy industrial stock.",
            "We remember every debt owed by Fire Mandrill and Blood Spirit.",
        ],
    },
    "Cloud Cobra": {
        "aggression": 0.4, "trade_bias": 0.35, "tech_bias": 0.5, "navy_bias": 0.45,
        "preferred_units": ["ARW", "SMM", "SLM"],
        "preferred_techs": ["23.1", "24.2", "25.2"],
        "lines": [
            "The Way lifts our wings above the dust of ground-bound fools.",
            "Our Cloisters meditate on victory from high altitude.",
            "Send your skies against our Aerowings if you dare test faith.",
        ],
    },
    "Coyote": {
        "aggression": 0.4, "trade_bias": 0.55, "tech_bias": 0.95, "navy_bias": 0.3,
        "preferred_units": ["SMM", "SHM", "SLM"],
        "preferred_techs": ["4.4", "4.4.1", "20.6", "20.4", "23.1"],
        "lines": [
            "Our Laboratories chart breakthroughs while others squabble over scrap.",
            "Clan Coyote honors our bond with Wolf and Sea Fox. Knowledge builds the Star League.",
            "Who would trade raw minerals for a glimpse of tomorrow's engineering?",
        ],
    },
    "Fire Mandrill": {
        "aggression": 0.65, "trade_bias": 0.3, "tech_bias": 0.3, "navy_bias": 0.25,
        "preferred_units": ["SMM", "SHM", "SLM", "ARM"],
        "preferred_techs": ["23.2", "24.1", "20.5"],
        "lines": [
            "My Kindraa stands ready—do not mistake our rivalries for weakness!",
            "Name your stakes, stravag, and my Cluster shall teach you manners.",
            "The Kindraa debate inside the halls, but strike as fire outside them.",
        ],
    },
    "Ghost Bear": {
        "aggression": 0.35, "trade_bias": 0.45, "tech_bias": 0.3, "navy_bias": 0.35,
        "preferred_units": ["SHM", "SAM", "ELE"],
        "preferred_techs": ["20.5", "3.1", "3.4", "24.2"],
        "lines": [
            "We move slowly, yet when the Bear strikes, nothing left standing disputes it.",
            "Every caste belongs to the family. Prosperity breeds enduring warriors.",
            "Hasty Trials waste good bloodlines, quiaff?",
        ],
    },
    "Goliath Scorpion": {
        "aggression": 0.4, "trade_bias": 0.4, "tech_bias": 0.65, "navy_bias": 0.3,
        "preferred_units": ["SMM", "SHM", "ARW"],
        "preferred_techs": ["4.4", "24.3", "20.6", "7.4"],
        "lines": [
            "Our Seekers have uncovered whispers of another Brian Cache in the outer cluster.",
            "Fewer warriors, cleaner victories—such is the sting of the Scorpion.",
            "Honor demands we preserve the heritage of the true Star League.",
        ],
    },
    "Hell's Horses": {
        "aggression": 0.6, "trade_bias": 0.35, "tech_bias": 0.4, "navy_bias": 0.2,
        "preferred_units": ["ARM", "INF", "JINF", "SMM"],
        "preferred_techs": ["20.5", "24.2", "23.2", "22.0"],
        "lines": [
            "MechWarriors alone do not win wars—combined arms breaks every line!",
            "Roll out the Armor stars and let our Elemental points crush the flanks.",
            "Leave the sky duels to Cobras; we hold the ground where victory lives.",
        ],
    },
    "Ice Hellion": {
        "aggression": 0.8, "trade_bias": 0.2, "tech_bias": 0.35, "navy_bias": 0.2,
        "preferred_units": ["SLM", "SMM", "ARW"],
        "preferred_techs": ["24.4", "23.1", "25.2", "7.4"],
        "lines": [
            "Too slow, trothkin! Our Light stars will raid your depots before you drop!",
            "I issue a challenge! Bring something nimble enough to catch the Hellion.",
            "Speed is armor. Hesitation is death.",
        ],
    },
    "Jade Falcon": {
        "aggression": 0.82, "trade_bias": 0.2, "tech_bias": 0.45, "navy_bias": 0.3,
        "preferred_units": ["SHM", "SAM", "SMM"],
        "preferred_techs": ["23.1", "24.2", "20.1", "20.4"],
        "lines": [
            "Zellbrigen holds absolute! Let the Wolves hide behind caution; the Falcon dives!",
            "State what forces defend your enclave—we will match them honorably and take our isorla.",
            "BattleMechs are the lords of the battlefield. All else is mere support.",
        ],
    },
    "Mongoose": {
        "aggression": 0.72, "trade_bias": 0.3, "tech_bias": 0.3, "navy_bias": 0.35,
        "preferred_units": ["SHM", "SMM", "SLM"],
        "preferred_techs": ["23.2", "20.1", "1.3"],
        "lines": [
            "In the Hall of Khans, words cut before autocannons ever speak.",
            "Our political leverage stands ready—heed our motion or answer our Cluster.",
            "Blood Spirit clings to its caves like a frightened freebirth.",
        ],
    },
    "Nova Cat": {
        "aggression": 0.35, "trade_bias": 0.55, "tech_bias": 0.65, "navy_bias": 0.35,
        "preferred_units": ["SMM", "SHM", "SLM"],
        "preferred_techs": ["4.4", "23.1", "24.3", "5.1"],
        "lines": [
            "The vision shifts tonight; our warriors wait upon the omens before declaring war.",
            "Smoke Jaguar's blind fury will burn itself to ash.",
            "Trade with Sea Fox sustains the path the Great Father revealed.",
        ],
    },
    "Sea Fox": {
        "aggression": 0.25, "trade_bias": 0.98, "tech_bias": 0.55, "navy_bias": 0.45,
        "preferred_units": ["SMM", "ARW", "SLM"],
        "preferred_techs": ["5.1", "5.2", "5.4", "5.4.1", "7.1", "7.5"],
        "lines": [
            "Open markets fill every war chest, quiaff? Clan Sea Fox welcomes all honorable traders.",
            "Before issuing a Batchall, consider the c-bills a contract could yield instead.",
            "Our Jumpships stand ready to carry your industrial materials at a fair tariff.",
        ],
    },
    "Smoke Jaguar": {
        "aggression": 0.95, "trade_bias": 0.1, "tech_bias": 0.35, "navy_bias": 0.4,
        "preferred_units": ["SAM", "SHM", "ARW"],
        "preferred_techs": ["23.1", "23.2", "20.5", "24.6"],
        "lines": [
            "Mercy breeds rot. Submit your enclave or be broken beneath our Assault stars!",
            "Lower castes exist to forge weapons, not to whine about morale.",
            "We grant no easy peace. Strike first and strike to kill.",
        ],
    },
    "Snow Raven": {
        "aggression": 0.4, "trade_bias": 0.5, "tech_bias": 0.6, "navy_bias": 0.98,
        "preferred_units": ["ARW", "SMM", "SLM"],
        "preferred_techs": ["7.6", "7.4", "23.6", "26.2", "26.3"],
        "lines": [
            "Who commands the orbital lanes dictates every landing on the world below.",
            "Our Shipyards launch hulls that dwarf your petty ground garrisons.",
            "Step carefully in space above Circe, Mongoose.",
        ],
    },
    "Star Adder": {
        "aggression": 0.5, "trade_bias": 0.5, "tech_bias": 0.55, "navy_bias": 0.45,
        "preferred_units": ["SHM", "SAM", "SMM", "ARM"],
        "preferred_techs": ["2.2", "20.1", "24.2", "23.2"],
        "lines": [
            "Victory belongs to the Clan with superior logistics and disciplined castes.",
            "Steel Viper mistakes reckless pride for strength.",
            "Every worker who feeds our Touman earns the Clan's respect.",
        ],
    },
    "Steel Viper": {
        "aggression": 0.78, "trade_bias": 0.15, "tech_bias": 0.4, "navy_bias": 0.3,
        "preferred_units": ["SAM", "SHM", "SMM"],
        "preferred_techs": ["23.1", "24.2", "20.4"],
        "lines": [
            "Show me a foe stronger than us, and the Viper will drag them into the dust!",
            "Weak Clans rot from within; only the purest endure the Golden Century.",
            "We seek no easy prey—our fangs are sharpened for Titans.",
        ],
    },
    "Widowmaker": {
        "aggression": 0.85, "trade_bias": 0.2, "tech_bias": 0.4, "navy_bias": 0.35,
        "preferred_units": ["SAM", "SHM", "SMM"],
        "preferred_techs": ["23.1", "23.2", "24.6"],
        "lines": [
            "Attack before the defender digs in! Widowmaker fury brooks no hesitation.",
            "We yield nothing to Wolf politics—our honor is forged in forward fire.",
            "Step into the Circle if you question our resolve.",
        ],
    },
    "Wolf": {
        "aggression": 0.42, "trade_bias": 0.45, "tech_bias": 0.65, "navy_bias": 0.4,
        "preferred_units": ["SHM", "SMM", "SLM", "ARW"],
        "preferred_techs": ["4.4", "24.2", "23.1", "26.1", "20.6"],
        "lines": [
            "Hold fast and guard the Founder's legacy. Let overeager Crusaders break upon our ambush lines.",
            "Honor places us in the top rank of the Grand Council, where Kerensky's Clan belongs.",
            "Coyote and Goliath Scorpion walk beside us as trusted allies, quiaff?",
        ],
    },
}


def generate_ai_orders(clan_state: Dict[str, Any], game_state: Dict[str, Any]) -> Dict[str, Any]:
    """Produce lore-appropriate turn orders and optional RP chat line for an AI clan."""
    cid = clan_state["id"]
    profile = LORE_PROFILES.get(cid, LORE_PROFILES["Wolf"])
    cbills = clan_state.get("cbills", 0)
    orders: Dict[str, Any] = {
        "research_id": None,
        "build_structures": [],
        "build_units": [],
        "build_warships": [],
        "trade_routes": [],
        "batchall": None,
        "chat_line": None,
        "convert_material": None,
    }

    # 1. Pick R&D if not currently researching
    if not clan_state.get("active_research"):
        known = set(clan_state.get("techs", []))
        available = [t for t in TECH_TREE if t["id"] not in known and all(p in known for p in t["prereqs"])]
        if available:
            pref = [t for t in available if t["id"] in profile["preferred_techs"]]
            choice = random.choice(pref) if pref else random.choice(available)
            orders["research_id"] = choice["id"]

    # 2. Convert resources to Construction/Light/Heavy Industrial Materials when owning Industrial Complex
    enc = clan_state["enclaves"][0] if clan_state.get("enclaves") else None
    if enc:
        res = clan_state.get("resources", {})
        if res.get("Minerals", 0) >= 2 and res.get("Fibre", 0) >= 2 and (res.get("Gas", 0) >= 2 or res.get("Industrial Chemicals", 0) >= 2):
            orders["convert_material"] = {"type": "Construction", "enclave_id": enc["id"]}
        elif res.get("Minerals", 0) >= 2 and res.get("Gemstones", 0) >= 2 and (res.get("Gas", 0) >= 2 or res.get("Industrial Chemicals", 0) >= 2):
            if profile["navy_bias"] > 0.6 and res.get("Minerals", 0) >= 3 and res.get("Gemstones", 0) >= 3:
                orders["convert_material"] = {"type": "Heavy Industrial", "enclave_id": enc["id"]}
            else:
                orders["convert_material"] = {"type": "Light Industrial", "enclave_id": enc["id"]}

    # 3. Build structure per lore preference
    cm = clan_state.get("materials", {}).get("Construction", 0)
    if enc and cbills >= 25 and cm >= 5:
        existing_types = {s["type"] for s in enc.get("structures", [])}
        if profile["tech_bias"] >= 0.6 and "Laboratory" in existing_types and cbills >= 30 and cm >= 9 and "4.4.1" in clan_state.get("techs", []):
            orders["build_structures"].append({"enclave_id": enc["id"], "type": "Adv. Laboratory"})
            cbills -= 30
        elif profile["trade_bias"] >= 0.6 and "Market, Small" not in existing_types:
            orders["build_structures"].append({"enclave_id": enc["id"], "type": "Market, Small"})
            cbills -= 20
        elif profile["navy_bias"] >= 0.6 and "Shipyard" not in existing_types and cm >= 6 and clan_state.get("materials", {}).get("Heavy Industrial", 0) >= 1:
            orders["build_structures"].append({"enclave_id": enc["id"], "type": "Shipyard"})
            cbills -= 30
        elif "Agrodome" not in existing_types and cm >= 6 and cbills >= 20:
            orders["build_structures"].append({"enclave_id": enc["id"], "type": "Agrodome"})
            cbills -= 20

    # 4. Build military trinary or warship
    lim = clan_state.get("materials", {}).get("Light Industrial", 0)
    hm = clan_state.get("materials", {}).get("Heavy Industrial", 0)
    recruits = clan_state.get("recruits", 0)
    if profile["navy_bias"] > 0.7 and hm >= 5 and cbills >= 15 and recruits >= 2:
        orders["build_warships"].append({"type": "Vincent MK42", "name": f"CS {cid[:3].upper()}-Raider"})
    elif lim >= 2 and recruits >= 2 and cbills >= 18:
        utype = random.choice(profile["preferred_units"])
        spec = TRINARY_TYPES.get(utype, TRINARY_TYPES["SMM"])
        cost_mult = 1.2 if (cid == "Snow Raven" and utype not in ("ARW", "OARW")) else 1.0
        eff_cost = int(spec["cost"] * cost_mult)
        if cbills >= eff_cost and lim >= spec["lim"] and recruits >= spec["recruits"]:
            orders["build_units"].append({"type": utype})

    # 5. Occasional lore-accurate Batchall against Hostile / Blood Feud clans
    turn = game_state.get("turn", 1)
    if turn >= 2 and random.random() < profile["aggression"] * 0.25:
        rels = game_state.get("relationships", {})
        targets = []
        for other_id, other_clan in game_state.get("clans", {}).items():
            if other_id == cid:
                continue
            key = tuple(sorted([cid, other_id]))
            r = rels.get(f"{key[0]}|{key[1]}", {"status": "Neutral", "points": 0})
            if r["status"] in ("Blood Feud", "Hostile"):
                targets.append((other_id, r["status"]))
            elif profile["aggression"] > 0.75 and other_clan.get("might_total", 0) >= clan_state.get("might_total", 0) * 0.8:
                targets.append((other_id, "Neutral"))
        if targets and clan_state.get("units"):
            target_id, status = random.choice(targets)
            # Pick 2-3 ground trinaries to bid
            avail_units = [u for u in clan_state["units"] if u.get("health", 100) > 40]
            if avail_units:
                bid_count = min(len(avail_units), random.randint(1, 3))
                bid_ids = [u["id"] for u in avail_units[:bid_count]]
                orders["batchall"] = {
                    "target_clan": target_id,
                    "battle_type": "ground",
                    "trial_type": "Minor" if bid_count <= 2 else "Normal",
                    "objective": "5 Normal Resources" if bid_count == 1 else "Minor Border Enclave Rights",
                    "unit_ids": bid_ids,
                    "safcon": status != "Blood Feud",
                    "hegira": status != "Blood Feud",
                    "tactic": "Frontal Assault" if profile["aggression"] > 0.6 else "Flanking Attack",
                    "retreat_pct": 10 if cid in ("Smoke Jaguar", "Jade Falcon") else 20,
                }

    # 6. Occasional in-character RP message
    if random.random() < 0.22:
        orders["chat_line"] = random.choice(profile["lines"])

    return orders
