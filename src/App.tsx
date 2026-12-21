import React, { useState, useEffect, useCallback, useRef } from 'react';
import {
  Globe, Package, Swords, MessageSquare, ArrowLeft, FastForward, Clock, Wifi, WifiOff, UserPlus,
} from 'lucide-react';
import { api } from './api';
import type { GameInstance, InstanceSummary, RulesBundle, PresenceUser, TurnOrders } from './types';
import LobbyView from './components/LobbyView';
import ClanSetupModal from './components/ClanSetupModal';
import OverviewAndOrders from './components/OverviewAndOrders';
import InventoryBoard from './components/InventoryBoard';
import BattleViewer from './components/BattleViewer';
import CouncilAndChat from './components/CouncilAndChat';

type ActiveTab = 'overview' | 'inventory' | 'battles' | 'council';

export default function App() {
  const [rules, setRules] = useState<RulesBundle | null>(null);
  const [instances, setInstances] = useState<InstanceSummary[]>([]);
  const [activeInst, setActiveInst] = useState<GameInstance | null>(null);
  const [activeClanId, setActiveClanId] = useState<string>(() => localStorage.getItem('wotc_clan') || 'Wolf');
  const [playerName, setPlayerName] = useState<string>(() => localStorage.getItem('wotc_player') || 'Commander');
  const [tab, setTab] = useState<ActiveTab>('overview');
  const [setupMode, setSetupMode] = useState<null | { mode: 'create_instance' | 'join_clan'; instId?: string; instName?: string }>(null);
  const [presence, setPresence] = useState<PresenceUser[]>([]);
  const [wsConnected, setWsConnected] = useState(false);
  const [countdown, setCountdown] = useState<number | null>(null);
  const [toast, setToast] = useState<string>('');
  const [loading, setLoading] = useState(true);
  const wsRef = useRef<WebSocket | null>(null);

  const showToast = useCallback((msg: string) => {
    setToast(msg);
    setTimeout(() => setToast((cur) => (cur === msg ? '' : cur)), 3200);
  }, []);

  const refreshInstances = useCallback(async () => {
    try {
      const data = await api.listInstances();
      setInstances(data.instances);
    } catch {
      // ignore transient startup
    }
  }, []);

  const refreshActive = useCallback(async (id: string) => {
    try {
      const data = await api.getInstance(id);
      setActiveInst(data);
    } catch {
      // ignore
    }
  }, []);

  useEffect(() => {
    Promise.all([api.getRules(), api.listInstances()])
      .then(([r, i]) => {
        setRules(r);
        setInstances(i.instances);
      })
      .finally(() => setLoading(false));
  }, []);

  // WebSocket real-time room connection with auto-reconnect
  useEffect(() => {
    if (!activeInst?.id) {
      setWsConnected(false);
      setPresence([]);
      return;
    }
    let closedByUser = false;
    let retryTimer: ReturnType<typeof setTimeout> | null = null;

    const connect = () => {
      const proto = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
      const url = `${proto}//${window.location.host}/ws?instanceId=${encodeURIComponent(activeInst.id)}&clan=${encodeURIComponent(activeClanId)}&name=${encodeURIComponent(playerName)}`;
      const ws = new WebSocket(url);
      wsRef.current = ws;

      ws.onopen = () => setWsConnected(true);
      ws.onmessage = (ev) => {
        try {
          const msg = JSON.parse(ev.data);
          if (msg.type === 'presence:update') {
            setPresence(msg.users || []);
          } else if (msg.type === 'chat:message' && msg.message) {
            setActiveInst((prev) => {
              if (!prev) return prev;
              if (prev.chat.some((c) => c.id === msg.message.id)) return prev;
              return { ...prev, chat: [...prev.chat, msg.message] };
            });
          } else if (msg.type === 'state:updated' || msg.type === 'battle:resolved') {
            refreshActive(activeInst.id);
            refreshInstances();
          }
        } catch {
          // ignore
        }
      };
      ws.onclose = () => {
        setWsConnected(false);
        if (!closedByUser) {
          retryTimer = setTimeout(connect, 2000);
        }
      };
    };

    connect();
    return () => {
      closedByUser = true;
      if (retryTimer) clearTimeout(retryTimer);
      wsRef.current?.close();
    };
  }, [activeInst?.id, activeClanId, playerName, refreshActive, refreshInstances]);

  // Live tick countdown timer
  useEffect(() => {
    if (!activeInst || activeInst.tick_rate_seconds <= 0 || !activeInst.next_tick_at) {
      setCountdown(null);
      return;
    }
    const update = () => {
      const left = Math.max(0, Math.round((activeInst.next_tick_at || 0) - Date.now() / 1000));
      setCountdown(left);
    };
    update();
    const timer = setInterval(update, 1000);
    return () => clearInterval(timer);
  }, [activeInst?.tick_rate_seconds, activeInst?.next_tick_at]);

  const handleEnterInstance = async (instId: string, openJoin?: boolean) => {
    const inst = await api.getInstance(instId);
    setActiveInst(inst);
    setTab('overview');
    if (openJoin) {
      setSetupMode({ mode: 'join_clan', instId, instName: inst.name });
    }
  };

  const handleSetupConfirm = async (payload: {
    instanceName: string;
    tickRate: number;
    clanName: string;
    playerName: string;
    customSetup: any;
  }) => {
    localStorage.setItem('wotc_clan', payload.clanName);
    localStorage.setItem('wotc_player', payload.playerName);
    setActiveClanId(payload.clanName);
    setPlayerName(payload.playerName);

    if (setupMode?.mode === 'create_instance') {
      const inst = await api.createInstance({
        name: payload.instanceName,
        tick_rate_seconds: payload.tickRate,
        host_clan: payload.clanName,
        player_name: payload.playerName,
        custom_setup: payload.customSetup,
      });
      setActiveInst(inst);
      await refreshInstances();
      showToast(`Campaign "${inst.name}" launched as Clan ${payload.clanName}.`);
    } else if (setupMode?.instId) {
      const inst = await api.joinInstance(setupMode.instId, {
        clan_name: payload.clanName,
        player_name: payload.playerName,
        custom_setup: payload.customSetup,
      });
      setActiveInst(inst);
      await refreshInstances();
      showToast(`Joined as Clan ${payload.clanName}.`);
    }
    setSetupMode(null);
  };

  const handleDeleteInstance = async (id: string) => {
    await api.deleteInstance(id);
    await refreshInstances();
    showToast('Campaign instance removed.');
  };

  const handleSubmitOrders = async (orders: TurnOrders, targetTurn: number) => {
    if (!activeInst) return;
    const res = await api.submitOrders(activeInst.id, activeClanId, orders, targetTurn);
    setActiveInst(res.instance);
    showToast(
      res.turn_advanced
        ? `All human players ready — Turn ${res.instance.turn} resolved!`
        : `Orders queued for Turn ${res.stacked_turn}.`
    );
  };

  const handleDeleteStacked = async (targetTurn: number) => {
    if (!activeInst) return;
    const inst = await api.deleteStackedOrder(activeInst.id, activeClanId, targetTurn);
    setActiveInst(inst);
    showToast(`Cleared Turn ${targetTurn} orders.`);
  };

  const handleAdvanceTurn = async () => {
    if (!activeInst) return;
    const inst = await api.advanceTurn(activeInst.id);
    setActiveInst(inst);
    showToast(`Advanced to Turn ${inst.turn} (${inst.year} Q${inst.quarter}).`);
  };

  const handleTickChange = async (sec: number) => {
    if (!activeInst) return;
    const inst = await api.setTickRate(activeInst.id, sec);
    setActiveInst(inst);
    showToast(sec === 0 ? 'Tick rate set to manual / all-ready.' : `Auto-tick set to ${sec}s.`);
  };

  if (loading || !rules) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-[#0B1117] text-sm text-[#92A2B3]">
        Loading Golden Century Rules Engine...
      </div>
    );
  }

  if (!activeInst) {
    return (
      <>
        <LobbyView
          instances={instances}
          onCreateClick={() => setSetupMode({ mode: 'create_instance' })}
          onEnterInstance={handleEnterInstance}
          onDeleteInstance={handleDeleteInstance}
        />
        {setupMode && (
          <ClanSetupModal
            mode={setupMode.mode}
            rules={rules}
            instanceName={setupMode.instName}
            onClose={() => setSetupMode(null)}
            onConfirm={handleSetupConfirm}
          />
        )}
      </>
    );
  }

  const activeClan = activeInst.clans[activeClanId] || Object.values(activeInst.clans)[0];
  const humans = Object.values(activeInst.clans).filter((c) => c.is_human);
  const readyCount = humans.filter((c) => c.submitted_turn === activeInst.turn).length;

  return (
    <div className="flex min-h-screen bg-[#0B1117] text-[#E6EDF3]">
      {/* Left Navigation Sidebar */}
      <aside className="hidden lg:flex w-60 shrink-0 flex-col border-r border-[#243140] bg-[#0E151D]">
        <div className="border-b border-[#243140] px-5 py-4">
          <button
            onClick={() => { setActiveInst(null); refreshInstances(); }}
            className="inline-flex items-center gap-1.5 text-xs text-[#92A2B3] hover:text-[#E6EDF3] mb-2"
          >
            <ArrowLeft className="h-3.5 w-3.5" /> Campaigns
          </button>
          <div className="font-display text-xl font-bold tracking-wide text-[#E6EDF3] truncate">{activeInst.name}</div>
          <div className="mt-0.5 font-mono text-[11px] tabular-nums text-[#D99B26]">
            T{activeInst.turn} · {activeInst.year} Q{activeInst.quarter} · {activeInst.phase.split(' ')[0]}
          </div>
        </div>

        <nav className="flex-1 p-3 space-y-1">
          {[
            { id: 'overview', label: 'Overview & Orders', icon: Globe },
            { id: 'inventory', label: 'Inventory Board', icon: Package },
            { id: 'battles', label: 'Battle Viewer', icon: Swords },
            { id: 'council', label: 'Council & Chat', icon: MessageSquare },
          ].map(({ id, label, icon: Icon }) => (
            <button
              key={id}
              onClick={() => setTab(id as ActiveTab)}
              className={`flex w-full items-center gap-2.5 rounded-md px-3 py-2.5 text-xs font-medium transition-colors whitespace-nowrap ${
                tab === id ? 'bg-[#1E2A38] text-[#D99B26]' : 'text-[#B8C5D3] hover:bg-[#151E28] hover:text-[#E6EDF3]'
              }`}
            >
              <Icon className="h-4 w-4 shrink-0" />
              {label}
            </button>
          ))}
        </nav>

        {/* Active Clan Switcher & Tick Control */}
        <div className="border-t border-[#243140] p-4 space-y-3 text-xs">
          <div>
            <label className="mb-1 block text-[11px] text-[#92A2B3]">Commanding / Viewing Clan</label>
            <select
              value={activeClanId}
              onChange={(e) => {
                setActiveClanId(e.target.value);
                localStorage.setItem('wotc_clan', e.target.value);
              }}
              className="w-full rounded border border-[#2A3847] bg-[#121A23] px-2 py-1.5 text-xs text-[#E6EDF3]"
            >
              {rules.clan_list.map((cn) => (
                <option key={cn} value={cn}>
                  {cn} {activeInst.clans[cn]?.is_human ? '(Human)' : '(AI)'}
                </option>
              ))}
            </select>
          </div>
          <button
            onClick={() => setSetupMode({ mode: 'join_clan', instId: activeInst.id, instName: activeInst.name })}
            className="flex w-full items-center justify-center gap-1.5 rounded border border-[#3A4D62] bg-[#18222E] py-1.5 text-[11px] text-[#E6EDF3] hover:border-[#D99B26]"
          >
            <UserPlus className="h-3.5 w-3.5" /> Customize Clan Setup
          </button>

          <div className="border-t border-[#1E2A38] pt-3">
            <label className="mb-1 block text-[11px] text-[#92A2B3]">Instance Tick Rate</label>
            <select
              value={activeInst.tick_rate_seconds}
              onChange={(e) => handleTickChange(Number(e.target.value))}
              className="w-full rounded border border-[#2A3847] bg-[#121A23] px-2 py-1.5 text-xs text-[#E6EDF3]"
            >
              <option value={0}>Manual / All-Ready</option>
              <option value={30}>30s Tick</option>
              <option value={60}>60s Tick</option>
              <option value={120}>120s Tick</option>
              <option value={300}>5m Tick</option>
            </select>
          </div>

          <div className="flex items-center justify-between text-[11px] text-[#92A2B3] pt-1">
            <span className="inline-flex items-center gap-1.5">
              {wsConnected ? <Wifi className="h-3.5 w-3.5 text-[#22C55E]" /> : <WifiOff className="h-3.5 w-3.5 text-[#E06C75]" />}
              {wsConnected ? 'Live Sync' : 'Reconnecting'}
            </span>
            <span className="font-mono tabular-nums">{presence.length} online</span>
          </div>
        </div>
      </aside>

      {/* Main Content */}
      <div className="flex min-w-0 flex-1 flex-col">
        {/* Top Command Header */}
        <header className="flex flex-wrap items-center justify-between gap-4 border-b border-[#243140] bg-[#0E151D] px-6 py-3">
          <div className="flex items-center gap-4 min-w-0">
            <button onClick={() => setActiveInst(null)} className="lg:hidden text-xs text-[#92A2B3] hover:text-[#E6EDF3]">
              ← Lobby
            </button>
            <div className="min-w-0">
              <div className="font-display text-xl font-bold tracking-wide text-[#E6EDF3] truncate">
                Clan {activeClan.id}
              </div>
              <div className="text-[11px] text-[#92A2B3]">
                {activeClan.is_human ? `Human · ${activeClan.player_name}` : 'Lore AI Controlled'} · {humans.length > 0 ? `${readyCount}/${humans.length} humans ready` : 'All AI skirmish mode'}
              </div>
            </div>
          </div>

          <div className="flex items-center gap-3">
            {countdown !== null && (
              <div className="inline-flex items-center gap-1.5 font-mono text-xs tabular-nums text-[#D99B26]">
                <Clock className="h-3.5 w-3.5" />
                Next tick: {countdown}s
              </div>
            )}
            <button
              onClick={handleAdvanceTurn}
              className="inline-flex items-center gap-1.5 whitespace-nowrap shrink-0 rounded-md bg-[#D99B26] px-4 py-2 text-xs font-semibold text-[#0B1117] transition-colors hover:bg-[#ECA92E]"
            >
              <FastForward className="h-3.5 w-3.5" />
              Advance Turn
            </button>
          </div>
        </header>

        {/* Mobile Tabs */}
        <div className="flex lg:hidden items-center gap-1 overflow-x-auto border-b border-[#243140] bg-[#0E151D] px-4 py-2">
          {([
            ['overview', 'Orders'],
            ['inventory', 'Inventory'],
            ['battles', 'Battles'],
            ['council', 'Council'],
          ] as const).map(([id, label]) => (
            <button
              key={id}
              onClick={() => setTab(id)}
              className={`whitespace-nowrap shrink-0 rounded px-3 py-1.5 text-xs font-medium ${tab === id ? 'bg-[#D99B26] text-[#0B1117]' : 'text-[#92A2B3]'}`}
            >
              {label}
            </button>
          ))}
        </div>

        {/* Workspace Viewport */}
        <main className="flex-1 overflow-y-auto p-5 sm:p-6">
          <div className="mx-auto max-w-7xl">
            {tab === 'overview' && (
              <OverviewAndOrders
                instance={activeInst}
                clan={activeClan}
                rules={rules}
                onSubmitOrders={handleSubmitOrders}
                onDeleteStacked={handleDeleteStacked}
                onSetTax={async (encId, tax) => {
                  const inst = await api.setTax(activeInst.id, activeClanId, encId, tax);
                  setActiveInst(inst);
                  showToast(`Tax set to ${tax} for ${encId}.`);
                }}
                onUpgradeCaste={async (caste, isSub) => {
                  try {
                    const inst = await api.upgradeCaste(activeInst.id, activeClanId, caste, isSub);
                    setActiveInst(inst);
                    showToast(`${caste} upgraded.`);
                  } catch (e: any) {
                    showToast(e.message);
                  }
                }}
              />
            )}
            {tab === 'inventory' && (
              <InventoryBoard
                clan={activeClan}
                rules={rules}
                onMove={async (payload) => {
                  const inst = await api.moveInventory(activeInst.id, { clan_name: activeClanId, ...payload });
                  setActiveInst(inst);
                }}
              />
            )}
            {tab === 'battles' && (
              <BattleViewer
                instance={activeInst}
                activeClanId={activeClanId}
                rules={rules}
                onLaunchBattle={async (payload) => {
                  const res = await api.launchBattle(activeInst.id, payload);
                  setActiveInst(res.instance);
                  showToast(`Trial resolved: ${res.battle.winner} victorious.`);
                  return res.battle;
                }}
              />
            )}
            {tab === 'council' && (
              <CouncilAndChat
                instance={activeInst}
                activeClanId={activeClanId}
                playerName={playerName}
                rules={rules}
                presence={presence}
                onSendChat={async (ch, txt, rec) => {
                  await api.postChat(activeInst.id, {
                    sender_clan: activeClanId,
                    sender_name: playerName,
                    channel: ch,
                    text: txt,
                    recipient_clan: rec,
                  });
                }}
                onCreateMotion={async (title, type, target) => {
                  const inst = await api.createMotion(activeInst.id, { clan_name: activeClanId, title, type, target_clan: target });
                  setActiveInst(inst);
                  showToast('Motion presented to the Grand Council.');
                }}
                onVoteMotion={async (motId, vote) => {
                  const inst = await api.voteMotion(activeInst.id, motId, { clan_name: activeClanId, vote });
                  setActiveInst(inst);
                }}
              />
            )}
          </div>
        </main>
      </div>

      {/* Clan Setup Modal */}
      {setupMode && (
        <ClanSetupModal
          mode={setupMode.mode}
          rules={rules}
          instanceName={setupMode.instName}
          onClose={() => setSetupMode(null)}
          onConfirm={handleSetupConfirm}
        />
      )}

      {/* Toast Notification */}
      {toast && (
        <div className="fixed bottom-5 right-5 z-50 rounded-md border border-[#D99B26]/60 bg-[#121A23] px-4 py-2.5 text-xs font-medium text-[#E6EDF3] shadow-xl">
          {toast}
        </div>
      )}
    </div>
  );
}
