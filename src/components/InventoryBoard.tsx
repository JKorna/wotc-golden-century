import React, { useState } from 'react';
import { GripVertical, Package, Rocket, Users, ArrowRight } from 'lucide-react';
import type { ClanState, RulesBundle } from '../types';

interface Props {
  clan: ClanState;
  rules: RulesBundle;
  onMove: (payload: { item_kind: string; item_id?: string | null; target_kind: string; target_id?: string | null }) => Promise<void>;
}

interface DragPayload {
  item_kind: 'trinary' | 'dropship' | 'character' | 'consumer_material';
  item_id: string;
}

export default function InventoryBoard({ clan, rules, onMove }: Props) {
  const [dragData, setDragData] = useState<DragPayload | null>(null);
  const [overZone, setOverZone] = useState<string | null>(null);
  const [feedback, setFeedback] = useState<string>('');
  const [error, setError] = useState<string>('');

  const handleDragStart = (e: React.DragEvent, data: DragPayload) => {
    setDragData(data);
    e.dataTransfer.setData('application/json', JSON.stringify(data));
    e.dataTransfer.effectAllowed = 'move';
  };

  const handleDragOver = (e: React.DragEvent, zoneKey: string) => {
    e.preventDefault();
    e.dataTransfer.dropEffect = 'move';
    if (overZone !== zoneKey) setOverZone(zoneKey);
  };

  const handleDrop = async (e: React.DragEvent, acceptedKind: DragPayload['item_kind'], target_kind: string, target_id?: string | null) => {
    e.preventDefault();
    setOverZone(null);
    setError('');
    let data = dragData;
    if (!data) {
      try {
        data = JSON.parse(e.dataTransfer.getData('application/json'));
      } catch {
        return;
      }
    }
    if (!data || data.item_kind !== acceptedKind) {
      setError(`Cannot drop ${data?.item_kind || 'item'} here — expected ${acceptedKind}.`);
      return;
    }
    try {
      await onMove({
        item_kind: data.item_kind,
        item_id: data.item_id,
        target_kind,
        target_id: target_id ?? null,
      });
      setFeedback(`Moved ${data.item_kind} to ${target_kind}.`);
      setTimeout(() => setFeedback(''), 2500);
    } catch (err: any) {
      setError(err.message || 'Move rejected by rules engine');
    } finally {
      setDragData(null);
    }
  };

  const reserveUnits = clan.units.filter((u) => u.container_type === 'reserve');
  const dsCap = clan.techs.includes('7.2') ? 2 : 1;

  return (
    <div className="space-y-6">
      {/* Header Banner */}
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-[#243140] bg-[#121A23] px-5 py-4">
        <div>
          <h2 className="font-display text-2xl font-semibold tracking-wide text-[#E6EDF3]">Drag-and-Drop Clan Inventory &amp; Logistics</h2>
          <p className="text-xs text-[#92A2B3]">
            Drag Trinaries between Clusters, Reserve &amp; Dropships · Dock Dropships onto Jumpships/Warships · Assign Characters · Spend Consumer Stock
          </p>
        </div>
        <div className="text-xs">
          {feedback && <span className="text-[#22C55E] font-medium">{feedback}</span>}
          {error && <span className="text-[#E06C75] font-medium">{error}</span>}
        </div>
      </div>

      {/* Section 1: Trinaries & Clusters + Strategic Reserve */}
      <section className="rounded-lg border border-[#243140] bg-[#121A23] p-5">
        <div className="mb-4 flex items-center justify-between">
          <h3 className="font-display text-lg font-semibold text-[#E6EDF3]">1. Ground &amp; Aero Trinaries → Clusters / Strategic Reserve</h3>
          <span className="text-xs text-[#92A2B3] font-mono tabular-nums">{clan.units.length} active trinaries</span>
        </div>

        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
          {clan.clusters.map((cl) => {
            const cUnits = clan.units.filter((u) => u.container_type === 'cluster' && u.container_id === cl.id);
            const zoneKey = `cluster:${cl.id}`;
            return (
              <div
                key={cl.id}
                onDragOver={(e) => handleDragOver(e, zoneKey)}
                onDragLeave={() => setOverZone(null)}
                onDrop={(e) => handleDrop(e, 'trinary', 'cluster', cl.id)}
                className={`rounded-md border border-[#243140] bg-[#0E151D] p-3.5 transition-colors min-h-[190px] ${overZone === zoneKey ? 'drag-over' : ''}`}
              >
                <div className="mb-2.5 border-b border-[#1E2A38] pb-2">
                  <div className="font-semibold text-xs text-[#E6EDF3] truncate">{cl.name}</div>
                  <div className="text-[11px] text-[#92A2B3]">{cl.location} · Kindraa {cl.kindraa} · {cUnits.length} units</div>
                </div>
                <div className="space-y-1.5">
                  {cUnits.map((u) => (
                    <div
                      key={u.id}
                      draggable
                      onDragStart={(e) => handleDragStart(e, { item_kind: 'trinary', item_id: u.id })}
                      className="flex items-center justify-between gap-2 rounded border border-[#2A3847] bg-[#18222E] px-2.5 py-2 text-xs cursor-grab active:cursor-grabbing hover:border-[#D99B26]"
                    >
                      <div className="flex items-center gap-1.5 min-w-0">
                        <GripVertical className="h-3.5 w-3.5 shrink-0 text-[#6C7D90]" />
                        <span className="font-mono font-semibold text-[#D99B26]">{u.type}</span>
                        <span className="truncate text-[#E6EDF3]">{u.name}</span>
                      </div>
                      <span className="font-mono text-[10px] text-[#92A2B3] tabular-nums shrink-0">{u.crew} · {Math.round(u.health)}%</span>
                    </div>
                  ))}
                  {cUnits.length === 0 && (
                    <div className="rounded border border-dashed border-[#2A3847] py-6 text-center text-[11px] text-[#6C7D90]">
                      Drop Trinary here
                    </div>
                  )}
                </div>
              </div>
            );
          })}

          {/* Strategic Reserve Drop Zone */}
          <div
            onDragOver={(e) => handleDragOver(e, 'reserve')}
            onDragLeave={() => setOverZone(null)}
            onDrop={(e) => handleDrop(e, 'trinary', 'reserve', null)}
            className={`rounded-md border border-[#243140] bg-[#0E151D] p-3.5 transition-colors min-h-[190px] ${overZone === 'reserve' ? 'drag-over' : ''}`}
          >
            <div className="mb-2.5 border-b border-[#1E2A38] pb-2">
              <div className="font-semibold text-xs text-[#D99B26]">Strategic Reserve</div>
              <div className="text-[11px] text-[#92A2B3]">Mothballed &amp; unassigned pool · {reserveUnits.length} units</div>
            </div>
            <div className="space-y-1.5">
              {reserveUnits.map((u) => (
                <div
                  key={u.id}
                  draggable
                  onDragStart={(e) => handleDragStart(e, { item_kind: 'trinary', item_id: u.id })}
                  className="flex items-center justify-between gap-2 rounded border border-[#2A3847] bg-[#18222E] px-2.5 py-2 text-xs cursor-grab active:cursor-grabbing hover:border-[#D99B26]"
                >
                  <div className="flex items-center gap-1.5 min-w-0">
                    <GripVertical className="h-3.5 w-3.5 shrink-0 text-[#6C7D90]" />
                    <span className="font-mono font-semibold text-[#D99B26]">{u.type}</span>
                    <span className="truncate text-[#E6EDF3]">{u.name}</span>
                  </div>
                  <span className="font-mono text-[10px] text-[#92A2B3] tabular-nums shrink-0">{u.crew}</span>
                </div>
              ))}
              {reserveUnits.length === 0 && (
                <div className="rounded border border-dashed border-[#2A3847] py-6 text-center text-[11px] text-[#6C7D90]">
                  Drop Trinary to mothball
                </div>
              )}
            </div>
          </div>
        </div>
      </section>

      {/* Section 2: Dropships Cargo & Naval Docking Collars */}
      <section className="rounded-lg border border-[#243140] bg-[#121A23] p-5">
        <div className="mb-4 flex items-center justify-between">
          <h3 className="font-display text-lg font-semibold text-[#E6EDF3] flex items-center gap-2">
            <Rocket className="h-4 w-4 text-[#D99B26]" />
            2. Transport Logistics — Dropships, Jumpships &amp; Warship Docking Collars
          </h3>
          <span className="text-xs text-[#92A2B3]">Drag Trinaries into Dropships · Drag Dropships onto Jumpships/Warships</span>
        </div>

        <div className="grid gap-5 lg:grid-cols-12">
          {/* Undocked Dropships */}
          <div
            onDragOver={(e) => handleDragOver(e, 'ds_pool')}
            onDragLeave={() => setOverZone(null)}
            onDrop={(e) => handleDrop(e, 'dropship', 'unassigned', null)}
            className={`lg:col-span-5 rounded-md border border-[#243140] bg-[#0E151D] p-3.5 ${overZone === 'ds_pool' ? 'drag-over' : ''}`}
          >
            <div className="mb-2.5 text-xs font-semibold text-[#E6EDF3]">Dropships (Max {dsCap} trinary each)</div>
            <div className="grid gap-2 sm:grid-cols-2 max-h-72 overflow-y-auto pr-1">
              {clan.dropships.map((ds) => {
                const zKey = `ds:${ds.id}`;
                const cargoUnits = clan.units.filter((u) => ds.cargo_units.includes(u.id));
                const parentVessel = [...clan.jumpships, ...clan.warships].find((v) => v.id === ds.docked_on);
                return (
                  <div
                    key={ds.id}
                    draggable
                    onDragStart={(e) => handleDragStart(e, { item_kind: 'dropship', item_id: ds.id })}
                    onDragOver={(e) => handleDragOver(e, zKey)}
                    onDragLeave={() => setOverZone(null)}
                    onDrop={(e) => handleDrop(e, 'trinary', 'dropship', ds.id)}
                    className={`rounded border border-[#2A3847] bg-[#18222E] p-2.5 text-xs cursor-grab active:cursor-grabbing ${overZone === zKey ? 'drag-over' : ''}`}
                  >
                    <div className="flex items-center justify-between gap-1">
                      <span className="font-mono font-semibold text-[#E6EDF3] flex items-center gap-1">
                        <GripVertical className="h-3 w-3 text-[#6C7D90]" /> {ds.name}
                      </span>
                      <span className="font-mono text-[10px] text-[#92A2B3]">{cargoUnits.length}/{dsCap}</span>
                    </div>
                    <div className="mt-1 text-[10px] text-[#92A2B3] truncate">
                      {parentVessel ? `Docked: ${parentVessel.name}` : `Orbit: ${ds.location}`}
                    </div>
                    {cargoUnits.map((cu) => (
                      <div key={cu.id} className="mt-1 rounded bg-[#0E151D] px-1.5 py-0.5 font-mono text-[10px] text-[#D99B26] truncate">
                        Loaded: {cu.name}
                      </div>
                    ))}
                  </div>
                );
              })}
            </div>
          </div>

          {/* Jumpships & Warships */}
          <div className="lg:col-span-7 grid gap-3 sm:grid-cols-2">
            {[
              ...clan.warships.map((w) => ({ ...w, kind: 'warship' as const, cap: w.collars })),
              ...clan.jumpships.slice(0, 4).map((j) => ({ ...j, kind: 'jumpship' as const, cap: j.collars + (clan.techs.includes('7.5') ? 2 : 0) })),
            ].map((v) => {
              const docked = clan.dropships.filter((d) => d.docked_on === v.id);
              const zKey = `vessel:${v.id}`;
              return (
                <div
                  key={v.id}
                  onDragOver={(e) => handleDragOver(e, zKey)}
                  onDragLeave={() => setOverZone(null)}
                  onDrop={(e) => handleDrop(e, 'dropship', v.kind, v.id)}
                  className={`rounded-md border border-[#243140] bg-[#0E151D] p-3 text-xs transition-colors ${overZone === zKey ? 'drag-over' : ''}`}
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-semibold text-[#E6EDF3] truncate">{v.name}</span>
                    <span className="font-mono text-[10px] text-[#D99B26] shrink-0">
                      Collars {docked.length}/{v.cap}
                    </span>
                  </div>
                  <div className="text-[11px] text-[#92A2B3] mt-0.5">
                    {v.kind === 'warship' ? 'Warship' : 'Jumpship'} · {v.location}
                  </div>
                  <div className="mt-2 flex flex-wrap gap-1">
                    {docked.map((d) => (
                      <span
                        key={d.id}
                        draggable
                        onDragStart={(e) => handleDragStart(e, { item_kind: 'dropship', item_id: d.id })}
                        className="cursor-grab rounded bg-[#18222E] border border-[#2A3847] px-2 py-0.5 font-mono text-[10px] text-[#E6EDF3]"
                      >
                        {d.name}
                      </span>
                    ))}
                    {docked.length === 0 && (
                      <span className="text-[10px] text-[#6C7D90]">Drop Dropship here</span>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* Section 3: Characters Command Drag & Drop */}
      <section className="grid gap-6 lg:grid-cols-2">
        <div className="rounded-lg border border-[#243140] bg-[#121A23] p-5">
          <h3 className="font-display text-lg font-semibold text-[#E6EDF3] flex items-center gap-2 mb-3">
            <Users className="h-4 w-4 text-[#D99B26]" />
            3. Command Assignments (Characters)
          </h3>
          <div className="space-y-2 mb-4">
            {clan.characters.map((ch) => (
              <div
                key={ch.id}
                draggable
                onDragStart={(e) => handleDragStart(e, { item_kind: 'character', item_id: ch.id })}
                className="flex items-center justify-between gap-3 rounded border border-[#2A3847] bg-[#18222E] px-3 py-2 text-xs cursor-grab active:cursor-grabbing hover:border-[#D99B26]"
              >
                <div className="flex items-center gap-2 min-w-0">
                  <GripVertical className="h-3.5 w-3.5 text-[#6C7D90] shrink-0" />
                  <div className="min-w-0">
                    <div className="font-semibold text-[#E6EDF3] truncate">{ch.name} · {ch.rank} (Lvl {ch.level})</div>
                    <div className="font-mono text-[10px] text-[#92A2B3]">
                      GT {ch.gt} · ST {ch.st} · CH {ch.ch} · PA {ch.pa} · BA {ch.ba} · DF {ch.df}
                    </div>
                  </div>
                </div>
                <span className="text-[10px] text-[#D99B26] shrink-0">
                  {ch.assigned_kind === 'unassigned' ? 'Unassigned' : `Assigned (${ch.assigned_kind})`}
                </span>
              </div>
            ))}
          </div>
          <div className="grid grid-cols-2 gap-2">
            {clan.clusters.map((cl) => (
              <div
                key={cl.id}
                onDragOver={(e) => handleDragOver(e, `ch:${cl.id}`)}
                onDragLeave={() => setOverZone(null)}
                onDrop={(e) => handleDrop(e, 'character', 'cluster', cl.id)}
                className={`rounded border border-dashed border-[#334559] bg-[#0E151D] p-2.5 text-[11px] text-[#92A2B3] ${overZone === `ch:${cl.id}` ? 'drag-over' : ''}`}
              >
                <div className="font-medium text-[#E6EDF3] truncate">{cl.name}</div>
                <div className="text-[10px] text-[#D99B26] mt-0.5">
                  CO: {clan.characters.filter((c) => c.assigned_to === cl.id).map((c) => c.name).join(', ') || 'Drop character'}
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Section 4: Raw Resources & Industrial Materials + Consumer Drop Zones */}
        <div className="rounded-lg border border-[#243140] bg-[#121A23] p-5">
          <h3 className="font-display text-lg font-semibold text-[#E6EDF3] flex items-center gap-2 mb-3">
            <Package className="h-4 w-4 text-[#D99B26]" />
            4. Resources, Materials &amp; Consumer Stock
          </h3>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 mb-4">
            {Object.entries(clan.materials).map(([mat, qty]) => (
              <div
                key={mat}
                draggable={mat === 'Consumer' && qty > 0}
                onDragStart={(e) => mat === 'Consumer' && handleDragStart(e, { item_kind: 'consumer_material', item_id: 'consumer' })}
                className={`rounded border border-[#243140] bg-[#0E151D] p-2.5 text-center ${mat === 'Consumer' && qty > 0 ? 'cursor-grab border-[#D99B26]/60' : ''}`}
              >
                <div className="text-[10px] text-[#92A2B3] truncate">{mat}</div>
                <div className="font-mono text-lg font-semibold tabular-nums text-[#E6EDF3]">{qty}</div>
                {mat === 'Consumer' && qty > 0 && <div className="text-[9px] text-[#D99B26]">Drag to spend</div>}
              </div>
            ))}
          </div>

          <div className="mb-4 grid grid-cols-2 gap-2">
            {[
              ['growth', 'Drop Consumer → +50 Growth', clan.enclaves[0]?.id],
              ['colonization', 'Drop Consumer → +50 Col. Pts', null],
              ['caste_morale', 'Drop Consumer → +1 Warrior Morale', 'Warrior'],
              ['enclave_morale', 'Drop Consumer → +1 Enclave Morale', clan.enclaves[0]?.id],
            ].map(([tk, label, tid]) => (
              <div
                key={tk as string}
                onDragOver={(e) => handleDragOver(e, `con:${tk}`)}
                onDragLeave={() => setOverZone(null)}
                onDrop={(e) => handleDrop(e, 'consumer_material', tk as string, tid as string | null)}
                className={`rounded border border-dashed border-[#334559] bg-[#0E151D] px-2.5 py-2 text-[11px] text-[#92A2B3] ${overZone === `con:${tk}` ? 'drag-over' : ''}`}
              >
                {label}
              </div>
            ))}
          </div>

          <div className="mb-3 flex flex-wrap gap-1.5">
            {['Construction', 'Light Industrial', 'Heavy Industrial', 'Consumer'].map((mat) => (
              <button
                key={mat}
                onClick={() => onMove({ item_kind: 'convert_material', target_kind: 'material', target_id: mat }).catch((err) => setError(err.message))}
                className="inline-flex items-center gap-1 rounded border border-[#2A3847] bg-[#18222E] px-2.5 py-1.5 text-[11px] text-[#E6EDF3] hover:border-[#D99B26]"
              >
                Craft {mat} <ArrowRight className="h-3 w-3 text-[#D99B26]" />
              </button>
            ))}
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-3 gap-x-4 gap-y-1 text-xs border-t border-[#1E2A38] pt-3">
            {Object.entries(clan.resources).filter(([, q]) => q > 0).map(([r, q]) => (
              <div key={r} className="flex items-center justify-between py-0.5">
                <span className="text-[#92A2B3] truncate">{r}</span>
                <span className="font-mono tabular-nums text-[#E6EDF3]">{q}</span>
              </div>
            ))}
          </div>
        </div>
      </section>
    </div>
  );
}
