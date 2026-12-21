export interface ClanMeta {
  id: string;
  color: string;
  home_planet: string;
  home_enclave: number;
  strana_enclave: number;
  advantage_name: string;
  advantage_desc: string;
  disadvantage_name: string;
  disadvantage_desc: string;
  spec_mil: { name: string; desc: string };
  spec_non_mil: { name: string; desc: string };
  doctrine: string;
  motto: string;
}

export interface Character {
  id: string;
  name: string;
  rank: string;
  level: number;
  xp: number;
  warrior_type: string;
  gt: number;
  st: number;
  ch: number;
  pa: number;
  ba: number;
  df: number;
  advantage: string;
  disadvantage: string;
  assigned_to: string | null;
  assigned_kind: string;
  is_clan_specific?: boolean;
}

export interface Structure {
  id: string;
  type: string;
  hp: number;
}

export interface EnclaveResource {
  name: string;
  quality: string;
}

export interface Enclave {
  id: string;
  planet: string;
  index: number;
  terrain: string;
  level: number;
  growth: number;
  morale: string;
  morale_mod: number;
  tax: string;
  classification: string;
  resources: EnclaveResource[];
  structures: Structure[];
}

export interface Cluster {
  id: string;
  galaxy: string;
  name: string;
  location: string;
  kindraa: string;
}

export interface MilitaryUnit {
  id: string;
  name: string;
  type: string;
  crew: string;
  xp: number;
  health: number;
  might: number;
  omni_config?: string;
  trueborn?: boolean;
  location: string;
  container_type: 'cluster' | 'reserve' | 'dropship';
  container_id: string | null;
  techs: string[];
}

export interface Warship {
  id: string;
  name: string;
  type: string;
  crew: string;
  xp: number;
  health: number;
  might: number;
  collars: number;
  location: string;
  transit: number | null;
  techs: string[];
}

export interface Jumpship {
  id: string;
  name: string;
  collars: number;
  location: string;
  transit: number | null;
}

export interface Dropship {
  id: string;
  name: string;
  location: string;
  docked_on: string | null;
  cargo_units: string[];
  cargo_res: Record<string, number>;
}

export interface TradeRoute {
  id: string;
  partner: string;
  kind: string;
  level: number;
  status: string;
  income: number;
}

export interface BuildQueueItem {
  kind: string;
  type: string;
  enclave_id?: string;
  name?: string;
  turns_left: number;
}

export interface TurnOrders {
  research_id?: string | null;
  convert_material?: { type: string; enclave_id?: string } | null;
  build_structures?: Array<{ enclave_id: string; type: string }>;
  build_units?: Array<{ type: string }>;
  build_warships?: Array<{ type: string; name?: string }>;
  batchall?: {
    target_clan: string;
    battle_type: 'ground' | 'space';
    trial_type: string;
    objective: string;
    unit_ids: string[];
    safcon: boolean;
    hegira: boolean;
    tactic?: string;
    retreat_pct: number;
  } | null;
  chat_line?: string | null;
}

export interface ClanState {
  id: string;
  name: string;
  color: string;
  is_human: boolean;
  player_name: string;
  cbills: number;
  honour: number;
  political_pts: number;
  rd_pts: number;
  colonization_pts: number;
  colonization_units: number;
  recruits: number;
  techs: string[];
  active_research: { id: string; name: string; progress: number; required: number } | null;
  caste_morale: Record<string, string>;
  warrior_subcastes: Record<string, number>;
  lower_castes: Record<string, number>;
  enclaves: Enclave[];
  clusters: Cluster[];
  units: MilitaryUnit[];
  warships: Warship[];
  jumpships: Jumpship[];
  dropships: Dropship[];
  characters: Character[];
  resources: Record<string, number>;
  materials: Record<string, number>;
  trade_routes: TradeRoute[];
  build_queue: BuildQueueItem[];
  might_mil: number;
  might_eco: number;
  might_total: number;
  submitted_turn: number | null;
  stacked_orders: Record<string, TurnOrders>;
  last_report: string[];
  nova_cat_mod?: number;
}

export interface BattleUnitResult {
  id: string;
  name: string;
  type: string;
  crew: string;
  trueborn?: boolean;
  omni_config?: string;
  health: number;
  start_health: number;
  might: number;
  status: 'active' | 'retreated' | 'routed' | 'destroyed';
}

export interface BattleFrame {
  phase: string;
  round: number;
  summary: string;
  details: Record<string, any>;
  attacker_units: BattleUnitResult[];
  defender_units: BattleUnitResult[];
}

export interface BattleReport {
  id: string;
  turn: number;
  planet: string;
  enclave_idx: number;
  terrain: string;
  battle_type: 'ground' | 'space';
  trial_type: string;
  objective: string;
  attacker_clan: string;
  defender_clan: string;
  winner: string;
  loser: string;
  rounds: number;
  salvage_pct: number;
  reverse_engineered: boolean;
  honour_gain: number;
  injuries: string[];
  frames: BattleFrame[];
  attacker_results: BattleUnitResult[];
  defender_results: BattleUnitResult[];
}

export interface ChatMessage {
  id: string;
  channel: 'IC Council' | 'OOC' | 'Batchall' | 'Whisper';
  sender_clan: string;
  sender_name: string;
  text: string;
  timestamp: number;
  recipient_clan: string | null;
}

export interface CouncilMotion {
  id: string;
  title: string;
  type: string;
  proposer: string;
  target: string;
  votes_for: string[];
  votes_against: string[];
  status: string;
  turn_created: number;
}

export interface GameInstance {
  id: string;
  name: string;
  turn: number;
  year: number;
  quarter: number;
  phase: string;
  tick_rate_seconds: number;
  next_tick_at: number | null;
  spirit_of_kerensky: string;
  il_khan_clan: string;
  clans: Record<string, ClanState>;
  relationships: Record<string, { status: string; points: number }>;
  outer_planets: Record<string, { explored_by: string[]; enclaves: any[] }>;
  council_motions: CouncilMotion[];
  battles: BattleReport[];
  chat: ChatMessage[];
  events_log: Array<{ turn: number; text: string }>;
  created_at: number;
  updated_at: number;
}

export interface InstanceSummary {
  id: string;
  name: string;
  turn: number;
  year: number;
  quarter: number;
  phase: string;
  tick_rate_seconds: number;
  next_tick_at: number | null;
  human_clans: string[];
  ready_clans: string[];
  battle_count: number;
  spirit_of_kerensky: string;
}

export interface RulesBundle {
  clans: Record<string, ClanMeta>;
  clan_list: string[];
  terrains: Record<string, { max_pop: number; growth: number; resources: string[] }>;
  raw_resources: Record<string, { id: number; structure: string; rare: boolean }>;
  trinary_types: Record<string, { name: string; time: number; cost: number; lim: number; recruits: number; cf: number; might: number; cat: string; omni: boolean; weight: string }>;
  naval_types: Record<string, { type: string; time: number; cost: number; hm: number; recruits: number; cf: number; cag: number; collars: number; might: number; adv: boolean }>;
  structures: Record<string, { time: number; cost: number; cm: number; hm: number; might: number; basic: boolean; er?: number; rd?: number; growth?: number; col?: number; pol?: number; morale?: number; routes?: number }>;
  tech_tree: Array<{ id: string; name: string; cat: string; root: boolean; prereqs: string[]; desc: string }>;
  planets: Record<string, { x: number; y: number; cluster: string; enclaves: number; sacred: boolean }>;
  ground_tactics: Array<{ id: string; side: string; adv: boolean; desc: string }>;
  space_tactics: Array<{ id: string; side: string; adv: boolean; desc: string }>;
  char_advantages: Array<{ id: string; desc: string }>;
  char_disadvantages: Array<{ id: string; desc: string }>;
  custom_setup_options: Array<{ id: string; label: string; cost: number; max: number }>;
  clan_glossary: Record<string, string>;
  tax_levels: Record<string, { cbills_per_lvl: number; morale_mod: number }>;
  caste_upgrade_costs: Record<string, number>;
  material_recipes: Record<string, Record<string, number>>;
}

export interface PresenceUser {
  clan: string;
  name: string;
}
