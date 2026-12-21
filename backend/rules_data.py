"""Complete game rules data extracted from wotc-gc-rules.txt (Dawn of the Golden Century, Year 2834)."""

from typing import Dict, List, Any

# ---------------------------------------------------------------------------
# Section 2.0: The 19 Playable Clans (Wolverine annihilated)
# ---------------------------------------------------------------------------
CLANS: Dict[str, Dict[str, Any]] = {
    "Blood Spirit": {
        "id": "Blood Spirit",
        "color": "#9E2A2B",
        "home_planet": "Arcadia",
        "home_enclave": 2,
        "strana_enclave": 1,
        "advantage_name": "Hard Training",
        "advantage_desc": "New trinaries are built with Regular (RE, 2 XP) crews instead of Green (GR, 0 XP).",
        "disadvantage_name": "Isolationist",
        "disadvantage_desc": "Cost for all offensive political manoeuvres is +15 pts.",
        "spec_mil": {"name": "Isolationist", "desc": "+20% DF when defending a Cluster."},
        "spec_non_mil": {"name": "IlChi", "desc": "+10 trade income with Friendly/Allied; +1 Merchant morale."},
        "doctrine": "isolationist_defender",
        "motto": "Alone we stand; blood and honor endure.",
    },
    "Burrock": {
        "id": "Burrock",
        "color": "#7F6A4F",
        "home_planet": "Dagda",
        "home_enclave": 1,
        "strana_enclave": 2,
        "advantage_name": "Strong Watch",
        "advantage_desc": "+10% on offensive political manoeuvres; enemies take -5% against Burrock.",
        "disadvantage_name": "Dark Caste Dealings",
        "disadvantage_desc": "All castes suffer -1 to caste morale rolls.",
        "spec_mil": {"name": "Spirit Hunter", "desc": "+5% CF and +1 crew XP tier to assigned Cluster."},
        "spec_non_mil": {"name": "Burrock Agent", "desc": "+30% political success; -10% to hostile manoeuvres on enclave."},
        "doctrine": "covert_opportunist",
        "motto": "Nothing escapes The Watch.",
    },
    "Cloud Cobra": {
        "id": "Cloud Cobra",
        "color": "#4E6E81",
        "home_planet": "Babylon",
        "home_enclave": 4,
        "strana_enclave": 3,
        "advantage_name": "Strong Aerospace",
        "advantage_desc": "ARW & OARW trinaries get +20% CF in combat.",
        "disadvantage_name": "Weaker Ground Forces",
        "disadvantage_desc": "Non-ARW/OARW trinaries get -10% CF in combat.",
        "spec_mil": {"name": "Aerospace Master", "desc": "+15% CF & +1 air superiority with 2+ Aero trinaries."},
        "spec_non_mil": {"name": "Cloister Leader", "desc": "+2 caste status to all lower castes."},
        "doctrine": "aerospace_monastic",
        "motto": "Strike from the heavens as guided by the Way.",
    },
    "Coyote": {
        "id": "Coyote",
        "color": "#B07D3E",
        "home_planet": "Babylon",
        "home_enclave": 3,
        "strana_enclave": 4,
        "advantage_name": "Strong Scientist Caste",
        "advantage_desc": "+5 R&D per Lab, +15 per Adv. Lab; +1 Scientist morale.",
        "disadvantage_name": "Inter-Caste Strife",
        "disadvantage_desc": "A random lower caste suffers -2 on morale rolls each economic turn.",
        "spec_mil": {"name": "Pack Hunter", "desc": "+15% CF & 2x XP if 50%+ of Cluster is one trinary type."},
        "spec_non_mil": {"name": "Reaving Inquisitor", "desc": "+15% enclave status & +1 lower caste morale."},
        "doctrine": "science_pioneer",
        "motto": "Knowledge sharpens the fang.",
    },
    "Fire Mandrill": {
        "id": "Fire Mandrill",
        "color": "#C44536",
        "home_planet": "Dagda",
        "home_enclave": 2,
        "strana_enclave": 5,
        "advantage_name": "Kindraa Forces",
        "advantage_desc": "+10% CF fighting with same Kindraa; -10% fighting mixed Kindraa.",
        "disadvantage_name": "Kindraa Infighting",
        "disadvantage_desc": "Cannot transfer or merge trinaries across different Kindraa.",
        "spec_mil": {"name": "Kindraa Warrior", "desc": "+5% CF & +1 crew tier within own Kindraa."},
        "spec_non_mil": {"name": "Kindraa Leader", "desc": "+5 c-bills/lvl & +10% enclave status."},
        "doctrine": "fragmented_raider",
        "motto": "Fierce is the Kindraa, unyielding in fury.",
    },
    "Ghost Bear": {
        "id": "Ghost Bear",
        "color": "#5C8AB8",
        "home_planet": "Arcadia",
        "home_enclave": 1,
        "strana_enclave": 6,
        "advantage_name": "Strong Family Bond",
        "advantage_desc": "+1 to all caste morale rolls; caste upgrades cost 5 c-bills less.",
        "disadvantage_name": "Bear Slumber",
        "disadvantage_desc": "Research requires +25 R&D points (175 Root / 225 Branch).",
        "spec_mil": {"name": "Fearless Hunter", "desc": "+1 initiative & +10% to negative terrain modifiers."},
        "spec_non_mil": {"name": "Family Leader", "desc": "+10 growth pts & +10% enclave status."},
        "doctrine": "patient_warden",
        "motto": "Measured strength, enduring family.",
    },
    "Goliath Scorpion": {
        "id": "Goliath Scorpion",
        "color": "#8E5B3E",
        "home_planet": "Dagda",
        "home_enclave": 3,
        "strana_enclave": 7,
        "advantage_name": "Living Heraldry",
        "advantage_desc": "+10% CF when fielding fewer trinaries; +2 Investigate Brian Cache.",
        "disadvantage_name": "Necrosia",
        "disadvantage_desc": "Recruit generation is halved due to Necrosia mortality.",
        "spec_mil": {"name": "Visionary", "desc": "Negates all negative terrain modifiers for Cluster."},
        "spec_non_mil": {"name": "Legendary Seeker", "desc": "-10 c-bills explore cost & auto-succeeds Brian Cache."},
        "doctrine": "seeker_precision",
        "motto": "We reclaim the lost glories of the Star League.",
    },
    "Hell's Horses": {
        "id": "Hell's Horses",
        "color": "#946A46",
        "home_planet": "Eden",
        "home_enclave": 1,
        "strana_enclave": 8,
        "advantage_name": "Combined Arms Expertise",
        "advantage_desc": "ARM, OARM, INF, JINF & ELE trinaries get +20% CF.",
        "disadvantage_name": "Pilot Genetic Flaw",
        "disadvantage_desc": "ARW & OARW trinaries suffer -20% CF in combat.",
        "spec_mil": {"name": "Tactical Genius", "desc": "+10% CF & 2x XP with Mech + Armor + Infantry Cluster."},
        "spec_non_mil": {"name": "Armourer", "desc": "-2 c-bills INF/ELE/ARM builds; +1 Labourer morale."},
        "doctrine": "combined_arms",
        "motto": "Steel hoof and infantry march as one.",
    },
    "Ice Hellion": {
        "id": "Ice Hellion",
        "color": "#6EA3C1",
        "home_planet": "Babylon",
        "home_enclave": 2,
        "strana_enclave": 9,
        "advantage_name": "Hellion's Claws",
        "advantage_desc": "Light/Medium mechs get +20% CF; Heavy/Assault get -20% CF.",
        "disadvantage_name": "Hellion's Fury",
        "disadvantage_desc": "After round 5, 2-in-6 chance of -10% CF from rash command.",
        "spec_mil": {"name": "Quick Strike Artist", "desc": "+15% CF round 1, +10% CF rounds 2-3."},
        "spec_non_mil": {"name": "Master Technician", "desc": "-2 c-bills build/repair/upgrade; +1 Tech morale."},
        "doctrine": "swift_raider",
        "motto": "Speed kills before steel can turn.",
    },
    "Jade Falcon": {
        "id": "Jade Falcon",
        "color": "#3C8D40",
        "home_planet": "Eden",
        "home_enclave": 4,
        "strana_enclave": 10,
        "advantage_name": "Mech Superiority",
        "advantage_desc": "All mech trinaries +10% CF; non-mech trinaries -10% CF.",
        "disadvantage_name": "Tradition Bound",
        "disadvantage_desc": "Must match or bid below enemy per Zellbrigen or suffer -4 Warrior morale.",
        "spec_mil": {"name": "Falconer", "desc": "+10% CF & 2x XP for Cluster trinaries."},
        "spec_non_mil": {"name": "Falcon Trainer", "desc": "+50% recruits & +20% enclave status."},
        "doctrine": "crusader_zealot",
        "motto": "The Falcon strikes first, highest, and hardest.",
    },
    "Mongoose": {
        "id": "Mongoose",
        "color": "#A37B2B",
        "home_planet": "Circe",
        "home_enclave": 2,
        "strana_enclave": 11,
        "advantage_name": "Politically Connected",
        "advantage_desc": "+20 Political Points generated every turn.",
        "disadvantage_name": "Political Infighting",
        "disadvantage_desc": "When Warrior Caste morale is below Neutral, all units suffer -20% CF.",
        "spec_mil": {"name": "Aggressor", "desc": "+10% CF & +2 initiative roll."},
        "spec_non_mil": {"name": "Enclave Leader", "desc": "+5 growth pts & +2 resources collected."},
        "doctrine": "political_hawk",
        "motto": "In council and battle, the strike is swift.",
    },
    "Nova Cat": {
        "id": "Nova Cat",
        "color": "#5B6FA8",
        "home_planet": "Circe",
        "home_enclave": 1,
        "strana_enclave": 12,
        "advantage_name": "Spirit World",
        "advantage_desc": "Combat CF modifier swings from -20% to +20% rolled each turn.",
        "disadvantage_name": "Vision Guided",
        "disadvantage_desc": "Variable Spirit World roll can yield penalties during bad omens.",
        "spec_mil": {"name": "Dream Warrior", "desc": "+10% CF & +1 init with 3+ trinary types."},
        "spec_non_mil": {"name": "Dreamer", "desc": "+5 c-bills/lvl, +10% status, +5 R&D pts."},
        "doctrine": "mystic_visionary",
        "motto": "We walk the path revealed by the vision.",
    },
    "Sea Fox": {
        "id": "Sea Fox",
        "color": "#2E8A99",
        "home_planet": "Babylon",
        "home_enclave": 1,
        "strana_enclave": 13,
        "advantage_name": "Strong Merchant Caste",
        "advantage_desc": "+10% c-bill income on all trade routes with another Clan.",
        "disadvantage_name": "Merchant Caste Control",
        "disadvantage_desc": "Actions must align with mercantile prosperity.",
        "spec_mil": {"name": "Privateer", "desc": "+5% CF & +1 crew tier on assigned Warship."},
        "spec_non_mil": {"name": "Legendary Merchant", "desc": "+10 c-bills on enclave trade routes & +2 Merchant morale."},
        "doctrine": "merchant_syndicate",
        "motto": "Every Trial has a price; every contract holds honor.",
    },
    "Smoke Jaguar": {
        "id": "Smoke Jaguar",
        "color": "#71797E",
        "home_planet": "Eden",
        "home_enclave": 2,
        "strana_enclave": 14,
        "advantage_name": "Jaguar Anger",
        "advantage_desc": "+20% AF to all trinaries and warships when attacking.",
        "disadvantage_name": "Oppressed Caste",
        "disadvantage_desc": "Lower caste upgrades cost +15 c-bills; -1 to lower caste morale rolls.",
        "spec_mil": {"name": "War Leader", "desc": "+10% CF & +1 initiative roll."},
        "spec_non_mil": {"name": "Overseer", "desc": "+10% enclave morale & +10 growth pts."},
        "doctrine": "crusader_berserker",
        "motto": "Mercy is the refuge of the weak.",
    },
    "Snow Raven": {
        "id": "Snow Raven",
        "color": "#455A75",
        "home_planet": "Circe",
        "home_enclave": 3,
        "strana_enclave": 15,
        "advantage_name": "Warship Expert",
        "advantage_desc": "Warships cost -20% c-bills and gain +10% CF in combat.",
        "disadvantage_name": "Space Focus",
        "disadvantage_desc": "Ground trinaries (except ARW/OARW) cost +20% c-bills.",
        "spec_mil": {"name": "Legendary Captain", "desc": "+10% CF & -5% damage taken on Warship."},
        "spec_non_mil": {"name": "Shipwright", "desc": "-2 HM & -1 turn on ship builds; RE starting crews."},
        "doctrine": "naval_hegemon",
        "motto": "Who commands the void commands the worlds below.",
    },
    "Star Adder": {
        "id": "Star Adder",
        "color": "#8D7F43",
        "home_planet": "Arcadia",
        "home_enclave": 3,
        "strana_enclave": 16,
        "advantage_name": "Cooperative Society",
        "advantage_desc": "+1 lower caste morale roll & +10% enclave morale rolls.",
        "disadvantage_name": "Scorned Clan",
        "disadvantage_desc": "-20% on coordinated character actions with other Clans.",
        "spec_mil": {"name": "Adjutant", "desc": "+10% terrain effects & -5% damage taken."},
        "spec_non_mil": {"name": "Explorer", "desc": "New colonies start at 25 growth pts (lvl 2) & +10 growth/turn."},
        "doctrine": "grand_strategist",
        "motto": "Patience, logistics, and overwhelming execution.",
    },
    "Steel Viper": {
        "id": "Steel Viper",
        "color": "#4F7942",
        "home_planet": "Arcadia",
        "home_enclave": 4,
        "strana_enclave": 17,
        "advantage_name": "Viper's Might",
        "advantage_desc": "+10% CF vs equal might; +20% CF vs greater might.",
        "disadvantage_name": "Complacency",
        "disadvantage_desc": "-20% CF when Steel Viper holds greater might than its foe.",
        "spec_mil": {"name": "Boa Leader", "desc": "+15% CF if 50%+ Heavy/Assault mechs in Cluster."},
        "spec_non_mil": {"name": "Expert Trainer", "desc": "New clusters start RE (2 XP); +25% recruits."},
        "doctrine": "purist_challenger",
        "motto": "Strike down the mighty to prove purity.",
    },
    "Widowmaker": {
        "id": "Widowmaker",
        "color": "#8F3939",
        "home_planet": "Dagda",
        "home_enclave": 4,
        "strana_enclave": 18,
        "advantage_name": "Widowmaker's Fury",
        "advantage_desc": "+10% AF to all units when attacking.",
        "disadvantage_name": "Widowmaker's Woe",
        "disadvantage_desc": "-10% DF penalty when defending.",
        "spec_mil": {"name": "Offensive Genius", "desc": "+10% AF & +2 initiative."},
        "spec_non_mil": {"name": "Lower Caste Leader", "desc": "+5 colonization, +5 growth, +5 c-bills/lvl."},
        "doctrine": "aggressive_duelist",
        "motto": "Leave no foe standing to strike back.",
    },
    "Wolf": {
        "id": "Wolf",
        "color": "#A89974",
        "home_planet": "Eden",
        "home_enclave": 3,
        "strana_enclave": 19,
        "advantage_name": "Wolf Tactics",
        "advantage_desc": "+20% DF to all units when defending.",
        "disadvantage_name": "Kerensky Legacy",
        "disadvantage_desc": "Must stay in top 5 Honour or suffer -6 Warrior Caste morale.",
        "spec_mil": {"name": "Pack Leader", "desc": "+10% CF & +5% to negative terrain modifiers."},
        "spec_non_mil": {"name": "Clan Visionary", "desc": "+5 c-bills/lvl & +20% enclave status."},
        "doctrine": "warden_legacy",
        "motto": "By Kerensky's blood, we guard the Way.",
    },
}

CLAN_LIST = list(CLANS.keys())

# ---------------------------------------------------------------------------
# Section 2.1: Starting Relationships
# ---------------------------------------------------------------------------
STARTING_RELATIONSHIPS = [
    ("Blood Spirit", "Burrock", "Blood Feud", -35),
    ("Blood Spirit", "Mongoose", "Blood Feud", -35),
    ("Burrock", "Fire Mandrill", "Hostile", -20),
    ("Burrock", "Goliath Scorpion", "Hostile", -18),
    ("Coyote", "Jade Falcon", "Hostile", -18),
    ("Goliath Scorpion", "Jade Falcon", "Hostile", -20),
    ("Jade Falcon", "Wolf", "Hostile", -25),
    ("Mongoose", "Snow Raven", "Hostile", -20),
    ("Nova Cat", "Smoke Jaguar", "Hostile", -25),
    ("Star Adder", "Steel Viper", "Hostile", -20),
    ("Widowmaker", "Wolf", "Hostile", -22),
    ("Coyote", "Sea Fox", "Friendly", 24),
    ("Fire Mandrill", "Blood Spirit", "Friendly", 22),
    ("Fire Mandrill", "Sea Fox", "Friendly", 22),
    ("Nova Cat", "Sea Fox", "Friendly", 22),
    ("Coyote", "Wolf", "Allied", 42),
    ("Wolf", "Goliath Scorpion", "Allied", 42),
]

# ---------------------------------------------------------------------------
# Section 5.1: Terrains & Resources
# ---------------------------------------------------------------------------
TERRAINS: Dict[str, Dict[str, Any]] = {
    "Coast": {"max_pop": 12, "growth": 20, "resources": ["Gas", "Meat", "Fruit & Vegetables"]},
    "Desert": {"max_pop": 4, "growth": 5, "resources": ["Industrial Chemicals", "Gas", "Gemstones"]},
    "Forest": {"max_pop": 6, "growth": 15, "resources": ["Fibre", "Meat", "Industrial Chemicals"]},
    "Forested Mountain": {"max_pop": 6, "growth": 15, "resources": ["Minerals", "Gemstones", "Fibre"]},
    "Ice Field": {"max_pop": 2, "growth": 0, "resources": ["Industrial Chemicals", "Gas", "Gemstones"]},
    "Jungle": {"max_pop": 6, "growth": 15, "resources": ["Gemstones", "Fibre", "Fruit & Vegetables"]},
    "Marsh": {"max_pop": 6, "growth": 5, "resources": ["Gas", "Grain", "Fibre"]},
    "Mountain": {"max_pop": 6, "growth": 10, "resources": ["Minerals", "Gemstones", "Meat"]},
    "Plains": {"max_pop": 12, "growth": 20, "resources": ["Fruit & Vegetables", "Meat", "Grain"]},
    "Steppes": {"max_pop": 8, "growth": 15, "resources": ["Minerals", "Grain", "Meat"]},
    "Tundra": {"max_pop": 2, "growth": 5, "resources": ["Minerals", "Industrial Chemicals", "Gas"]},
}

RAW_RESOURCES: Dict[str, Dict[str, Any]] = {
    "Industrial Chemicals": {"id": 1, "structure": "Refinery", "rare": False},
    "Minerals": {"id": 2, "structure": "Mine", "rare": False},
    "Gas": {"id": 3, "structure": "Refinery", "rare": False},
    "Gemstones": {"id": 4, "structure": "Mine", "rare": False},
    "Light Metals": {"id": 5, "structure": "Mine", "rare": True},
    "Radioactive Materials": {"id": 6, "structure": "Mine", "rare": True},
    "Rare Gases": {"id": 7, "structure": "Refinery", "rare": True},
    "Rare Minerals": {"id": 8, "structure": "Mine", "rare": True},
    "Fibre": {"id": 9, "structure": "Mill", "rare": False},
    "Grain": {"id": 10, "structure": "Mill", "rare": False},
    "Fruit & Vegetables": {"id": 11, "structure": "Farm", "rare": False},
    "Meat": {"id": 12, "structure": "Farm", "rare": False},
    "Exotic Foods": {"id": 13, "structure": "Farm", "rare": True},
}

RESOURCE_QUALITY_YIELD = {"Poor": 2, "Minor": 4, "Normal": 6, "Major": 10}
INDUSTRIAL_MATERIALS = ["Consumer", "Construction", "Heavy Industrial", "Light Industrial"]

# Section 5.7.1.2 recipes (simplified key sets supporting gas or industrial chemicals)
MATERIAL_RECIPES: Dict[str, Dict[str, Any]] = {
    "Construction": {"Minerals": 2, "Fibre": 2, "Gas_or_Chem": 2},
    "Heavy Industrial": {"Minerals": 3, "Gemstones": 3, "Gas_or_Chem": 3},
    "Light Industrial": {"Minerals": 2, "Gemstones": 2, "Gas_or_Chem": 2},
    "Consumer": {"Food_Two_Groups": 5, "Gas": 5},
}

TAX_LEVELS = {
    "Lowest": {"cbills_per_lvl": -4, "morale_mod": 50},
    "Low": {"cbills_per_lvl": -2, "morale_mod": 25},
    "Normal": {"cbills_per_lvl": 0, "morale_mod": 0},
    "Moderate": {"cbills_per_lvl": 2, "morale_mod": -25},
    "High": {"cbills_per_lvl": 4, "morale_mod": -50},
}

# Section 5.5 growth thresholds
GROWTH_THRESHOLDS = [
    0, 1, 25, 75, 150, 250, 375, 525, 700, 900, 1150, 1450, 1800, 2200,
    2650, 3150, 3700, 4300, 4950, 5650, 6400, 7200, 8050, 8950, 9900, 10900, 11950
]

# ---------------------------------------------------------------------------
# Section 4.0: Castes
# ---------------------------------------------------------------------------
WARRIOR_SUBCASTES = ["Mechwarrior", "Pilot", "Elemental", "Infantry/Armour", "Naval"]
LOWER_CASTES = ["Scientific", "Merchant", "Labourer", "Technician"]
ALL_CASTES = ["Warrior", "Scientific", "Merchant", "Labourer", "Technician"]
CASTE_UPGRADE_COSTS = {1: 30, 2: 45, 3: 60, 4: 75}
CASTE_MORALE_LEVELS = ["Open Revolt", "Disloyal", "Angry", "Discontent", "Neutral", "Content", "Happy", "Loyal"]
ENCLAVE_MORALE_LEVELS = ["Hostile", "Unhappy", "Normal", "Happy", "Loyal"]

# ---------------------------------------------------------------------------
# Section 3.4: Character Advantages & Disadvantages
# ---------------------------------------------------------------------------
CHAR_ADVANTAGES = [
    {"id": "Flexible", "desc": "Khan can select another warrior type"},
    {"id": "Tactician", "desc": "+1 battle initiative in ground combat"},
    {"id": "Connected", "desc": "General intelligence on another Clan"},
    {"id": "Organizer", "desc": "+1 free jumpship factor at setup"},
    {"id": "Scientist", "desc": "+5 R&D pts each turn"},
    {"id": "Manager", "desc": "+5 growth pts each enclave"},
    {"id": "Merchant", "desc": "+5 economic rating per enclave"},
    {"id": "Socialist", "desc": "+1 max pop at Clan HQ enclave"},
    {"id": "Defensive", "desc": "-5% damage taken in duels"},
    {"id": "Aggressive", "desc": "+5% damage dealt in duels"},
    {"id": "Capitalist", "desc": "+2 c-bills income per enclave"},
    {"id": "Hero", "desc": "Recruiting characters costs -25% c-bills"},
    {"id": "Master of Spies", "desc": "+10 Political pts per turn"},
    {"id": "Naval Master", "desc": "+5% CF & +1 init on warship/naval star"},
    {"id": "Open Minded", "desc": "+1 trade route at Clan HQ"},
    {"id": "Non-Traditionalist", "desc": "Caste upgrades cost -5 c-bills"},
    {"id": "Diplomatic", "desc": "+10% coordinated action rolls"},
    {"id": "Salvager", "desc": "+33% chance salvaging new tech"},
]

CHAR_DISADVANTAGES = [
    {"id": "Unimaginative", "desc": "-1 battle initiative in ground combat"},
    {"id": "Poor Organizer", "desc": "-1 jumpship factor at setup"},
    {"id": "Anti Science", "desc": "-5 R&D pts each turn"},
    {"id": "Poor Manager", "desc": "-5 growth pts per enclave"},
    {"id": "Poor Merchant", "desc": "-5 economic rating per enclave"},
    {"id": "Close Minded", "desc": "-1 trade route at Clan HQ"},
    {"id": "Non-Socialist", "desc": "-1 max pop at Clan HQ enclave"},
    {"id": "Risk Taker", "desc": "+5% damage taken in duels"},
    {"id": "Faint Hearted", "desc": "-5% damage dealt in duels"},
    {"id": "Communist", "desc": "-2 c-bills income per enclave"},
    {"id": "Infamous", "desc": "Recruiting characters costs +25% c-bills"},
    {"id": "Honour Bound", "desc": "-10 Political pts per turn"},
    {"id": "Ground Lubber", "desc": "-5% CF & -1 init on warship/naval star"},
    {"id": "Traditionalist", "desc": "Caste upgrades cost +5 c-bills"},
    {"id": "Non-Diplomatic", "desc": "-10% coordinated action rolls"},
    {"id": "Aged", "desc": "10% chance of dying each turn of old age"},
    {"id": "Bad Salvager", "desc": "-33% chance salvaging new tech"},
]

WARRIOR_TYPES = ["Mechwarrior", "Pilot", "Infantry/Armour", "Naval", "Elemental"]

# Section 3.3.1: Level progression
LEVEL_XP_REQ = {1: 0, 2: 5, 3: 10, 4: 15, 5: 20, 6: 25, 7: 30, 8: 35, 9: 40, 10: 50, 11: 60, 12: 70, 13: 80}
LEVEL_CF_BONUS = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 6: 5, 7: 10, 8: 10, 9: 10, 10: 15}
PURE_MIL_RANKS = {
    "Clan Ristar": {"cost": 15, "start_lvl": 1, "might": 0.5, "branch": "ground", "bonus": "+5% CF non-aero trinary"},
    "Fighter Ace": {"cost": 15, "start_lvl": 1, "might": 0.5, "branch": "aero", "bonus": "+5% CF aero trinary"},
    "Excellent Star Colonel": {"cost": 25, "start_lvl": 3, "might": 1.0, "branch": "ground", "bonus": "+5% CF cluster"},
    "Star Commodore": {"cost": 25, "start_lvl": 3, "might": 1.0, "branch": "naval", "bonus": "+1 crew tier warship"},
    "Great Galaxy Commander": {"cost": 35, "start_lvl": 5, "might": 2.0, "branch": "ground", "bonus": "+5% CF galaxy"},
    "Star Admiral": {"cost": 35, "start_lvl": 5, "might": 2.0, "branch": "naval", "bonus": "+5% CF naval star & +1 tier"},
    "saKhan": {"cost": 0, "start_lvl": 7, "might": 3.0, "branch": "any", "bonus": "Applies level bonus to command"},
    "Khan": {"cost": 0, "start_lvl": 10, "might": 4.0, "branch": "any", "bonus": "Applies level bonus to command"},
}

# ---------------------------------------------------------------------------
# Section 8.2, 8.3 & 8.3.1: Combat Units
# ---------------------------------------------------------------------------
TRINARY_TYPES: Dict[str, Dict[str, Any]] = {
    "SAM": {"name": "Star League Assault Mech", "time": 2, "cost": 21, "lim": 3, "recruits": 2, "cf": 17, "might": 8.0, "cat": "mech", "omni": False, "weight": "assault", "tech": "20.3.4"},
    "SHM": {"name": "Star League Heavy Mech", "time": 2, "cost": 18, "lim": 3, "recruits": 2, "cf": 15, "might": 7.0, "cat": "mech", "omni": False, "weight": "heavy", "tech": "20.3.3"},
    "SMM": {"name": "Star League Medium Mech", "time": 2, "cost": 16, "lim": 3, "recruits": 2, "cf": 13, "might": 6.0, "cat": "mech", "omni": False, "weight": "medium", "tech": "20.3.2"},
    "SLM": {"name": "Star League Light Mech", "time": 1, "cost": 13, "lim": 2, "recruits": 2, "cf": 11, "might": 5.0, "cat": "mech", "omni": False, "weight": "light", "tech": "20.3.1"},
    "ARW": {"name": "Star League Aerowing", "time": 1, "cost": 22, "lim": 2, "recruits": 2, "cf": 14, "might": 6.0, "cat": "aero", "omni": False, "weight": "aero", "tech": "20.3.5"},
    "ARM": {"name": "Star League Armour", "time": 1, "cost": 10, "lim": 2, "recruits": 4, "cf": 8, "might": 4.0, "cat": "armour", "omni": False, "weight": "armour", "tech": "20.3.6"},
    "INF": {"name": "Infantry", "time": 1, "cost": 5, "lim": 1, "recruits": 6, "cf": 4, "might": 2.0, "cat": "infantry", "omni": False, "weight": "infantry", "tech": "20.2.3"},
    "JINF": {"name": "Jump Infantry", "time": 1, "cost": 8, "lim": 1, "recruits": 6, "cf": 5, "might": 2.5, "cat": "infantry", "omni": False, "weight": "infantry", "tech": "20.2.3"},
    "OAM": {"name": "Omni Assault Mech", "time": 2, "cost": 25, "lim": 3, "recruits": 2, "cf": 19, "might": 9.0, "cat": "mech", "omni": True, "weight": "assault", "tech": "20.4.4"},
    "OHM": {"name": "Omni Heavy Mech", "time": 2, "cost": 22, "lim": 3, "recruits": 2, "cf": 17, "might": 8.0, "cat": "mech", "omni": True, "weight": "heavy", "tech": "20.4.3"},
    "OMM": {"name": "Omni Medium Mech", "time": 2, "cost": 19, "lim": 3, "recruits": 2, "cf": 15, "might": 7.0, "cat": "mech", "omni": True, "weight": "medium", "tech": "20.4.2"},
    "OLM": {"name": "Omni Light Mech", "time": 1, "cost": 17, "lim": 2, "recruits": 2, "cf": 13, "might": 6.0, "cat": "mech", "omni": True, "weight": "light", "tech": "20.4.1"},
    "OARW": {"name": "Omni Aerowing", "time": 1, "cost": 25, "lim": 2, "recruits": 2, "cf": 17, "might": 7.0, "cat": "aero", "omni": True, "weight": "aero", "tech": "20.4.5"},
    "OARM": {"name": "Omni Armour", "time": 1, "cost": 15, "lim": 2, "recruits": 4, "cf": 11, "might": 5.0, "cat": "armour", "omni": True, "weight": "armour", "tech": "20.4.6"},
    "ELE": {"name": "Elemental", "time": 1, "cost": 13, "lim": 2, "recruits": 4, "cf": 7, "might": 3.0, "cat": "elemental", "omni": False, "weight": "elemental", "tech": "20.5"},
    "GNO": {"name": "Gnome", "time": 1, "cost": 18, "lim": 2, "recruits": 4, "cf": 8, "might": 3.5, "cat": "elemental", "omni": False, "weight": "elemental", "tech": "20.5.2"},
    "PRO": {"name": "Protomech", "time": 1, "cost": 18, "lim": 3, "recruits": 4, "cf": 9, "might": 4.0, "cat": "elemental", "omni": False, "weight": "elemental", "tech": "20.5.3"},
    "SNO-A": {"name": "Supernova Assault", "time": 3, "cost": 38, "lim": 5, "recruits": 6, "cf": 26, "might": 12.0, "cat": "mech", "omni": True, "weight": "assault", "tech": "20.5.4"},
    "SNO-H": {"name": "Supernova Heavy", "time": 3, "cost": 35, "lim": 5, "recruits": 6, "cf": 24, "might": 11.0, "cat": "mech", "omni": True, "weight": "heavy", "tech": "20.5.4"},
    "SNO-M": {"name": "Supernova Medium", "time": 3, "cost": 32, "lim": 5, "recruits": 6, "cf": 22, "might": 10.0, "cat": "mech", "omni": True, "weight": "medium", "tech": "20.5.4"},
    "SNO-L": {"name": "Supernova Light", "time": 3, "cost": 30, "lim": 5, "recruits": 6, "cf": 20, "might": 9.0, "cat": "mech", "omni": True, "weight": "light", "tech": "20.5.4"},
}

OMNI_CONFIGS = {
    "A": {"af_bonus": 15, "df_bonus": 5, "label": "Attack (+15% AF / +5% DF)"},
    "C": {"af_bonus": 10, "df_bonus": 10, "label": "Balanced (+10% AF / +10% DF)"},
    "D": {"af_bonus": 5, "df_bonus": 15, "label": "Defence (+5% AF / +15% DF)"},
}

NAVAL_TYPES: Dict[str, Dict[str, Any]] = {
    "Dropship": {"type": "Assault / Transport", "time": 2, "cost": 5, "hm": 3, "recruits": 1, "cf": 0.5, "cag": 1, "collars": 1, "might": 2.0, "adv": False},
    "Jumpship": {"type": "Transport", "time": 3, "cost": 8, "hm": 4, "recruits": 2, "cf": 0.0, "cag": 0, "collars": 5, "might": 5.0, "adv": False},
    "Bug-Eye": {"type": "Reconnaissance", "time": 3, "cost": 4, "hm": 4, "recruits": 2, "cf": 0.0, "cag": 0, "collars": 0, "might": 2.0, "adv": False},
    "Vincent MK42": {"type": "Corvette", "time": 3, "cost": 7, "hm": 5, "recruits": 2, "cf": 5.0, "cag": 2, "collars": 0, "might": 3.5, "adv": False},
    "Carrack": {"type": "Military Transport", "time": 3, "cost": 9, "hm": 5, "recruits": 2, "cf": 8.0, "cag": 0, "collars": 2, "might": 6.3, "adv": False},
    "Essex": {"type": "Destroyer", "time": 4, "cost": 12, "hm": 6, "recruits": 3, "cf": 10.0, "cag": 1, "collars": 0, "might": 9.7, "adv": False},
    "Lola III": {"type": "Destroyer", "time": 4, "cost": 13, "hm": 6, "recruits": 3, "cf": 10.0, "cag": 2, "collars": 0, "might": 9.9, "adv": False},
    "Whirlwind": {"type": "Destroyer", "time": 4, "cost": 16, "hm": 6, "recruits": 2, "cf": 12.0, "cag": 2, "collars": 0, "might": 13.0, "adv": False},
    "Congress": {"type": "Frigate", "time": 4, "cost": 18, "hm": 6, "recruits": 3, "cf": 12.0, "cag": 3, "collars": 2, "might": 13.2, "adv": False},
    "Sovetskii Soyuz": {"type": "Heavy Cruiser", "time": 5, "cost": 24, "hm": 7, "recruits": 4, "cf": 15.0, "cag": 4, "collars": 5, "might": 16.6, "adv": False},
    "Volga": {"type": "Military Transport", "time": 5, "cost": 26, "hm": 7, "recruits": 4, "cf": 16.0, "cag": 4, "collars": 4, "might": 19.7, "adv": False},
    "Potemkin": {"type": "Troop Cruiser", "time": 6, "cost": 40, "hm": 9, "recruits": 5, "cf": 20.0, "cag": 0, "collars": 25, "might": 25.3, "adv": False},
    "Cameron": {"type": "Battle Cruiser", "time": 5, "cost": 31, "hm": 7, "recruits": 4, "cf": 21.0, "cag": 4, "collars": 2, "might": 26.0, "adv": False},
    "Aegis": {"type": "Heavy Cruiser", "time": 6, "cost": 35, "hm": 8, "recruits": 4, "cf": 22.0, "cag": 4, "collars": 4, "might": 29.2, "adv": False},
    "Black Lion": {"type": "Battle Cruiser", "time": 6, "cost": 42, "hm": 8, "recruits": 4, "cf": 26.0, "cag": 4, "collars": 4, "might": 35.5, "adv": False},
    "Texas": {"type": "Battleship", "time": 6, "cost": 49, "hm": 9, "recruits": 9, "cf": 32.0, "cag": 8, "collars": 6, "might": 39.5, "adv": False},
    "McKenna": {"type": "Battleship", "time": 6, "cost": 53, "hm": 10, "recruits": 8, "cf": 35.0, "cag": 10, "collars": 6, "might": 43.0, "adv": False},
    "Fredesa": {"type": "Corvette/Raider", "time": 3, "cost": 12, "hm": 5, "recruits": 2, "cf": 2.0, "cag": 4, "collars": 1, "might": 7.1, "adv": True},
    "York": {"type": "Destroyer/Carrier", "time": 5, "cost": 26, "hm": 7, "recruits": 4, "cf": 5.0, "cag": 10, "collars": 2, "might": 17.7, "adv": True},
    "Liberator": {"type": "Cruiser", "time": 6, "cost": 34, "hm": 8, "recruits": 6, "cf": 8.0, "cag": 6, "collars": 6, "might": 26.4, "adv": True},
    "Leviathan": {"type": "Heavy Transport", "time": 6, "cost": 45, "hm": 10, "recruits": 13, "cf": 10.0, "cag": 10, "collars": 8, "might": 33.5, "adv": True},
    "Conqueror": {"type": "Battle Cruiser/Carrier", "time": 6, "cost": 52, "hm": 8, "recruits": 5, "cf": 11.0, "cag": 20, "collars": 4, "might": 38.6, "adv": True},
    "Nightlord": {"type": "Battleship", "time": 6, "cost": 51, "hm": 10, "recruits": 16, "cf": 14.0, "cag": 4, "collars": 20, "might": 45.0, "adv": True},
    "Leviathan II": {"type": "Dreadnaught/Carrier", "time": 12, "cost": 165, "hm": 30, "recruits": 20, "cf": 37.0, "cag": 60, "collars": 8, "might": 128.5, "adv": True},
}

CREW_LEVELS = {
    "GR": {"name": "Green", "xp": 0, "cf_mod": -5, "might_mod": -5, "morale": 25},
    "RE": {"name": "Regular", "xp": 2, "cf_mod": 0, "might_mod": 0, "morale": 15},
    "VE": {"name": "Veteran", "xp": 5, "cf_mod": 5, "might_mod": 5, "morale": 7},
    "EL": {"name": "Elite", "xp": 9, "cf_mod": 10, "might_mod": 10, "morale": 5},
    "SU": {"name": "Supreme", "xp": 14, "cf_mod": 15, "might_mod": 15, "morale": 2},
}

# ---------------------------------------------------------------------------
# Section 7.0: Structures (Basic & Advanced)
# ---------------------------------------------------------------------------
STRUCTURES: Dict[str, Dict[str, Any]] = {
    "Clan HQ": {"time": 0, "cost": 0, "cm": 0, "hm": 0, "might": 8, "basic": True, "counts_limit": False, "er": 2, "rd": 10, "growth": 10, "col": 5, "pol": 10, "morale": 10, "routes": 1},
    "Enclave HQ": {"time": 2, "cost": 25, "cm": 5, "hm": 0, "might": 5, "basic": True, "counts_limit": True, "er": 1, "growth": 10, "pol": 5, "morale": 5, "max_pop": 1},
    "Factory": {"time": 2, "cost": 20, "cm": 6, "hm": 0, "might": 4, "basic": True, "counts_limit": True, "er": 2, "col": 5, "slots": 3},
    "Adv. Factory": {"time": 3, "cost": 30, "cm": 9, "hm": 0, "might": 6, "basic": False, "counts_limit": True, "er": 4, "col": 20, "slots": 6, "req_tech": "2.2"},
    "Mega Factory": {"time": 3, "cost": 50, "cm": 12, "hm": 0, "might": 10, "basic": False, "counts_limit": True, "er": 8, "col": 25, "slots": 99, "req_tech": "2.2.1"},
    "Laboratory": {"time": 2, "cost": 20, "cm": 6, "hm": 0, "might": 4, "basic": True, "counts_limit": True, "er": 2, "rd": 20},
    "Adv. Laboratory": {"time": 3, "cost": 30, "cm": 9, "hm": 0, "might": 6, "basic": False, "counts_limit": True, "er": 4, "rd": 30, "req_tech": "4.4.1"},
    "Industrial Complex": {"time": 2, "cost": 30, "cm": 6, "hm": 0, "might": 6, "basic": True, "counts_limit": True, "er": 5},
    "Shipyard": {"time": 3, "cost": 30, "cm": 6, "hm": 1, "might": 6, "basic": True, "counts_limit": True, "er": 2, "col": 5, "slots": 2},
    "Adv. Shipyard": {"time": 3, "cost": 30, "cm": 9, "hm": 2, "might": 6, "basic": False, "counts_limit": True, "er": 4, "col": 20, "slots": 6, "req_tech": "7.6"},
    "Agrodome": {"time": 2, "cost": 20, "cm": 6, "hm": 0, "might": 5, "basic": True, "counts_limit": True, "er": 2, "growth": 10, "col": 10},
    "Adv. Agrodome": {"time": 3, "cost": 40, "cm": 9, "hm": 0, "might": 8, "basic": False, "counts_limit": True, "er": 6, "growth": 25, "col": 20, "req_tech": "3.4"},
    "Market, Small": {"time": 2, "cost": 20, "cm": 4, "hm": 0, "might": 4, "basic": True, "counts_limit": True, "er": 2, "routes": 2},
    "Market, Medium": {"time": 3, "cost": 30, "cm": 5, "hm": 0, "might": 6, "basic": True, "counts_limit": True, "er": 4, "routes": 3},
    "Market, Large": {"time": 3, "cost": 30, "cm": 6, "hm": 0, "might": 6, "basic": False, "counts_limit": True, "er": 6, "routes": 4, "req_tech": "5.4.1"},
    "Media Centre": {"time": 2, "cost": 20, "cm": 6, "hm": 0, "might": 4, "basic": True, "counts_limit": True, "er": 2, "morale": 10, "pol": 5},
    "Adv. Media Centre": {"time": 3, "cost": 30, "cm": 9, "hm": 0, "might": 6, "basic": False, "counts_limit": True, "er": 4, "morale": 20, "pol": 10, "req_tech": "1.3"},
    "Farm": {"time": 1, "cost": 15, "cm": 1, "hm": 0, "might": 3, "basic": True, "counts_limit": True, "er": 1},
    "Mill": {"time": 1, "cost": 15, "cm": 1, "hm": 0, "might": 3, "basic": True, "counts_limit": True, "er": 1},
    "Mine": {"time": 1, "cost": 15, "cm": 1, "hm": 0, "might": 3, "basic": True, "counts_limit": True, "er": 1},
    "Refinery": {"time": 1, "cost": 15, "cm": 1, "hm": 0, "might": 3, "basic": True, "counts_limit": True, "er": 1},
    "Clan Depot": {"time": 3, "cost": 30, "cm": 4, "hm": 0, "might": 6, "basic": True, "counts_limit": True},
    "Military Outpost": {"time": 3, "cost": 30, "cm": 4, "hm": 0, "might": 0, "basic": True, "counts_limit": False},
    "Recharge Station": {"time": 3, "cost": 30, "cm": 4, "hm": 0, "might": 6, "basic": True, "counts_limit": False},
    "Scientific Outpost": {"time": 3, "cost": 30, "cm": 4, "hm": 0, "might": 6, "basic": False, "counts_limit": False, "rd": 10, "er": 1},
    "Military Academy": {"time": 3, "cost": 40, "cm": 6, "hm": 0, "might": 8, "basic": False, "counts_limit": True, "req_tech": "20.1"},
    "Genetic Repository": {"time": 4, "cost": 50, "cm": 6, "hm": 0, "might": 10, "basic": False, "counts_limit": True, "rd": 20, "er": 4, "req_tech": "27.0"},
    "Ground Defence Installation": {"time": 2, "cost": 30, "cm": 3, "hm": 0, "might": 5, "basic": False, "counts_limit": False, "mil_might": True, "req_tech": "26.1"},
    "Adv. Ground Def. Installation": {"time": 4, "cost": 50, "cm": 6, "hm": 0, "might": 10, "basic": False, "counts_limit": False, "mil_might": True, "req_tech": "26.1.1"},
    "Orbital Defence Satellites": {"time": 2, "cost": 30, "cm": 0, "hm": 3, "might": 5, "basic": False, "counts_limit": False, "mil_might": True, "req_tech": "26.2"},
    "Orbital Defence Grid": {"time": 4, "cost": 50, "cm": 0, "hm": 6, "might": 10, "basic": False, "counts_limit": False, "mil_might": True, "req_tech": "26.2.1"},
    "Orbital Space Station": {"time": 8, "cost": 80, "cm": 0, "hm": 12, "might": 14, "basic": False, "counts_limit": False, "er": 10, "routes": 2, "growth": 10, "col": 10, "req_tech": "26.3"},
}

# ---------------------------------------------------------------------------
# Appendices 1 & 2: R&D Tech Trees
# ---------------------------------------------------------------------------
STARTING_NON_MIL_TECHS = ["1.0", "2.0", "3.0", "4.0", "5.0", "6.0", "7.0"]
STARTING_MIL_TECHS = [
    "20.0", "20.2", "20.2.1", "20.2.2", "20.2.3",
    "20.3", "20.3.1", "20.3.2", "20.3.3", "20.3.4", "20.3.5", "20.3.6",
    "21.0", "23.0", "24.0", "26.0"
]

TECH_TREE: List[Dict[str, Any]] = [
    # Non-Military
    {"id": "1.1", "name": "Holographic Systems", "cat": "Non-Military", "root": False, "prereqs": ["1.0"], "desc": "Media Centres grant +10 enclave morale."},
    {"id": "1.2", "name": "Inter-business Networking", "cat": "Non-Military", "root": False, "prereqs": ["1.0"], "desc": "Media Centres grant +10 growth pts."},
    {"id": "1.3", "name": "Centralised Media Centers", "cat": "Non-Military", "root": False, "prereqs": ["1.0"], "desc": "Unlocks Adv. Media Centres."},
    {"id": "1.3.3", "name": "Holotank Projected Battlefield", "cat": "Non-Military", "root": False, "prereqs": ["1.3", "4.4"], "desc": "Leading character gains +2 GT or +2 ST in combat."},
    {"id": "2.1", "name": "High Tech Alloys", "cat": "Non-Military", "root": False, "prereqs": ["2.0"], "desc": "Factories grant +2 c-bills/pop level."},
    {"id": "2.2", "name": "Automated Systems", "cat": "Non-Military", "root": False, "prereqs": ["2.0"], "desc": "Unlocks Adv. Factories."},
    {"id": "2.2.1", "name": "Robotics", "cat": "Non-Military", "root": False, "prereqs": ["2.2"], "desc": "Unlocks Mega Factories."},
    {"id": "2.2.2", "name": "Quantum Energies", "cat": "Non-Military", "root": False, "prereqs": ["2.2"], "desc": "New constructions require -1 material (min 1)."},
    {"id": "3.1", "name": "Weather Predictions", "cat": "Non-Military", "root": False, "prereqs": ["3.0"], "desc": "Agrodomes grant +20 colonization pts."},
    {"id": "3.3", "name": "Soil Rejuvenation", "cat": "Non-Military", "root": False, "prereqs": ["3.0"], "desc": "Agrodomes grant +10 growth pts."},
    {"id": "3.4", "name": "Climate Control", "cat": "Non-Military", "root": False, "prereqs": ["3.0"], "desc": "Unlocks Adv. Agrodomes."},
    {"id": "4.1", "name": "Advanced Medicines", "cat": "Non-Military", "root": False, "prereqs": ["4.0"], "desc": "Laboratories grant +10 growth pts."},
    {"id": "4.3", "name": "Phase Shifting", "cat": "Non-Military", "root": False, "prereqs": ["4.0"], "desc": "Laboratories grant +25 political pts."},
    {"id": "4.4", "name": "Quantum Computers", "cat": "Non-Military", "root": False, "prereqs": ["4.0"], "desc": "Laboratories grant +15 R&D pts."},
    {"id": "4.4.1", "name": "Advanced Science", "cat": "Non-Military", "root": False, "prereqs": ["4.4"], "desc": "Unlocks Adv. Laboratories (2 research tracks)."},
    {"id": "5.1", "name": "Secure Banking", "cat": "Non-Military", "root": False, "prereqs": ["5.0"], "desc": "Trade routes earn +5 c-bills."},
    {"id": "5.2", "name": "Supply More-Demand More", "cat": "Non-Military", "root": False, "prereqs": ["5.0"], "desc": "Markets support +2 extra trade routes."},
    {"id": "5.3", "name": "Social Networking", "cat": "Non-Military", "root": False, "prereqs": ["5.0"], "desc": "Markets grant +15 R&D pts."},
    {"id": "5.4", "name": "Financial Indexes", "cat": "Non-Military", "root": False, "prereqs": ["5.0"], "desc": "Markets grant +2 c-bills/pop level."},
    {"id": "5.4.1", "name": "Consumer Demand Predictions", "cat": "Non-Military", "root": False, "prereqs": ["5.4"], "desc": "Unlocks Large Markets."},
    {"id": "6.1", "name": "Advanced Mining", "cat": "Non-Military", "root": False, "prereqs": ["6.0"], "desc": "Mines extract +1 resource/turn."},
    {"id": "7.1", "name": "Advanced Cargo Holds", "cat": "Non-Military", "root": False, "prereqs": ["7.0"], "desc": "Dropships carry +2 resources / +1 material."},
    {"id": "7.2", "name": "Advanced Mech Cradles", "cat": "Non-Military", "root": False, "prereqs": ["7.0"], "desc": "Dropships carry 2 trinaries instead of 1."},
    {"id": "7.4", "name": "Lithium Jump Batteries", "cat": "Non-Military", "root": False, "prereqs": ["7.0"], "desc": "Jump travel time halved (round up)."},
    {"id": "7.5", "name": "Additional Docking Collars", "cat": "Non-Military", "root": False, "prereqs": ["7.0"], "desc": "Jumpships carry 7 dropships (from 5)."},
    {"id": "7.6", "name": "Advanced Station Keeping", "cat": "Non-Military", "root": False, "prereqs": ["7.0"], "desc": "Unlocks Adv. Shipyards."},
    # Military
    {"id": "20.1", "name": "Military Schooling", "cat": "Military", "root": False, "prereqs": ["20.0"], "desc": "Unlocks Military Academy (RE starting crews)."},
    {"id": "20.4", "name": "Omni Technology", "cat": "Military", "root": False, "prereqs": ["2.1", "2.2", "4.4", "20.3", "20.6"], "desc": "Unlocks modular Omni unit engineering."},
    {"id": "20.4.1", "name": "Light OmniMech", "cat": "Military", "root": False, "prereqs": ["20.4"], "desc": "Unlocks OLM trinary."},
    {"id": "20.4.2", "name": "Medium OmniMech", "cat": "Military", "root": False, "prereqs": ["20.4"], "desc": "Unlocks OMM trinary."},
    {"id": "20.4.3", "name": "Heavy OmniMech", "cat": "Military", "root": False, "prereqs": ["20.4"], "desc": "Unlocks OHM trinary."},
    {"id": "20.4.4", "name": "Assault OmniMech", "cat": "Military", "root": False, "prereqs": ["20.4"], "desc": "Unlocks OAM trinary."},
    {"id": "20.4.5", "name": "Omni Aerowing", "cat": "Military", "root": False, "prereqs": ["20.4"], "desc": "Unlocks OARW trinary."},
    {"id": "20.4.6", "name": "Omni Armour", "cat": "Military", "root": False, "prereqs": ["20.4"], "desc": "Unlocks OARM trinary."},
    {"id": "20.5", "name": "Battle Armour Technology", "cat": "Military", "root": False, "prereqs": ["20.2"], "desc": "Unlocks Elemental (ELE) trinaries."},
    {"id": "20.6", "name": "Military Engineering Apps", "cat": "Military", "root": False, "prereqs": ["2.0", "20.0"], "desc": "Prerequisite for Omni & Advanced Warships."},
    {"id": "22.0", "name": "Military Recruitment", "cat": "Military", "root": True, "prereqs": [], "desc": "Root tech for recruitment cost reductions."},
    {"id": "23.1", "name": "Improved Lasers (ER, Pulse)", "cat": "Military", "root": False, "prereqs": ["23.0"], "desc": "+10% AF (or CAG on warships)."},
    {"id": "23.2", "name": "Improved Ballistics (Ultra, LBX)", "cat": "Military", "root": False, "prereqs": ["23.0"], "desc": "+10% AF (or CAG on warships)."},
    {"id": "23.3", "name": "Improved Missiles (Streak)", "cat": "Military", "root": False, "prereqs": ["23.0"], "desc": "+10% AF (or CAG on warships)."},
    {"id": "23.6", "name": "Improved Naval Lasers", "cat": "Military", "root": False, "prereqs": ["23.0"], "desc": "+10% AF on warships."},
    {"id": "24.1", "name": "Integrated Anti-Missile Sys", "cat": "Military", "root": False, "prereqs": ["24.0"], "desc": "+10% DF on units."},
    {"id": "24.2", "name": "Improved Armour (Endo, Ferro)", "cat": "Military", "root": False, "prereqs": ["24.0"], "desc": "+10% DF on units."},
    {"id": "24.4", "name": "Advanced Movement (MASC)", "cat": "Military", "root": False, "prereqs": ["24.0"], "desc": "+10% CF on mech & supernova trinaries."},
    {"id": "24.6", "name": "Integrated CASE", "cat": "Military", "root": False, "prereqs": ["24.0"], "desc": "-10% damage received."},
    {"id": "25.0", "name": "Pilot Research", "cat": "Military", "root": True, "prereqs": [], "desc": "Root tech for neurohelmets & targeting."},
    {"id": "25.2", "name": "Targeting Computers", "cat": "Military", "root": False, "prereqs": ["25.0"], "desc": "+10% AF & CAG."},
    {"id": "26.1", "name": "Ground Defence Technology", "cat": "Military", "root": False, "prereqs": ["26.0"], "desc": "Unlocks Ground Defence Installations (+15% DF)."},
    {"id": "26.2", "name": "Orbital Defence Research", "cat": "Military", "root": False, "prereqs": ["7.6", "26.0"], "desc": "Unlocks Orbital Defence Satellites (+15% DF)."},
    {"id": "26.3", "name": "Orbital Space Station", "cat": "Military", "root": False, "prereqs": ["26.0"], "desc": "Unlocks Orbital Space Stations."},
    {"id": "27.0", "name": "Eugenic Sciences", "cat": "Military", "root": True, "prereqs": ["4.4.1"], "desc": "Unlocks Genetic Repository & Trueborn lines."},
    {"id": "27.1", "name": "Mechwarrior Archetype", "cat": "Military", "root": False, "prereqs": ["27.0"], "desc": "Unlocks Trueborn Mechwarrior recruits (+10% CF, 2x XP)."},
    {"id": "27.2", "name": "Aerospace Archetype", "cat": "Military", "root": False, "prereqs": ["27.0"], "desc": "Unlocks Trueborn Aero recruits."},
    {"id": "27.3", "name": "Naval Archetype", "cat": "Military", "root": False, "prereqs": ["27.0"], "desc": "Unlocks Trueborn Naval recruits."},
]

# ---------------------------------------------------------------------------
# Section 15.1 / 15.2: Exact Odds Battle Chart (roll -1..8, cols -30..-9..+30)
# ---------------------------------------------------------------------------
BATTLE_COLS = [-30, -20, -10, 0, 10, 20, 30]
BATTLE_CHART: Dict[int, List[tuple]] = {
    -1: [(35, 15), (35, 15), (35, 15), (35, 15), (35, 15), (30, 15), (25, 15)],
    0:  [(35, 15), (35, 15), (35, 15), (30, 15), (30, 15), (25, 15), (20, 15)],
    1:  [(35, 15), (30, 15), (30, 15), (25, 15), (25, 15), (20, 15), (15, 15)],
    2:  [(30, 15), (30, 15), (25, 15), (20, 15), (20, 15), (15, 15), (15, 20)],
    3:  [(25, 15), (25, 15), (20, 15), (15, 15), (15, 15), (15, 20), (15, 25)],
    4:  [(25, 15), (20, 15), (15, 15), (15, 15), (15, 20), (15, 25), (15, 25)],
    5:  [(20, 15), (15, 15), (15, 20), (15, 20), (15, 25), (15, 30), (15, 30)],
    6:  [(15, 15), (15, 20), (15, 25), (15, 25), (15, 30), (15, 30), (15, 35)],
    7:  [(15, 20), (15, 25), (15, 30), (15, 30), (15, 35), (15, 35), (15, 35)],
    8:  [(15, 25), (15, 30), (15, 35), (15, 35), (15, 35), (15, 35), (15, 35)],
}

# Section 15.5: Terrain Effects on Combat
TERRAIN_COMBAT_MODS: Dict[str, Dict[str, int]] = {
    "Tundra":            {"SAM": 10, "SHM": 10, "SMM": 5, "SLM": 5, "ARM": 0, "ARW": 10, "INF": -5, "JINF": 0, "ELE": 0, "GNO": -5, "PRO": 0, "SNO-A": 5, "SNO-H": 5, "SNO-M": 5, "SNO-L": 5},
    "Ice Field":         {"SAM": 10, "SHM": 10, "SMM": 5, "SLM": 5, "ARM": 0, "ARW": 10, "INF": -5, "JINF": 0, "ELE": 0, "GNO": -5, "PRO": 0, "SNO-A": 5, "SNO-H": 5, "SNO-M": 5, "SNO-L": 5},
    "Plains":            {"SAM": 0, "SHM": 0, "SMM": 0, "SLM": 0, "ARM": 0, "ARW": 0, "INF": 0, "JINF": 0, "ELE": 0, "GNO": 0, "PRO": 0, "SNO-A": 0, "SNO-H": 0, "SNO-M": 0, "SNO-L": 0},
    "Coast":             {"SAM": 0, "SHM": 0, "SMM": 0, "SLM": 0, "ARM": 0, "ARW": 0, "INF": 0, "JINF": 0, "ELE": 0, "GNO": 0, "PRO": 0, "SNO-A": 0, "SNO-H": 0, "SNO-M": 0, "SNO-L": 0},
    "Desert":            {"SAM": -10, "SHM": -10, "SMM": 0, "SLM": 0, "ARM": -10, "ARW": -20, "INF": 5, "JINF": 5, "ELE": 5, "GNO": 5, "PRO": 5, "SNO-A": -5, "SNO-H": -5, "SNO-M": 0, "SNO-L": 0},
    "Steppes":           {"SAM": -10, "SHM": -10, "SMM": 0, "SLM": 0, "ARM": -10, "ARW": -20, "INF": 5, "JINF": 5, "ELE": 5, "GNO": 5, "PRO": 5, "SNO-A": -5, "SNO-H": -5, "SNO-M": 0, "SNO-L": 0},
    "Forest":            {"SAM": -20, "SHM": -10, "SMM": -5, "SLM": -5, "ARM": -5, "ARW": -25, "INF": 5, "JINF": 5, "ELE": 5, "GNO": 10, "PRO": 5, "SNO-A": -10, "SNO-H": -5, "SNO-M": 0, "SNO-L": 0},
    "Jungle":            {"SAM": -20, "SHM": -10, "SMM": -5, "SLM": -5, "ARM": -5, "ARW": -25, "INF": 5, "JINF": 5, "ELE": 5, "GNO": 10, "PRO": 5, "SNO-A": -10, "SNO-H": -5, "SNO-M": 0, "SNO-L": 0},
    "Mountain":          {"SAM": -20, "SHM": -10, "SMM": -5, "SLM": -5, "ARM": -5, "ARW": 10, "INF": 5, "JINF": 10, "ELE": 10, "GNO": 10, "PRO": 5, "SNO-A": -10, "SNO-H": -5, "SNO-M": 0, "SNO-L": 0},
    "Forested Mountain": {"SAM": -25, "SHM": -15, "SMM": -10, "SLM": -10, "ARM": -10, "ARW": -35, "INF": 5, "JINF": 10, "ELE": 10, "GNO": 10, "PRO": 10, "SNO-A": -10, "SNO-H": -5, "SNO-M": -5, "SNO-L": -5},
    "Marsh":             {"SAM": -20, "SHM": -10, "SMM": -5, "SLM": -5, "ARM": 5, "ARW": -45, "INF": 10, "JINF": 10, "ELE": 15, "GNO": 15, "PRO": 10, "SNO-A": -5, "SNO-H": 0, "SNO-M": 0, "SNO-L": 5},
}

# Section 15.8: Battle Tactics
GROUND_TACTICS = [
    {"id": "Frontal Assault", "side": "attacker", "adv": False, "desc": "+5% damage to Defender"},
    {"id": "Defence in Depth", "side": "defender", "adv": False, "desc": "+5% damage to Attacker"},
    {"id": "Break Through Attack", "side": "attacker", "adv": False, "desc": "+1 next battle initiative"},
    {"id": "Counter Attack", "side": "defender", "adv": False, "desc": "+1 next battle initiative"},
    {"id": "Flanking Attack", "side": "attacker", "adv": False, "desc": "+1 to battle dice"},
    {"id": "Flanking Defence", "side": "defender", "adv": False, "desc": "-1 to battle dice"},
    {"id": "Cautious Attack", "side": "attacker", "adv": False, "desc": "-5% damage to own units"},
    {"id": "Fighting Retreat", "side": "defender", "adv": False, "desc": "-5% damage to own units"},
    {"id": "Surprise Attack", "side": "attacker", "adv": True, "desc": "+2 battle dice, +5% self dmg"},
    {"id": "Hit n Run", "side": "defender", "adv": True, "desc": "-2 battle dice, -10% self dmg"},
    {"id": "Mobile Assault", "side": "attacker", "adv": True, "desc": "+2 init, -5% opp dmg"},
    {"id": "Ambush", "side": "defender", "adv": True, "desc": "+10% opp dmg (round 2, rough terrain)"},
]

SPACE_TACTICS = [
    {"id": "Full Broadside", "side": "attacker", "adv": False, "desc": "+5% damage to Defender"},
    {"id": "Fighter Screen", "side": "defender", "adv": False, "desc": "+5% damage to Attacker"},
    {"id": "Target Engines", "side": "attacker", "adv": False, "desc": "+1 next initiative"},
    {"id": "Target Enemy Batteries", "side": "defender", "adv": False, "desc": "+1 next initiative"},
    {"id": "Skilled Manoeuvre", "side": "attacker", "adv": False, "desc": "+1 to battle dice"},
    {"id": "Counter Manoeuvre", "side": "defender", "adv": False, "desc": "-1 to battle dice"},
    {"id": "Cautious Advance", "side": "attacker", "adv": False, "desc": "-5% self damage"},
    {"id": "Cautious Withdrawal", "side": "defender", "adv": False, "desc": "-5% self damage"},
    {"id": "Ramming Speed", "side": "attacker", "adv": True, "desc": "+10% opp dmg, +15% self dmg"},
    {"id": "McKenna Roll", "side": "defender", "adv": True, "desc": "-10% self dmg, -2 next init"},
    {"id": "Cross the T", "side": "attacker", "adv": True, "desc": "+10% opp dmg (round 2)"},
]

# Appendix 3 & 4: Kerensky & Pentagon Worlds (with schematic map coords 0..100)
PLANETS: Dict[str, Dict[str, Any]] = {
    "Strana Mechty": {"x": 50, "y": 46, "cluster": "Kerensky", "enclaves": 20, "sacred": True},
    "Arcadia":       {"x": 36, "y": 28, "cluster": "Pentagon", "enclaves": 4, "sacred": False},
    "Babylon":       {"x": 64, "y": 28, "cluster": "Pentagon", "enclaves": 4, "sacred": False},
    "Circe":         {"x": 70, "y": 60, "cluster": "Pentagon", "enclaves": 4, "sacred": False},
    "Dagda":         {"x": 50, "y": 74, "cluster": "Pentagon", "enclaves": 4, "sacred": False},
    "Eden":          {"x": 30, "y": 60, "cluster": "Pentagon", "enclaves": 4, "sacred": False},
    "Huntress":      {"x": 18, "y": 32, "cluster": "Kerensky", "enclaves": 4, "sacred": False},
    "Foster":        {"x": 82, "y": 34, "cluster": "Kerensky", "enclaves": 4, "sacred": False},
    "Albion":        {"x": 20, "y": 78, "cluster": "Kerensky", "enclaves": 4, "sacred": False},
    "Tamarind":      {"x": 80, "y": 78, "cluster": "Kerensky", "enclaves": 4, "sacred": False},
    "Lum":           {"x": 50, "y": 14, "cluster": "Kerensky", "enclaves": 4, "sacred": False},
}

def travel_time(origin: str, dest: str) -> int:
    if origin == dest:
        return 0
    p1 = PLANETS.get(origin)
    p2 = PLANETS.get(dest)
    if not p1 or not p2:
        return 2
    dist = ((p1["x"] - p2["x"]) ** 2 + (p1["y"] - p2["y"]) ** 2) ** 0.5
    return max(1, min(4, round(dist / 22)))

# Section 1.4: Random Events Table (1d10==10 -> d100)
RANDOM_EVENTS = [
    (1, 4, "Natural Disaster (Major)", "Enclave drops 1 population level", "pop_down"),
    (5, 8, "Population Boom", "Enclave increases 1 population level", "pop_up"),
    (9, 12, "Natural Disaster (Minor)", "Minor facility damage reported", "minor_dmg"),
    (13, 16, "Construction Material Cache", "+4 Construction Materials discovered", "cm_plus_4"),
    (17, 20, "Training Accident", "A random trinary suffers 25% damage", "unit_dmg"),
    (21, 24, "Unsanctioned Training", "A random unit gains +2 XP", "unit_xp"),
    (25, 28, "Lab Accident", "R&D pool loses 15 points", "rd_down"),
    (29, 32, "Lab Breakthrough", "R&D pool gains +40 points", "rd_up"),
    (33, 36, "Dissatisfaction", "Enclave morale drops slightly", "enc_morale_down"),
    (37, 40, "Satisfaction", "Enclave morale improves", "enc_morale_up"),
    (41, 44, "Caste Strife", "Lower castes grow restless (-1 morale)", "caste_down"),
    (45, 48, "Caste Harmony", "Castes work in harmony (+1 morale)", "caste_up"),
    (49, 52, "Resource Depletion", "Enclave resource extraction reduced", "res_down"),
    (53, 56, "Resource Expansion", "Rich vein boosts resource output", "res_up"),
    (57, 60, "Resource Discovery", "+4 Minerals found in unclaimed hills", "minerals_plus_4"),
    (61, 64, "Resource Exhaustion", "Minor seam depleted", "res_down"),
    (65, 68, "Warrior Caste Popularity", "+6 bonus recruits enlist", "recruits_plus"),
    (69, 72, "Warrior Caste Unpopularity", "Recruit intake slowed", "recruits_down"),
    (73, 76, "Minor Accident", "Equipment failure delays patrol", "minor_dmg"),
    (77, 80, "Recruiting Boon", "A promising Star Commander joins", "recruits_plus"),
    (81, 84, "Poor Investments", "-25 c-bills lost on bad ventures", "cbills_down"),
    (85, 88, "Treasure Found", "+50 c-bills recovered in old SLDF vault", "cbills_up"),
    (89, 92, "Popular Markets", "+25 c-bills trade surplus", "cbills_up"),
    (93, 96, "Unpopular Markets", "-15 c-bills trade shortfall", "cbills_down"),
    (97, 100, "Brian Cache Discovered", "A hidden Star League Brian Cache is located!", "brian_cache"),
]

# Appendix 10: Custom Setup Options (35 pts)
CUSTOM_SETUP_OPTIONS = [
    {"id": "col_pts", "label": "+20 Colonization Points", "cost": 1, "max": 10},
    {"id": "survey", "label": "Full Survey of One Planet", "cost": 5, "max": 5},
    {"id": "pop_up", "label": "+1 Enclave Population Level", "cost": 5, "max": 3},
    {"id": "extra_cbills", "label": "+10 Touman C-Bills", "cost": 1, "max": 10},
    {"id": "basic_struct", "label": "30 C-Bills Basic Structures Pack (Factory+Market)", "cost": 5, "max": 3},
    {"id": "caste_lvl2", "label": "Upgrade One Caste to Level 2", "cost": 10, "max": 5},
    {"id": "raw_res", "label": "+2 Raw Resources (Minerals & Gas)", "cost": 1, "max": 10},
    {"id": "rare_res", "label": "+1 Rare Resource (Light Metals)", "cost": 1, "max": 10},
    {"id": "cm_pack", "label": "+2 Construction Materials", "cost": 5, "max": 5},
    {"id": "hm_pack", "label": "+2 Heavy Industrial Materials", "cost": 5, "max": 5},
    {"id": "lim_pack", "label": "+2 Light Industrial Materials", "cost": 5, "max": 5},
    {"id": "consumer_pack", "label": "+1 Consumer Material", "cost": 5, "max": 5},
    {"id": "su_upgrade", "label": "Upgrade 1 Elite Unit to Supreme (SU)", "cost": 1, "max": 5},
]

# Appendix 11: Quick Clan Roleplay Glossary
CLAN_GLOSSARY = {
    "Batchall": "Ritual battle challenge stating target and bidding forces.",
    "Quiaff / Quineg": "Rhetorical closers expecting Yes / No respectively.",
    "Seyla": "Solemn ritual response affirming Clan unity and oath.",
    "Isorla": "Rightful spoils of battle claimed by the victor.",
    "Hegira": "Honorable withdrawal granted to a defeated opponent.",
    "Dezgra": "Disgraced unit or denial of Hegira.",
    "Safcon": "Safe conduct allowing attacker to land before combat.",
    "Zellbrigen": "Ritual code of honorable one-on-one dueling.",
    "Trothkin": "Peer or sibko-mate addressed with respect.",
    "Stravag / Savashri": "Sharp Clan insults.",
    "Freebirth / Trueborn": "Naturally born vs eugenics-bred warrior.",
}
