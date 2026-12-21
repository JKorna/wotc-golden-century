import React, { useState } from 'react';
import { Layers, Plus, Trash2, Check, ArrowUpCircle, Compass } from 'lucide-react';
import type { GameInstance, ClanState, RulesBundle, TurnOrders } from '../types';

interface Props {
  instance: GameInstance;
  clan: ClanState;
  rules: RulesBundle;
  onSubmitOrders: (orders: TurnOrders, targetTurn: number) => Promise<void>;
  onDeleteStacked: (targetTurn: number) => Promise<void>;
  onSetTax: (enclaveId: string, tax: string) => Promise<void>;
  onUpgradeCaste: (casteName: string, isSubcaste: boolean) => Promise<void>;
}

export default function OverviewAndOrders({
  instance,
  clan,
  rules,
  onSubmitOrders,
  onDeleteStacked,
  onSetTax,
  onUpgradeCaste,
}: Props) {
  const [selectedPlanet, setSelectedPlanet] = useState<string>(clan.enclaves[1]?.planet || 'Strana Mechty');
  const [targetTurn, setTargetTurn] = useState<number>(instance.turn);

  // Order composer state
  const [researchId, setResearchId] = useState<string>('');
  const [buildStruct, setBuildStruct] = useState<string>('');
  const [buildStructEnc, setBuildStructEnc] = useState<string>(clan.enclaves[0]?.id || '');
  const [buildUnit, setBuildUnit] = useState<string>('');
  const [buildWarship, setBuildWarship] = useState<string>('');
  const [convertMat, setConvertMat] = useState<string>('');
  const [batchallTarget, setBatchallTarget] = useState<string>('');
  const [batchallType, setBatchallType] = useState<'Minor' | 'Normal' | 'Greater'>('Minor');
  const [batchallTactic, setBatchallTactic] = useState<string>('Frontal Assault');
  const [submitting, setSubmitting] = useState(false);

  const meta = rules.clans[clan.id];
  const knownTechs = new Set(clan.techs);
  const availTechs = rules.tech_tree.filter((t) => !knownTechs.has(t.id) && t.prereqs.every((p) => knownTechs.has(p)));

  const handleQueue = async () => {
    setSubmitting(true);
    try {
      const orders: TurnOrders = {};
      if (researchId) orders.research_id = researchId;
      if (convertMat) orders.convert_material = { type: convertMat, enclave_id: clan.enclaves[0]?.id };
      if (buildStruct) orders.build_structures = [{ enclave_id: buildStructEnc || clan.enclaves[0].id, type: buildStruct }];
      if (buildUnit) orders.build_units = [{ type: buildUnit }];
      if (buildWarship) orders.build_warships = [{ type: buildWarship, name: `CS ${clan.id.slice(0, 3).toUpperCase()} ${buildWarship}` }];
      if (batchallTarget) {
        orders.batchall = {
          target_clan: batchallTarget,
          battle_type: 'ground',
          trial_type: batchallType,
          objective: `${batchallTarget} Border Enclave Rights`,
          unit_ids: clan.units.slice(0, 2).map((u) => u.id),
          safcon: true,
          hegira: true,
          tactic: batchallTactic,
          retreat_pct: 15,
        };
      }
      await onSubmitOrders(orders, targetTurn);
      setResearchId('');
      setBuildStruct('');
      setBuildUnit('');
      setBuildWarship('');
      setConvertMat('');
      setBatchallTarget('');
    } finally {
      setSubmitting(false);
    }
  };

  // Compute planet owners
  const planetOwners = (planetName: string) => {
    const owners: string[] = [];
    for (const c of Object.values(instance.clans)) {
      if (c.enclaves.some((e) => e.planet === planetName)) owners.push(c.id);
    }
    return owners;
  };

  const stackedEntries = Object.entries(clan.stacked_orders || {}).sort((a, b) => Number(a[0]) - Number(b[0]));

  return (
    <div className="space-y-6">
      {/* Top KPI Strip */}
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 xl:grid-cols-6">
        {[
          { label: 'C-Bills', value: clan.cbills, sub: 'Treasury' },
          { label: 'Military Might', value: clan.might_mil, sub: 'Touman & Navy' },
          { label: 'Economic Might', value: clan.might_eco, sub: 'Enclaves & Trade' },
          { label: 'Honour', value: clan.honour, sub: instance.spirit_of_kerensky === clan.id ? 'Spirit of Kerensky' : 'Council Standing' },
          { label: 'Political Pts', value: clan.political_pts, sub: 'Manoeuvre Pool' },
          { label: 'Recruits', value: clan.recruits, sub: `${clan.colonization_pts}/100 Col. Pts` },
        ].map((kpi) => (
          <div key={kpi.label} className="rounded-md border border-[#243140] bg-[#121A23] px-4 py-3">
            <div className="text-[11px] font-medium text-[#92A2B3]">{kpi.label}</div>
            <div className="mt-1 font-mono text-xl font-semibold tabular-nums text-[#E6EDF3]">{kpi.value}</div>
            <div className="mt-0.5 text-[11px] text-[#6C7D90] truncate">{kpi.sub}</div>
          </div>
        ))}
      </div>

      {/* Main Split: Kerensky Star Map + Turn Stacking Orders */}
      <div className="grid gap-6 lg:grid-cols-12 items-start">
        {/* Interactive Kerensky & Pentagon Star Chart */}
        <section className="lg:col-span-7 rounded-lg border border-[#243140] bg-[#121A23] overflow-hidden">
          <div className="flex items-center justify-between border-b border-[#243140] px-5 py-3.5">
            <div>
              <h2 className="font-display text-lg font-semibold tracking-wide text-[#E6EDF3]">Kerensky &amp; Pentagon Cluster Map</h2>
              <p className="text-xs text-[#92A2B3]">Click any world to inspect Clan enclaves and resources</p>
            </div>
            <Compass className="h-4 w-4 text-[#D99B26]" />
          </div>

          <div className="grid md:grid-cols-12">
            <div className="md:col-span-8 relative bg-[#090E14] p-3">
              <svg viewBox="0 0 100 92" className="w-full h-[320px] select-none">
                {/* Orbital guide rings */}
                <circle cx="50" cy="48" r="24" fill="none" stroke="#1E2A38" strokeWidth="0.35" strokeDasharray="1.5 1.5" />
                <circle cx="50" cy="48" r="39" fill="none" stroke="#17222D" strokeWidth="0.3" strokeDasharray="1 2" />

                {/* Pentagon links */}
                {['Arcadia', 'Babylon', 'Circe', 'Dagda', 'Eden'].map((p, idx, arr) => {
                  const p1 = rules.planets[p];
                  const p2 = rules.planets[arr[(idx + 1) % arr.length]];
                  if (!p1 || !p2) return null;
                  return <line key={p} x1={p1.x} y1={p1.y} x2={p2.x} y2={p2.y} stroke="#243140" strokeWidth="0.35" />;
                })}

                {/* Trade lines from Strana Mechty */}
                <line x1={50} y1={46} x2={64} y2={28} stroke="#D99B26" strokeOpacity="0.35" strokeWidth="0.35" strokeDasharray="1 1" />
                <line x1={64} y1={28} x2={70} y2={60} stroke="#2E8A99" strokeOpacity="0.5" strokeWidth="0.4" />

                {/* Planets */}
                {Object.entries(rules.planets).map(([pname, p]) => {
                  const isSel = selectedPlanet === pname;
                  const mine = clan.enclaves.some((e) => e.planet === pname);
                  const fill = p.sacred ? '#D99B26' : mine ? '#5C8AB8' : p.cluster === 'Pentagon' ? '#708499' : '#3B4C5E';
                  return (
                    <g key={pname} className="cursor-pointer" onClick={() => setSelectedPlanet(pname)}>
                      {isSel && <circle cx={p.x} cy={p.y} r="5.2" fill="none" stroke="#D99B26" strokeWidth="0.6" />}
                      <circle cx={p.x} cy={p.y} r={p.sacred ? 3.2 : p.cluster === 'Pentagon' ? 2.4 : 1.7} fill={fill} />
                      <text
                        x={p.x}
                        y={p.y + (p.sacred ? 6.2 : 5.1)}
                        textAnchor="middle"
                        fill={isSel ? '#F6D37C' : '#B8C5D3'}
                        fontSize={p.sacred ? '3.1' : '2.6'}
                        fontFamily="Barlow Condensed, sans-serif"
                        fontWeight={isSel ? '700' : '500'}
                      >
                        {pname}
                      </text>
                    </g>
                  );
                })}
              </svg>
            </div>

            <div className="md:col-span-4 border-t md:border-t-0 md:border-l border-[#243140] p-4 bg-[#0E151D]">
              <h3 className="font-display text-lg font-semibold text-[#E6EDF3]">{selectedPlanet}</h3>
              <p className="text-[11px] text-[#92A2B3] mb-3">
                {rules.planets[selectedPlanet]?.cluster} Cluster · {rules.planets[selectedPlanet]?.sacred ? 'Sacred World' : `${rules.planets[selectedPlanet]?.enclaves} Enclaves`}
              </p>

              <div className="space-y-2 max-h-[245px] overflow-y-auto pr-1">
                {planetOwners(selectedPlanet).length > 0 ? (
                  planetOwners(selectedPlanet).map((oid) => {
                    const oc = instance.clans[oid];
                    const enc = oc.enclaves.find((e) => e.planet === selectedPlanet);
                    return (
                      <div key={oid} className="rounded border border-[#243140] bg-[#121A23] px-2.5 py-2 text-xs">
                        <div className="flex items-center justify-between gap-2">
                          <span className="font-semibold text-[#E6EDF3]">{oid}</span>
                          <span className="font-mono text-[10px] text-[#D99B26]">Lvl {enc?.level}</span>
                        </div>
                        <div className="mt-0.5 text-[11px] text-[#92A2B3]">
                          {enc?.terrain} · {enc?.structures.length} structures · {enc?.morale}
                        </div>
                      </div>
                    );
                  })
                ) : (
                  <p className="text-xs text-[#92A2B3] leading-relaxed">
                    Unclaimed outer world. Deploy a Jumpship or Bug-Eye to survey for resources and hidden Brian Caches.
                  </p>
                )}
              </div>
            </div>
          </div>

          {/* Enclaves Taxation & Clan Trait Strip */}
          <div className="border-t border-[#243140] p-4 space-y-3">
            <div className="grid gap-3 md:grid-cols-2">
              {clan.enclaves.map((enc) => (
                <div key={enc.id} className="flex flex-wrap items-center justify-between gap-2 rounded-md border border-[#243140] bg-[#0E151D] px-3.5 py-2.5 text-xs">
                  <div>
                    <div className="font-semibold text-[#E6EDF3]">{enc.id} · Pop {enc.level}</div>
                    <div className="text-[11px] text-[#92A2B3]">
                      {enc.terrain} · {enc.classification} · Morale: {enc.morale}
                    </div>
                  </div>
                  <select
                    value={enc.tax}
                    onChange={(e) => onSetTax(enc.id, e.target.value)}
                    aria-label={`Tax level for ${enc.id}`}
                    className="rounded border border-[#2A3847] bg-[#121A23] px-2 py-1 text-[11px] text-[#D99B26]"
                  >
                    {Object.keys(rules.tax_levels).map((t) => (
                      <option key={t} value={t}>Tax: {t}</option>
                    ))}
                  </select>
                </div>
              ))}
            </div>
            {meta && (
              <div className="flex flex-wrap items-center gap-x-5 gap-y-1 text-xs text-[#92A2B3] pt-1">
                <span><strong className="text-[#D99B26] font-medium">{meta.advantage_name}:</strong> {meta.advantage_desc}</span>
                <span><strong className="text-[#E06C75] font-medium">{meta.disadvantage_name}:</strong> {meta.disadvantage_desc}</span>
              </div>
            )}
          </div>
        </section>

        {/* Turn Orders & Turn Stacking Queue */}
        <section className="lg:col-span-5 rounded-lg border border-[#243140] bg-[#121A23]">
          <div className="flex items-center justify-between border-b border-[#243140] px-5 py-3.5">
            <div>
              <h2 className="font-display text-lg font-semibold tracking-wide text-[#E6EDF3]">Turn Orders &amp; Stacking</h2>
              <p className="text-xs text-[#92A2B3]">Submit current turn or stack future turns ahead of time</p>
            </div>
            <Layers className="h-4 w-4 text-[#D99B26]" />
          </div>

          <div className="p-5 space-y-3.5">
            {/* Target turn selector */}
            <div className="flex items-center gap-2">
              <span className="text-xs text-[#92A2B3] whitespace-nowrap">Queue for:</span>
              <div className="flex items-center gap-1 bg-[#0E151D] p-1 rounded-md">
                {[0, 1, 2, 3].map((off) => {
                  const t = instance.turn + off;
                  return (
                    <button
                      key={t}
                      onClick={() => setTargetTurn(t)}
                      className={`whitespace-nowrap shrink-0 rounded px-2.5 py-1 font-mono text-xs tabular-nums transition-colors ${
                        targetTurn === t ? 'bg-[#D99B26] text-[#0B1117] font-semibold' : 'text-[#92A2B3] hover:text-[#E6EDF3]'
                      }`}
                    >
                      T{t}{off === 0 ? ' (Now)' : ''}
                    </button>
                  );
                })}
              </div>
            </div>

            {/* Research */}
            <div>
              <label className="mb-1 block text-xs text-[#92A2B3]">
                R&amp;D Project {clan.active_research ? `(Active: ${clan.active_research.id} · ${clan.active_research.progress}/${clan.active_research.required})` : `(Pool: ${clan.rd_pts} pts)`}
              </label>
              <select
                value={researchId}
                onChange={(e) => setResearchId(e.target.value)}
                disabled={Boolean(clan.active_research)}
                className="w-full rounded border border-[#2A3847] bg-[#0B1117] px-2.5 py-2 text-xs text-[#E6EDF3] disabled:opacity-50"
              >
                <option value="">{clan.active_research ? 'Research already in progress' : '— Select technology —'}</option>
                {availTechs.map((t) => (
                  <option key={t.id} value={t.id}>[{t.cat === 'Military' ? 'MIL' : 'CIV'}] {t.id} {t.name} — {t.desc}</option>
                ))}
              </select>
            </div>

            {/* Build Structure */}
            <div className="grid grid-cols-2 gap-2">
              <div>
                <label className="mb-1 block text-xs text-[#92A2B3]">Construct Structure</label>
                <select value={buildStruct} onChange={(e) => setBuildStruct(e.target.value)} className="w-full rounded border border-[#2A3847] bg-[#0B1117] px-2.5 py-2 text-xs text-[#E6EDF3]">
                  <option value="">— None —</option>
                  {Object.entries(rules.structures).filter(([n]) => n !== 'Clan HQ').map(([n, s]) => (
                    <option key={n} value={n}>{n} ({s.cost}CB, {s.cm}CM)</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="mb-1 block text-xs text-[#92A2B3]">Target Enclave</label>
                <select value={buildStructEnc} onChange={(e) => setBuildStructEnc(e.target.value)} className="w-full rounded border border-[#2A3847] bg-[#0B1117] px-2.5 py-2 text-xs text-[#E6EDF3]">
                  {clan.enclaves.map((e) => <option key={e.id} value={e.id}>{e.id}</option>)}
                </select>
              </div>
            </div>

            {/* Build Units & Warships */}
            <div className="grid grid-cols-2 gap-2">
              <div>
                <label className="mb-1 block text-xs text-[#92A2B3]">Commission Trinary</label>
                <select value={buildUnit} onChange={(e) => setBuildUnit(e.target.value)} className="w-full rounded border border-[#2A3847] bg-[#0B1117] px-2.5 py-2 text-xs text-[#E6EDF3]">
                  <option value="">— None —</option>
                  {Object.entries(rules.trinary_types).slice(0, 14).map(([code, u]) => (
                    <option key={code} value={code}>{code} ({u.cost}CB, {u.lim}LIM)</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="mb-1 block text-xs text-[#92A2B3]">Launch Warship</label>
                <select value={buildWarship} onChange={(e) => setBuildWarship(e.target.value)} className="w-full rounded border border-[#2A3847] bg-[#0B1117] px-2.5 py-2 text-xs text-[#E6EDF3]">
                  <option value="">— None —</option>
                  {Object.entries(rules.naval_types).filter(([n]) => !['Dropship', 'Jumpship'].includes(n)).slice(0, 12).map(([n, w]) => (
                    <option key={n} value={n}>{n} ({w.cost}CB, {w.hm}HM)</option>
                  ))}
                </select>
              </div>
            </div>

            {/* Convert Materials */}
            <div>
              <label className="mb-1 block text-xs text-[#92A2B3]">Industrial Complex Conversion</label>
              <select value={convertMat} onChange={(e) => setConvertMat(e.target.value)} className="w-full rounded border border-[#2A3847] bg-[#0B1117] px-2.5 py-2 text-xs text-[#E6EDF3]">
                <option value="">— Skip conversion —</option>
                <option value="Construction">Construction Material (2 Min, 2 Fibre, 2 Gas/Chem)</option>
                <option value="Light Industrial">Light Industrial Material (2 Min, 2 Gems, 2 Gas/Chem)</option>
                <option value="Heavy Industrial">Heavy Industrial Material (3 Min, 3 Gems, 3 Gas/Chem)</option>
                <option value="Consumer">Consumer Material (5 Gas, 5 Grain, 5 Meat)</option>
              </select>
            </div>

            {/* Queue Batchall */}
            <div className="grid grid-cols-3 gap-2">
              <div className="col-span-2">
                <label className="mb-1 block text-xs text-[#92A2B3]">Issue Trial / Batchall (Optional)</label>
                <select value={batchallTarget} onChange={(e) => setBatchallTarget(e.target.value)} className="w-full rounded border border-[#2A3847] bg-[#0B1117] px-2.5 py-2 text-xs text-[#E6EDF3]">
                  <option value="">— No Trial —</option>
                  {rules.clan_list.filter((cn) => cn !== clan.id).map((cn) => (
                    <option key={cn} value={cn}>Challenge {cn}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="mb-1 block text-xs text-[#92A2B3]">Scale</label>
                <select value={batchallType} onChange={(e) => setBatchallType(e.target.value as any)} className="w-full rounded border border-[#2A3847] bg-[#0B1117] px-2.5 py-2 text-xs text-[#E6EDF3]">
                  <option>Minor</option>
                  <option>Normal</option>
                  <option>Greater</option>
                </select>
              </div>
            </div>

            <button
              onClick={handleQueue}
              disabled={submitting}
              className="flex w-full items-center justify-center gap-2 rounded-md bg-[#D99B26] px-4 py-2.5 text-sm font-semibold text-[#0B1117] transition-colors hover:bg-[#ECA92E] disabled:opacity-50"
            >
              {targetTurn === instance.turn ? <Check className="h-4 w-4" /> : <Plus className="h-4 w-4" />}
              {targetTurn === instance.turn ? `Submit Turn ${targetTurn} Orders` : `Stack Orders for Turn ${targetTurn}`}
            </button>

            {/* Stacked Orders Queue */}
            <div className="border-t border-[#243140] pt-3">
              <div className="mb-2 flex items-center justify-between text-xs text-[#92A2B3]">
                <span>Queued Turn Stack</span>
                <span className="font-mono tabular-nums">{stackedEntries.length} queued</span>
              </div>
              {stackedEntries.length === 0 ? (
                <p className="text-xs text-[#6C7D90]">No orders queued yet. Submit Turn {instance.turn} or pre-stack future turns.</p>
              ) : (
                <div className="space-y-1.5">
                  {stackedEntries.map(([tStr, ord]) => {
                    const summaryBits: string[] = [];
                    if (ord.research_id) summaryBits.push(`R&D ${ord.research_id}`);
                    if (ord.convert_material?.type) summaryBits.push(`Convert ${ord.convert_material.type}`);
                    if (ord.build_structures?.length) summaryBits.push(`Build ${ord.build_structures[0].type}`);
                    if (ord.build_units?.length) summaryBits.push(`Train ${ord.build_units[0].type}`);
                    if (ord.build_warships?.length) summaryBits.push(`Ship ${ord.build_warships[0].type}`);
                    if (ord.batchall) summaryBits.push(`Trial vs ${ord.batchall.target_clan}`);
                    return (
                      <div key={tStr} className="flex items-center justify-between rounded border border-[#243140] bg-[#0E151D] px-3 py-2 text-xs">
                        <div className="min-w-0 pr-2">
                          <span className="font-mono font-semibold text-[#D99B26]">T{tStr}</span>
                          <span className="ml-2 text-[#D8E2EC] truncate">{summaryBits.join(' · ') || 'Hold / Stand Ready'}</span>
                        </div>
                        <button
                          onClick={() => onDeleteStacked(Number(tStr))}
                          className="shrink-0 text-[#92A2B3] hover:text-[#E06C75]"
                          aria-label={`Remove Turn ${tStr} stacked order`}
                        >
                          <Trash2 className="h-3.5 w-3.5" />
                        </button>
                      </div>
                    );
                  })}
                </div>
              )}
            </div>
          </div>
        </section>
      </div>

      {/* Bottom Split: Caste Levels + Build Queue / Last Turn Report */}
      <div className="grid gap-6 md:grid-cols-2">
        <section className="rounded-lg border border-[#243140] bg-[#121A23] p-5">
          <h3 className="font-display text-lg font-semibold text-[#E6EDF3] mb-3">Castes &amp; Society (Section 4.0)</h3>
          <div className="grid gap-4 sm:grid-cols-2">
            <div className="space-y-2">
              <div className="text-[11px] font-medium text-[#92A2B3]">Warrior Sub-Castes</div>
              {Object.entries(clan.warrior_subcastes).map(([name, lvl]) => {
                const cost = (rules.caste_upgrade_costs[String(lvl)] || 75) - (clan.id === 'Ghost Bear' ? 5 : 0);
                return (
                  <div key={name} className="flex items-center justify-between rounded border border-[#243140] bg-[#0E151D] px-3 py-2 text-xs">
                    <div>
                      <div className="font-medium text-[#E6EDF3]">{name}</div>
                      <div className="font-mono text-[11px] text-[#92A2B3]">Level {lvl} / 5</div>
                    </div>
                    {lvl < 5 && (
                      <button
                        onClick={() => onUpgradeCaste(name, true)}
                        className="inline-flex items-center gap-1 rounded bg-[#1E2A38] px-2 py-1 font-mono text-[11px] text-[#D99B26] hover:bg-[#2B3B4E]"
                      >
                        <ArrowUpCircle className="h-3 w-3" /> {cost}
                      </button>
                    )}
                  </div>
                );
              })}
            </div>
            <div className="space-y-2">
              <div className="text-[11px] font-medium text-[#92A2B3]">Lower Castes</div>
              {Object.entries(clan.lower_castes).map(([name, lvl]) => {
                const base = rules.caste_upgrade_costs[String(lvl)] || 75;
                const cost = base - (clan.id === 'Ghost Bear' ? 5 : 0) + (clan.id === 'Smoke Jaguar' ? 15 : 0);
                return (
                  <div key={name} className="flex items-center justify-between rounded border border-[#243140] bg-[#0E151D] px-3 py-2 text-xs">
                    <div>
                      <div className="font-medium text-[#E6EDF3]">{name}</div>
                      <div className="font-mono text-[11px] text-[#92A2B3]">Lvl {lvl} · {clan.caste_morale[name] || 'Neutral'}</div>
                    </div>
                    {lvl < 5 && (
                      <button
                        onClick={() => onUpgradeCaste(name, false)}
                        className="inline-flex items-center gap-1 rounded bg-[#1E2A38] px-2 py-1 font-mono text-[11px] text-[#D99B26] hover:bg-[#2B3B4E]"
                      >
                        <ArrowUpCircle className="h-3 w-3" /> {cost}
                      </button>
                    )}
                  </div>
                );
              })}
            </div>
          </div>
        </section>

        <section className="rounded-lg border border-[#243140] bg-[#121A23] p-5">
          <h3 className="font-display text-lg font-semibold text-[#E6EDF3] mb-3">Build Queue &amp; Turn Dispatch</h3>
          {clan.build_queue.length > 0 && (
            <div className="mb-4 space-y-1.5">
              {clan.build_queue.map((item, i) => (
                <div key={i} className="flex items-center justify-between rounded border border-[#243140] bg-[#0E151D] px-3 py-2 text-xs">
                  <span className="text-[#E6EDF3]">{item.type} ({item.kind})</span>
                  <span className="font-mono text-[#D99B26] tabular-nums">{item.turns_left}t left</span>
                </div>
              ))}
            </div>
          )}
          <div className="space-y-1.5 max-h-48 overflow-y-auto pr-1">
            {(clan.last_report.length > 0 ? clan.last_report : instance.events_log.slice(0, 6).map((e) => e.text)).map((line, i) => (
              <div key={i} className="rounded bg-[#0E151D] px-3 py-2 text-xs text-[#B8C5D3]">{line}</div>
            ))}
          </div>
        </section>
      </div>
    </div>
  );
}
