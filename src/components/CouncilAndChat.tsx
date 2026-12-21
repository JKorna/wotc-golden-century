import React, { useState, useRef, useEffect } from 'react';
import { Send, ThumbsUp, ThumbsDown, ShieldAlert } from 'lucide-react';
import type { GameInstance, RulesBundle, PresenceUser } from '../types';

interface Props {
  instance: GameInstance;
  activeClanId: string;
  playerName: string;
  rules: RulesBundle;
  presence: PresenceUser[];
  onSendChat: (channel: string, text: string, recipientClan?: string | null) => Promise<void>;
  onCreateMotion: (title: string, type: string, targetClan: string) => Promise<void>;
  onVoteMotion: (motionId: string, vote: 'for' | 'against') => Promise<void>;
}

const CHANNELS = ['IC Council', 'OOC', 'Batchall', 'Whisper'] as const;

export default function CouncilAndChat({
  instance,
  activeClanId,
  rules,
  presence,
  onSendChat,
  onCreateMotion,
  onVoteMotion,
}: Props) {
  const [channel, setChannel] = useState<string>('IC Council');
  const [recipient, setRecipient] = useState<string>(activeClanId === 'Wolf' ? 'Coyote' : 'Wolf');
  const [text, setText] = useState<string>('');
  const [sending, setSending] = useState<boolean>(false);

  // Motion creator
  const [motionTitle, setMotionTitle] = useState('');
  const [motionType, setMotionType] = useState('Censure');
  const [motionTarget, setMotionTarget] = useState('Smoke Jaguar');
  const [sortBy, setSortBy] = useState<'might' | 'honour' | 'mil'>('might');
  const endRef = useRef<HTMLDivElement>(null);

  const visibleMessages = instance.chat.filter((m) => {
    if (m.channel !== channel) return false;
    if (channel === 'Whisper') {
      return m.sender_clan === activeClanId || m.recipient_clan === activeClanId;
    }
    return true;
  });

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [visibleMessages.length, channel]);

  const handleSend = async (e?: React.FormEvent) => {
    e?.preventDefault();
    if (!text.trim()) return;
    setSending(true);
    try {
      await onSendChat(channel, text.trim(), channel === 'Whisper' ? recipient : null);
      setText('');
    } finally {
      setSending(false);
    }
  };

  const handleRaiseMotion = async () => {
    if (!motionTitle.trim()) return;
    await onCreateMotion(motionTitle.trim(), motionType, motionTarget);
    setMotionTitle('');
  };

  const clanRankings = Object.values(instance.clans).sort((a, b) => {
    if (sortBy === 'honour') return b.honour - a.honour;
    if (sortBy === 'mil') return b.might_mil - a.might_mil;
    return b.might_total - a.might_total;
  });

  const relWith = (otherId: string) => {
    if (otherId === activeClanId) return { status: 'Self', points: 0 };
    const [x, y] = [activeClanId, otherId].sort();
    return instance.relationships[`${x}|${y}`] || { status: 'Neutral', points: 0 };
  };

  const rpPhrases = ['quiaff?', 'quineg', 'Seyla.', 'I issue a Batchall!', 'Grant Hegira?', 'For the Founder!'];

  return (
    <div className="space-y-6">
      {/* Grand Council Hero */}
      <div className="relative h-36 overflow-hidden rounded-lg border border-[#243140]">
        <img
          src="/src/assets/images/clan_council_hall_1797850083151.jpg"
          alt="Hall of Khans on Strana Mechty"
          referrerPolicy="no-referrer"
          className="h-full w-full object-cover object-center opacity-70"
        />
        <div className="absolute inset-0 bg-gradient-to-r from-[#0B1117]/95 via-[#0B1117]/65 to-transparent" />
        <div className="absolute inset-0 flex flex-col justify-center px-6">
          <p className="text-xs font-medium text-[#D99B26]">Strana Mechty · Hall of Khans</p>
          <h2 className="font-display text-3xl font-bold tracking-wide text-[#E6EDF3]">Grand Council &amp; Roleplay Comms</h2>
          <p className="text-xs text-[#B8C5D3]">
            Spirit of Kerensky: {instance.spirit_of_kerensky} · {presence.length} commanders connected live
          </p>
        </div>
      </div>

      {/* Main Split: Live Roleplay Chat + Council Motions */}
      <div className="grid gap-6 lg:grid-cols-12 items-start">
        <section className="lg:col-span-7 flex flex-col rounded-lg border border-[#243140] bg-[#121A23] overflow-hidden h-[540px]">
          <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[#243140] bg-[#0E151D] px-4 py-2.5">
            <div className="flex items-center gap-1">
              {CHANNELS.map((ch) => (
                <button
                  key={ch}
                  onClick={() => setChannel(ch)}
                  className={`whitespace-nowrap shrink-0 rounded px-3 py-1.5 text-xs font-medium transition-colors ${
                    channel === ch ? 'bg-[#D99B26] text-[#0B1117]' : 'text-[#92A2B3] hover:bg-[#18222E] hover:text-[#E6EDF3]'
                  }`}
                >
                  {ch}
                </button>
              ))}
            </div>
            {channel === 'Whisper' && (
              <select value={recipient} onChange={(e) => setRecipient(e.target.value)} className="rounded border border-[#2A3847] bg-[#121A23] px-2 py-1 text-xs text-[#E6EDF3]">
                {rules.clan_list.filter((c) => c !== activeClanId).map((c) => <option key={c}>{c}</option>)}
              </select>
            )}
          </div>

          <div className="flex-1 overflow-y-auto p-4 space-y-3">
            {visibleMessages.map((m) => (
              <div key={m.id} className="rounded-md border border-[#1E2A38] bg-[#0E151D] px-3.5 py-2.5">
                <div className="flex items-center justify-between gap-2 text-xs">
                  <div>
                    <span className="font-semibold text-[#D99B26]">{m.sender_clan}</span>
                    <span className="mx-1.5 text-[#6C7D90]">·</span>
                    <span className="text-[#92A2B3]">{m.sender_name}</span>
                    {m.recipient_clan && (
                      <span className="ml-2 text-[#6EA3C1]">→ {m.recipient_clan}</span>
                    )}
                  </div>
                  <span className="font-mono text-[10px] text-[#6C7D90] tabular-nums">
                    {new Date(m.timestamp * 1000).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                  </span>
                </div>
                <p className="mt-1 text-sm text-[#E6EDF3] leading-relaxed">{m.text}</p>
              </div>
            ))}
            {visibleMessages.length === 0 && (
              <div className="py-12 text-center text-xs text-[#6C7D90]">
                No transmissions on {channel} yet. Address the Khans below.
              </div>
            )}
            <div ref={endRef} />
          </div>

          {/* RP Glossary Quick-Insert + Composer */}
          <div className="border-t border-[#243140] bg-[#0E151D] p-3 space-y-2">
            <div className="flex flex-wrap gap-1.5">
              {rpPhrases.map((p) => (
                <button
                  key={p}
                  onClick={() => setText((prev) => (prev ? `${prev} ${p}` : p))}
                  className="rounded border border-[#243140] bg-[#18222E] px-2 py-0.5 text-[11px] text-[#B8C5D3] hover:border-[#D99B26] hover:text-[#E6EDF3]"
                >
                  {p}
                </button>
              ))}
            </div>
            <form onSubmit={handleSend} className="flex items-center gap-2">
              <input
                value={text}
                onChange={(e) => setText(e.target.value)}
                placeholder={`Speak as ${activeClanId} in ${channel}...`}
                className="flex-1 rounded-md border border-[#2A3847] bg-[#0B1117] px-3 py-2 text-sm text-[#E6EDF3] focus:border-[#D99B26] focus:outline-none"
              />
              <button
                type="submit"
                disabled={sending || !text.trim()}
                className="inline-flex items-center gap-1.5 whitespace-nowrap shrink-0 rounded-md bg-[#D99B26] px-4 py-2 text-xs font-semibold text-[#0B1117] hover:bg-[#ECA92E] disabled:opacity-50"
              >
                <Send className="h-3.5 w-3.5" /> Send
              </button>
            </form>
          </div>
        </section>

        {/* Grand Council Motions */}
        <section className="lg:col-span-5 rounded-lg border border-[#243140] bg-[#121A23] p-5 space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="font-display text-xl font-semibold text-[#E6EDF3]">Council Motions &amp; Sanctions</h3>
            <ShieldAlert className="h-4 w-4 text-[#D99B26]" />
          </div>

          <div className="space-y-2 rounded-md border border-[#243140] bg-[#0E151D] p-3">
            <input
              value={motionTitle}
              onChange={(e) => setMotionTitle(e.target.value)}
              placeholder="Raise motion title..."
              className="w-full rounded border border-[#2A3847] bg-[#121A23] px-2.5 py-1.5 text-xs text-[#E6EDF3]"
            />
            <div className="grid grid-cols-2 gap-2">
              <select value={motionType} onChange={(e) => setMotionType(e.target.value)} className="rounded border border-[#2A3847] bg-[#121A23] px-2 py-1.5 text-xs text-[#E6EDF3]">
                <option>Censure</option>
                <option>Economic Sanctions</option>
                <option>Trade Embargo</option>
                <option>Trial of Refusal</option>
              </select>
              <select value={motionTarget} onChange={(e) => setMotionTarget(e.target.value)} className="rounded border border-[#2A3847] bg-[#121A23] px-2 py-1.5 text-xs text-[#E6EDF3]">
                {rules.clan_list.filter((c) => c !== activeClanId).map((c) => <option key={c}>{c}</option>)}
              </select>
            </div>
            <button onClick={handleRaiseMotion} className="w-full rounded bg-[#1E2A38] py-1.5 text-xs font-medium text-[#E6EDF3] hover:bg-[#2B3B4E]">
              Submit Motion to Floor
            </button>
          </div>

          <div className="space-y-2.5 max-h-[310px] overflow-y-auto pr-1">
            {instance.council_motions.map((mot) => (
              <div key={mot.id} className="rounded-md border border-[#243140] bg-[#0E151D] p-3 text-xs">
                <div className="font-semibold text-[#E6EDF3]">{mot.title}</div>
                <div className="mt-0.5 text-[11px] text-[#92A2B3]">
                  {mot.type} · Target: {mot.target} · Proposed by {mot.proposer}
                </div>
                <div className="mt-2.5 flex items-center justify-between">
                  <span className="font-mono text-[11px] tabular-nums text-[#D8E2EC]">
                    For {mot.votes_for.length} / Against {mot.votes_against.length}
                  </span>
                  <div className="flex items-center gap-1.5">
                    <button
                      onClick={() => onVoteMotion(mot.id, 'for')}
                      className="inline-flex items-center gap-1 rounded bg-[#22C55E]/15 px-2 py-1 text-[11px] text-[#86EFAC] hover:bg-[#22C55E]/25"
                    >
                      <ThumbsUp className="h-3 w-3" /> For
                    </button>
                    <button
                      onClick={() => onVoteMotion(mot.id, 'against')}
                      className="inline-flex items-center gap-1 rounded bg-[#E06C75]/15 px-2 py-1 text-[11px] text-[#F5B7B1] hover:bg-[#E06C75]/25"
                    >
                      <ThumbsDown className="h-3 w-3" /> Against
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </section>
      </div>

      {/* 19-Clan Standings & Diplomacy Table */}
      <section className="rounded-lg border border-[#243140] bg-[#121A23] overflow-hidden">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#243140] px-5 py-3.5">
          <div>
            <h3 className="font-display text-xl font-semibold text-[#E6EDF3]">Clan Rankings &amp; Diplomacy</h3>
            <p className="text-xs text-[#92A2B3]">All 19 Golden Century Clans · Relationships relative to {activeClanId}</p>
          </div>
          <div className="flex items-center gap-1 rounded bg-[#0E151D] p-1">
            {[
              ['might', 'Total Might'],
              ['mil', 'Military'],
              ['honour', 'Honour'],
            ].map(([k, label]) => (
              <button
                key={k}
                onClick={() => setSortBy(k as any)}
                className={`whitespace-nowrap rounded px-2.5 py-1 text-xs ${sortBy === k ? 'bg-[#D99B26] text-[#0B1117] font-semibold' : 'text-[#92A2B3]'}`}
              >
                {label}
              </button>
            ))}
          </div>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full min-w-[640px] text-left text-xs">
            <thead className="border-b border-[#243140] bg-[#0E151D] text-[#92A2B3]">
              <tr>
                <th className="px-4 py-2.5">#</th>
                <th className="px-4 py-2.5">Clan</th>
                <th className="px-4 py-2.5">Control</th>
                <th className="px-4 py-2.5">Relation</th>
                <th className="px-4 py-2.5 text-right">Military</th>
                <th className="px-4 py-2.5 text-right">Economic</th>
                <th className="px-4 py-2.5 text-right">Total Might</th>
                <th className="px-4 py-2.5 text-right">Honour</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#1E2A38]">
              {clanRankings.map((c, idx) => {
                const rel = relWith(c.id);
                const relColor =
                  rel.status === 'Blood Feud' ? 'text-[#E06C75]' :
                  rel.status === 'Hostile' ? 'text-[#F09A6A]' :
                  rel.status === 'Allied' ? 'text-[#22C55E]' :
                  rel.status === 'Friendly' ? 'text-[#6EA3C1]' : 'text-[#92A2B3]';
                return (
                  <tr key={c.id} className="hover:bg-[#18222E]">
                    <td className="px-4 py-2 font-mono tabular-nums text-[#6C7D90]">{idx + 1}</td>
                    <td className="px-4 py-2 font-semibold text-[#E6EDF3]">
                      {c.id} {instance.spirit_of_kerensky === c.id && <span className="ml-1.5 text-[10px] font-normal text-[#D99B26]">(Spirit of Kerensky)</span>}
                    </td>
                    <td className="px-4 py-2 text-[#92A2B3]">{c.is_human ? `Human (${c.player_name})` : 'Lore AI'}</td>
                    <td className={`px-4 py-2 font-medium ${relColor}`}>{rel.status}</td>
                    <td className="px-4 py-2 text-right font-mono tabular-nums text-[#D8E2EC]">{c.might_mil}</td>
                    <td className="px-4 py-2 text-right font-mono tabular-nums text-[#D8E2EC]">{c.might_eco}</td>
                    <td className="px-4 py-2 text-right font-mono tabular-nums font-semibold text-[#E6EDF3]">{c.might_total}</td>
                    <td className="px-4 py-2 text-right font-mono tabular-nums text-[#D99B26]">{c.honour}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
