"""FastAPI REST & WebSocket interface for War of the Clans: Golden Century.

Run directly in any Python environment with FastAPI installed:
    uvicorn backend.fastapi_app:app --host 0.0.0.0 --port 8000 --reload
"""

import asyncio
from typing import Dict, Any, Optional, List
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from engine import GAME_MANAGER, get_rules_bundle

app = FastAPI(title="War of the Clans: Golden Century API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class CreateInstanceBody(BaseModel):
    name: str = "New Campaign"
    tick_rate_seconds: int = 120
    host_clan: Optional[str] = None
    player_name: str = "Khan"
    custom_setup: Optional[Dict[str, Any]] = None


class JoinInstanceBody(BaseModel):
    clan_name: str
    player_name: str = "Khan"
    custom_setup: Optional[Dict[str, Any]] = None


class SubmitOrdersBody(BaseModel):
    clan_name: str
    orders: Dict[str, Any]
    target_turn: Optional[int] = None


class InventoryMoveBody(BaseModel):
    clan_name: str
    item_kind: str
    item_id: Optional[str] = None
    target_kind: str
    target_id: Optional[str] = None


class ChatBody(BaseModel):
    sender_clan: str
    sender_name: str = ""
    channel: str = "IC Council"
    text: str
    recipient_clan: Optional[str] = None


class BattleBody(BaseModel):
    attacker_clan: str
    defender_clan: str
    battle_type: str = "ground"
    trial_type: str = "Normal"
    terrain: Optional[str] = None
    planet: Optional[str] = None
    enclave_idx: Optional[int] = None
    objective: Optional[str] = None
    attacker_unit_ids: Optional[List[str]] = None
    defender_unit_ids: Optional[List[str]] = None
    safcon: bool = True
    hegira: bool = True
    attacker_tactic: Optional[str] = None
    defender_tactic: Optional[str] = None
    attacker_retreat_pct: int = 15
    defender_retreat_pct: int = 15


class MotionBody(BaseModel):
    clan_name: str
    title: str
    type: str = "Censure"
    target_clan: str


class VoteBody(BaseModel):
    clan_name: str
    vote: str


class TickRateBody(BaseModel):
    tick_rate_seconds: int


class TaxBody(BaseModel):
    clan_name: str
    enclave_id: str
    tax_level: str


class CasteUpgradeBody(BaseModel):
    clan_name: str
    caste_name: str
    is_subcaste: bool = False


class ConnectionManager:
    def __init__(self):
        self.rooms: Dict[str, List[WebSocket]] = {}

    async def connect(self, inst_id: str, ws: WebSocket):
        await ws.accept()
        self.rooms.setdefault(inst_id, []).append(ws)

    def disconnect(self, inst_id: str, ws: WebSocket):
        if inst_id in self.rooms and ws in self.rooms[inst_id]:
            self.rooms[inst_id].remove(ws)

    async def broadcast(self, inst_id: str, event: Dict[str, Any]):
        for ws in list(self.rooms.get(inst_id, [])):
            try:
                await ws.send_json(event)
            except Exception:
                self.disconnect(inst_id, ws)


ws_mgr = ConnectionManager()


@app.get("/api/health")
def health():
    return {"ok": True, "engine": "wotc-gc-fastapi"}


@app.get("/api/rules")
def rules():
    return get_rules_bundle()


@app.get("/api/instances")
def list_instances():
    return {"instances": GAME_MANAGER.list_instances()}


@app.post("/api/instances")
def create_instance(body: CreateInstanceBody):
    return GAME_MANAGER.create_instance(
        name=body.name,
        tick_rate_seconds=body.tick_rate_seconds,
        host_clan=body.host_clan,
        player_name=body.player_name,
        custom_setup=body.custom_setup,
    )


@app.get("/api/instances/{inst_id}")
def get_instance(inst_id: str):
    inst = GAME_MANAGER.get_instance(inst_id)
    if not inst:
        raise HTTPException(status_code=404, detail="Instance not found")
    return inst


@app.delete("/api/instances/{inst_id}")
def delete_instance(inst_id: str):
    ok = GAME_MANAGER.delete_instance(inst_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Instance not found")
    return {"ok": True}


@app.post("/api/instances/{inst_id}/join")
async def join_instance(inst_id: str, body: JoinInstanceBody):
    try:
        inst = GAME_MANAGER.join_instance(inst_id, body.clan_name, body.player_name, body.custom_setup)
        await ws_mgr.broadcast(inst_id, {"type": "state:updated", "reason": "join"})
        return inst
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/instances/{inst_id}/tick-rate")
async def set_tick_rate(inst_id: str, body: TickRateBody):
    try:
        inst = GAME_MANAGER.update_tick_rate(inst_id, body.tick_rate_seconds)
        await ws_mgr.broadcast(inst_id, {"type": "state:updated", "reason": "tick_rate"})
        return inst
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/instances/{inst_id}/orders")
async def submit_orders(inst_id: str, body: SubmitOrdersBody):
    try:
        res = GAME_MANAGER.submit_orders(inst_id, body.clan_name, body.orders, body.target_turn)
        await ws_mgr.broadcast(inst_id, {"type": "state:updated", "reason": "turn_advanced" if res["turn_advanced"] else "orders_submitted"})
        return res
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.delete("/api/instances/{inst_id}/orders/{clan_name}/{target_turn}")
async def delete_order(inst_id: str, clan_name: str, target_turn: int):
    try:
        inst = GAME_MANAGER.delete_stacked_order(inst_id, clan_name, target_turn)
        await ws_mgr.broadcast(inst_id, {"type": "state:updated", "reason": "orders_removed"})
        return inst
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/instances/{inst_id}/advance")
async def advance_turn(inst_id: str):
    try:
        inst = GAME_MANAGER.force_advance_turn(inst_id)
        await ws_mgr.broadcast(inst_id, {"type": "state:updated", "reason": "turn_advanced"})
        return inst
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/instances/{inst_id}/inventory/move")
async def inventory_move(inst_id: str, body: InventoryMoveBody):
    try:
        inst = GAME_MANAGER.move_inventory_item(inst_id, body.clan_name, body.model_dump())
        await ws_mgr.broadcast(inst_id, {"type": "state:updated", "reason": "inventory"})
        return inst
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/instances/{inst_id}/battles")
async def launch_battle(inst_id: str, body: BattleBody):
    try:
        res = GAME_MANAGER.launch_battle(inst_id, body.model_dump())
        await ws_mgr.broadcast(inst_id, {"type": "battle:resolved", "battle_id": res["battle"]["id"]})
        return res
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/instances/{inst_id}/chat")
async def post_chat(inst_id: str, body: ChatBody):
    try:
        msg = GAME_MANAGER.post_chat(inst_id, body.sender_clan, body.sender_name, body.channel, body.text, body.recipient_clan)
        await ws_mgr.broadcast(inst_id, {"type": "chat:message", "message": msg})
        return msg
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/instances/{inst_id}/council/motions")
async def create_motion(inst_id: str, body: MotionBody):
    try:
        inst = GAME_MANAGER.create_motion(inst_id, body.clan_name, body.title, body.type, body.target_clan)
        await ws_mgr.broadcast(inst_id, {"type": "state:updated", "reason": "council"})
        return inst
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/instances/{inst_id}/council/motions/{motion_id}/vote")
async def vote_motion(inst_id: str, motion_id: str, body: VoteBody):
    try:
        inst = GAME_MANAGER.vote_motion(inst_id, motion_id, body.clan_name, body.vote)
        await ws_mgr.broadcast(inst_id, {"type": "state:updated", "reason": "council"})
        return inst
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/instances/{inst_id}/tax")
async def set_tax(inst_id: str, body: TaxBody):
    try:
        inst = GAME_MANAGER.set_tax(inst_id, body.clan_name, body.enclave_id, body.tax_level)
        await ws_mgr.broadcast(inst_id, {"type": "state:updated", "reason": "tax"})
        return inst
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/instances/{inst_id}/caste/upgrade")
async def upgrade_caste(inst_id: str, body: CasteUpgradeBody):
    try:
        inst = GAME_MANAGER.upgrade_caste(inst_id, body.clan_name, body.caste_name, body.is_subcaste)
        await ws_mgr.broadcast(inst_id, {"type": "state:updated", "reason": "caste"})
        return inst
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.websocket("/ws/{inst_id}")
async def ws_endpoint(ws: WebSocket, inst_id: str):
    await ws_mgr.connect(inst_id, ws)
    try:
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        ws_mgr.disconnect(inst_id, ws)
