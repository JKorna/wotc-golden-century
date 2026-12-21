import React, { useState, useMemo } from 'react';
import { X, Shield, Plus, Minus, Sparkles, Check } from 'lucide-react';
import type { RulesBundle } from '../types';

interface Props {
  mode: 'create_instance' | 'join_clan';
  rules: RulesBundle;
  instanceName?: string;
  onClose: () => void;
  onConfirm: (payload: {
    instanceName: string;
    tickRate: number;
    clanName: string;
    playerName: string;
    customSetup: any;
  }) => Promise<void>;
}

const DEFAULT_ATTRS = { gt: 6, st: 5, ch: 5, pa: 5, ba: 4, df: 5 };
const SAKHAN_ATTRS = { gt: 5, st: 4, ch: 4, pa: 4, ba: 4, df: 4 };
const SPEC_ATTRS = { gt: 5, st: 3, ch: 3, pa: 2, ba: 2, df: 4 };

export default function ClanSetupModal({ mode, rules, instanceName: defaultInstName, onClose, onConfirm }: Props) {
  const [step, setStep] = useState(1);
  const [instName, setInstName] = useState(defaultInstName || 'Kerensky Campaign II');
  const [tickRate, setTickRate] = useState(120);
  const [clanName, setClanName] = useState('Wolf');
  const [playerName, setPlayerName] = useState('Commander');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  // Step 1: Characters
  const [khanName, setKhanName] = useState('Khan Natasha');
  const [khanType, setKhanType] = useState('Mechwarrior');
  const [khanAdv, setKhanAdv] = useState('Tactician');
  const [khanDis, setKhanDis] = useState('Honour Bound');
  const [khanStats, setKhanStats] = useState<Record<string, number>>(DEFAULT_ATTRS);

  const [sakhanName, setSakhanName] = useState('saKhan Vlad');
  const [sakhanStats, setSakhanStats] = useState<Record<string, number>>(SAKHAN_ATTRS);
  const [specStats, setSpecStats] = useState<Record<string, number>>(SPEC_ATTRS);

  // Step 2: Enclaves
  const [stranaTerrain, setStranaTerrain] = useState('Mountain');
  const [pentTerrain, setPentTerrain] = useState('Plains');

  // Step 3: Touman (500 c-bills) & Warships (min 2)
  const [touman, setTouman] = useState<Array<{ type: string; crew: string }>>([
    { type: 'SAM', crew: 'EL' }, { type: 'SHM', crew: 'EL' }, { type: 'SHM', crew: 'EL' },
    { type: 'SMM', crew: 'VE' }, { type: 'SMM', crew: 'VE' }, { type: 'SMM', crew: 'VE' },
    { type: 'SLM', crew: 'VE' }, { type: 'SLM', crew: 'RE' }, { type: 'ARW', crew: 'VE' },
    { type: 'ARM', crew: 'RE' }, { type: 'INF', crew: 'RE' },
  ]);
  const [warships, setWarships] = useState<Array<{ type: string; crew: string }>>([
    { type: 'Sovetskii Soyuz', crew: 'EL' },
    { type: 'Essex', crew: 'VE' },
  ]);

  // Step 4: 35 Custom Setup Points
  const [setupPts, setSetupPts] = useState<Record<string, number>>({
    extra_cbills: 5,
    basic_struct: 1,
    caste_lvl2: 1,
    cm_pack: 2,
    lim_pack: 1,
  });

  const clanMeta = rules.clans[clanName];

  const khanPtsUsed = Object.values(khanStats).reduce((a, b) => a + b, 0);
  const sakhanPtsUsed = Object.values(sakhanStats).reduce((a, b) => a + b, 0);
  const specPtsUsed = Object.values(specStats).reduce((a, b) => a + b, 0);

  const extraToumanCbills = (setupPts.extra_cbills || 0) * 10;
  const toumanBudget = 500 + extraToumanCbills;

  const toumanSpent = useMemo(() => {
    let total = 0;
    for (const u of touman) {
      const sp = rules.trinary_types[u.type];
      if (!sp) continue;
      let cost = sp.cost;
      if (clanName === 'Snow Raven' && !['ARW', 'OARW'].includes(u.type)) cost = Math.round(cost * 1.2);
      total += cost;
    }
    for (const w of warships) {
      const sp = rules.naval_types[w.type];
      if (!sp) continue;
      let cost = sp.cost;
      if (clanName === 'Snow Raven') cost = Math.round(cost * 0.8);
      total += cost;
    }
    return total;
  }, [touman, warships, clanName, rules]);

  const customPtsUsed = useMemo(() => {
    return rules.custom_setup_options.reduce((acc, opt) => acc + (setupPts[opt.id] || 0) * opt.cost, 0);
  }, [setupPts, rules]);

  const adjustStat = (
    bucket: Record<string, number>,
    setter: React.Dispatch<React.SetStateAction<Record<string, number>>>,
    maxTotal: number,
    key: string,
    delta: number
  ) => {
    const cur = bucket[key] || 0;
    const total = Object.values(bucket).reduce((a, b) => a + b, 0);
    if (delta > 0 && (cur >= 10 || total >= maxTotal)) return;
    if (delta < 0 && cur <= 0) return;
    setter({ ...bucket, [key]: cur + delta });
  };

  const adjustSetupOpt = (id: string, cost: number, max: number, delta: number) => {
    const cur = setupPts[id] || 0;
    if (delta > 0 && (cur >= max || customPtsUsed + cost > 35)) return;
    if (delta < 0 && cur <= 0) return;
    setSetupPts({ ...setupPts, [id]: cur + delta });
  };

  const handleConfirm = async () => {
    setError('');
    if (!playerName.trim()) {
      setError('Enter a commander name.');
      return;
    }
    if (warships.length < 2) {
      setError('Appendix 10 requires at least 2 Warships in your starting Touman.');
      return;
    }
    if (toumanSpent > toumanBudget) {
      setError(`Touman exceeds budget (${toumanSpent} / ${toumanBudget} c-bills).`);
      return;
    }
    setSubmitting(true);
    try {
      await onConfirm({
        instanceName: instName.trim() || 'Golden Century Campaign',
        tickRate,
        clanName,
        playerName: playerName.trim(),
        customSetup: {
          khan: { name: khanName, warrior_type: khanType, advantage: khanAdv, disadvantage: khanDis, ...khanStats },
          sakhan: { name: sakhanName, warrior_type: khanType, ...sakhanStats },
          specialist: { name: `Star Colonel ${clanMeta.spec_mil.name}`, warrior_type: khanType, ...specStats },
          strana_terrain: stranaTerrain,
          strana_resources: rules.terrains[stranaTerrain]?.resources.slice(0, 2) || ['Minerals', 'Gemstones'],
          pentagon_terrain: pentTerrain,
          pentagon_resources: rules.terrains[pentTerrain]?.resources.slice(0, 2) || ['Grain', 'Meat'],
          touman,
          warships,
          setup_points: setupPts,
        },
      });
    } catch (e: any) {
      setError(e.message || 'Setup failed');
    } finally {
      setSubmitting(false);
    }
  };

  const statLabels: Array<[string, string]> = [
    ['gt', 'Ground Tactics (GT)'],
    ['st', 'Space Tactics (ST)'],
    ['ch', 'Charisma (CH)'],
    ['pa', 'Political (PA)'],
    ['ba', 'Business (BA)'],
    ['df', 'Duel Fighting (DF)'],
  ];

  const availableTrinaries = ['SAM', 'SHM', 'SMM', 'SLM', 'ARW', 'ARM', 'INF', 'JINF'];
  const availableWarships = ['Vincent MK42', 'Carrack', 'Essex', 'Lola III', 'Whirlwind', 'Congress', 'Sovetskii Soyuz', 'Cameron', 'Aegis', 'Black Lion'];

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/75 p-4 backdrop-blur-xs">
      <div className="flex max-h-[90vh] w-full max-w-5xl flex-col overflow-hidden rounded-lg border border-[#2A3847] bg-[#121A23] shadow-2xl">
        {/* Header */}
        <div className="flex items-center justify-between border-b border-[#243140] px-6 py-4">
          <div>
            <h2 className="font-display text-2xl font-semibold tracking-wide text-[#E6EDF3]">
              {mode === 'create_instance' ? 'Create Campaign & Custom Clan Setup' : 'Custom Clan Setup'}
            </h2>
            <p className="text-xs text-[#92A2B3]">
              Appendix 10 rules · Keep default Clan identity · Customize Khan, Enclaves, Touman &amp; 35 Setup Points
            </p>
          </div>
          <button
            onClick={onClose}
            className="rounded-md p-2 text-[#92A2B3] transition-colors hover:bg-[#1E2A38] hover:text-white"
            aria-label="Close setup"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        {/* Step Navigation */}
        <div className="flex items-center gap-1 border-b border-[#243140] bg-[#0E151D] px-6 py-2.5 overflow-x-auto">
          {[
            [1, '1. Clan & Settings'],
            [2, '2. Leaders & Skills'],
            [3, '3. Enclaves'],
            [4, '4. Touman (500 CB)'],
            [5, '5. Custom Points (35)'],
          ].map(([n, label]) => (
            <button
              key={n}
              onClick={() => setStep(n as number)}
              className={`whitespace-nowrap shrink-0 rounded-md px-3 py-1.5 text-xs font-medium transition-colors ${
                step === n
                  ? 'bg-[#D99B26] text-[#0B1117]'
                  : 'text-[#92A2B3] hover:bg-[#18222E] hover:text-[#E6EDF3]'
              }`}
            >
              {label}
            </button>
          ))}
        </div>

        {/* Body */}
        <div className="flex-1 overflow-y-auto p-6">
          {step === 1 && (
            <div className="space-y-6">
              {mode === 'create_instance' && (
                <div className="grid gap-4 md:grid-cols-3 border-b border-[#243140] pb-6">
                  <div>
                    <label className="mb-1.5 block text-xs font-medium text-[#92A2B3]">Campaign Instance Name</label>
                    <input
                      value={instName}
                      onChange={(e) => setInstName(e.target.value)}
                      className="w-full rounded-md border border-[#2A3847] bg-[#0B1117] px-3 py-2 text-sm text-[#E6EDF3] focus:border-[#D99B26] focus:outline-none"
                    />
                  </div>
                  <div>
                    <label className="mb-1.5 block text-xs font-medium text-[#92A2B3]">Tick Rate (Seconds per Auto-Turn)</label>
                    <select
                      value={tickRate}
                      onChange={(e) => setTickRate(Number(e.target.value))}
                      className="w-full rounded-md border border-[#2A3847] bg-[#0B1117] px-3 py-2 text-sm text-[#E6EDF3] focus:border-[#D99B26] focus:outline-none"
                    >
                      <option value={0}>Manual / All Humans Ready Only</option>
                      <option value={30}>30 Seconds (Blitz)</option>
                      <option value={60}>60 Seconds (Fast)</option>
                      <option value={120}>120 Seconds (Standard)</option>
                      <option value={300}>5 Minutes (Tactical)</option>
                      <option value={600}>10 Minutes (Grand Strategy)</option>
                    </select>
                  </div>
                  <div>
                    <label className="mb-1.5 block text-xs font-medium text-[#92A2B3]">Your Commander Name</label>
                    <input
                      value={playerName}
                      onChange={(e) => setPlayerName(e.target.value)}
                      className="w-full rounded-md border border-[#2A3847] bg-[#0B1117] px-3 py-2 text-sm text-[#E6EDF3] focus:border-[#D99B26] focus:outline-none"
                    />
                  </div>
                </div>
              )}

              {mode === 'join_clan' && (
                <div className="max-w-sm">
                  <label className="mb-1.5 block text-xs font-medium text-[#92A2B3]">Your Commander Name</label>
                  <input
                    value={playerName}
                    onChange={(e) => setPlayerName(e.target.value)}
                    className="w-full rounded-md border border-[#2A3847] bg-[#0B1117] px-3 py-2 text-sm text-[#E6EDF3] focus:border-[#D99B26] focus:outline-none"
                  />
                </div>
              )}

              <div>
                <div className="mb-3 flex items-center justify-between">
                  <h3 className="text-sm font-semibold text-[#E6EDF3]">Select Default Clan</h3>
                  <span className="text-xs text-[#92A2B3]">19 Golden Century Clans available</span>
                </div>
                <div className="grid grid-cols-2 gap-2 sm:grid-cols-3 md:grid-cols-4">
                  {rules.clan_list.map((cn) => {
                    const m = rules.clans[cn];
                    const selected = cn === clanName;
                    return (
                      <button
                        key={cn}
                        onClick={() => {
                          setClanName(cn);
                          setKhanName(`Khan ${cn.split(' ')[0]}`);
                          setSakhanName(`saKhan ${cn.split(' ')[0]}`);
                        }}
                        className={`flex flex-col items-start rounded-md border px-3 py-2.5 text-left transition-colors ${
                          selected
                            ? 'border-[#D99B26] bg-[#1E2A38] text-white'
                            : 'border-[#243140] bg-[#151E28] text-[#B8C5D3] hover:border-[#3A4D62]'
                        }`}
                      >
                        <div className="flex w-full items-center justify-between gap-2">
                          <span className="font-display text-base font-semibold tracking-wide truncate">{cn}</span>
                          {selected && <Check className="h-3.5 w-3.5 shrink-0 text-[#D99B26]" />}
                        </div>
                        <span className="mt-0.5 text-[11px] text-[#8FA1B4] truncate w-full">{m.home_planet}-{m.home_enclave} · {m.advantage_name}</span>
                      </button>
                    );
                  })}
                </div>
              </div>

              {clanMeta && (
                <div className="grid gap-4 rounded-md border border-[#243140] bg-[#0E151D] p-4 md:grid-cols-2">
                  <div>
                    <p className="text-xs font-medium text-[#D99B26]">Clan Advantage · {clanMeta.advantage_name}</p>
                    <p className="mt-1 text-sm text-[#D8E2EC]">{clanMeta.advantage_desc}</p>
                    <p className="mt-3 text-xs italic text-[#92A2B3]">“{clanMeta.motto}”</p>
                  </div>
                  <div>
                    <p className="text-xs font-medium text-[#E06C75]">Clan Disadvantage · {clanMeta.disadvantage_name}</p>
                    <p className="mt-1 text-sm text-[#D8E2EC]">{clanMeta.disadvantage_desc}</p>
                    <p className="mt-3 text-xs text-[#92A2B3]">Specialist: {clanMeta.spec_mil.name} — {clanMeta.spec_mil.desc}</p>
                  </div>
                </div>
              )}
            </div>
          )}

          {step === 2 && (
            <div className="grid gap-6 lg:grid-cols-3">
              {/* Khan */}
              <div className="rounded-md border border-[#243140] bg-[#0E151D] p-4">
                <div className="mb-3 flex items-center justify-between">
                  <h3 className="font-display text-lg font-semibold text-[#E6EDF3]">Khan (Level X)</h3>
                  <span className="font-mono text-xs tabular-nums text-[#D99B26]">{khanPtsUsed} / 30 pts</span>
                </div>
                <input
                  value={khanName}
                  onChange={(e) => setKhanName(e.target.value)}
                  className="mb-3 w-full rounded border border-[#2A3847] bg-[#121A23] px-2.5 py-1.5 text-sm text-[#E6EDF3]"
                  placeholder="Khan name"
                />
                <div className="mb-3 grid grid-cols-2 gap-2">
                  <select value={khanType} onChange={(e) => setKhanType(e.target.value)} className="rounded border border-[#2A3847] bg-[#121A23] px-2 py-1.5 text-xs text-[#E6EDF3]">
                    {['Mechwarrior', 'Pilot', 'Infantry/Armour', 'Naval', 'Elemental'].map((t) => <option key={t}>{t}</option>)}
                  </select>
                  <select value={khanAdv} onChange={(e) => setKhanAdv(e.target.value)} className="rounded border border-[#2A3847] bg-[#121A23] px-2 py-1.5 text-xs text-[#E6EDF3]">
                    {rules.char_advantages.map((a) => <option key={a.id} value={a.id}>{a.id}</option>)}
                  </select>
                </div>
                <select value={khanDis} onChange={(e) => setKhanDis(e.target.value)} className="mb-4 w-full rounded border border-[#2A3847] bg-[#121A23] px-2 py-1.5 text-xs text-[#E6EDF3]">
                  {rules.char_disadvantages.map((d) => <option key={d.id} value={d.id}>Disadv: {d.id}</option>)}
                </select>
                <div className="space-y-2">
                  {statLabels.map(([k, label]) => (
                    <div key={k} className="flex items-center justify-between text-xs">
                      <span className="text-[#B8C5D3]">{label}</span>
                      <div className="flex items-center gap-2">
                        <button onClick={() => adjustStat(khanStats, setKhanStats, 30, k, -1)} className="rounded bg-[#1E2A38] p-1 hover:bg-[#2B3B4E]"><Minus className="h-3 w-3" /></button>
                        <span className="w-5 text-center font-mono tabular-nums text-[#E6EDF3]">{khanStats[k]}</span>
                        <button onClick={() => adjustStat(khanStats, setKhanStats, 30, k, 1)} className="rounded bg-[#1E2A38] p-1 hover:bg-[#2B3B4E]"><Plus className="h-3 w-3" /></button>
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {/* saKhan */}
              <div className="rounded-md border border-[#243140] bg-[#0E151D] p-4">
                <div className="mb-3 flex items-center justify-between">
                  <h3 className="font-display text-lg font-semibold text-[#E6EDF3]">saKhan (Level VII)</h3>
                  <span className="font-mono text-xs tabular-nums text-[#D99B26]">{sakhanPtsUsed} / 25 pts</span>
                </div>
                <input
                  value={sakhanName}
                  onChange={(e) => setSakhanName(e.target.value)}
                  className="mb-4 w-full rounded border border-[#2A3847] bg-[#121A23] px-2.5 py-1.5 text-sm text-[#E6EDF3]"
                  placeholder="saKhan name"
                />
                <div className="space-y-2">
                  {statLabels.map(([k, label]) => (
                    <div key={k} className="flex items-center justify-between text-xs">
                      <span className="text-[#B8C5D3]">{label}</span>
                      <div className="flex items-center gap-2">
                        <button onClick={() => adjustStat(sakhanStats, setSakhanStats, 25, k, -1)} className="rounded bg-[#1E2A38] p-1 hover:bg-[#2B3B4E]"><Minus className="h-3 w-3" /></button>
                        <span className="w-5 text-center font-mono tabular-nums text-[#E6EDF3]">{sakhanStats[k]}</span>
                        <button onClick={() => adjustStat(sakhanStats, setSakhanStats, 25, k, 1)} className="rounded bg-[#1E2A38] p-1 hover:bg-[#2B3B4E]"><Plus className="h-3 w-3" /></button>
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Specialist */}
              <div className="rounded-md border border-[#243140] bg-[#0E151D] p-4">
                <div className="mb-3 flex items-center justify-between">
                  <h3 className="font-display text-lg font-semibold text-[#E6EDF3]">Specialist (Lvl III)</h3>
                  <span className="font-mono text-xs tabular-nums text-[#D99B26]">{specPtsUsed} / 19 pts</span>
                </div>
                <p className="mb-1 text-xs font-medium text-[#D99B26]">{clanMeta?.spec_mil.name}</p>
                <p className="mb-4 text-xs text-[#92A2B3]">{clanMeta?.spec_mil.desc}</p>
                <div className="space-y-2">
                  {statLabels.map(([k, label]) => (
                    <div key={k} className="flex items-center justify-between text-xs">
                      <span className="text-[#B8C5D3]">{label}</span>
                      <div className="flex items-center gap-2">
                        <button onClick={() => adjustStat(specStats, setSpecStats, 19, k, -1)} className="rounded bg-[#1E2A38] p-1 hover:bg-[#2B3B4E]"><Minus className="h-3 w-3" /></button>
                        <span className="w-5 text-center font-mono tabular-nums text-[#E6EDF3]">{specStats[k]}</span>
                        <button onClick={() => adjustStat(specStats, setSpecStats, 19, k, 1)} className="rounded bg-[#1E2A38] p-1 hover:bg-[#2B3B4E]"><Plus className="h-3 w-3" /></button>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}

          {step === 3 && (
            <div className="grid gap-6 md:grid-cols-2">
              <div className="rounded-md border border-[#243140] bg-[#0E151D] p-5">
                <h3 className="font-display text-xl font-semibold text-[#E6EDF3]">
                  Strana Mechty-{clanMeta?.strana_enclave} · Level 3 Capital
                </h3>
                <p className="mb-4 text-xs text-[#92A2B3]">Sacred founding world · Includes Clan HQ, Factory, Laboratory &amp; Industrial Complex</p>
                <label className="mb-1.5 block text-xs text-[#92A2B3]">Select Terrain</label>
                <select
                  value={stranaTerrain}
                  onChange={(e) => setStranaTerrain(e.target.value)}
                  className="mb-4 w-full rounded border border-[#2A3847] bg-[#121A23] px-3 py-2 text-sm text-[#E6EDF3]"
                >
                  {Object.keys(rules.terrains).map((t) => (
                    <option key={t} value={t}>{t} (Max Pop {rules.terrains[t].max_pop} · Growth +{rules.terrains[t].growth})</option>
                  ))}
                </select>
                <p className="text-xs text-[#92A2B3]">
                  Starting Resources: <span className="text-[#E6EDF3]">{rules.terrains[stranaTerrain]?.resources.slice(0, 2).join(', ')}</span>
                </p>
              </div>
              <div className="rounded-md border border-[#243140] bg-[#0E151D] p-5">
                <h3 className="font-display text-xl font-semibold text-[#E6EDF3]">
                  {clanMeta?.home_planet}-{clanMeta?.home_enclave} · Level 2 Pentagon Enclave
                </h3>
                <p className="mb-4 text-xs text-[#92A2B3]">Planetary capital · Includes Enclave HQ &amp; Shipyard</p>
                <label className="mb-1.5 block text-xs text-[#92A2B3]">Select Terrain</label>
                <select
                  value={pentTerrain}
                  onChange={(e) => setPentTerrain(e.target.value)}
                  className="mb-4 w-full rounded border border-[#2A3847] bg-[#121A23] px-3 py-2 text-sm text-[#E6EDF3]"
                >
                  {Object.keys(rules.terrains).map((t) => (
                    <option key={t} value={t}>{t} (Max Pop {rules.terrains[t].max_pop} · Growth +{rules.terrains[t].growth})</option>
                  ))}
                </select>
                <p className="text-xs text-[#92A2B3]">
                  Starting Resources: <span className="text-[#E6EDF3]">{rules.terrains[pentTerrain]?.resources.slice(0, 2).join(', ')}</span>
                </p>
              </div>
            </div>
          )}

          {step === 4 && (
            <div className="space-y-5">
              <div className="flex flex-wrap items-center justify-between gap-3 rounded-md border border-[#243140] bg-[#0E151D] px-4 py-3">
                <div className="text-sm text-[#E6EDF3]">
                  Touman Budget: <span className={`font-mono tabular-nums font-semibold ${toumanSpent > toumanBudget ? 'text-[#E06C75]' : 'text-[#D99B26]'}`}>{toumanSpent} / {toumanBudget} c-bills</span>
                </div>
                <div className="text-xs text-[#92A2B3]">
                  Trinaries: {touman.length} · Warships: {warships.length} (min 2 required)
                </div>
              </div>

              <div className="grid gap-6 md:grid-cols-2">
                <div>
                  <h4 className="mb-2 text-xs font-semibold uppercase tracking-wider text-[#92A2B3]">Add Trinary</h4>
                  <div className="mb-3 flex flex-wrap gap-1.5">
                    {availableTrinaries.map((code) => {
                      const sp = rules.trinary_types[code];
                      const cost = clanName === 'Snow Raven' && !['ARW', 'OARW'].includes(code) ? Math.round(sp.cost * 1.2) : sp.cost;
                      return (
                        <button
                          key={code}
                          onClick={() => setTouman([...touman, { type: code, crew: 'VE' }])}
                          className="rounded border border-[#2A3847] bg-[#18222E] px-2.5 py-1 text-xs text-[#E6EDF3] hover:border-[#D99B26]"
                        >
                          +{code} ({cost} CB)
                        </button>
                      );
                    })}
                  </div>
                  <div className="max-h-56 space-y-1.5 overflow-y-auto pr-1">
                    {touman.map((u, i) => (
                      <div key={i} className="flex items-center justify-between rounded border border-[#243140] bg-[#0E151D] px-3 py-1.5 text-xs">
                        <span className="font-mono text-[#E6EDF3]">{i + 1}. {u.type} · {rules.trinary_types[u.type]?.name}</span>
                        <div className="flex items-center gap-2">
                          <select
                            value={u.crew}
                            onChange={(e) => {
                              const next = [...touman];
                              next[i] = { ...u, crew: e.target.value };
                              setTouman(next);
                            }}
                            className="rounded bg-[#18222E] px-1.5 py-0.5 font-mono text-[11px] text-[#D99B26]"
                          >
                            <option value="EL">EL</option>
                            <option value="VE">VE</option>
                            <option value="RE">RE</option>
                          </select>
                          <button onClick={() => setTouman(touman.filter((_, idx) => idx !== i))} className="text-[#92A2B3] hover:text-[#E06C75]">×</button>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

                <div>
                  <h4 className="mb-2 text-xs font-semibold uppercase tracking-wider text-[#92A2B3]">Add Warship (Min 2)</h4>
                  <div className="mb-3 flex flex-wrap gap-1.5">
                    {availableWarships.map((wname) => {
                      const sp = rules.naval_types[wname];
                      const cost = clanName === 'Snow Raven' ? Math.round(sp.cost * 0.8) : sp.cost;
                      return (
                        <button
                          key={wname}
                          onClick={() => setWarships([...warships, { type: wname, crew: 'VE' }])}
                          className="rounded border border-[#2A3847] bg-[#18222E] px-2.5 py-1 text-xs text-[#E6EDF3] hover:border-[#D99B26]"
                        >
                          +{wname} ({cost} CB)
                        </button>
                      );
                    })}
                  </div>
                  <div className="max-h-56 space-y-1.5 overflow-y-auto pr-1">
                    {warships.map((w, i) => (
                      <div key={i} className="flex items-center justify-between rounded border border-[#243140] bg-[#0E151D] px-3 py-1.5 text-xs">
                        <span className="font-mono text-[#E6EDF3]">{w.type}</span>
                        <div className="flex items-center gap-2">
                          <select
                            value={w.crew}
                            onChange={(e) => {
                              const next = [...warships];
                              next[i] = { ...w, crew: e.target.value };
                              setWarships(next);
                            }}
                            className="rounded bg-[#18222E] px-1.5 py-0.5 font-mono text-[11px] text-[#D99B26]"
                          >
                            <option value="EL">EL</option>
                            <option value="VE">VE</option>
                            <option value="RE">RE</option>
                          </select>
                          <button onClick={() => setWarships(warships.filter((_, idx) => idx !== i))} className="text-[#92A2B3] hover:text-[#E06C75]">×</button>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          )}

          {step === 5 && (
            <div>
              <div className="mb-4 flex items-center justify-between rounded-md border border-[#243140] bg-[#0E151D] px-4 py-3">
                <span className="text-sm text-[#E6EDF3]">Operation Klondike Bonus Allocation</span>
                <span className="font-mono text-sm font-semibold tabular-nums text-[#D99B26]">{customPtsUsed} / 35 points used</span>
              </div>
              <div className="grid gap-2.5 sm:grid-cols-2">
                {rules.custom_setup_options.map((opt) => {
                  const qty = setupPts[opt.id] || 0;
                  return (
                    <div key={opt.id} className="flex items-center justify-between rounded-md border border-[#243140] bg-[#0E151D] px-3.5 py-2.5">
                      <div className="min-w-0 pr-2">
                        <p className="text-xs font-medium text-[#E6EDF3] truncate">{opt.label}</p>
                        <p className="text-[11px] text-[#92A2B3] font-mono tabular-nums">{opt.cost} pt · max {opt.max}</p>
                      </div>
                      <div className="flex items-center gap-2 shrink-0">
                        <button onClick={() => adjustSetupOpt(opt.id, opt.cost, opt.max, -1)} className="rounded bg-[#1E2A38] p-1 hover:bg-[#2B3B4E]"><Minus className="h-3.5 w-3.5" /></button>
                        <span className="w-5 text-center font-mono text-xs tabular-nums text-[#E6EDF3]">{qty}</span>
                        <button onClick={() => adjustSetupOpt(opt.id, opt.cost, opt.max, 1)} className="rounded bg-[#1E2A38] p-1 hover:bg-[#2B3B4E]"><Plus className="h-3.5 w-3.5" /></button>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          )}

          {error && (
            <div className="mt-4 rounded-md border border-[#9E2A2B] bg-[#9E2A2B]/15 px-3.5 py-2 text-xs text-[#F5B7B1]">
              {error}
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="flex items-center justify-between border-t border-[#243140] bg-[#0E151D] px-6 py-4">
          <div className="text-xs text-[#92A2B3]">
            Selected: <span className="font-semibold text-[#E6EDF3]">Clan {clanName}</span> · {playerName}
          </div>
          <div className="flex items-center gap-2.5">
            {step > 1 && (
              <button
                onClick={() => setStep(step - 1)}
                className="whitespace-nowrap shrink-0 rounded-md border border-[#2A3847] bg-[#18222E] px-4 py-2 text-xs font-medium text-[#E6EDF3] hover:bg-[#223040]"
              >
                Back
              </button>
            )}
            {step < 5 ? (
              <button
                onClick={() => setStep(step + 1)}
                className="whitespace-nowrap shrink-0 rounded-md bg-[#1E2A38] px-4 py-2 text-xs font-medium text-[#E6EDF3] hover:bg-[#2B3B4E]"
              >
                Next Step
              </button>
            ) : null}
            <button
              onClick={handleConfirm}
              disabled={submitting}
              className="whitespace-nowrap shrink-0 rounded-md bg-[#D99B26] px-5 py-2 text-xs font-semibold text-[#0B1117] transition-colors hover:bg-[#ECA92E] disabled:opacity-50"
            >
              {submitting ? 'Deploying...' : mode === 'create_instance' ? 'Launch Campaign' : 'Join as Clan ' + clanName}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
