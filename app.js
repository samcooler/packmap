import { firebaseConfig } from './config.js';

const COLORS = ['#ff5d5d', '#ffa53d', '#ffe14d', '#b6f23d', '#6be675', '#3dd6d0', '#8fd3ff', '#5aa2ff', '#b18cff', '#e14bff', '#ff7ad1', '#f4f1ff'];
// Painted animal characters: name -> how long its stand-up / take-off clip runs, in ms. Stored as "@name".
// IDLE: how long each one's resting loop runs, in ms (the loop starts and ends in the plain resting pose).
const IDLE = { wolf: 9000, dog: 8000, cat: 8000, raccoon: 9000, possum: 8000, moth: 8000, pigeon: 8000, crow: 9000, otter: 9000, snail: 9000 };
const ANIMALS = { wolf: 1000, dog: 1000, cat: 1000, raccoon: 1000, possum: 1000, moth: 900, pigeon: 1200, crow: 1000, otter: 900, snail: 1100 };
const EMOJI = ['🐺', '🦊', '🐻', '🐼', '🐯', '🦁', '🐸', '🐙', '🦉', '🦇', '🦄', '🐝', '🦋', '🐢', '🐬', '🦖', '🐧', '🦩', '👽', '🤖', '👻', '💀', '🎃', '🍄', '🌵', '🌈', '🔥', '⚡', '⭐', '🌙', '💎', '🍕', '🎈', '🎧', '🚀'];
const ICONS = [...Object.keys(ANIMALS).map((a) => `@${a}`), ...EMOJI];
const SOUNDS = [['chime', 'Chime'], ['howl', 'Wolf howl']];   // ping sounds a pack can use
const MARK_COOLDOWN_MS = 2 * 60_000;    // one pin per person per this long
const UNDO_MS = 20_000;                 // how long the Undo button stays after dropping a star
const NOTE_MAX = 50;                    // longest note on a pin
// A star can be drawn as any of these simple shapes, in any of these seven colours. Stored as "sh" and "k".
const MARK_SHAPES = {
  star: 'M12 1.8l3.1 6.5 7.1.9-5.2 4.9 1.3 7-6.3-3.4-6.3 3.4 1.3-7L1.8 9.2l7.1-.9z',
  circle: 'M12 2.4a9.6 9.6 0 1 0 0 19.2 9.6 9.6 0 1 0 0-19.2z',
  square: 'M3.4 3.4h17.2v17.2H3.4z',
  triangle: 'M12 2.6 22 20.6H2z',
  heart: 'M12 21.2C5.6 16.2 2 12.6 2 8.4 2 5.3 4.4 3 7.3 3c1.9 0 3.6 1 4.7 2.6C13.1 4 14.8 3 16.7 3 19.6 3 22 5.3 22 8.4c0 4.2-3.6 7.8-10 12.8z',
  diamond: 'M12 1.8 21 12l-9 10.2L3 12z',
};
const MARK_COLORS = ['#ff5d5d', '#ffa53d', '#ffd24a', '#6be675', '#5aa2ff', '#b18cff', '#ff7ad1'];
const markShape = (m) => (Object.hasOwn(MARK_SHAPES, m?.sh) ? m.sh : 'star');
const markColor = (m) => (MARK_COLORS.includes(m?.k) ? m.k : MARK_COLORS[2]);
const shapeSvg = (sh) => `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${MARK_SHAPES[sh] || MARK_SHAPES.star}"/></svg>`;
const PACK_KEEP_MS = 30 * 86_400_000;   // a pack nobody has used for this long is wiped by the next visitor
const MARK_KEEP_MS = 3 * 3_600_000;     // pins disappear this long after they were left or last scent-marked
const SCENT_M = 60;                     // how close you must be to scent-mark a star
const MARK_GAP_M = 30.5;                // no new star within 100 ft of another: scent-mark that one instead
const SCENT_COOLDOWN_MS = 5 * 60_000;   // one scent mark per person per star per this long
// Outlines an owner can switch on for a pack. Points are [lat, lng] corners, joined in order.
const OVERLAYS = {
  'magick-sf': {
    name: 'Magick Festival area (SF)',
    points: [
      [37.77282, -122.47885],   // Fulton & 20th Ave
      [37.77476, -122.45467],   // Fulton & Stanyan
      [37.77687, -122.43815],   // Fulton & Divisadero
      [37.77750, -122.43324],   // Fulton & Steiner (Alamo Square corner, estimated)
      [37.77564, -122.43286],   // Hayes & Steiner
      [37.77501, -122.43777],   // Hayes & Divisadero
      [37.77023, -122.43683],   // where Divisadero becomes Castro
      [37.76770, -122.43572],   // Castro & 14th (estimated)
      [37.75611, -122.43457],   // Castro & 21st, level with Moraga
      [37.75611, -122.47658],   // Moraga & 19th Ave
      [37.76545, -122.47733],   // Lincoln & 19th Ave
    ],
  },
};
// How far away a howl (ping) can come from and still sound on this phone. Metres; 0 = never.
const HEAR_ANY = 1e9, HEARS = [HEAR_ANY, 1609, 805, 304, 152, 0];   // 1 mi, ½ mi, 1000 ft, 500 ft
// Pack-wide (owners choose): people offline longer than this are hidden from everyone's map and lists. 0 = never.
const HIDE_AFTERS = [[15, '15 minutes'], [30, '30 minutes'], [60, '1 hour'], [120, '2 hours'], [240, '4 hours'], [720, '12 hours'], [1440, '1 day'], [0, 'Never (each person\'s own choice)']];
const hideAfterMin = () => (Number.isFinite(packMeta.hideAfter) ? packMeta.hideAfter : 60);
const TTLS = [[0, 'Disappear right away'], [15, '15 minutes'], [60, '1 hour'], [240, '4 hours'], [720, '12 hours']];
const STALE_MS = 45_000;        // no update for this long = treated as having left
const BG_FRESH_MS = 180_000;   // a screen-off fix newer than this still counts as "here"
const PUBLISH_MS = 3_000;       // at most one upload per this interval
const HEARTBEAT_MS = 15_000;
const FULL_SEND_MS = 60_000;    // the whole record (name, icon, trace) goes at most this often; in between, position only    // upload even when standing still
const TRAIL_STEP_M = 10;        // add a trace point after moving this far
const TRAIL_MAX = 250;
const NAMES_ZOOM = 16;         // people's names show at this zoom and closer
const SMALL_PINS_ZOOM = 13;    // further out than this (about 3 miles across a phone), pins are drawn smaller
const FIREBASE_V = '10.14.1';
const MAPLIBRE = 'https://unpkg.com/maplibre-gl@4.7.1/dist';

const $ = (id) => document.getElementById(id);
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
const okColor = (c) => (/^#[0-9a-f]{6}$/i.test(c) ? c : '#ffffff');
const okIcon = (i) => (ICONS.includes(i) ? i : EMOJI[0]);   // only known icons are ever drawn
const animalOf = (i) => (i[0] === '@' ? i.slice(1) : null);
// What to draw for an icon. clip: 'walk' or 'sit' (moving pictures), or 'still'. big: the sharper set, for the
// one-person card and the icon preview (pins and lists use the small set).
// A moving picture is a few hundred KB, so until it has arrived the tiny still frame stands in: see showLoops.
const loopReady = new Set(), loopLoads = new Map();
const iconHtml = (i, clip = 'still', big = false) => {
  const a = animalOf(i);
  if (!a) return i;
  const url = (c) => `animals/${a}-${c}${big ? '-lg' : ''}.webp`;
  // Always animated, even when the phone asks for less motion (battery saver does): the characters are the point.
  const loop = clip === 'still' ? null : url(clip);
  return loop && loopReady.has(loop) ? `<img class="an" src="${loop}" alt="" draggable="false">`
    : `<img class="an" src="${url('still')}"${loop ? ` data-loop="${loop}"` : ''} alt="" draggable="false">`;
};
/** Swap each stand-in still under el for its moving picture once that has downloaded and decoded. */
function showLoops(el) {
  for (const img of el?.querySelectorAll('img.an[data-loop]') || []) {
    const url = img.dataset.loop;
    if (!loopLoads.has(url)) {
      // Ready once it has downloaded. Decoding ahead only avoids a blank instant, and some phones refuse to
      // pre-decode a moving picture, so a failed decode must not keep the still frame up for good.
      const pre = new Image();
      const got = new Promise((ok, no) => { pre.onload = ok; pre.onerror = no; });
      pre.src = url;
      loopLoads.set(url, got.then(() => pre.decode().catch(() => {})).then(() => loopReady.add(url), () => loopLoads.delete(url)));   // failed download: try again next time
    }
    loopLoads.get(url).then(() => { if (img.isConnected && img.dataset.loop === url) { img.src = url; delete img.dataset.loop; } });
  }
}
const iconText = (i) => (animalOf(i) ? '🐾' : i);              // for plain-text places such as toasts
const clipFor = (state, fresh) => (!fresh || state === 'off' ? 'still' : state === 'moving' ? 'walk' : 'sit');
function setIconEl(el, icon, clip = 'still', big = false) {   // redraw only on change, so a moving picture is not restarted
  const key = `${icon}|${clip}|${big}`;
  if (el.dataset.icon !== key) { el.dataset.icon = key; el.firstChild.innerHTML = iconHtml(icon, clip, big); showLoops(el); }
}
// Play an animal's stand-up (or, backwards, sit-down) clip once in an <img>, then show its loop.
// Each play gets a fresh address for the same downloaded file: a browser will not replay a play-once picture it has already shown.
const moveBlobs = new Map();
function playMove(img, animal, move, then) {
  if (!img) return;
  delete img.dataset.loop;                                   // this play decides what the picture shows from here
  const url = `animals/${animal}-${move}.webp`;
  if (!moveBlobs.has(url)) moveBlobs.set(url, fetch(url).then((r) => (r.ok ? r.blob() : Promise.reject(new Error(url)))));
  moveBlobs.get(url).then(async (blob) => {
    if (!img.isConnected) return;
    const once = URL.createObjectURL(blob);
    const pre = new Image(); pre.src = once;
    await pre.decode().catch(() => {});
    if (!img.isConnected) { URL.revokeObjectURL(once); return; }
    img.src = once;
    new Image().src = then;                                  // start fetching the loop that follows
    setTimeout(() => { if (img.isConnected) img.src = then; URL.revokeObjectURL(once); }, ANIMALS[animal] || 1000);
  }).catch(() => { moveBlobs.delete(url); if (img.isConnected) img.src = then; });
}
// The icon picker's preview acts the animal out, over and over: sitting, standing up, walking, sitting down.
// Each clip is fetched once; each play gets a fresh address (a play-once clip will not replay otherwise) and is
// decoded before it is shown, so there is no blank frame between clips.
const clipBlobs = new Map();
const clipBlob = (url) => {
  if (!clipBlobs.has(url)) clipBlobs.set(url, fetch(url).then((r) => (r.ok ? r.blob() : Promise.reject(new Error(url))))
    .catch((e) => { clipBlobs.delete(url); throw e; }));
  return clipBlobs.get(url);
};
function actOut(el, animal) {
  const run = el.act = (el.act || 0) + 1;          // a newer call (another animal picked) stops this one
  const img = el.querySelector('img.an');
  if (!animal || !img) return;
  const ms = ANIMALS[animal] || 1000, steps = [['sit', 3000], ['rise', ms], ['walk', 3900], ['settle', ms]];
  let i = 0, shown = null;
  const next = async () => {
    if (el.act !== run || !img.isConnected) { if (shown) URL.revokeObjectURL(shown); return; }
    if (!el.offsetParent) { i = 0; setTimeout(next, 1000); return; }   // picker closed: wait, then start again sitting
    const [clip, wait] = steps[i++ % steps.length];
    try {
      const url = URL.createObjectURL(await clipBlob(`animals/${animal}-${clip}-lg.webp`));
      const pre = new Image(); pre.src = url; await pre.decode().catch(() => {});
      if (el.act !== run) { URL.revokeObjectURL(url); return; }
      delete img.dataset.loop; img.src = url;
      if (shown) URL.revokeObjectURL(shown);
      shown = url;
    } catch { /* offline: keep what is showing and try the next clip */ }
    setTimeout(next, wait);
  };
  next();
}
const r5 = (n) => Math.round(n * 1e5) / 1e5;
const imperial = /^en-(US|LR|MM)/.test(navigator.language || '');

// ---------- saved state ----------
const load = (k, d) => { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch { return d; } };
const save = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* private mode */ } };
const randId = (n) => {
  const abc = 'abcdefghijkmnpqrstuvwxyz23456789';
  return [...crypto.getRandomValues(new Uint8Array(n))].map((b) => abc[b % abc.length]).join('');
};

const me = Object.assign({ id: randId(12), name: '', icon: ICONS[Math.floor(Math.random() * Object.keys(ANIMALS).length)], color: COLORS[Math.floor(Math.random() * COLORS.length)], ttl: 60, wake: true, hear: HEAR_ANY },
  load('packmap.me', {}));
const saveMe = () => save('packmap.me', me);

const CODE_RE = /^[a-z0-9_-]{6,40}$/;   // pack codes: random 20-character ones, or ones people choose
// Accepts #g=code and the shorter #code, so a chosen code is easy to type by hand.
const gidFromHash = () => { const c = decodeURIComponent(location.hash).replace(/^#(g=)?/, '').split('&')[0].toLowerCase(); return CODE_RE.test(c) ? c : null; };
let gid = gidFromHash() || load('packmap.group', null);
// An owner's secret recovery link adds &k=KEY: opening it makes this device an owner. Read once, then cleared from the address.
const ownerKeyIn = (location.hash.match(/[#&]k=([a-z0-9]{24,64})\b/) || [])[1] || null;

// ---------- helpers ----------
function dist(a, b) {
  const R = 6371000, p = Math.PI / 180;
  const dLa = (b.la - a.la) * p, dLo = (b.lo - a.lo) * p;
  const h = Math.sin(dLa / 2) ** 2 + Math.cos(a.la * p) * Math.cos(b.la * p) * Math.sin(dLo / 2) ** 2;
  return 2 * R * Math.asin(Math.sqrt(h));
}
function fmtDist(m) {
  if (imperial) { const ft = m * 3.281; return ft < 1000 ? `${Math.round(ft / 10) * 10} ft` : `${(m / 1609.34).toFixed(1)} mi`; }
  return m < 1000 ? `${Math.round(m / 10) * 10} m` : `${(m / 1000).toFixed(1)} km`;
}
function fmtAgo(ms) {
  const m = Math.round(ms / 60000);
  if (m < 1) return 'just now';
  if (m < 60) return `${m} min ago`;
  return `${Math.floor(m / 60)}h ${m % 60}m ago`;
}
let toastTimer;
/** Brief message. With `action`, it stays for `ms` and carries a button, e.g. Undo. */
function toast(msg, action, ms = 2200) {
  const el = $('toast');
  el.textContent = msg; el.hidden = false; el.classList.toggle('act', !!action);
  if (action) {
    const b = document.createElement('button');
    b.textContent = action.label;
    b.onclick = () => { el.hidden = true; action.run(); };
    el.append(b);
  }
  clearTimeout(toastTimer); toastTimer = setTimeout(() => { el.hidden = true; }, ms);
}
const banners = {};
function banner(key, msg) {
  if (msg) banners[key] = msg; else delete banners[key];
  const all = Object.values(banners);
  $('banner').hidden = !all.length; $('banner').textContent = all.join(' · ');
}

// ---------- stores: Firebase (real) or local (demo) ----------
async function firebaseStore(group, uid) {
  const base = `https://www.gstatic.com/firebasejs/${FIREBASE_V}`;
  const [{ initializeApp }, db] = await Promise.all([import(`${base}/firebase-app.js`), import(`${base}/firebase-database.js`)]);
  const app = initializeApp(firebaseConfig);
  const d = db.getDatabase(app);
  // Each device signs in anonymously in the background. Only pack ownership needs it, so the map never waits for it.
  const whoami = import(`${base}/firebase-auth.js`)
    .then(async (a) => (await a.signInAnonymously(a.getAuth(app))).user.uid).catch(() => null);
  const path = `groups/${group}/members`;
  const meRef = db.ref(d, `${path}/${uid}`);
  let offset = 0;
  db.onValue(db.ref(d, '.info/serverTimeOffset'), (s) => { offset = s.val() || 0; });
  // Members arrive one child at a time, so a friend moving costs decoding that one friend, not the whole pack.
  const onMembers = (f) => {
    const cur = {}, pack = db.ref(d, path), emit = () => f({ ...cur });
    db.onChildAdded(pack, (s) => { cur[s.key] = s.val(); emit(); });
    db.onChildChanged(pack, (s) => { cur[s.key] = s.val(); emit(); });
    db.onChildRemoved(pack, (s) => { delete cur[s.key]; emit(); });
  };
  return {
    demo: false,
    now: () => Date.now() + offset,
    onMembers,
    onConnection: (f) => db.onValue(db.ref(d, '.info/connected'), (s) => {
      if (s.val()) db.onDisconnect(meRef).update({ live: false });   // server marks us gone if we drop
      f(!!s.val());
    }),
    write: (rec) => db.set(meRef, { ...rec, t: db.serverTimestamp() }),
    patch: (p) => db.update(meRef, p),
    move: (p) => db.update(meRef, { ...p, t: db.serverTimestamp() }),   // position only: a tiny message
    remove: (id) => Promise.all([db.remove(db.ref(d, `${path}/${id}`)), db.remove(db.ref(d, `groups/${group}/ot/${id}`)), db.remove(db.ref(d, `groups/${group}/pings/${id}`))]),
    addMark: (m) => db.push(db.ref(d, `groups/${group}/marks`), { ...m, t: db.serverTimestamp() }).then((r) => r.key),
    removeMark: (id) => db.remove(db.ref(d, `groups/${group}/marks/${id}`)),
    // Each person's scent marks on a star are a counter in its own slot, so two people marking at once both count.
    scentMark: (id) => db.update(db.ref(d, `groups/${group}/marks/${id}`), { [`s/${uid}`]: db.increment(1), ls: db.serverTimestamp() }),
    onMarks: (f) => db.onValue(db.ref(d, `groups/${group}/marks`), (s) => f(s.val() || {})),
    // Stamp the pack as in use. If its last stamp is over a month old, wipe it first (the rules allow that, and only that)
    // so it starts again empty. Resolves to true when it was wiped.
    touch: async () => {
      const seenRef = db.ref(d, `groups/${group}/seen`);
      let wiped = false;
      try {
        const seen = (await db.get(seenRef)).val();
        if (typeof seen === 'number' && Date.now() + offset - seen > PACK_KEEP_MS) {
          await db.remove(db.ref(d, `groups/${group}`));
          wiped = true;
          whoami.then(() => db.remove(db.ref(d, `ownerKeys/${group}`))).catch(() => {});   // old owner links stop working too
        }
      } catch { /* offline, or not expired after all */ }
      db.set(seenRef, db.serverTimestamp()).catch(() => {});
      return wiped;
    },
    whoami: () => whoami,
    // Secret owner link: an owner sets the pack's key (replacing the old one); a device holding it claims ownership.
    setOwnerKey: (k) => db.set(db.ref(d, `ownerKeys/${group}`), { [k]: true }),
    claimOwner: async (k) => { const a = await whoami; if (!a) throw new Error('not signed in'); await db.set(db.ref(d, `claims/${group}/${a}`), k); },
    // Pack-wide settings; the rules only accept these from an owner. Owners are written one path each so none is overwritten.
    setMeta: async (m) => {
      await whoami;
      const flat = { ...m }; delete flat.owners;
      for (const k of Object.keys(m.owners || {})) flat[`owners/${k}`] = true;
      return db.update(db.ref(d, `groups/${group}/meta`), flat);
    },
    onMeta: (f) => db.onValue(db.ref(d, `groups/${group}/meta`), (s) => f(s.val() || {})),
    ping: () => db.set(db.ref(d, `groups/${group}/pings/${uid}`), { t: db.serverTimestamp() }),   // one slot per member
    onPings: (f) => db.onValue(db.ref(d, `groups/${group}/pings`), (s) => f(s.val() || {})),
    // Screen-off tracking: the OwnTracks app posts straight into groups/<pack>/ot/<member> over Firebase's REST API.
    watchTrack: (id, f) => db.onValue(db.query(db.ref(d, `groups/${group}/ot/${id}`), db.limitToLast(40)), (s) => f(id, Object.values(s.val() || {}))),
    trackUrl: (id) => `${String(firebaseConfig.databaseURL).replace(/\/+$/, '')}/groups/${group}/ot/${id}.json?print=silent`,
  };
}

function localStore(group, uid) {
  const key = `packmap.demo.${group}`;
  const ch = 'BroadcastChannel' in window ? new BroadcastChannel(key) : null;
  const read = () => load(key, {});
  let cb = () => {}, bots = {};
  const trackCbs = {};
  let metaCb = () => {}, marksCb = () => {};
  const pingCh = 'BroadcastChannel' in window ? new BroadcastChannel(`${key}.pings`) : null;
  const emit = () => cb({ ...read(), ...bots });
  if (ch) ch.onmessage = emit;
  const put = (all) => { save(key, all); ch?.postMessage(1); emit(); };
  return {
    demo: true,
    now: () => Date.now(),
    onMembers: (f) => { cb = f; emit(); },
    onConnection: (f) => f(true),
    write: (rec) => { const all = read(); all[uid] = { ...rec, t: Date.now() }; put(all); },
    patch: (p) => { const all = read(); if (all[uid]) { Object.assign(all[uid], p); put(all); } },
    move(p) { this.patch({ ...p, t: Date.now() }); },
    remove: (id) => { const all = read(); delete all[id]; put(all); },
    watchTrack: (id, f) => { trackCbs[id] = f; },
    trackUrl: () => null,
    addMark: async (m) => { const all = load(`${key}.marks`, {}); const id = randId(10); all[id] = { ...m, t: Date.now() }; save(`${key}.marks`, all); marksCb(all); return id; },
    removeMark: async (id) => { const all = load(`${key}.marks`, {}); delete all[id]; save(`${key}.marks`, all); marksCb(all); },
    scentMark: async (id) => {
      const all = load(`${key}.marks`, {}), m = all[id];
      if (!m) throw new Error('gone');
      m.s = { ...m.s, [uid]: (Number(m.s?.[uid]) || 0) + 1 }; m.ls = Date.now();
      save(`${key}.marks`, all); marksCb(all);
    },
    onMarks: (f) => { marksCb = f; f(load(`${key}.marks`, {})); },
    touch: async () => {
      const wiped = Date.now() - load(`${key}.seen`, Date.now()) > PACK_KEEP_MS;
      if (wiped) for (const k of ['', '.marks', '.meta', '.pings', '.ownerKeys']) localStorage.removeItem(key + k);
      save(`${key}.seen`, Date.now());
      return wiped;
    },
    whoami: () => Promise.resolve(`demo${uid}`),
    setOwnerKey: async (k) => save(`${key}.ownerKeys`, { [k]: true }),
    claimOwner: async (k) => { if (!load(`${key}.ownerKeys`, {})[k]) throw new Error('bad key'); },
    setMeta: async (m) => { const old = load(`${key}.meta`, {}); save(`${key}.meta`, { ...old, ...m, owners: { ...old.owners, ...m.owners } }); metaCb(load(`${key}.meta`, {})); },
    onMeta: (f) => { metaCb = f; f(load(`${key}.meta`, {})); },
    ping: () => { const k = `${key}.pings`, all = load(k, {}); all[uid] = { t: Date.now() }; save(k, all); pingCh?.postMessage(1); },
    onPings: (f) => { if (pingCh) pingCh.onmessage = () => f(load(`${key}.pings`, {})); },
    // Pretend friends so the map has something to show before Firebase is set up.
    startBots(c) {
      if (Object.keys(bots).length) return;
      const walk = (la, lo, n, step) => { const tr = []; for (let i = 0; i < n; i++) { la += (Math.random() - .3) * step; lo += (Math.random() - .5) * step; tr.push([r5(la), r5(lo), 0]); } return tr; };
      const mk = (id, n, i, c2, dLa, dLo, live, agoMin) => {
        const tr = walk(c.la + dLa, c.lo + dLo, 14, 0.0004), t = Date.now() - agoMin * 60000;
        tr.forEach((p, i) => { p[2] = t - (tr.length - i) * 40000; });
        const last = tr[tr.length - 1];
        bots[id] = { n, i, c: c2, la: last[0], lo: last[1], ac: 15, live, ttl: 60, tr, t };
      };
      mk('bot1', 'Juno (demo)', '🦊', '#ff7ad1', 0.003, 0.002, true, 0);
      mk('bot2', 'Kai (demo)', '🦉', '#6be675', -0.002, 0.004, true, 0);
      mk('bot3', 'Rio (demo)', '👻', '#ffa53d', 0.001, -0.005, false, 12);
      mk('bot4', 'Mika (demo)', '🦖', '#5aa2ff', -0.004, -0.003, false, 25);   // phone in pocket, tracked by OwnTracks
      const pocket = [], p4 = { lat: bots.bot4.la, lon: bots.bot4.lo };
      setInterval(() => {
        p4.lat += (Math.random() - .3) * 0.00015; p4.lon += (Math.random() - .3) * 0.00015;
        pocket.push({ _type: 'location', lat: p4.lat, lon: p4.lon, acc: 14, tst: Math.floor(Date.now() / 1000) });
        trackCbs.bot4?.('bot4', pocket.slice(-40));
        for (const b of [bots.bot1, bots.bot2]) {
          b.la = r5(b.la + (Math.random() - .45) * 0.00012); b.lo = r5(b.lo + (Math.random() - .5) * 0.00012);
          b.t = Date.now(); b.tr.push([b.la, b.lo, b.t]);
        }
        emit();
      }, 4000);
      emit();
    },
  };
}

// ---------- map ----------
let map, store, pos = null, members = {}, selected = null, connected = true, firstFix = true;
let trail = [], lastPub = 0, pubTimer = null, fullDue = true, lastFull = 0, lastSent = null, trailSent = null;
const removing = new Set();   // cleanup deletes already sent, so each goes once rather than on every redraw
const chipEls = new Map(); // uid -> chip button
const tracks = new Map();   // uid -> screen-off fixes [{ la, lo, ac, t }], oldest first
const watched = new Set();
const layers = new Map();
let packMeta = {}, myAuth = null;   // pack-wide settings, and this device's sign-in id (null until signed in)
let marks = {}, overlayLayer = null, maskRenderer = null, pendingMark = null;
const markLayers = new Map();   // mark id -> { marker, key }
let lastList = [];           // what render() last drew, for looking up who pinged   // uid -> { marker, line, circle, key }

const loadScript = (src) => new Promise((res, rej) => {
  const el = document.createElement('script');
  el.src = src; el.crossOrigin = 'anonymous'; el.onload = res; el.onerror = rej;
  document.head.append(el);
});

/**
 * Background map. First choice: OpenFreeMap vector tiles drawn with our own night style (map-style.json):
 * streets, paths, parks, water and names only, no transit lines or road clutter. If that cannot start
 * (old phone, no WebGL, library blocked), fall back to standard OpenStreetMap tiles darkened in CSS.
 */
async function addBasemap() {
  let rasterOn = false;
  const raster = () => {
    if (rasterOn) return; rasterOn = true;
    document.body.classList.add('raster');
    L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
      maxZoom: 19, crossOrigin: true,   // CORS tiles, so the offline cache stores them at their real size
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
    }).addTo(map);
  };
  try {
    const css = document.createElement('link');
    css.rel = 'stylesheet'; css.href = `${MAPLIBRE}/maplibre-gl.css`; css.crossOrigin = 'anonymous';
    document.head.append(css);
    await loadScript(`${MAPLIBRE}/maplibre-gl.js`);
    await loadScript('https://unpkg.com/@maplibre/maplibre-gl-leaflet@0.0.22/leaflet-maplibre-gl.js');
    const gl = L.maplibreGL({
      style: 'map-style.json',
      attribution: '<a href="https://openfreemap.org">OpenFreeMap</a> &copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
    }).addTo(map);
    let ok = false;
    gl.getMaplibreMap().once('load', () => { ok = true; });
    setTimeout(() => { if (!ok) { map.removeLayer(gl); raster(); } }, 12_000);   // never leave people with a blank map
  } catch { raster(); }
}

function initMap() {
  map = L.map('map', { zoomControl: false, attributionControl: true }).setView([20, 0], 2);
  addBasemap();
  map.attributionControl.setPrefix(false);
  window.packmapMap = map;   // handy for poking at the map from the browser console
  map.on('click', () => select(null));
  // Zoomed out, names would cover the map: show only the picked person's until zoomed in to street level.
  // Zoomed out over several miles, the pictures shrink a little too.
  const names = () => { const z = map.getZoom(); $('map').classList.toggle('far', z < NAMES_ZOOM); $('map').classList.toggle('tiny', z < SMALL_PINS_ZOOM); };
  map.on('zoomend', () => { names(); render(); }); names();   // render: traces are simplified to suit the zoom
  new ResizeObserver(() => map.invalidateSize()).observe($('map'));   // phone rotation, address bar hiding
}

const okAuth = (a) => typeof a === 'string' && /^[A-Za-z0-9]{6,60}$/.test(a);
const owners = () => Object.keys(packMeta.owners || {}).filter((k) => packMeta.owners[k] === true);
const isOwner = (a = myAuth) => !!a && owners().includes(a);
const createdKey = () => `packmap.created.${gid}`;

/** The creator's device takes ownership as soon as it has signed in (retried on later visits if it failed). */
function maybeClaim() {
  if (!myAuth || owners().length || !load(createdKey(), null)) return;
  const sound = load(createdKey(), {}).sound;
  store.setMeta({ owners: { [myAuth]: true }, ...(sound ? { sound } : {}) }).catch(() => {});
}

function refreshOwnerUi() {
  const mine = isOwner(), free = !owners().length;
  $('set-sound').disabled = $('set-overlay').disabled = $('set-hide').disabled = !myAuth || !(mine || free);
  $('set-hide').value = hideAfterMin();
  $('btn-ownerkey').hidden = !mine;
  $('owner-note').textContent = !myAuth ? 'Connecting…'
    : mine ? 'You are an owner of this pack. Only owners can change these three. To add another owner, tap them on the map, then More.'
      : free ? 'This pack has no owner yet. Changing these makes you its owner.'
        : 'Only the pack\'s owner can change these three.';
}

/** What everyone should see for a member right now: live, away (with age), or hidden. */
function statusOf(uid, m, now) {
  if (uid === me.id) return { live: true, fresh: true, age: 0 };
  const age = Math.max(0, now - (m.t || 0));
  if (m.live && !m.bg && age < STALE_MS) return { live: true, fresh: true, age };
  if (age > keepMin(m) * 60000) return null;
  if (hideAfterMin() && age > hideAfterMin() * 60000) return null;   // the pack's own limit, set by its owners
  return { live: false, bg: !!m.bg, fresh: !!m.bg && age < BG_FRESH_MS, age };
}

// Recent positions seen for each member on this device, to tell walking from standing.
const recent = new Map();   // uid -> [[la, lo, t]], oldest first
const MOVE_M = 25;          // moved further than this in the last minute or two = on the move
function noteSeen(uid, m, t) {
  const h = recent.get(uid) || [];
  const last = h[h.length - 1];
  if (!last || t - last[2] > 10_000 || dist(m, { la: last[0], lo: last[1] }) > 5) h.push([m.la, m.lo, t]);
  while (h.length && t - h[0][2] > 240_000) h.shift();
  recent.set(uid, h);
}
/** 'moving' (with a compass heading), 'still', or 'off' for someone who is not being tracked right now. */
function motionOf(uid, m, st, now) {
  if (!st.fresh) return { state: 'off' };
  const t = st.live ? now : (m.t || now);
  if (st.live) noteSeen(uid, m, now);
  const pts = [...(Array.isArray(m.tr) ? m.tr.filter(Array.isArray) : []), ...(recent.get(uid) || [])]
    .filter((p) => t - p[2] >= 30_000 && t - p[2] <= 180_000).sort((a, b) => b[2] - a[2]);
  const from = pts[0] && { la: pts[0][0], lo: pts[0][1] };
  if (!from || dist(from, m) < MOVE_M) return { state: 'still' };
  const rad = Math.PI / 180, dLo = (m.lo - from.lo) * rad;
  const y = Math.sin(dLo) * Math.cos(m.la * rad);
  const x = Math.cos(from.la * rad) * Math.sin(m.la * rad) - Math.sin(from.la * rad) * Math.cos(m.la * rad) * Math.cos(dLo);
  return { state: 'moving', heading: (Math.round(Math.atan2(y, x) / rad / 30) * 30 + 360) % 360 };
}
// ---------- tidy traces: GPS wanders 5–30 m even when nobody moves ----------
const STAY_M = 20;            // fixes that stay within this of each other are one spot, drawn as a single point
const SPIKE_M = 30;           // a lone fix this far off that comes straight back is a glitch
/** A trace as it should be drawn: stays collapsed, glitches dropped, then smoothed and simplified for the zoom.
 *  pts: [[lat, lng], ...] oldest first; the last is where the pin is. tolM: simplify away wiggles smaller than this. */
function tidyTrace(pts, tolM) {
  if (pts.length < 2) return [];
  const P = pts.map(([la, lo]) => ({ la, lo }));
  // 1. Glitches: out and straight back again.
  const q = P.filter((p, i) => {
    if (i === 0 || i === P.length - 1) return true;
    const a = dist(P[i - 1], p), b = dist(p, P[i + 1]), c = dist(P[i - 1], P[i + 1]);
    return !(a > SPIKE_M && b > SPIKE_M && c < Math.min(a, b) / 2);
  });
  // 2. Stays: a run of fixes within STAY_M of its running centre becomes that centre. Twice: the centres of a long
  //    stay's pieces sit close together (the noise averages out), while a walk's stay STAY_M or more apart.
  const stays = (pts) => {
    const r = []; let c = null;
    for (const p of pts) {
      if (c && dist(c, p) <= STAY_M) { c.n += p.n || 1; const w = (p.n || 1) / c.n; c.la += (p.la - c.la) * w; c.lo += (p.lo - c.lo) * w; continue; }
      if (c) r.push(c);
      c = { la: p.la, lo: p.lo, n: p.n || 1 };
    }
    return [...r, c];
  };
  const out = stays(stays(q.slice(0, -1)));
  out.push({ ...P[P.length - 1] });          // the line ends at the pin itself
  if (out.length > 1 && dist(out[out.length - 2], out[out.length - 1]) <= STAY_M) out.splice(out.length - 2, 1);
  if (out.every((p) => dist(p, out[out.length - 1]) <= 2 * STAY_M)) return [];   // has not gone anywhere: no line at all
  // 3. Smooth the corners a little (ends stay put).
  const sm = out.map((p, i) => (i === 0 || i === out.length - 1 ? p
    : { la: (out[i - 1].la + 2 * p.la + out[i + 1].la) / 4, lo: (out[i - 1].lo + 2 * p.lo + out[i + 1].lo) / 4 }));
  // 4. Drop points that bend the line by less than tolM (Douglas–Peucker, on a flat local projection).
  const k = Math.cos(sm[0].la * Math.PI / 180), xy = sm.map((p) => [p.lo * 111320 * k, p.la * 110540]);
  const keep = new Uint8Array(sm.length); keep[0] = keep[sm.length - 1] = 1;
  const stack = [[0, sm.length - 1]];
  while (stack.length) {
    const [i, j] = stack.pop(); let far = -1, fd = tolM;
    const [ax, ay] = xy[i], [bx, by] = xy[j], dx = bx - ax, dy = by - ay, L = Math.hypot(dx, dy) || 1;
    for (let m = i + 1; m < j; m++) { const d = Math.abs(dy * (xy[m][0] - ax) - dx * (xy[m][1] - ay)) / L; if (d > fd) { fd = d; far = m; } }
    if (far > 0) { keep[far] = 1; stack.push([i, far], [far, j]); }
  }
  return sm.filter((_, i) => keep[i]).map((p) => [p.la, p.lo]);
}
const keepMin = (m) => (m.bg ? Math.max(m.ttl || 0, 15) : (m.ttl || 0));

/** Fixes that arrived from OwnTracks while a member's screen was off. */
function onTrack(uid, raw) {
  tracks.set(uid, raw
    .filter((p) => p && p._type === 'location' && Math.abs(p.lat) <= 90 && Math.abs(p.lon) <= 180 && p.tst > 0)
    .map((p) => ({ la: r5(p.lat), lo: r5(p.lon), ac: Math.round(Number(p.acc) || 0), t: p.tst * 1000 }))
    .sort((a, b) => a.t - b.t));
  render();
}

/** Fold screen-off fixes into a member: they extend the trace, and move the icon if newer than the app's own report. */
function withTrack(uid, m, now) {
  const pts = tracks.get(uid);
  if (!pts?.length) return m;
  const tr = [...(Array.isArray(m.tr) ? m.tr : []).filter(Array.isArray), ...pts.map((p) => [p.la, p.lo, p.t])].sort((a, b) => a[2] - b[2]);
  const last = pts[pts.length - 1];
  const appOpen = uid === me.id || (m.live && now - (m.t || 0) < STALE_MS);
  if (appOpen || last.t <= (m.t || 0)) return { ...m, tr };
  return { ...m, la: last.la, lo: last.lo, ac: last.ac, t: last.t, tr, bg: true };
}

function everyone() {
  const all = { ...members };
  if (pos) all[me.id] = { n: me.name, i: me.icon, c: me.color, ...(myAuth ? { au: myAuth } : {}), la: pos.la, lo: pos.lo, ac: pos.ac, live: true, ttl: me.ttl, tr: trail, t: store.now() };
  else delete all[me.id];
  return all;
}

/** Ask for a redraw. Many updates arriving together (a pack loading, GPS and sync at once) share one, on the next frame;
 *  while the app is in the background nothing is drawn, and showing it again draws once. */
let renderQueued = false;
function render() {
  if (renderQueued) return;
  renderQueued = true;
  const run = () => { if (renderQueued) { renderQueued = false; renderNow(); } };
  requestAnimationFrame(run);
  // Some embedded or power-saving views stop animation frames while still showing the page: never let that freeze the map.
  setTimeout(() => { if (!document.hidden) run(); }, 250);
}

function renderNow() {
  if (!map || !store) return;
  const now = store.now(), all = everyone(), seen = new Set(), list = [], shown = [];
  for (const [uid, m0] of Object.entries(all)) {
    if (typeof m0?.la !== 'number' || typeof m0?.lo !== 'number') continue;
    const m = withTrack(uid, m0, now);
    const st = statusOf(uid, m, now);
    if (st) shown.push([uid, m, st]);
  }
  // The same person often appears twice (a new phone, a home-screen icon, cleared storage). When someone with a name
  // is here now, older inactive entries with that name are hidden rather than shown as a second, stale copy of them.
  const nameKey = (m) => String(m.n || '').trim().toLowerCase();
  const activeNames = new Set(shown.filter(([, m, st]) => st.fresh && nameKey(m)).map(([, m]) => nameKey(m)));
  for (const [uid, m, st] of shown) {
    if (uid !== me.id && !st.fresh && activeNames.has(nameKey(m))) continue;
    seen.add(uid);
    const self = uid === me.id, color = okColor(m.c), icon = okIcon(m.i), name = String(m.n || '?').slice(0, 20);
    const ago = st.live ? '' : fmtAgo(st.age);
    const mo = motionOf(uid, m, st, now);
    list.push({ uid, m, st, mo, self, color, icon, name, ago });

    let ly = layers.get(uid);
    if (!ly) {
      ly = {
        marker: L.marker([m.la, m.lo], { icon: L.divIcon({ className: 'pin-wrap', iconSize: [0, 0] }), keyboard: false }).addTo(map),
        line: L.polyline([], { weight: 3, opacity: .7, dashArray: '2 7', lineCap: 'round', interactive: false }).addTo(map),
        circle: null, key: '',
      };
      ly.marker.on('click', (e) => { L.DomEvent.stopPropagation(e); select(uid); });
      layers.set(uid, ly);
    }
    if (mo.state === 'moving' && mo.heading % 180) ly.left = mo.heading > 180;   // keep facing the way it last walked
    const animal = animalOf(icon), clip = clipFor(mo.state, st.fresh);
    const key = [name, icon, color, ago, self, st.fresh, mo.state, mo.heading, ly.left, selected === uid].join('|');
    if (key !== ly.key) {
      ly.key = key;
      // Standing up or sitting down: start from the old pose, play the move once, then loop the new pose.
      const move = animal && ly.icon === icon && ly.clip !== clip && (ly.clip === 'sit' && clip === 'walk' ? 'rise' : ly.clip === 'walk' && clip === 'sit' ? 'settle' : '');
      const shown = move ? ly.clip : clip;
      const sat = ly.sat; if (shown === 'sit') { if (!move) ly.sat = performance.now(); } else ly.sat = 0;
      ly.icon = icon; ly.clip = clip;
      const oldImg = ly.marker.getElement()?.querySelector('img.an');
      const cls = `pin ${mo.state}${st.fresh ? '' : ' away'}${self ? ' self' : ''}${selected === uid ? ' sel' : ''}${ly.left ? ' left' : ''}`;
      ly.marker.setIcon(L.divIcon({
        className: 'pin-wrap', iconSize: [0, 0],
        html: `<div class="${cls}" style="--c:${color}">${mo.state === 'moving' ? `<i class="hd" style="--h:${mo.heading}deg"></i>` : ''}<span class="av"><span>${iconHtml(icon, shown)}</span></span><span class="lbl">${esc(self ? 'You' : name)}${ago ? ` · ${esc(ago)}` : ''}</span></div>`,
      }));
      // A pin is redrawn for many small reasons (its label, being selected, the minutes-ago count). Keep the picture
      // that is already playing when the animal and pose are the same, or its loop restarts and the sitting animals'
      // grooming and howling, which come late in the loop, would never be seen.
      const newImg = ly.marker.getElement()?.querySelector('img.an'), pic = `${icon}|${clip}`;   // after a stand-up or sit-down, the pose it ends in
      if (newImg && oldImg && !move && oldImg.dataset.pic === pic) newImg.replaceWith(oldImg);
      else if (newImg) newImg.dataset.pic = pic;
      showLoops(ly.marker.getElement());
      if (move) {
        const img = ly.marker.getElement()?.querySelector('img.an'), then = `animals/${animal}-${clip}.webp`;
        // The resting loop may be mid-howl or mid-groom. If it comes back to its plain pose soon, wait for that,
        // so standing up does not start with a jump. (A redrawn pin restarts its loop, so this is a best guess.)
        const left = move === 'rise' && sat ? IDLE[animal] - ((performance.now() - sat) % IDLE[animal]) : 0;
        if (left > 0 && left < 3000) setTimeout(() => playMove(img, animal, move, then), left);
        else playMove(img, animal, move, then);
      }
      ly.marker.setZIndexOffset(self ? 1000 : st.fresh ? 500 : 0);
      ly.line.setStyle({ color, opacity: st.fresh ? .75 : .5 });
    }
    ly.marker.setLatLng([m.la, m.lo]);

    // Trace: only the part newer than the member's chosen duration.
    const keep = keepMin(m) * 60000;
    const pts = (Array.isArray(m.tr) ? m.tr : []).filter((p) => Array.isArray(p) && now - p[2] < keep).map((p) => [p[0], p[1]]);
    pts.push([m.la, m.lo]);
    const z = map.getZoom(), lineKey = `${pts.length}|${pts[0]}|${pts[pts.length - 1]}|${z}`;
    if (lineKey !== ly.lineKey) {
      // Simplify by about 2 screen pixels at this zoom (at least 4 m), so zoomed out, close traces stay calm.
      const mPerPx = 156543 * Math.cos(m.la * Math.PI / 180) / 2 ** z;
      ly.lineKey = lineKey; ly.line.setLatLngs(tidyTrace(pts, Math.max(4, 2 * mPerPx)));
    }

    // Accuracy ring, only when the fix is rough enough to matter.
    const ring = st.live && m.ac > 25 ? Math.min(m.ac, 500) : 0;
    if (ring && !ly.circle) ly.circle = L.circle([m.la, m.lo], { radius: ring, color, weight: 1, opacity: .4, fillOpacity: .08, interactive: false }).addTo(map);
    if (ring && ly.circle) ly.circle.setLatLng([m.la, m.lo]).setRadius(ring);
    if (!ring && ly.circle) { ly.circle.remove(); ly.circle = null; }
  }
  for (const [uid, ly] of layers) {
    if (seen.has(uid)) continue;
    ly.marker.remove(); ly.line.remove(); ly.circle?.remove(); layers.delete(uid);
    if (selected === uid) selected = null;
  }
  lastList = list;
  renderMarks();
  renderChips(list);
  renderSheet(list);
  const others = list.filter((x) => !x.self && x.st.fresh).length;
  $('title').textContent = `Packmap · ${others + (pos ? 1 : 0)} here`;
}

function subline(x) {
  const how = x.mo.state === 'moving' ? 'on the move' : 'staying put';
  const parts = [x.st.live ? (x.self ? `sharing · ${how}` : how) : x.st.bg ? `screen off · ${x.ago}${x.st.fresh ? ` · ${how}` : ''}` : `offline · left ${x.ago}`];
  if (!x.self && pos) parts.push(fmtDist(dist(pos, x.m)));
  return parts.join(' · ');
}

function renderChips(list) {
  list.sort((a, b) => (b.self - a.self) || (b.st.fresh - a.st.fresh) || a.name.localeCompare(b.name));
  $('chips-empty')?.remove();
  syncChips($('chips'), chipEls, list);
  if (!list.length) $('chips').innerHTML = '<div class="chip" id="chips-empty"><span class="sub">Finding your location…</span></div>';
  if (!$('people').hidden) renderPeople(list);
}

/** Tapping a person anywhere: select them and bring them into view. */
function goTo(uid) {
  const l = layers.get(uid);
  $('people').hidden = true;
  select(uid);
  if (l) map.setView(l.marker.getLatLng(), Math.max(map.getZoom(), 16));
}

/** Everyone in the pack, nearest first (you at the top). */
const peopleEls = new Map();
function renderPeople(list = lastList) {
  const far = (x) => (x.self ? -1 : pos ? dist(pos, x.m) : 0);
  const sorted = [...list].sort((a, b) => (far(a) - far(b)) || a.name.localeCompare(b.name));
  $('people-count').textContent = `${sorted.length} ${sorted.length === 1 ? 'person' : 'people'}${pos ? ', nearest first' : ''}`;
  syncChips($('people-list'), peopleEls, sorted);
  renderStarList();
}

/** Starred spots, nearest first (newest first until your location is known). */
const starEls = new Map();
function renderStarList() {
  const now = store.now();
  const items = [...markLayers.keys()].map((id) => [id, marks[id]]).filter(([, m]) => okMark(m))
    .map(([id, m]) => ({ id, m, d: pos ? dist(pos, m) : null, n: scents(m) }))
    .sort((a, b) => (pos ? a.d - b.d : (Number(b.m.t) || 0) - (Number(a.m.t) || 0)));
  $('stars-count').textContent = items.length ? `${items.length} mark${items.length === 1 ? '' : 's'}${pos ? ', nearest first' : ''}` : 'No marks yet. Tap the ★ button to leave one where you are.';
  const box = $('stars-list');
  items.forEach((x, i) => {
    let b = starEls.get(x.id);
    if (!b) {
      b = document.createElement('button');
      b.className = 'chip star-row';
      b.onclick = () => { $('people').hidden = true; select(`mark:${x.id}`); map.setView([x.m.la, x.m.lo], Math.max(map.getZoom(), 17)); };
      starEls.set(x.id, b);
    }
    const note = String(x.m.x || '').slice(0, NOTE_MAX) || 'Marked spot';
    const sub = [`🐾 ${x.n}`, x.d !== null && fmtDist(x.d), fmtAgo(now - (Number(x.m.t) || 0))].filter(Boolean).join(' · ');
    const key = `${note}|${sub}|${markShape(x.m)}|${markColor(x.m)}`;
    if (b.dataset.key !== key) {
      b.dataset.key = key;
      b.innerHTML = `<span class="star-ic" style="--k:${markColor(x.m)}">${shapeSvg(markShape(x.m))}</span><span><div class="nm">${esc(note)}</div><div class="sub">${esc(sub)}</div></span>`;
    }
    if (box.children[i] !== b) box.insertBefore(b, box.children[i] || null);
  });
  const ids = new Set(items.map((x) => x.id));
  for (const [id, b] of starEls) if (!ids.has(id)) { b.remove(); starEls.delete(id); }
}

/** Update a row of person buttons in place: rebuilding them on every refresh would swallow taps on a phone. */
function syncChips(box, els, list) {
  list.forEach((x, i) => {
    let b = els.get(x.uid);
    if (!b) {
      b = document.createElement('button');
      b.onclick = () => goTo(x.uid);
      els.set(x.uid, b);
    }
    const key = [x.name, x.icon, x.color, x.self, x.st.fresh, x.mo.state, selected === x.uid, subline(x)].join('|');
    if (b.dataset.key !== key) {
      b.dataset.key = key;
      b.className = `chip ${x.mo.state}${x.st.fresh ? '' : ' away'}${selected === x.uid ? ' sel' : ''}`;
      b.style.setProperty('--c', x.color);
      b.innerHTML = `<span class="av sm"><span>${iconHtml(x.icon)}</span></span><span><div class="nm">${esc(x.self ? `${x.name} (you)` : x.name)}</div><div class="sub">${esc(subline(x))}</div></span>`;
    }
    if (box.children[i] !== b) box.insertBefore(b, box.children[i] || null);
  });
  const ids = new Set(list.map((x) => x.uid));
  for (const [uid, b] of els) if (!ids.has(uid)) { b.remove(); els.delete(uid); }
}

let moreFor = null;
function renderSheet(list) {
  $('sheet-remove').hidden = true; $('sheet-scent').hidden = true;
  if (String(selected).startsWith('mark:')) return renderMarkSheet(selected.slice(5));
  const x = list.find((y) => y.uid === selected);
  $('sheet').hidden = !x;
  if (!x) { moreFor = null; return; }
  $('sheet-dot').style.setProperty('--c', x.color); setIconEl($('sheet-dot'), x.icon, clipFor(x.mo.state, x.st.fresh), true);
  $('sheet-dot').classList.toggle('gone', !x.st.fresh); $('sheet-dot').classList.toggle('going', x.mo.state === 'moving');
  $('sheet-name').textContent = x.self ? `${x.name} (you)` : x.name;
  $('sheet-sub').textContent = subline(x) + (x.m.ac > 25 && x.st.live ? ` · ±${fmtDist(x.m.ac)}` : '');
  if (okAuth(x.m.au) && isOwner(x.m.au)) $('sheet-sub').textContent += ' · pack owner';
  const canPromote = isOwner() && !x.self && okAuth(x.m.au) && !isOwner(x.m.au);
  // Tucked under "More", folded shut whenever a different person is opened, so it is never one stray tap away.
  if (moreFor !== x.uid) { $('sheet-more').open = false; moreFor = x.uid; }
  $('sheet-more').hidden = !canPromote;
  $('sheet-owner').onclick = () => {
    $('sheet-more').open = false;
    if (!confirm(`Make ${x.name} an owner of this pack?\n\nThey will be able to change its settings and add other owners, and this cannot be undone from the app.`)) return;
    store.setMeta({ owners: { [x.m.au]: true } }).then(() => toast(`${x.name} is now an owner`), () => toast('Could not add the owner'));
  };
  $('sheet-dir').hidden = x.self;
  $('sheet-dir').href = `https://www.google.com/maps/dir/?api=1&destination=${x.m.la},${x.m.lo}&travelmode=walking`;
  $('sheet-center').onclick = () => map.setView([x.m.la, x.m.lo], Math.max(map.getZoom(), 17));
}

function select(uid) { selected = uid; render(); }

// ---------- pins: a spot someone marked for the pack ----------
const okMark = (m) => m && typeof m.la === 'number' && typeof m.lo === 'number' && Math.abs(m.la) <= 90 && Math.abs(m.lo) <= 180;
const lastMarkKey = () => `packmap.lastMark.${gid}`;
/** Scent marks on a star: the one who left it, plus every re-mark since. */
const scents = (m) => 1 + Object.values(m.s || {}).reduce((n, v) => n + (Number(v) > 0 ? Math.min(Number(v), 1e4) : 0), 0);
const markAge = (m, now) => now - Math.max(Number(m.t) || 0, Number(m.ls) || 0);   // a fresh scent keeps a star alive
const scentKey = (id) => `packmap.scent.${gid}.${id}`;
/** A star's look as a strength meter: more scent marks make it bigger, bolder and brighter, in its own colour.
 *  Full strength at 16 marks; each doubling is a clear step up (1, 2, 4, 8, 16). */
function scentStyle(n, color) {
  const k = Math.min(1, Math.log2(Math.max(1, n)) / 4), mix = (a, b) => a + (b - a) * k;
  return [`--sz:${mix(38, 62).toFixed(0)}px`, `--fill:${color}`, '--edge:#fff7dc', `--sw:${mix(1, 2.4).toFixed(1)}`,
    `--glow:${mix(6, 18).toFixed(0)}px`, `--gc:${color}`].join(';');
}

function renderMarks() {
  if (!map || !store) return;
  const now = store.now(), seen = new Set();
  for (const [id, m] of Object.entries(marks)) {
    // A scent mark landing on a star just removed leaves a stub with no position: tidy it away.
    const age = okMark(m) ? markAge(m, now) : m && !('la' in m) ? Infinity : -1;
    if (age < 0) continue;
    if (age > MARK_KEEP_MS) {
      if (age > MARK_KEEP_MS + 60_000 && !removing.has(`mark:${id}`)) {
        removing.add(`mark:${id}`);
        Promise.resolve(store.removeMark(id)).catch(() => removing.delete(`mark:${id}`));
      }
      continue;
    }
    seen.add(id);
    let ly = markLayers.get(id);
    if (!ly) {
      ly = { marker: L.marker([m.la, m.lo], { icon: L.divIcon({ className: 'pin-wrap', iconSize: [0, 0] }), keyboard: false, zIndexOffset: 200 }).addTo(map), key: '' };
      ly.marker.on('click', (e) => { L.DomEvent.stopPropagation(e); select(`mark:${id}`); });
      markLayers.set(id, ly);
      if (age < 15_000) celebrate([m.la, m.lo]);   // a star just landed: everyone watching gets the little show
    }
    const full = String(m.x || '').slice(0, NOTE_MAX), note = full.length > 26 ? `${full.slice(0, 25).trimEnd()}…` : full;
    const sel = selected === `mark:${id}`, n = scents(m), sh = markShape(m), k = markColor(m), key = [note, sel, n, sh, k].join('|');
    if (key !== ly.key) {
      ly.key = key;
      const lbl = [note && esc(note), n > 1 && `🐾 ${n}`].filter(Boolean).join(' · ');
      ly.marker.setIcon(L.divIcon({
        className: 'pin-wrap', iconSize: [0, 0],
        html: `<div class="mark${sel ? ' sel' : ''}" style="${scentStyle(n, k)}"><span class="star">${shapeSvg(sh)}</span>${lbl ? `<span class="lbl">${lbl}</span>` : ''}</div>`,
      }));
    }
  }
  for (const [id, ly] of markLayers) if (!seen.has(id)) { ly.marker.remove(); markLayers.delete(id); if (selected === `mark:${id}`) selected = null; }
}

/** A small burst where a star lands: yellow arcs spinning away, and a few sparkles. */
function celebrate(latlng) {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  let html = '';
  for (let k = 0; k < 9; k++) {
    const a = k * 40 + Math.random() * 24 - 12, d = 46 + Math.random() * 30;
    html += `<i style="--a:${a.toFixed(0)}deg;--d:${d.toFixed(0)}px;--s:${Math.random() < .5 ? 1 : -1};animation-delay:${(Math.random() * .18).toFixed(2)}s"></i>`;
  }
  for (let k = 0; k < 5; k++) {
    const a = k * 72 + 20 + Math.random() * 30, d = 30 + Math.random() * 34;
    html += `<b style="--a:${a.toFixed(0)}deg;--d:${d.toFixed(0)}px;animation-delay:${(.1 + Math.random() * .35).toFixed(2)}s">✦</b>`;
  }
  const burst = L.marker(latlng, { interactive: false, keyboard: false, zIndexOffset: 1500,
    icon: L.divIcon({ className: 'pin-wrap', iconSize: [0, 0], html: `<div class="burst">${html}</div>` }) }).addTo(map);
  setTimeout(() => burst.remove(), 2200);
}

function renderMarkSheet(id) {
  const m = marks[id];
  $('sheet').hidden = !okMark(m) || !markLayers.has(id);
  if ($('sheet').hidden) return;
  const who = m.u === me.id ? 'you' : String(m.n || '?').slice(0, 20);
  $('sheet-dot').style.setProperty('--c', okColor(m.c)); setIconEl($('sheet-dot'), okIcon(m.i), 'still', true);
  $('sheet-dot').classList.remove('gone', 'going');
  $('sheet-name').innerHTML = `<span class="star-ic" style="--k:${markColor(m)}">${shapeSvg(markShape(m))}</span>${esc(String(m.x || '').slice(0, NOTE_MAX) || 'Marked spot')}`;
  const n = scents(m);
  $('sheet-sub').textContent = `Left by ${who} · ${fmtAgo(store.now() - (Number(m.t) || 0))} · 🐾 ${n} scent mark${n === 1 ? '' : 's'}${pos ? ` · ${fmtDist(dist(pos, m))}` : ''}`;
  // Scent-marking it yourself: only up close, and not again straight away.
  const near = pos && dist(pos, m) <= SCENT_M, wait = SCENT_COOLDOWN_MS - (Date.now() - load(scentKey(id), 0));
  const btn = $('sheet-scent');
  btn.hidden = false;
  btn.disabled = !near || wait > 0;
  btn.textContent = !near ? `Get within ${fmtDist(SCENT_M)} to scent-mark it`
    : wait > 0 ? `Scent-marked · again in ${Math.ceil(wait / 60000)} min` : '🐾 Scent-mark it';
  btn.onclick = () => {
    save(scentKey(id), Date.now()); btn.disabled = true;
    Promise.resolve(store.scentMark(id))
      .then(() => toast('Scent marked'), () => { localStorage.removeItem(scentKey(id)); toast('Could not scent-mark it'); render(); });
  };
  $('sheet-dir').hidden = false;
  $('sheet-dir').href = `https://www.google.com/maps/dir/?api=1&destination=${m.la},${m.lo}&travelmode=walking`;
  $('sheet-center').onclick = () => map.setView([m.la, m.lo], Math.max(map.getZoom(), 17));
  $('sheet-more').hidden = true; moreFor = null;
  $('sheet-remove').hidden = !(m.u === me.id || isOwner());
  $('sheet-remove').onclick = () => { Promise.resolve(store.removeMark(id)).catch(() => toast('Could not remove the mark')); select(null); };
}

/** A star always goes where you are standing right now. */
function startMark() {
  const wait = MARK_COOLDOWN_MS - (Date.now() - load(lastMarkKey(), 0));
  if (wait > 0) return toast(`You can leave your next mark in ${Math.ceil(wait / 60000)} min`);
  if (!pos) return toast('Still finding your location');
  if (showNearStar(pos)) return;
  dropMark({ lat: pos.la, lng: pos.lo });
}

/** The closest star within MARK_GAP_M of a spot, if any. */
function nearStar(at) {
  let best = null, bestD = MARK_GAP_M;
  for (const [id, m] of Object.entries(marks)) {
    if (!okMark(m)) continue;
    const d = dist(at, m);
    if (d <= bestD) { best = id; bestD = d; }
  }
  return best;
}

/** Point to a star already close by, rather than drop a second one on top of it. */
function showNearStar(at) {
  const id = nearStar(at);
  if (!id) return false;
  map.setView([marks[id].la, marks[id].lo], Math.max(map.getZoom(), 17));
  select(`mark:${id}`);
  toast(`There's already a mark within ${fmtDist(MARK_GAP_M)}. Scent-mark it instead.`);
  return true;
}

/** The shape and colour for the next star: remembered from last time, shown as two rows of buttons. */
const markPick = load('packmap.markPick', {});
function renderMarkPick() {
  const sh = markShape(markPick), k = markColor(markPick);
  const row = (box, items, make) => $(box).replaceChildren(...items.map((v) => {
    const b = document.createElement('button');
    b.type = 'button'; make(b, v);
    b.onclick = () => { Object.assign(markPick, b.dataset); save('packmap.markPick', markPick); renderMarkPick(); };
    return b;
  }));
  row('note-shapes', Object.keys(MARK_SHAPES), (b, v) => {
    b.className = `shape-opt${v === sh ? ' on' : ''}`; b.dataset.sh = v; b.setAttribute('aria-label', v); b.setAttribute('aria-pressed', v === sh);
    b.style.setProperty('--k', k); b.innerHTML = shapeSvg(v);
  });
  row('note-colors', MARK_COLORS, (b, v) => {
    b.className = `swatch${v === k ? ' on' : ''}`; b.dataset.k = v; b.setAttribute('aria-label', `Colour ${MARK_COLORS.indexOf(v) + 1}`); b.setAttribute('aria-pressed', v === k);
    b.style.setProperty('--c', v);
  });
}

function dropMark(latlng) {
  pendingMark = latlng;
  renderMarkPick();
  $('note-text').value = ''; $('note-count').textContent = `0 / ${NOTE_MAX}`;
  $('note').hidden = false;
  setTimeout(() => $('note-text').focus(), 50);
}

function saveMark() {
  const at = pendingMark, note = $('note-text').value.trim().slice(0, NOTE_MAX);
  pendingMark = null; $('note').hidden = true;
  if (!at || showNearStar({ la: at.lat, lo: at.lng })) return;   // someone else may have dropped one while you typed
  save(lastMarkKey(), Date.now());
  Promise.resolve(store.addMark({ u: me.id, n: me.name, i: me.icon, c: okColor(me.color), la: r5(at.lat), lo: r5(at.lng), x: note, sh: markShape(markPick), k: markColor(markPick) }))
    .then((id) => toast('Mark left', {
      label: 'Undo',
      run: () => Promise.resolve(store.removeMark(id)).then(
        () => { localStorage.removeItem(lastMarkKey()); toast('Mark removed'); },   // and you get your star back
        () => toast('Could not remove the mark')),
    }, UNDO_MS), () => { localStorage.removeItem(lastMarkKey()); toast('Could not leave the mark'); });
}

// ---------- pack outline ----------
function drawOverlay() {
  overlayLayer?.remove(); overlayLayer = null;
  const o = OVERLAYS[packMeta.overlay];
  $('set-overlay').value = o ? packMeta.overlay : '';
  $('btn-area').hidden = !o;
  if (!o || !map) return;
  if (!map.getPane('mask')) {
    map.createPane('mask').style.zIndex = 250;   // above the map, below traces and people
    map.getPane('mask').style.pointerEvents = 'none';
    // Leaflet draws shapes only a little past the screen edge and redraws them when a pan ends, so newly revealed
    // map showed undimmed (lighter) until then. The mask gets a whole screen of margin and is redrawn while moving.
    maskRenderer = L.svg({ pane: 'mask', padding: 1 });
    // Only while panning: mid-pinch the zoom is in between, the shapes are not yet worked out for it, and redrawing then
    // scaled the outline out of step with the map. Leaflet scales it smoothly through a zoom by itself.
    map.on('move', L.Util.throttle(() => {
      if (maskRenderer._map && !map._animatingZoom && map.getZoom() === maskRenderer._zoom) maskRenderer._update();
    }, 120));
  }
  const world = [[-89, -540], [89, -540], [89, 540], [-89, 540]];
  overlayLayer = L.layerGroup([
    // Everything outside the area fades into the dark.
    L.polygon([world, o.points], { pane: 'mask', renderer: maskRenderer, stroke: false, fillColor: '#070605', fillOpacity: .68, interactive: false }),
    L.polygon(o.points, { pane: 'mask', renderer: maskRenderer, color: '#d9592e', weight: 11, opacity: .32, fill: false, interactive: false }),
    L.polygon(o.points, { pane: 'mask', renderer: maskRenderer, color: '#efe6cf', weight: 3, opacity: .95, dashArray: '12 9', fill: false, interactive: false }),
  ]).addTo(map);
}

/** Show everyone in the pack, and the pack's outline if it has one. Room is left for the top bar and the people below. */
function fitAll() {
  const pts = [...layers.values()].map((l) => l.marker.getLatLng());
  const o = OVERLAYS[packMeta.overlay];
  if (o) pts.push(...o.points.map(([la, lo]) => L.latLng(la, lo)));
  if (pts.length > 1) map.fitBounds(L.latLngBounds(pts), { paddingTopLeft: [30, 90], paddingBottomRight: [30, 150], maxZoom: 17 });
  else if (pts.length) map.setView(pts[0], 16);
}

/** Show just the pack's outline, such as the festival area. */
function fitArea() {
  const o = OVERLAYS[packMeta.overlay];
  if (o) map.fitBounds(L.latLngBounds(o.points), { paddingTopLeft: [20, 90], paddingBottomRight: [70, 110] });   // clear of the buttons on the right
}

// On opening, the view keeps fitting the pack and its outline as they load (the outline, friends arriving one by one,
// your own fix, which can take a while outdoors). It stops when you touch the screen, or a few seconds after your
// first fix, so it never jumps once you are looking around.
let autoFit = false, autoFitTimer = null;
const stopAutoFit = () => { autoFit = false; clearTimeout(autoFitTimer); };
function startAutoFit() {
  autoFit = true;
  for (const ev of ['pointerdown', 'wheel', 'keydown']) document.addEventListener(ev, stopAutoFit, { capture: true, once: true, passive: true });
  setTimeout(stopAutoFit, 45_000);   // no location at all: stop anyway
}
function autoFitSoon() {
  if (!autoFit) return;
  clearTimeout(autoFitTimer);
  autoFitTimer = setTimeout(() => { if (autoFit) fitAll(); }, 400);   // after the next redraw has placed everyone
}

// ---------- location + publishing ----------
const trailKey = () => `packmap.trail.${gid}`;

function onPosition(la, lo, ac) {
  pos = { la: r5(la), lo: r5(lo), ac: Math.round(ac || 0) };
  banner('gps', null);
  const last = trail[trail.length - 1];
  // A rough fix has to move further to count, so standing still with a wandering GPS adds little to the trace.
  if (pos.ac < 60 && (!last || dist(pos, { la: last[0], lo: last[1] }) > Math.max(TRAIL_STEP_M, Math.min(pos.ac, 40)))) {
    trail.push([pos.la, pos.lo, store.now()]);
    const cutoff = store.now() - Math.max(me.ttl, 15) * 60000;
    trail = trail.filter((p) => p[2] > cutoff).slice(-TRAIL_MAX);
    save(trailKey(), trail);
  }
  if (firstFix) { firstFix = false; store.startBots?.(pos); autoFitSoon(); setTimeout(stopAutoFit, 8000); }
  render();
  schedulePublish();
}

function schedulePublish() {
  if (pubTimer) return;
  pubTimer = setTimeout(() => { pubTimer = null; publish(); }, Math.max(0, PUBLISH_MS - (Date.now() - lastPub)));
}

/**
 * Upload where we are. To keep data use low for the whole pack, most uploads carry only the position;
 * the full record with the trace goes once a minute or when something about us changed (full = true).
 */
function publish(full = false) {
  if (full) fullDue = true;
  if (!store || !pos || document.hidden) return;
  const now = Date.now();
  if (!fullDue && lastSent && dist(pos, lastSent) < 3 && now - lastPub < HEARTBEAT_MS) return;   // standing still
  lastPub = now; lastSent = pos;
  const head = { la: pos.la, lo: pos.lo, ac: pos.ac, live: true };
  const sendFull = fullDue || now - lastFull > FULL_SEND_MS;
  if (sendFull) { fullDue = false; lastFull = now; }
  // The trace is the bulk of a full record, and everyone in the pack downloads it. Send it only when it has changed.
  const trKey = `${trail.length}|${trail[0]?.[2]}|${trail[trail.length - 1]?.[2]}`;
  const sendTrail = sendFull && trKey !== trailSent;
  const about = { n: me.name, i: me.icon, c: me.color, ...(myAuth ? { au: myAuth } : {}), ttl: me.ttl };
  Promise.resolve(sendTrail ? store.write({ ...about, ...head, tr: trail })
    : store.move(sendFull ? { ...about, ...head } : head))
    .then(() => { if (sendTrail) trailSent = trKey; banner('net', null); },
      (e) => { fullDue = true; trailSent = null; banner('net', `Can't save location (${e.code || e.message})`); });
}

function startLocation() {
  if (!navigator.geolocation) return locationFailed({ code: 0 });
  banner('gps', 'Finding your location…');
  navigator.geolocation.watchPosition(
    (p) => onPosition(p.coords.latitude, p.coords.longitude, p.coords.accuracy),
    locationFailed,
    { enableHighAccuracy: true, maximumAge: 5000, timeout: 20000 },
  );
}

let fakeTimer;
function locationFailed(err) {
  // Demo mode, or ?fake in the address (for testing on a computer): wander around a made-up spot.
  if ((store.demo || new URLSearchParams(location.search).has('fake')) && !pos && !fakeTimer) {
    let la = 37.8087, lo = -122.4098;
    // ?fake=walk: stride west for a minute, stand for a minute, and so on (to watch the characters change pose).
    const stride = new URLSearchParams(location.search).get('fake') === 'walk'; let n = 0;
    const tick = () => {
      if (stride) { if (Math.floor(n++ / 20) % 2 === 0) lo -= 0.00012; }
      else { la += (Math.random() - .4) * 0.00008; lo += (Math.random() - .5) * 0.00008; }
      onPosition(la, lo, 12);
    };
    tick(); fakeTimer = setInterval(tick, 3000);
    banner('gps', null); banner('fake', 'No location access, so your dot is simulated');
    return;
  }
  if (pos) return;                                // a later timeout after a good fix is harmless
  banner('gps', err.code === 1
    ? 'Location is blocked. Allow location for this site in your browser settings, then reload.'
    : 'Still looking for your location. Try stepping outside or turning on GPS.');
}

// ---------- pings: a chime and a ripple on everyone's map ----------
let actx = null, lastPing = 0, packSound = 'chime', newPackSound = null, howlBuf = null, howlLoading = null;
const seenPing = {};
// Phones only allow sound after a touch, so wake the audio engine on the first one.
function unlockAudio() {
  try { actx ??= new (window.AudioContext || window.webkitAudioContext)(); if (actx.state === 'suspended') actx.resume(); } catch { /* no audio */ }
  if (packSound === 'howl') loadHowl();
}

function loadHowl() {
  if (howlBuf || howlLoading || !actx) return;
  howlLoading = fetch('sounds/howl.m4a').then((r) => r.arrayBuffer()).then((b) => actx.decodeAudioData(b))
    .then((buf) => { howlBuf = buf; }).catch(() => { howlLoading = null; });
}

/** The pack's ping sound. Falls back to the chime while the howl is still downloading. */
function playPing(uid) {
  if (!actx || actx.state !== 'running') return;
  if (packSound !== 'howl') return chime(uid);
  if (!howlBuf) { loadHowl(); return chime(uid); }
  const src = actx.createBufferSource(), g = actx.createGain();
  src.buffer = howlBuf; g.gain.value = 0.9;
  src.connect(g).connect(actx.destination); src.start();
}

function setPackSound(v) {
  packSound = SOUNDS.some(([k]) => k === v) ? v : 'chime';
  $('set-sound').value = packSound;
  if (packSound === 'howl') loadHowl();
}
for (const ev of ['pointerdown', 'keydown']) document.addEventListener(ev, unlockAudio, { capture: true, passive: true });

/** Three rising bell tones. The notes depend on who pinged, so each person has their own little tune. */
function chime(uid) {
  if (!actx || actx.state !== 'running') return;
  const scale = [523.25, 587.33, 659.25, 783.99, 880, 1046.5, 1174.66, 1318.51];   // C major pentatonic, C5 to E6
  let h = 0; for (const ch of uid) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
  const a = h % 5, notes = [scale[a], scale[a + 1 + ((h >> 3) % 2)], scale[a + 3]];
  const t0 = actx.currentTime + 0.03;
  notes.forEach((f, i) => {
    const o = actx.createOscillator(), g = actx.createGain(), t = t0 + i * 0.17;
    o.type = 'triangle'; o.frequency.value = f;
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(0.4, t + 0.02);
    g.gain.exponentialRampToValueAtTime(0.0001, t + 0.7);
    o.connect(g).connect(actx.destination); o.start(t); o.stop(t + 0.75);
  });
}

function showPing(uid) {
  const self = uid === me.id, x = lastList.find((y) => y.uid === uid), m = members[uid];
  if (!x && !m && !self) return;
  // Out of earshot (this phone's setting): no sound, buzz or message, just the ripple on the map. Off: nothing at all.
  const from = x?.m || m, far = !self && pos && from && typeof from.la === 'number' && dist(pos, from) > me.hear;
  if (!self && me.hear === 0) return;
  if (far) return showRipple(uid, self ? okColor(me.color) : x?.color || okColor(m?.c));
  const name = self ? me.name : x?.name || String(m?.n || '?').slice(0, 20);
  const icon = self ? me.icon : x?.icon || okIcon(m?.i), color = self ? okColor(me.color) : x?.color || okColor(m?.c);
  playPing(uid);
  navigator.vibrate?.([70, 60, 70, 60, 140]);
  toast(self ? 'Ping sent to the pack' : `${iconText(icon)} ${name} pinged`);
  showRipple(uid, color);
}
function showRipple(uid, color) {
  const ly = layers.get(uid);
  if (!ly || !map) return;
  const ripple = L.marker(ly.marker.getLatLng(), {
    interactive: false, keyboard: false, zIndexOffset: -1000,
    icon: L.divIcon({ className: 'pin-wrap', iconSize: [0, 0], html: `<div class="ping${packSound === 'howl' ? ' long' : ''}" style="--c:${color}"><i></i><i></i><i></i></div>` }),
  }).addTo(map);
  setTimeout(() => ripple.remove(), packSound === 'howl' ? 8600 : 3400);
}

function onPings(all) {
  const now = store.now();
  for (const [uid, p] of Object.entries(all)) {
    const t = Number(p?.t) || 0;
    if (t <= (seenPing[uid] || 0)) continue;
    seenPing[uid] = t;
    if (uid !== me.id && now - t < 20_000) showPing(uid);     // ignore old pings when opening the app
  }
}

function sendPing() {
  if (!store || Date.now() - lastPing < (packSound === 'howl' ? 8000 : 4000)) return;        // no machine-gunning
  lastPing = Date.now();
  showPing(me.id);
  Promise.resolve().then(() => store.ping()).catch(() => toast('Could not send the ping'));
}

// ---------- screen wake lock ----------
let wake = null;
async function syncWake() {
  try {
    if (me.wake && !document.hidden && 'wakeLock' in navigator) wake = await navigator.wakeLock.request('screen');
    else { await wake?.release(); wake = null; }
  } catch { /* low battery or unsupported */ }
}

// ---------- UI wiring ----------
/** Icon grid + ring colour (presets or any colour) with a live preview. prefix is "welcome" or "set". */
function pickers(prefix, onPick) {
  const iconBox = $(`${prefix}-icons`), colorBox = $(`${prefix}-swatches`), prev = $(`${prefix}-preview`);
  const btn = (cls, on, label) => {
    const b = document.createElement('button');
    b.type = 'button'; b.className = `${cls}${on ? ' on' : ''}`; b.setAttribute('aria-label', label);
    return b;
  };
  const preview = () => {
    prev.style.setProperty('--c', me.color); iconBox.style.setProperty('--c', me.color);   // the animals' glow rings match
    const was = prev.dataset.icon;
    setIconEl(prev, me.icon, 'sit', true);
    if (prev.dataset.icon !== was) actOut(prev, animalOf(me.icon));   // only on a new animal, not a new colour
  };
  const draw = () => {
    preview();
    iconBox.replaceChildren(...ICONS.map((ic) => {
      const b = btn('icon-opt', ic === me.icon, `Icon ${animalOf(ic) || ic}`);
      b.innerHTML = iconHtml(ic);
      b.onclick = () => { me.icon = ic; draw(); onPick?.(); };
      return b;
    }));
    const sw = COLORS.map((c) => {
      const b = btn('swatch', c === me.color, `Colour ${c}`);
      b.style.setProperty('--c', c);
      b.onclick = () => { me.color = c; draw(); onPick?.(); };
      return b;
    });
    // Last swatch opens the phone's own colour picker for any colour at all.
    const any = document.createElement('label'), inp = document.createElement('input');
    const custom = !COLORS.includes(me.color);
    any.className = `swatch custom${custom ? ' on' : ''}`; any.style.setProperty('--c', me.color);
    inp.type = 'color'; inp.value = okColor(me.color); inp.setAttribute('aria-label', 'Any colour');
    inp.oninput = () => {                       // no redraw here: that would close the open picker
      me.color = okColor(inp.value); preview();
      colorBox.querySelectorAll('.on').forEach((e) => e.classList.remove('on'));
      any.classList.add('on'); any.style.setProperty('--c', me.color);
    };
    inp.onchange = () => { me.color = okColor(inp.value); draw(); onPick?.(); };
    any.append(inp);
    colorBox.replaceChildren(...sw, any);
  };
  draw();
}

const inviteUrl = () => `${location.origin}${location.pathname}#g=${gid}`;
async function invite() {
  const url = inviteUrl();
  try {
    if (navigator.share) await navigator.share({ title: 'Packmap', text: `Find ${me.name} on Packmap`, url });
    else { await navigator.clipboard.writeText(url); toast('Link copied'); }
  } catch (e) { if (e.name !== 'AbortError') prompt('Copy this link and send it to your friends:', url); }
}

function wireUi() {
  $('btn-share').onclick = invite;
  $('btn-people').onclick = () => { renderPeople(); $('people').hidden = false; };
  $('people-close').onclick = () => { $('people').hidden = true; };
  $('people').onclick = (e) => { if (e.target === $('people')) $('people').hidden = true; };
  $('btn-fit').onclick = fitAll;
  $('btn-area').onclick = fitArea;
  $('btn-ping').onclick = sendPing;
  $('btn-mark').onclick = startMark;
  $('note-text').maxLength = NOTE_MAX;
  $('note-text').oninput = (e) => { $('note-count').textContent = `${e.target.value.length} / ${NOTE_MAX}`; };
  renderMarkPick();
  $('note-form').onsubmit = (e) => { e.preventDefault(); saveMark(); };
  $('note-cancel').onclick = () => { pendingMark = null; $('note').hidden = true; };
  $('btn-me').onclick = () => { if (pos) map.setView([pos.la, pos.lo], Math.max(map.getZoom(), 17)); };
  $('sheet-close').onclick = () => select(null);

  const changed = () => { saveMe(); render(); publish(true); };
  $('btn-settings').onclick = () => {
    $('set-name').value = me.name; $('set-ttl').value = me.ttl; $('set-hear').value = HEARS.includes(me.hear) ? me.hear : HEAR_ANY; $('set-wake').checked = me.wake; refreshOwnerUi();
    pickers('set', changed);
    $('settings').hidden = false;
  };
  $('settings-close').onclick = () => { $('settings').hidden = true; };
  $('settings').onclick = (e) => { if (e.target === $('settings')) $('settings').hidden = true; };
  $('set-sound').replaceChildren(...SOUNDS.map(([v, t]) => new Option(t, v)));
  $('in-sound').replaceChildren(...SOUNDS.map(([v, t]) => new Option(t, v)));
  // Pack-wide settings. The first person to set one on an ownerless pack becomes its owner.
  const setPack = (patch, undo) => {
    const claim = !owners().length && myAuth;
    store.setMeta({ ...patch, ...(claim ? { owners: { [myAuth]: true } } : {}) })
      .catch(() => { undo(); toast('Only the pack owner can change this'); });
  };
  $('set-sound').onchange = (e) => { const was = packSound; setPackSound(e.target.value); setPack({ sound: packSound }, () => setPackSound(was)); };
  $('btn-ownerkey').onclick = async () => {
    if (!confirm('Make a secret owner link for this pack?\n\nOpening it on any phone makes that phone an owner, so keep it somewhere private, like your password manager or notes, and never share it.\n\nAny owner link made before stops working.')) return;
    const k = randId(32), url = `${inviteUrl()}&k=${k}`;
    try { await store.setOwnerKey(k); } catch { toast('Could not make the link. Check your connection.'); return; }
    try { await navigator.clipboard.writeText(url); toast('Owner link copied. Save it somewhere private.'); } catch { /* shown below to copy by hand */ }
    prompt('Your secret owner link. Save it somewhere private. Anyone who opens it becomes an owner of this pack.', url);
  };
  $('set-hide').replaceChildren(...HIDE_AFTERS.map(([v, t]) => new Option(t, v)));
  $('set-hide').onchange = (e) => {
    const was = packMeta.hideAfter;
    packMeta = { ...packMeta, hideAfter: Number(e.target.value) }; render();
    setPack({ hideAfter: packMeta.hideAfter }, () => { packMeta = { ...packMeta, hideAfter: was }; render(); $('set-hide').value = hideAfterMin(); });
  };
  $('set-overlay').replaceChildren(new Option('None', ''), ...Object.entries(OVERLAYS).map(([k, o]) => new Option(o.name, k)));
  $('set-overlay').onchange = (e) => {
    const was = packMeta.overlay || '';
    packMeta = { ...packMeta, overlay: e.target.value }; drawOverlay();
    setPack({ overlay: e.target.value }, () => { packMeta = { ...packMeta, overlay: was }; drawOverlay(); });
  };
  $('set-ttl').replaceChildren(...TTLS.map(([v, t]) => new Option(t, v)));
  $('set-name').onchange = (e) => { me.name = e.target.value.trim().slice(0, 20) || me.name; changed(); };
  $('set-ttl').onchange = (e) => { me.ttl = Number(e.target.value); changed(); };
  $('set-hear').replaceChildren(...HEARS.map((v) => new Option(v === HEAR_ANY ? 'From anywhere' : v ? `Only within ${fmtDist(v)}` : 'Never: silence pings', v)));
  $('set-hear').onchange = (e) => { me.hear = Number(e.target.value); saveMe(); };
  $('set-wake').onchange = (e) => { me.wake = e.target.checked; saveMe(); syncWake(); };
  $('btn-track').onclick = openTrack;
  $('track-close').onclick = () => { $('track').hidden = true; };
  $('track').onclick = (e) => { if (e.target === $('track')) $('track').hidden = true; };
  // Back to the start screen to make another pack. The current one is left as it is, and its link still works.
  $('btn-new').onclick = () => {
    try { store?.patch({ live: false }); } catch { /* offline */ }
    localStorage.removeItem('packmap.group');
    history.replaceState(null, '', location.pathname); location.reload();
  };
  $('btn-leave').onclick = async () => {
    if (!confirm('Leave this pack? Your icon and trace disappear for everyone. If you set up OwnTracks, switch it to Quiet too.')) return;
    try { await store.remove(me.id); } catch { /* offline */ }
    localStorage.removeItem('packmap.group'); localStorage.removeItem(trailKey()); localStorage.removeItem(createdKey());
    location.hash = ''; location.reload();
  };

  // Home-screen install
  const standalone = matchMedia('(display-mode: standalone)').matches || navigator.standalone;
  const ios = /iPhone|iPad|iPod/.test(navigator.userAgent);
  $('install-hint').textContent = standalone ? '' : ios
    ? 'For a home-screen icon: open this pack link in Safari, tap Share, then "Add to Home Screen".'
    : 'For a home-screen icon: open the browser menu (⋮) and tap "Add to Home screen".';
  window.addEventListener('beforeinstallprompt', (e) => {
    e.preventDefault();
    $('btn-install').hidden = false; $('install-hint').textContent = '';
    $('btn-install').onclick = () => { e.prompt(); $('btn-install').hidden = true; };
  });

  document.addEventListener('visibilitychange', () => {
    if (document.hidden) store?.patch({ live: false });
    else { publish(true); render(); }
    syncWake();
  });
  window.addEventListener('pagehide', () => store?.patch({ live: false }));
  window.addEventListener('hashchange', () => { const g = gidFromHash(); if (g && g !== gid) location.reload(); });
}

/** Screen-off tracking setup: a one-tap link that points the OwnTracks app at this member's slot in the pack. */
function openTrack() {
  const url = store.trackUrl?.(me.id);
  $('track-off').hidden = !!url; $('track-steps').hidden = !url;
  if (url) {
    const cfg = {
      _type: 'configuration', mode: 3, url, auth: false, monitoring: 2,          // HTTP mode, "move" monitoring
      deviceId: 'packmap', tid: (me.name.replace(/[^a-z0-9]/gi, '').slice(0, 2) || 'pm').toLowerCase(),
      locatorInterval: 30, locatorDisplacement: 25, moveModeLocatorInterval: 15,
      ignoreInaccurateLocations: 150, extendedData: false,
    };
    $('track-link').href = `owntracks:///config?inline=${encodeURIComponent(btoa(JSON.stringify(cfg)))}`;
  }
  const ua = navigator.userAgent, ios = /iPhone|iPad|iPod/.test(ua), android = /Android/.test(ua);
  $('track-ios').hidden = android; $('track-android').hidden = ios;
  $('settings').hidden = true; $('track').hidden = false;
}

function welcome() {
  return new Promise((resolve) => {
    const creating = !gid;
    $('welcome-msg').textContent = creating
      ? 'Start a pack, then send the link to your friends so you can all find each other.'
      : 'You\'ve been invited to a pack. Pick a name and icon so your friends know which one is you.';
    $('welcome-go').textContent = creating ? 'Start a pack' : 'Join the pack';
    $('code-row').hidden = !creating;
    $('in-name').value = me.name;
    pickers('welcome');
    $('welcome').hidden = false;
    $('welcome-form').onsubmit = async (e) => {
      e.preventDefault();
      const name = $('in-name').value.trim().slice(0, 20);
      if (!name) return;
      const code = creating ? $('in-code').value.trim().toLowerCase() : '';
      $('code-err').textContent = '';
      if (code && !CODE_RE.test(code)) { $('code-err').textContent = 'Use 6 to 40 letters, numbers or dashes, with no spaces.'; return; }
      let existing = false;
      if (code && firebaseConfig) {            // a chosen code may already be someone's pack
        try {
          const at = `${String(firebaseConfig.databaseURL).replace(/\/+$/, '')}/groups/${code}`;
          const [mem, seen] = await Promise.all([`${at}/members.json?shallow=true`, `${at}/seen.json`].map((u) => fetch(u).then((r) => (r.ok ? r.json() : null))));
          existing = !!mem && !(typeof seen === 'number' && Date.now() - seen > PACK_KEEP_MS);   // an expired pack counts as free
          if (existing && !confirm('That pack exists. Join it?')) return;
        } catch { /* offline: carry on */ }
      }
      if (creating && !existing) newPackSound = $('in-sound').value;   // only a brand-new pack takes the chosen sound and an owner
      if (code) gid = code;
      me.name = name; saveMe();
      $('welcome').hidden = true;
      resolve(creating);
    };
  });
}

async function main() {
  initMap();
  wireUi();
  let created = false;
  if (!gid || !me.name) created = await welcome();
  if (!gid) gid = randId(20);
  save('packmap.group', gid);
  history.replaceState(null, '', `#g=${gid}`);
  trail = load(trailKey(), []);

  // On bad signal the server libraries may not load at first. Keep trying, backing off, rather than needing a reload.
  for (let wait = 2000; !store; wait = Math.min(wait * 2, 30_000)) {
    try {
      store = firebaseConfig ? await firebaseStore(gid, me.id) : localStore(gid, me.id);
    } catch {
      banner('net', 'Could not reach the server. Retrying…');
      await new Promise((r) => setTimeout(r, wait));
    }
  }
  // A pack left alone for a month starts again empty, and whoever reopened it starts it. Never wait long for this on bad signal.
  const expired = await Promise.race([store.touch(), new Promise((r) => setTimeout(r, 4000))]);
  if (expired) { save(createdKey(), { sound: newPackSound || 'chime' }); setTimeout(() => toast('This pack had expired, so it starts fresh.', null, 4000), 1200); }
  setInterval(() => { if (!document.hidden) store.touch(); }, 3_600_000);
  banner('net', null);
  if (store.demo) banner('demo', 'Demo mode: not connected yet, friends shown are pretend');
  for (const id of ['topbar', 'fabs', 'bottom']) $(id).hidden = false;
  startAutoFit();

  const watch = (uid) => { if (!watched.has(uid)) { watched.add(uid); store.watchTrack(uid, onTrack); } };
  watch(me.id);
  store.onMembers((all) => {
    members = all;
    const now = store.now();
    for (const [uid, m] of Object.entries(all)) {          // tidy up people gone for over a day
      watch(uid);
      if (uid !== me.id && now - (m?.t || 0) > 86_400_000 && !store.demo && !removing.has(uid)) {
        removing.add(uid);
        Promise.resolve(store.remove(uid)).catch(() => removing.delete(uid));
      }
    }
    render();
    autoFitSoon();
  });
  store.onConnection((ok) => {
    connected = ok;
    banner('net', ok ? null : 'No connection. Your dot will update when signal returns.');
    if (ok) publish(true);
  });

  if (newPackSound) save(createdKey(), { sound: newPackSound });        // remember that this device started the pack
  store.onMeta((m) => { packMeta = m || {}; setPackSound(packMeta.sound); drawOverlay(); maybeClaim(); refreshOwnerUi(); render(); autoFitSoon(); });
  store.onMarks((all) => { marks = all || {}; render(); });
  store.whoami().then((a) => { myAuth = a; maybeClaim(); refreshOwnerUi(); publish(true); render(); });
  if (ownerKeyIn) {                         // opened from a secret owner link
    store.whoami().then(async (a) => {
      if (!a) throw new Error('not signed in');
      await store.claimOwner(ownerKeyIn);
      await store.setMeta({ owners: { [a]: true } });
      toast('You are now an owner of this pack');
    }).catch(() => toast('That owner link no longer works. An owner may have made a newer one.'));
  }
  store.onPings(onPings);
  startLocation();
  syncWake();
  setInterval(() => {
    if (document.hidden) return;              // nothing to send or draw in the background; showing the app catches up
    if (Date.now() - lastPub > HEARTBEAT_MS) publish();
    render();
  }, 10_000);
  if (created) setTimeout(() => toast('Pack started. Tap Invite to share the link.'), 800);
}

if ('serviceWorker' in navigator && location.protocol.startsWith('http')) navigator.serviceWorker.register('sw.js').catch(() => {});

// ---------- new version on the server ----------
// Firebase Hosting gives each file an ETag that changes with its content. The app notes them when it opens and looks
// again now and then; if any has changed, a new version was deployed, and a note offers to reload into it.
const VERSION_FILES = ['./', 'app.js', 'style.css'];
let runningVersion = null, lastVersionCheck = 0;
const showUpdate = () => { $('update').hidden = false; };
async function checkForUpdate() {
  if (!$('update').hidden || document.hidden || Date.now() - lastVersionCheck < 60_000) return;
  lastVersionCheck = Date.now();
  try {
    const tags = await Promise.all(VERSION_FILES.map((f) => fetch(f, { method: 'HEAD', cache: 'no-store' })
      .then((r) => { if (!r.ok) throw new Error(r.status); return r.headers.get('etag') || r.headers.get('last-modified') || ''; })));
    const v = tags.join('|');
    if (!runningVersion) runningVersion = v;
    else if (v !== runningVersion) showUpdate();
  } catch { /* offline: try again later */ }
}
if (location.protocol.startsWith('http')) {
  $('update-go').onclick = () => location.reload();
  // Opened from the phone's saved copy on a slow signal: the service worker says when the download it finished is newer.
  navigator.serviceWorker?.addEventListener('message', (e) => { if (e.data?.type === 'updated') showUpdate(); });
  document.addEventListener('visibilitychange', checkForUpdate);
  setInterval(checkForUpdate, 5 * 60_000);
  checkForUpdate();
}
main();
