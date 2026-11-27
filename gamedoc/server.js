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
const CONFIG = path.join(ROOT, 'config.json');
const SECTIONS = { stages: 'Этапы разработки', ideas: 'Идеи и механики', logic: 'Логика и системы' };
const STATIC = { '/': 'index.html', '/index.html': 'index.html', '/app.js': 'app.js', '/styles.css': 'styles.css' };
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

// --- Доступ: просмотр открыт всем, правка — по паролю (config.json или EDIT_PASSWORD) ---
function getPassword() {
  if (process.env.EDIT_PASSWORD) return String(process.env.EDIT_PASSWORD);
  try {
    const c = JSON.parse(fs.readFileSync(CONFIG, 'utf8'));
    if (c.password) return String(c.password);
  } catch (_) {}
  const pw = crypto.randomBytes(5).toString('hex');
  fs.writeFileSync(CONFIG, JSON.stringify({ password: pw }, null, 2));
  console.log(`Создан пароль для редактирования: ${pw}  (его можно изменить в config.json)`);
  return pw;
}
const PASSWORD = getPassword();
const sha = s => crypto.createHash('sha256').update(s).digest();
const TOKEN = sha('gamedoc:' + PASSWORD).toString('hex');
const COOKIE = 'HttpOnly; SameSite=Strict; Path=/';

function isEditor(req) {
  const m = /(?:^|;\s*)gd_edit=([a-f0-9]+)/.exec(req.headers.cookie || '');
  return !!m && m[1].length === TOKEN.length && crypto.timingSafeEqual(Buffer.from(m[1]), Buffer.from(TOKEN));
}

function readBody(req, cb) {
  const chunks = [];
  let size = 0;
  req.on('data', c => { size += c.length; if (size > 50e6) req.destroy(); else chunks.push(c); });
  req.on('end', () => cb(Buffer.concat(chunks).toString('utf8')));
}

function send(res, code, obj, extra = {}) {
  res.writeHead(code, { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store', ...extra });
  res.end(JSON.stringify(obj));
}

const fails = new Map();

http.createServer((req, res) => {
  const url = req.url.split('?')[0];

  if (url === '/api/me' && req.method === 'GET') return send(res, 200, { edit: isEditor(req) });

  if (url === '/api/logout' && req.method === 'POST') {
    return send(res, 200, { ok: true }, { 'Set-Cookie': `gd_edit=; ${COOKIE}; Max-Age=0` });
  }

  if (url === '/api/login' && req.method === 'POST') {
    const ip = req.socket.remoteAddress;
    let rec = fails.get(ip) || { n: 0, t: Date.now() };
    if (Date.now() - rec.t > 600000) rec = { n: 0, t: Date.now() };
    if (rec.n >= 10) return send(res, 429, { error: 'too many' });
    return readBody(req, body => {
      let pw = '';
      try { pw = String(JSON.parse(body).password || ''); } catch (_) {}
      if (crypto.timingSafeEqual(sha(pw), sha(PASSWORD))) {
        fails.delete(ip);
        return send(res, 200, { ok: true }, { 'Set-Cookie': `gd_edit=${TOKEN}; ${COOKIE}; Max-Age=2592000` });
      }
      rec.n++;
      fails.set(ip, rec);
      setTimeout(() => send(res, 401, { error: 'wrong' }), 600);
    });
  }

  if (url === '/api/project') {
    if (req.method === 'GET') {
      const s = load();
      if (!s) { res.writeHead(404); return res.end(); }
      return send(res, 200, s);
    }
    if (req.method === 'POST') {
      if (!isEditor(req)) { res.writeHead(403); return res.end('read only'); }
      return readBody(req, body => {
        try {
          const s = JSON.parse(body);
          if (!s || !Array.isArray(s.pages) || !s.pages.length) throw new Error('bad');
          save(s);
          res.writeHead(200);
          res.end('ok');
        } catch (_) {
          res.writeHead(400);
          res.end('bad');
        }
      });
    }
  }

  const f = STATIC[url];
  if (!f) { res.writeHead(404); return res.end('Not found'); }
  fs.readFile(path.join(ROOT, f), (err, buf) => {
    if (err) { res.writeHead(500); return res.end(); }
    res.writeHead(200, { 'Content-Type': MIME[path.extname(f)], 'Cache-Control': 'no-store' });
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
