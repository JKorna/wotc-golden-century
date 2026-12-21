import React from 'react';
import { Plus, Play, Trash2, Clock, Users, Swords } from 'lucide-react';
import type { InstanceSummary } from '../types';

interface Props {
  instances: InstanceSummary[];
  onCreateClick: () => void;
  onEnterInstance: (instId: string, openJoin?: boolean) => void;
  onDeleteInstance: (instId: string) => void;
}

export default function LobbyView({ instances, onCreateClick, onEnterInstance, onDeleteInstance }: Props) {
  return (
    <div className="min-h-screen bg-[#0B1117] text-[#E6EDF3]">
      {/* Clean 3-zone Top Bar Contract */}
      <header className="border-b border-[#243140] bg-[#0E151D]">
        <div className="mx-auto flex max-w-7xl items-center justify-between gap-8 px-6 py-4">
          <a href="#top" className="font-display text-xl font-bold tracking-wider text-[#E6EDF3] whitespace-nowrap shrink-0">
            War of the Clans
          </a>
          <nav className="hidden items-center gap-7 text-sm font-medium text-[#92A2B3] md:flex">
            <a href="#campaigns" className="hover:text-[#E6EDF3] transition-colors whitespace-nowrap shrink-0">Campaigns</a>
            <a href="#systems" className="hover:text-[#E6EDF3] transition-colors whitespace-nowrap shrink-0">Rules Engine</a>
            <a href="#pillars" className="hover:text-[#E6EDF3] transition-colors whitespace-nowrap shrink-0">Multiplayer</a>
          </nav>
          <button
            onClick={onCreateClick}
            className="whitespace-nowrap shrink-0 rounded-md bg-[#D99B26] px-4 py-2 text-xs font-semibold text-[#0B1117] transition-colors hover:bg-[#ECA92E]"
          >
            New Campaign
          </button>
        </div>
      </header>

      {/* Atmospheric Hero Banner */}
      <section className="relative overflow-hidden border-b border-[#243140]">
        <img
          src="/src/assets/images/hero_kerensky_cluster_1797850081922.jpg"
          alt="Kerensky Cluster orbital view"
          referrerPolicy="no-referrer"
          className="h-[340px] w-full object-cover object-center opacity-70"
        />
        <div className="absolute inset-0 bg-gradient-to-t from-[#0B1117] via-[#0B1117]/65 to-[#0B1117]/25" />
        <div className="absolute inset-0 mx-auto flex max-w-7xl flex-col justify-end px-6 pb-10">
          <p className="mb-2 text-xs font-medium tracking-wider text-[#D99B26]">
            Dawn of the Golden Century · Year 2834 · Kerensky Cluster
          </p>
          <h1 className="font-display max-w-2xl text-4xl font-bold leading-tight tracking-wide text-[#E6EDF3] sm:text-5xl text-balance">
            Command Your Clan Across the Pentagon Worlds
          </h1>
          <p className="mt-3 max-w-xl text-sm leading-relaxed text-[#B8C5D3]">
            Multiplayer turn-based strategy powered by a Python rules engine implementing the complete War of the Clans rulebook, custom Clan setup, drag-and-drop inventory, turn stacking, lore-accurate AI, and frame-by-frame battle replays.
          </p>
          <div className="mt-6 flex flex-wrap items-center gap-3">
            <button
              onClick={onCreateClick}
              className="inline-flex items-center gap-2 whitespace-nowrap shrink-0 rounded-md bg-[#D99B26] px-5 py-2.5 text-sm font-semibold text-[#0B1117] transition-colors hover:bg-[#ECA92E]"
            >
              <Plus className="h-4 w-4" />
              Create Game Instance
            </button>
            {instances[0] && (
              <button
                onClick={() => onEnterInstance(instances[0].id, false)}
                className="inline-flex items-center gap-2 whitespace-nowrap shrink-0 rounded-md border border-[#3A4D62] bg-[#121A23]/90 px-5 py-2.5 text-sm font-medium text-[#E6EDF3] transition-colors hover:bg-[#1E2A38]"
              >
                <Play className="h-4 w-4 text-[#D99B26]" />
                Enter {instances[0].name}
              </button>
            )}
          </div>
        </div>
      </section>

      {/* Active Game Instances Table */}
      <main className="mx-auto max-w-7xl px-6 py-10 space-y-12">
        <section id="campaigns">
          <div className="mb-4 flex items-center justify-between gap-4">
            <div>
              <h2 className="font-display text-2xl font-semibold tracking-wide text-[#E6EDF3]">Active Game Instances</h2>
              <p className="text-xs text-[#92A2B3]">Multiple parallel campaigns with independent tick rates, turn queues, and chat rooms</p>
            </div>
            <span className="font-mono text-xs tabular-nums text-[#92A2B3]">{instances.length} active</span>
          </div>

          <div className="overflow-x-auto rounded-lg border border-[#243140] bg-[#121A23]">
            <table className="w-full min-w-[680px] text-left text-sm">
              <thead className="border-b border-[#243140] bg-[#0E151D] text-xs font-medium text-[#92A2B3]">
                <tr>
                  <th className="px-4 py-3">Campaign</th>
                  <th className="px-4 py-3">Turn &amp; Phase</th>
                  <th className="px-4 py-3">Tick Rate</th>
                  <th className="px-4 py-3">Players Ready</th>
                  <th className="px-4 py-3">Spirit of Kerensky</th>
                  <th className="px-4 py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#1E2A38]">
                {instances.map((inst) => (
                  <tr key={inst.id} className="transition-colors hover:bg-[#18222E]">
                    <td className="px-4 py-3.5">
                      <div className="font-semibold text-[#E6EDF3]">{inst.name}</div>
                      <div className="mt-0.5 text-xs text-[#92A2B3] font-mono">
                        {inst.battle_count} battles recorded · ID {inst.id.slice(0, 10)}
                      </div>
                    </td>
                    <td className="px-4 py-3.5">
                      <div className="font-mono text-xs tabular-nums text-[#E6EDF3]">
                        Turn {inst.turn} · {inst.year} Q{inst.quarter}
                      </div>
                      <div className="mt-0.5 text-xs text-[#D99B26]">{inst.phase}</div>
                    </td>
                    <td className="px-4 py-3.5 font-mono text-xs tabular-nums text-[#B8C5D3]">
                      <span className="inline-flex items-center gap-1.5">
                        <Clock className="h-3.5 w-3.5 text-[#92A2B3]" />
                        {inst.tick_rate_seconds === 0 ? 'All-Ready / Manual' : `${inst.tick_rate_seconds}s tick`}
                      </span>
                    </td>
                    <td className="px-4 py-3.5 font-mono text-xs tabular-nums text-[#B8C5D3]">
                      <span className="inline-flex items-center gap-1.5">
                        <Users className="h-3.5 w-3.5 text-[#92A2B3]" />
                        {inst.human_clans.length === 0
                          ? 'Open (19 AI)'
                          : `${inst.ready_clans.length}/${inst.human_clans.length} ready`}
                      </span>
                    </td>
                    <td className="px-4 py-3.5 text-xs text-[#D8E2EC]">{inst.spirit_of_kerensky}</td>
                    <td className="px-4 py-3.5">
                      <div className="flex items-center justify-end gap-2">
                        <button
                          onClick={() => onEnterInstance(inst.id, true)}
                          className="whitespace-nowrap shrink-0 rounded-md border border-[#3A4D62] bg-[#18222E] px-3 py-1.5 text-xs font-medium text-[#E6EDF3] hover:border-[#D99B26]"
                        >
                          Join Clan
                        </button>
                        <button
                          onClick={() => onEnterInstance(inst.id, false)}
                          className="whitespace-nowrap shrink-0 rounded-md bg-[#D99B26] px-3 py-1.5 text-xs font-semibold text-[#0B1117] hover:bg-[#ECA92E]"
                        >
                          Observe
                        </button>
                        {instances.length > 1 && (
                          <button
                            onClick={() => onDeleteInstance(inst.id)}
                            className="rounded-md p-1.5 text-[#92A2B3] hover:bg-[#9E2A2B]/20 hover:text-[#F5B7B1]"
                            aria-label={`Delete ${inst.name}`}
                          >
                            <Trash2 className="h-4 w-4" />
                          </button>
                        )}
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        {/* Feature Overview */}
        <section id="systems" className="grid gap-6 border-t border-[#243140] pt-10 md:grid-cols-3">
          <div id="pillars">
            <h3 className="font-display text-xl font-semibold text-[#E6EDF3]">Turn Stacking &amp; Tick Engine</h3>
            <p className="mt-2 text-sm leading-relaxed text-[#92A2B3]">
              Runs immediately when every human player submits their orders, or automatically on each campaign’s custom tick interval. Queue orders multiple turns ahead and revise them before execution.
            </p>
          </div>
          <div>
            <h3 className="font-display text-xl font-semibold text-[#E6EDF3]">Drag-and-Drop Logistics</h3>
            <p className="mt-2 text-sm leading-relaxed text-[#92A2B3]">
              Reassign Trinaries between Clusters, Strategic Reserve, and Dropships; dock Dropships to Jumpships and Warships enforcing docking collars; allocate Characters and convert raw resources into industrial stock.
            </p>
          </div>
          <div>
            <h3 className="font-display text-xl font-semibold text-[#E6EDF3]">BattleTech Lore AI &amp; Viewer</h3>
            <p className="mt-2 text-sm leading-relaxed text-[#92A2B3]">
              All 19 Golden Century Clans fight, research, trade, and speak in character using authentic traits—Coyote labs, Sea Fox markets, Snow Raven fleets, Smoke Jaguar aggression, and Wolf defenses.
            </p>
          </div>
        </section>
      </main>
    </div>
  );
}
