import type { GameInstance, InstanceSummary, RulesBundle, TurnOrders, ChatMessage, BattleReport } from './types';

async function req<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(url, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.detail || `Request failed (${res.status})`);
  }
  return data as T;
}

export const api = {
  getRules: () => req<RulesBundle>('/api/rules'),
  listInstances: () => req<{ instances: InstanceSummary[] }>('/api/instances'),
  getInstance: (id: string) => req<GameInstance>(`/api/instances/${encodeURIComponent(id)}`),
  createInstance: (body: { name: string; tick_rate_seconds: number; host_clan?: string; player_name?: string; custom_setup?: any }) =>
    req<GameInstance>('/api/instances', { method: 'POST', body: JSON.stringify(body) }),
  deleteInstance: (id: string) =>
    req<{ ok: boolean }>(`/api/instances/${encodeURIComponent(id)}`, { method: 'DELETE' }),
  joinInstance: (id: string, body: { clan_name: string; player_name: string; custom_setup?: any }) =>
    req<GameInstance>(`/api/instances/${encodeURIComponent(id)}/join`, { method: 'POST', body: JSON.stringify(body) }),
  setTickRate: (id: string, tick_rate_seconds: number) =>
    req<GameInstance>(`/api/instances/${encodeURIComponent(id)}/tick-rate`, { method: 'POST', body: JSON.stringify({ tick_rate_seconds }) }),
  submitOrders: (id: string, clan_name: string, orders: TurnOrders, target_turn?: number) =>
    req<{ instance: GameInstance; turn_advanced: boolean; stacked_turn: number }>(`/api/instances/${encodeURIComponent(id)}/orders`, {
      method: 'POST',
      body: JSON.stringify({ clan_name, orders, target_turn }),
    }),
  deleteStackedOrder: (id: string, clan_name: string, target_turn: number) =>
    req<GameInstance>(`/api/instances/${encodeURIComponent(id)}/orders/${encodeURIComponent(clan_name)}/${target_turn}`, { method: 'DELETE' }),
  advanceTurn: (id: string) =>
    req<GameInstance>(`/api/instances/${encodeURIComponent(id)}/advance`, { method: 'POST' }),
  moveInventory: (id: string, body: { clan_name: string; item_kind: string; item_id?: string | null; target_kind: string; target_id?: string | null }) =>
    req<GameInstance>(`/api/instances/${encodeURIComponent(id)}/inventory/move`, { method: 'POST', body: JSON.stringify(body) }),
  launchBattle: (id: string, body: Record<string, any>) =>
    req<{ instance: GameInstance; battle: BattleReport }>(`/api/instances/${encodeURIComponent(id)}/battles`, { method: 'POST', body: JSON.stringify(body) }),
  postChat: (id: string, body: { sender_clan: string; sender_name: string; channel: string; text: string; recipient_clan?: string | null }) =>
    req<ChatMessage>(`/api/instances/${encodeURIComponent(id)}/chat`, { method: 'POST', body: JSON.stringify(body) }),
  createMotion: (id: string, body: { clan_name: string; title: string; type: string; target_clan: string }) =>
    req<GameInstance>(`/api/instances/${encodeURIComponent(id)}/council/motions`, { method: 'POST', body: JSON.stringify(body) }),
  voteMotion: (id: string, motionId: string, body: { clan_name: string; vote: 'for' | 'against' }) =>
    req<GameInstance>(`/api/instances/${encodeURIComponent(id)}/council/motions/${encodeURIComponent(motionId)}/vote`, { method: 'POST', body: JSON.stringify(body) }),
  setTax: (id: string, clan_name: string, enclave_id: string, tax_level: string) =>
    req<GameInstance>(`/api/instances/${encodeURIComponent(id)}/tax`, { method: 'POST', body: JSON.stringify({ clan_name, enclave_id, tax_level }) }),
  upgradeCaste: (id: string, clan_name: string, caste_name: string, is_subcaste: boolean) =>
    req<GameInstance>(`/api/instances/${encodeURIComponent(id)}/caste/upgrade`, { method: 'POST', body: JSON.stringify({ clan_name, caste_name, is_subcaste }) }),
};
