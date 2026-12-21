import React, { useState, useEffect } from 'react';
import { Play, Pause, SkipBack, SkipForward, Swords } from 'lucide-react';
import type { GameInstance, RulesBundle, BattleReport } from '../types';

interface Props {
  instance: GameInstance;
  activeClanId: string;
  rules: RulesBundle;
  onLaunchBattle: (payload: Record<string, any>) => Promise<BattleReport>;
}

export default function BattleViewer({ instance, activeClanId, rules, onLaunchBattle }: Props) {
  const [selectedId, setSelectedId] = useState<string>(instance.battles[0]?.id || '');
  const [frameIdx, setFrameIdx] = useState<number>(0);
  const [playing, setPlaying] = useState<boolean>(false);
  const [speedMs, setSpeedMs] = useState<number>(1100);

  // Instant Batchall Launcher state
  const [showLauncher, setShowLauncher] = useState<boolean>(false);
  const [atkClan, setAtkClan] = useState<string>(activeClanId);
  const [defClan, setDefClan] = useState<string>(activeClanId === 'Jade Falcon' ? 'Wolf' : 'Jade Falcon');
  const [battleType, setBattleType] = useState<'ground' | 'space'>('ground');
  const [trialType, setTrialType] = useState<string>('Normal');
  const [terrain, setTerrain] = useState<string>('Mountain');
  const [safcon, setSafcon] = useState<boolean>(true);
  const [hegira, setHegira] = useState<boolean>(true);
  const [atkTactic, setAtkTactic] = useState<string>('Frontal Assault');
  const [defTactic, setDefTactic] = useState<string>('Defence in Depth');
  const [launching, setLaunching] = useState<boolean>(false);
  const [error, setError] = useState<string>('');

  const battle = instance.battles.find((b) => b.id === selectedId) || instance.battles[0];
  const frame = battle?.frames[Math.min(frameIdx, (battle?.frames.length || 1) - 1)];

  useEffect(() => {
    if (!battle && instance.battles[0]) {
      setSelectedId(instance.battles[0].id);
      setFrameIdx(0);
    }
  }, [instance.battles, battle]);

  useEffect(() => {
    if (!playing || !battle) return;
    if (frameIdx >= battle.frames.length - 1) {
      setPlaying(false);
      return;
    }
    const timer = setTimeout(() => setFrameIdx((i) => Math.min(battle.frames.length - 1, i + 1)), speedMs);
    return () => clearTimeout(timer);
  }, [playing, frameIdx, battle, speedMs]);

  const handleLaunch = async () => {
    setError('');
    setLaunching(true);
    try {
      const b = await onLaunchBattle({
        attacker_clan: atkClan,
        defender_clan: defClan,
        battle_type: battleType,
        trial_type: trialType,
        terrain,
        safcon,
        hegira,
        attacker_tactic: atkTactic,
        defender_tactic: defTactic,
      });
      setSelectedId(b.id);
      setFrameIdx(0);
      setPlaying(true);
      setShowLauncher(false);
    } catch (e: any) {
      setError(e.message || 'Could not resolve battle');
    } finally {
      setLaunching(false);
    }
  };

  const heroImg = battle?.battle_type === 'space'
    ? '/src/assets/images/space_warship_fleet_1797850082698.jpg'
    : '/src/assets/images/battle_mech_field_1797850082512.jpg';

  const statusLabel = (st: string) => {
    if (st === 'destroyed') return 'DESTROYED';
    if (st === 'retreated') return 'HEGIRA';
    if (st === 'routed') return 'ROUTED';
    return 'ACTIVE';
  };

  return (
    <div className="space-y-5">
      {/* Header + Launcher Toggle */}
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-[#243140] bg-[#121A23] px-5 py-3.5">
        <div>
          <h2 className="font-display text-2xl font-semibold tracking-wide text-[#E6EDF3]">Tactical Battle Viewer</h2>
          <p className="text-xs text-[#92A2B3]">Section 15.0 exact odds chart, Air Superiority, Hegira, Safcon &amp; Isorla replay engine</p>
        </div>
        <button
          onClick={() => setShowLauncher((v) => !v)}
          className="inline-flex items-center gap-2 whitespace-nowrap shrink-0 rounded-md bg-[#D99B26] px-4 py-2 text-xs font-semibold text-[#0B1117] hover:bg-[#ECA92E]"
        >
          <Swords className="h-4 w-4" />
          {showLauncher ? 'Close Trial Composer' : 'Launch Trial / Batchall'}
        </button>
      </div>

      {/* Inline Trial Launcher */}
      {showLauncher && (
        <div className="rounded-lg border border-[#D99B26]/60 bg-[#121A23] p-5 space-y-4">
          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
            <div>
              <label className="mb-1 block text-xs text-[#92A2B3]">Attacker Clan</label>
              <select value={atkClan} onChange={(e) => setAtkClan(e.target.value)} className="w-full rounded border border-[#2A3847] bg-[#0B1117] px-2.5 py-2 text-xs text-[#E6EDF3]">
                {rules.clan_list.map((c) => <option key={c}>{c}</option>)}
              </select>
            </div>
            <div>
              <label className="mb-1 block text-xs text-[#92A2B3]">Defender Clan</label>
              <select value={defClan} onChange={(e) => setDefClan(e.target.value)} className="w-full rounded border border-[#2A3847] bg-[#0B1117] px-2.5 py-2 text-xs text-[#E6EDF3]">
                {rules.clan_list.map((c) => <option key={c}>{c}</option>)}
              </select>
            </div>
            <div>
              <label className="mb-1 block text-xs text-[#92A2B3]">Theatre &amp; Trial Scale</label>
              <div className="grid grid-cols-2 gap-2">
                <select value={battleType} onChange={(e) => setBattleType(e.target.value as any)} className="rounded border border-[#2A3847] bg-[#0B1117] px-2 py-2 text-xs text-[#E6EDF3]">
                  <option value="ground">Ground</option>
                  <option value="space">Space</option>
                </select>
                <select value={trialType} onChange={(e) => setTrialType(e.target.value)} className="rounded border border-[#2A3847] bg-[#0B1117] px-2 py-2 text-xs text-[#E6EDF3]">
                  <option>Lesser</option>
                  <option>Minor</option>
                  <option>Normal</option>
                  <option>Greater</option>
                  <option>Major</option>
                </select>
              </div>
            </div>
            <div>
              <label className="mb-1 block text-xs text-[#92A2B3]">Terrain</label>
              <select value={terrain} onChange={(e) => setTerrain(e.target.value)} className="w-full rounded border border-[#2A3847] bg-[#0B1117] px-2.5 py-2 text-xs text-[#E6EDF3]">
                {Object.keys(rules.terrains).map((t) => <option key={t}>{t}</option>)}
              </select>
            </div>
          </div>

          <div className="flex flex-wrap items-center justify-between gap-4 border-t border-[#243140] pt-3">
            <div className="flex flex-wrap items-center gap-4 text-xs text-[#D8E2EC]">
              <label className="inline-flex items-center gap-2 cursor-pointer">
                <input type="checkbox" checked={safcon} onChange={(e) => setSafcon(e.target.checked)} className="accent-[#D99B26]" />
                Grant Safcon
              </label>
              <label className="inline-flex items-center gap-2 cursor-pointer">
                <input type="checkbox" checked={hegira} onChange={(e) => setHegira(e.target.checked)} className="accent-[#D99B26]" />
                Grant Hegira
              </label>
              <select value={atkTactic} onChange={(e) => setAtkTactic(e.target.value)} className="rounded border border-[#2A3847] bg-[#0B1117] px-2 py-1 text-xs">
                {(battleType === 'space' ? rules.space_tactics : rules.ground_tactics).filter((t) => t.side === 'attacker').map((t) => (
                  <option key={t.id} value={t.id}>Atk: {t.id}</option>
                ))}
              </select>
              <select value={defTactic} onChange={(e) => setDefTactic(e.target.value)} className="rounded border border-[#2A3847] bg-[#0B1117] px-2 py-1 text-xs">
                {(battleType === 'space' ? rules.space_tactics : rules.ground_tactics).filter((t) => t.side === 'defender').map((t) => (
                  <option key={t.id} value={t.id}>Def: {t.id}</option>
                ))}
              </select>
            </div>
            <div className="flex items-center gap-3">
              {error && <span className="text-xs text-[#E06C75]">{error}</span>}
              <button
                onClick={handleLaunch}
                disabled={launching}
                className="rounded-md bg-[#D99B26] px-4 py-2 text-xs font-semibold text-[#0B1117] hover:bg-[#ECA92E] disabled:opacity-50"
              >
                {launching ? 'Resolving...' : 'Resolve & Replay Battle'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Main Split: Archive List + Replay Stage */}
      <div className="grid gap-5 lg:grid-cols-12 items-start">
        <aside className="lg:col-span-3 rounded-lg border border-[#243140] bg-[#121A23] overflow-hidden">
          <div className="border-b border-[#243140] px-4 py-3 text-xs font-semibold text-[#92A2B3]">
            Recorded Trials ({instance.battles.length})
          </div>
          <div className="divide-y divide-[#1E2A38] max-h-[540px] overflow-y-auto">
            {instance.battles.map((b) => {
              const active = battle?.id === b.id;
              return (
                <button
                  key={b.id}
                  onClick={() => { setSelectedId(b.id); setFrameIdx(0); setPlaying(false); }}
                  className={`w-full text-left px-4 py-3 transition-colors ${active ? 'bg-[#1E2A38]' : 'hover:bg-[#18222E]'}`}
                >
                  <div className="text-xs font-semibold text-[#E6EDF3]">
                    {b.attacker_clan} vs {b.defender_clan}
                  </div>
                  <div className="mt-0.5 text-[11px] text-[#92A2B3] font-mono">
                    T{b.turn} · {b.battle_type} · {b.planet}-{b.enclave_idx}
                  </div>
                  <div className="mt-1 text-[11px] text-[#D99B26]">
                    Victor: {b.winner} ({b.rounds} rds)
                  </div>
                </button>
              );
            })}
            {instance.battles.length === 0 && (
              <div className="p-6 text-center text-xs text-[#6C7D90]">No battles recorded yet. Launch a Trial above.</div>
            )}
          </div>
        </aside>

        <section className="lg:col-span-9 rounded-lg border border-[#243140] bg-[#121A23] overflow-hidden">
          {battle && frame ? (
            <>
              {/* Atmospheric Backdrop Header */}
              <div className="relative h-44 overflow-hidden border-b border-[#243140]">
                <img
                  src={heroImg}
                  alt={battle.battle_type === 'space' ? 'Space naval battle' : 'Ground battlemech clash'}
                  referrerPolicy="no-referrer"
                  className="h-full w-full object-cover object-center opacity-60"
                />
                <div className="absolute inset-0 bg-gradient-to-t from-[#121A23] via-[#121A23]/65 to-transparent" />
                <div className="absolute inset-0 flex flex-col justify-end px-6 pb-4">
                  <div className="text-xs font-medium text-[#D99B26]">
                    Turn {battle.turn} · {battle.trial_type} Trial ({battle.battle_type}) · {battle.planet}-{battle.enclave_idx} ({battle.terrain})
                  </div>
                  <h3 className="font-display text-3xl font-bold tracking-wide text-[#E6EDF3]">
                    {battle.attacker_clan} vs {battle.defender_clan}
                  </h3>
                  <div className="mt-1 text-xs text-[#B8C5D3]">
                    Objective: {battle.objective} · Phase: <span className="text-[#E6EDF3] font-medium">{frame.phase}</span> · Round {frame.round}
                  </div>
                </div>
              </div>

              {/* Playback Controls */}
              <div className="flex flex-wrap items-center justify-between gap-4 border-b border-[#243140] bg-[#0E151D] px-6 py-3">
                <div className="flex items-center gap-2">
                  <button onClick={() => { setPlaying(false); setFrameIdx((i) => Math.max(0, i - 1)); }} className="rounded bg-[#18222E] p-2 hover:bg-[#243140]" aria-label="Previous round">
                    <SkipBack className="h-4 w-4" />
                  </button>
                  <button onClick={() => { if (frameIdx >= battle.frames.length - 1) setFrameIdx(0); setPlaying((p) => !p); }} className="inline-flex items-center gap-1.5 rounded bg-[#D99B26] px-3.5 py-2 text-xs font-semibold text-[#0B1117] hover:bg-[#ECA92E]">
                    {playing ? <Pause className="h-3.5 w-3.5" /> : <Play className="h-3.5 w-3.5" />}
                    {playing ? 'Pause' : 'Play Replay'}
                  </button>
                  <button onClick={() => { setPlaying(false); setFrameIdx((i) => Math.min(battle.frames.length - 1, i + 1)); }} className="rounded bg-[#18222E] p-2 hover:bg-[#243140]" aria-label="Next round">
                    <SkipForward className="h-4 w-4" />
                  </button>
                  <select value={speedMs} onChange={(e) => setSpeedMs(Number(e.target.value))} className="ml-2 rounded border border-[#2A3847] bg-[#121A23] px-2 py-1.5 font-mono text-xs text-[#E6EDF3]">
                    <option value={1400}>1x</option>
                    <option value={700}>2x</option>
                    <option value={350}>4x</option>
                  </select>
                </div>
                <div className="flex flex-1 items-center gap-3 min-w-[200px]">
                  <input
                    type="range"
                    min={0}
                    max={battle.frames.length - 1}
                    value={frameIdx}
                    onChange={(e) => { setPlaying(false); setFrameIdx(Number(e.target.value)); }}
                    className="w-full accent-[#D99B26]"
                  />
                  <span className="font-mono text-xs tabular-nums text-[#92A2B3] shrink-0">
                    {frameIdx + 1}/{battle.frames.length}
                  </span>
                </div>
              </div>

              {/* Active Frame Narrative + Odds Readout */}
              <div className="border-b border-[#243140] bg-[#151E28] px-6 py-4">
                <p className="text-sm text-[#E6EDF3] leading-relaxed">{frame.summary}</p>
                {frame.details?.raw_d6 !== undefined && (
                  <div className="mt-2.5 flex flex-wrap gap-x-6 gap-y-1 font-mono text-xs tabular-nums text-[#92A2B3]">
                    <span>Dice Roll: <strong className="text-[#D99B26]">{frame.details.raw_d6}</strong> (eff {frame.details.effective_roll})</span>
                    <span>Odds: <strong className="text-[#E6EDF3]">{frame.details.odds_pct}%</strong></span>
                    <span>Initiative: <strong className="text-[#E6EDF3]">{frame.details.initiative_holder}</strong></span>
                  </div>
                )}
              </div>

              {/* Opposing Forces Grid */}
              <div className="grid gap-5 p-6 md:grid-cols-2">
                {[
                  { side: 'Attacker', clanName: battle.attacker_clan, units: frame.attacker_units },
                  { side: 'Defender', clanName: battle.defender_clan, units: frame.defender_units },
                ].map(({ side, clanName, units }) => (
                  <div key={side} className="space-y-2.5">
                    <div className="flex items-center justify-between border-b border-[#243140] pb-2">
                      <span className="font-display text-lg font-semibold text-[#E6EDF3]">{clanName}</span>
                      <span className="text-xs text-[#92A2B3]">{side}</span>
                    </div>
                    {units.map((u) => {
                      const hp = Math.max(0, Math.min(100, u.health));
                      const barColor = hp > 60 ? '#22C55E' : hp > 25 ? '#D99B26' : '#E06C75';
                      return (
                        <div key={u.id} className="rounded-md border border-[#243140] bg-[#0E151D] p-3">
                          <div className="flex items-center justify-between gap-2 text-xs">
                            <span className="font-semibold text-[#E6EDF3] truncate">{u.name}</span>
                            <span className="font-mono text-[10px] text-[#92A2B3] shrink-0">
                              {u.type} · {u.crew} · {statusLabel(u.status)}
                            </span>
                          </div>
                          <div className="mt-2 flex items-center gap-3">
                            <div className="h-2 flex-1 overflow-hidden rounded-full bg-[#1C2733]">
                              <div className="h-full transition-all duration-300" style={{ width: `${hp}%`, backgroundColor: barColor }} />
                            </div>
                            <span className="font-mono text-xs tabular-nums text-[#E6EDF3] w-11 text-right">{hp.toFixed(0)}%</span>
                          </div>
                        </div>
                      );
                    })}
                  </div>
                ))}
              </div>
            </>
          ) : (
            <div className="p-12 text-center text-sm text-[#92A2B3]">Select or launch a Trial to inspect its frame-by-frame combat replay.</div>
          )}
        </section>
      </div>
    </div>
  );
}
