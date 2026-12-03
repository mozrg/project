// Локальный сервер GameDoc: раздаёт сайт и сам сохраняет проект в папку data/
// 1 страница = 1 файл. Папка создаётся автоматически. Запуск: node server.js
const http = require('http');
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const os = require('os');

const ROOT = __dirname;
const DATA = path.join(ROOT, 'data');
const PORT = process.env.PORT || 3000;
const HOST = process.env.HOST || '127.0.0.1';
const PASSWORD_FILE = path.join(ROOT, '.editor-password');
const SECTIONS = { implemented: 'Реализовано в игре', stages: 'Этапы разработки', ideas: 'Идеи и механики', logic: 'Логика и системы' };
const STATIC = {
  '/': 'index.html',
  '/index.html': 'index.html',
  '/mermaid-flowchart.js': 'mermaid-flowchart.js',
  '/app.js': 'app.js',
  '/styles.css': 'styles.css'
};
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8' };

const slug = s => (s || '').replace(/[\\/:*?"<>|]+/g, '_').trim().slice(0, 60) || 'Без названия';

function writeAtomic(file, text) {
  fs.mkdirSync(path.dirname(file), { recursive: true });
  try { if (fs.readFileSync(file, 'utf8') === text) return; } catch (_) {}
  const tmp = file + '.tmp';
  fs.writeFileSync(tmp, text);
  fs.renameSync(tmp, file);
}

function load() {
  if (!fs.existsSync(DATA)) return null;
  let meta = {};
  try { meta = JSON.parse(fs.readFileSync(path.join(DATA, '_project.json'), 'utf8')); } catch (_) {}
  const pages = [];
  for (const d of fs.readdirSync(DATA, { withFileTypes: true })) {
    if (!d.isDirectory()) continue;
    for (const f of fs.readdirSync(path.join(DATA, d.name))) {
      if (!f.endsWith('.json')) continue;
      try {
        const p = JSON.parse(fs.readFileSync(path.join(DATA, d.name, f), 'utf8'));
        if (p && p.id && Array.isArray(p.blocks)) pages.push(p);
      } catch (_) {}
    }
  }
  if (!pages.length) return null;
  const order = meta.order || [];
  const rank = id => { const i = order.indexOf(id); return i < 0 ? 1e9 : i; };
  pages.sort((a, b) => rank(a.id) - rank(b.id));
  delete meta.order;
  return { ...meta, pages };
}

function save(state) {
  const wanted = new Set();
  const used = new Set();
  for (const p of state.pages) {
    const sec = SECTIONS[p.sectionId] || 'Прочее';
    const base = slug(p.title);
    let name = `${base}.json`;
    let n = 2;
    while (used.has(`${sec}/${name}`.toLowerCase())) name = `${base} (${n++}).json`;
    used.add(`${sec}/${name}`.toLowerCase());
    const file = path.join(DATA, sec, name);
    wanted.add(file);
    writeAtomic(file, JSON.stringify(p, null, 2));
  }
  for (const d of fs.readdirSync(DATA, { withFileTypes: true })) {
    if (!d.isDirectory()) continue;
    for (const f of fs.readdirSync(path.join(DATA, d.name))) {
      const fp = path.join(DATA, d.name, f);
      if (f.endsWith('.json') && !wanted.has(fp)) fs.unlinkSync(fp);
    }
  }
  writeAtomic(path.join(DATA, '_project.json'), JSON.stringify({
    projectTitle: state.projectTitle,
    activeView: state.activeView,
    activePageId: state.activePageId,
    migrations: state.migrations,
    kanban: state.kanban,
    order: state.pages.map(p => p.id)
  }, null, 2));
}

function getLocalPassword() {
  if (process.env.EDIT_PASSWORD) return process.env.EDIT_PASSWORD;
  try {
    return fs.readFileSync(PASSWORD_FILE, 'utf8').trimEnd();
  } catch (error) {
    if (error.code !== 'ENOENT') throw error;
  }
  const password = crypto.randomBytes(24).toString('base64url');
  try {
    fs.writeFileSync(PASSWORD_FILE, `${password}\n`, { flag: 'wx', mode: 0o600 });
  } catch (error) {
    if (error.code !== 'EEXIST') throw error;
    return fs.readFileSync(PASSWORD_FILE, 'utf8').trimEnd();
  }
  console.log(`Пароль для локального редактирования сохранён в ${PASSWORD_FILE}`);
  return password;
}
const sha = s => crypto.createHash('sha256').update(s).digest();
const SESSION_SECONDS = 30 * 24 * 60 * 60;

async function readJson(req, limit) {
  try {
    const body = req.body;
    if (body !== undefined) {
      return typeof body === 'string' || Buffer.isBuffer(body) ? JSON.parse(body) : body;
    }
    const chunks = [];
    let size = 0;
    for await (const chunk of req) {
      size += chunk.length;
      if (size > limit) return null;
      chunks.push(chunk);
    }
    return JSON.parse(Buffer.concat(chunks));
  } catch (_) {
    return null;
  }
}

function send(res, code, obj, extra = {}) {
  res.writeHead(code, { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store', ...extra });
  res.end(JSON.stringify(obj));
}

function createApi({ password, loadProject = load, saveProject = save, cloud = false }) {
  const passwordHash = password && sha(password);
  const cookie = `HttpOnly; SameSite=Strict; Path=/${cloud ? '; Secure' : ''}`;
  const sign = expiry => crypto.createHmac('sha256', password).update(`gamedoc:${expiry}`).digest('hex');
  const fails = new Map();
  let prunedAt = 0;

  function isEditor(req) {
    if (!passwordHash) return false;
    const match = /(?:^|;\s*)gd_edit=(\d{1,12})\.([a-f0-9]{64})(?:;|$)/.exec(req.headers.cookie || '');
    return !!match && Number(match[1]) > Date.now() / 1000 &&
      crypto.timingSafeEqual(Buffer.from(match[2]), Buffer.from(sign(match[1])));
  }

  return async (req, res) => {
    const url = req.url.split('?')[0];
    if (url === '/api/me' && req.method === 'GET') {
      return send(res, 200, { edit: !!saveProject && isEditor(req), cloud });
    }

    if (url === '/api/logout' && req.method === 'POST') {
      return send(res, 200, { ok: true }, { 'Set-Cookie': `gd_edit=; ${cookie}; Max-Age=0` });
    }

    if (url === '/api/login' && req.method === 'POST') {
      if (!passwordHash) return send(res, 503, { error: 'auth_not_configured' });
      if (!saveProject) return send(res, 503, { error: 'storage_not_configured' });
      const data = await readJson(req, 4096);
      const ip = (cloud && req.headers['x-vercel-forwarded-for']) || req.socket.remoteAddress;
      const now = Date.now();
      if (now - prunedAt > 600000) {
        for (const [address, record] of fails) {
          if (now - record.t > 600000) fails.delete(address);
        }
        prunedAt = now;
      }
      let rec = fails.get(ip);
      if (!rec || now - rec.t > 600000) rec = { n: 0, t: now };
      if (rec.n >= 10) return send(res, 429, { error: 'too_many_attempts' });
      const attempt = typeof data?.password === 'string' ? data.password : '';
      if (crypto.timingSafeEqual(sha(attempt), passwordHash)) {
        fails.delete(ip);
        const expiry = Math.floor(Date.now() / 1000) + SESSION_SECONDS;
        return send(res, 200, { ok: true }, { 'Set-Cookie': `gd_edit=${expiry}.${sign(expiry)}; ${cookie}; Max-Age=${SESSION_SECONDS}` });
      }
      rec.n++;
      fails.set(ip, rec);
      await new Promise(resolve => setTimeout(resolve, 600));
      return send(res, 401, { error: 'wrong_password' });
    }

    if (url === '/api/project') {
      if (req.method === 'GET') {
        try {
          const state = await loadProject();
          return state ? send(res, 200, state) : send(res, 404, { error: 'no_project' });
        } catch (_) {
          return send(res, 503, { error: 'storage_unavailable' });
        }
      }
      if (req.method === 'POST') {
        if (!isEditor(req)) return send(res, 403, { error: 'read_only' });
        if (!saveProject) return send(res, 503, { error: 'storage_not_configured' });
        const state = await readJson(req, 50e6);
        if (!Array.isArray(state?.pages) || !state.pages.length) {
          return send(res, 400, { error: 'invalid_project' });
        }
        try {
          await saveProject(state);
          return send(res, 200, { ok: true });
        } catch (_) {
          return send(res, 503, { error: 'storage_unavailable' });
        }
      }
    }

    return send(res, 404, { error: 'not_found' });
  };
}

module.exports = { createApi, load, staticFiles: [...new Set(Object.values(STATIC))] };

if (require.main === module) {
  const api = createApi({ password: getLocalPassword() });
  http.createServer((req, res) => {
    const url = req.url.split('?')[0];
    if (url.startsWith('/api/')) return api(req, res);

    const file = STATIC[url];
    if (!file) { res.writeHead(404); return res.end('Not found'); }
    fs.readFile(path.join(ROOT, file), (err, buf) => {
      if (err) { res.writeHead(500); return res.end(); }
      res.writeHead(200, { 'Content-Type': MIME[path.extname(file)], 'Cache-Control': 'no-store' });
      res.end(buf);
    });
  }).on('error', e => {
    console.error(e.code === 'EADDRINUSE' ? `Порт ${PORT} занят. Возможно, GameDoc уже запущен.` : e.message);
  }).listen(PORT, HOST, () => {
    console.log(`GameDoc запущен: http://localhost:${PORT}`);
    if (HOST !== '127.0.0.1') {
      Object.values(os.networkInterfaces()).flat()
        .filter(n => n && n.family === 'IPv4' && !n.internal)
        .forEach(n => console.log(`Для других устройств в вашей сети: http://${n.address}:${PORT}  (только просмотр)`));
    }
    console.log(`Проект сохраняется сам в папку: ${DATA}`);
  });
}
