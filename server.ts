import 'dotenv/config';
import express from 'express';
import http from 'http';
import path from 'path';
import { fileURLToPath } from 'url';
import { spawn, type ChildProcess } from 'child_process';
import { WebSocketServer, WebSocket } from 'ws';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const PORT = Number(process.env.PORT || 3000);
const PYTHON_PORT = Number(process.env.PYTHON_PORT || 8000);
const PYTHON_URL = `http://127.0.0.1:${PYTHON_PORT}`;
const isProd = process.env.NODE_ENV === 'production';

// Spawn the Python WOTC:GC backend
let pyProc: ChildProcess | null = null;
function startPythonBackend() {
  if (pyProc) return;
  pyProc = spawn('python3', [path.join(__dirname, 'backend', 'server.py')], {
    env: { ...process.env, PYTHON_PORT: String(PYTHON_PORT) },
    stdio: ['ignore', 'pipe', 'pipe'],
  });
  pyProc.stdout?.on('data', (d) => process.stdout.write(`[py] ${d}`));
  pyProc.stderr?.on('data', (d) => process.stderr.write(`[py-err] ${d}`));
  pyProc.on('exit', (code) => {
    console.log(`[py] exited with code ${code}`);
    pyProc = null;
  });
}

async function waitForPython(maxWaitMs = 8000) {
  const start = Date.now();
  while (Date.now() - start < maxWaitMs) {
    try {
      const r = await fetch(`${PYTHON_URL}/api/health`);
      if (r.ok) return true;
    } catch {
      // retry
    }
    await new Promise((r) => setTimeout(r, 150));
  }
  return false;
}

const app = express();
app.use(express.json({ limit: '4mb' }));

// WebSocket room manager for real-time multiplayer updates, presence, chat & ticks
const rooms = new Map<string, Set<WebSocket>>();
const presence = new Map<string, Map<WebSocket, { clan: string; name: string }>>();

function broadcastRoom(instId: string, payload: Record<string, unknown>) {
  const set = rooms.get(instId);
  if (!set) return;
  const raw = JSON.stringify(payload);
  for (const ws of set) {
    if (ws.readyState === WebSocket.OPEN) {
      ws.send(raw);
    }
  }
}

function broadcastPresence(instId: string) {
  const map = presence.get(instId);
  const users = map ? Array.from(map.values()) : [];
  broadcastRoom(instId, { type: 'presence:update', users });
}

// Track known instance turns to broadcast automatic tick advancements
const lastKnownTurns = new Map<string, number>();
setInterval(async () => {
  if (rooms.size === 0) return;
  try {
    const r = await fetch(`${PYTHON_URL}/api/instances`);
    if (!r.ok) return;
    const data = (await r.json()) as { instances: Array<{ id: string; turn: number }> };
    for (const info of data.instances) {
      const prev = lastKnownTurns.get(info.id);
      if (prev !== undefined && info.turn !== prev) {
        broadcastRoom(info.id, { type: 'state:updated', reason: 'tick_advanced', turn: info.turn });
      }
      lastKnownTurns.set(info.id, info.turn);
    }
  } catch {
    // ignore transient startup
  }
}, 1500);

// Proxy all /api/* requests to Python backend and emit real-time WS events on mutations
app.all('/api/*', async (req, res) => {
  try {
    const targetUrl = `${PYTHON_URL}${req.originalUrl}`;
    const opts: RequestInit = {
      method: req.method,
      headers: { 'Content-Type': 'application/json' },
    };
    if (req.method !== 'GET' && req.method !== 'HEAD') {
      opts.body = JSON.stringify(req.body ?? {});
    }
    const pyRes = await fetch(targetUrl, opts);
    const text = await pyRes.text();
    res.status(pyRes.status).type('application/json').send(text);

    // Trigger real-time broadcast after successful state mutations
    if (pyRes.ok && req.method !== 'GET') {
      const match = req.originalUrl.match(/^\/api\/instances\/([^/?]+)/);
      if (match) {
        const instId = decodeURIComponent(match[1]);
        if (req.originalUrl.includes('/chat')) {
          try {
            const msg = JSON.parse(text);
            broadcastRoom(instId, { type: 'chat:message', message: msg });
          } catch {
            broadcastRoom(instId, { type: 'state:updated', reason: 'chat' });
          }
        } else if (req.originalUrl.includes('/battles')) {
          try {
            const payload = JSON.parse(text);
            broadcastRoom(instId, { type: 'battle:resolved', battle: payload.battle });
            broadcastRoom(instId, { type: 'state:updated', reason: 'battle' });
          } catch {
            broadcastRoom(instId, { type: 'state:updated', reason: 'battle' });
          }
        } else {
          broadcastRoom(instId, { type: 'state:updated', reason: req.originalUrl });
        }
      }
    }
  } catch (err) {
    res.status(502).json({ detail: `Python backend unavailable: ${String(err)}` });
  }
});

async function start() {
  startPythonBackend();
  const ready = await waitForPython();
  console.log(ready ? '[py] backend ready' : '[py] backend startup timeout — continuing');

  const server = http.createServer(app);
  const wss = new WebSocketServer({ server, path: '/ws' });

  wss.on('connection', (ws, req) => {
    const url = new URL(req.url || '/ws', `http://localhost:${PORT}`);
    const instId = url.searchParams.get('instanceId') || 'lobby';
    const clan = url.searchParams.get('clan') || 'Observer';
    const name = url.searchParams.get('name') || 'Commander';

    if (!rooms.has(instId)) rooms.set(instId, new Set());
    rooms.get(instId)!.add(ws);

    if (!presence.has(instId)) presence.set(instId, new Map());
    presence.get(instId)!.set(ws, { clan, name });
    broadcastPresence(instId);

    ws.on('message', (raw) => {
      try {
        const msg = JSON.parse(String(raw));
        if (msg.type === 'ping') {
          ws.send(JSON.stringify({ type: 'pong', ts: Date.now() }));
        } else if (msg.type === 'presence:update' && msg.clan) {
          presence.get(instId)?.set(ws, { clan: String(msg.clan), name: String(msg.name || 'Commander') });
          broadcastPresence(instId);
        }
      } catch {
        // ignore invalid frames
      }
    });

    ws.on('close', () => {
      rooms.get(instId)?.delete(ws);
      presence.get(instId)?.delete(ws);
      broadcastPresence(instId);
    });
  });

  if (!isProd) {
    const { createServer: createViteServer } = await import('vite');
    const vite = await createViteServer({
      server: { middlewareMode: true },
      appType: 'spa',
    });
    app.use(vite.middlewares);
  } else {
    app.use(express.static(path.join(__dirname, 'dist')));
    app.get('*', (_req, res) => {
      res.sendFile(path.join(__dirname, 'dist', 'index.html'));
    });
  }

  server.listen(PORT, '0.0.0.0', () => {
    console.log(`War of the Clans server listening on http://localhost:${PORT}`);
  });
}

process.on('SIGINT', () => { pyProc?.kill(); process.exit(0); });
process.on('SIGTERM', () => { pyProc?.kill(); process.exit(0); });

start();
