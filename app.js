'use strict';
const D = window.DATA, $ = (q) => document.querySelector(q), svg = $('#svg'), panel = $('#panel');
// The books in the order of El Libro del Pueblo de Dios. A chapter with 0 verses is one the book does not have here:
// the Greek parts of Ester and Daniel are only some chapters, and some start after verse 1 (`desde`).
const LIBROS = Object.keys(D.versiculos), NOMBRE = Object.fromEntries(LIBROS.map((b, i) => [b, D.libros[i]])), EVANGELIOS = ['Mt', 'Mc', 'Lc', 'Jn'];
const primero = (b, c) => D.desde[`${b} ${c}`] || 1;
const hay = (b, c, v) => !!NOMBRE[b] && v >= primero(b, c) && v <= (D.versiculos[b][c - 1] || 0);
const unico = (b) => D.versiculos[b].length === 1;
const cita = (b, c, v) => `${b === 'Sal' ? 'Salmo' : NOMBRE[b]}${c && !(unico(b) && v) ? ` ${c}` : ''}${v ? unico(b) ? ` ${v}` : `, ${v}` : ''}`;
const TEXTO = 'https://www.vatican.va/archive/ESL0506/_INDEX.HTM';
const pagina = (b, c) => `https://www.vatican.va/archive/ESL0506/_${D.paginas[b].split(' ')[c - 1]}.HTM`;
// The mark of a verse opens the page on it; the few verses without one open on the verse before.
const enTexto = (b, c, v) => { const m = D.anclas[`${b} ${c}`].split(' ').slice(0, v - primero(b, c) + 1).findLast((x) => x !== '-'); return pagina(b, c) + (m ? `#${m}` : ''); };
const quieto = matchMedia('(prefers-reduced-motion: reduce)');
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const larga = (r) => r.replace(/^\w+/, (b) => NOMBRE[b]);
// Browsers with storage blocked throw on access; the app works without it.
const guardar = (k, v) => { try { localStorage.setItem(k, v); } catch { /* sin memoria */ } };
const leer = (k) => { try { return localStorage.getItem(k); } catch { return null; } };

/* ---------- Pasajes ---------- */
const orden = (b, c, v) => LIBROS.indexOf(b) * 1e6 + c * 1e3 + v;
const ESC = D.escenas.map(([b, c, v, l, cert, t], i) => ({ i, b, c, v, l, cert, t, o: orden(b, c, v) }));
const escenaDe = (b, c, v) => ESC.findLast((e) => e.o <= orden(b, c, v));
const viajeDe = (e) => D.viajes.find((t) => t.sc.includes(`${e.b} ${e.c}:${e.v}`));
const enlace = (e, v) => `#leer/${e.b}.${e.c}.${v || e.v}`;
// [verse, place] for every place named in a book, the most named places first.
const NOMBRAN = {};
function nombran(b) {
  const n = LIBROS.indexOf(b), r = [];
  for (const id of LISTA) for (const [k, t] of D.lugares[id].c || []) if (k === n) for (const x of t.split('; ')) { const [c, v] = unico(b) && !x.includes(',') ? [1, x] : x.split(', '); for (const w of v.split('.')) r.push([orden(b, +c, parseInt(w, 10)), id]); }
  return r.sort((x, y) => (D.lugares[y[1]].q || 0) - (D.lugares[x[1]].q || 0));
}
function menciones(e) {
  const fin = ESC[e.i + 1] ? ESC[e.i + 1].o : Infinity, r = new Set();
  for (const k in D.menciones) {
    const m = k.match(/(\w+) (\d+):(\d+)/), o = orden(m[1], +m[2], +m[3]);
    if (o >= e.o && o < fin) D.menciones[k].forEach((x) => r.add(x));
  }
  // Outside the Gospels, the list of verses that name each place.
  if (!EVANGELIOS.includes(e.b)) for (const [, id] of (NOMBRAN[e.b] ||= nombran(e.b)).filter(([o]) => o >= e.o && o < fin)) if (id !== e.l) r.add(D.lugares[id].n);
  if (e.l) for (const x of r) if (D.lugares[e.l].n.includes(x)) r.delete(x);
  return [...r];
}
function deRef(r) { // "Lc 2,1-14" -> primer versículo
  const m = r.match(/^(\w+) (\d+),(\d+)( a )?/), b = m[1], c = +m[2], v = +m[3];
  // "Mt 4,25 a 5,12": el último versículo de un capítulo solo introduce lo que sigue.
  return m[4] && v === D.versiculos[b][c - 1] ? { b, c: c + 1, v: 1 } : { b, c, v };
}

/* ---------- Lugares ---------- */
const plano = (s) => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
const LUGAR = {}; // any name shown on the map or in a passage -> place id
for (const id in D.lugares) if (id !== 'cam') for (const n of [D.lugares[id].n, ...D.lugares[id].o]) LUGAR[plano(n)] ||= id;
const idDe = (n) => LUGAR[plano(n)];
const LISTA = Object.keys(D.lugares).filter((i) => i !== 'cam').sort((a, b) => D.lugares[a].n.localeCompare(D.lugares[b].n, 'es'));
// Saved places live only in this browser; ids that no longer exist are ignored.
const misLugares = () => { try { const l = JSON.parse(leer('mis-lugares')); return Array.isArray(l) ? l.filter((i) => LISTA.includes(i)) : []; } catch { return []; } };
const cambiarGuardado = (id) => { const l = misLugares(), n = l.includes(id) ? l.filter((i) => i !== id) : [id, ...l]; guardar('mis-lugares', JSON.stringify(n)); return misLugares().includes(id); };
const estrella = (x, y, r) => Array.from({ length: 10 }, (_, i) => { const a = Math.PI * (i / 5 - .5), q = i % 2 ? r * .45 : r; return `${(x + q * Math.cos(a)).toFixed(1)},${(y + q * Math.sin(a)).toFixed(1)}`; }).join(' ');
const xy = (lo, la) => [(lo - 30.5) * 340, (34.1 - la) * 400];
const afuera = (l) => l.x < 0 || l.y < 0 || l.x > D.w || l.y > D.h;
// A region or a sea has no single point, so its distance is taken from the middle.
const extenso = (id) => D.lugares[id].t === 'r' || ['lago', 'mmuerto', 'marrojo', 'eufrates', 'tigris'].includes(id);
function recta(a, b) {
  const r = Math.PI / 180, [x, y] = a, [z, w] = b;
  return 12742 * Math.asin(Math.sqrt(Math.sin((w - y) * r / 2) ** 2 + Math.cos(y * r) * Math.cos(w * r) * Math.sin((z - x) * r / 2) ** 2));
}

/* ---------- Mapa ---------- */
const HOY = [['Haifa', 34.99, 32.8, 2], ['Tel Aviv', 34.78, 32.08, 3], ['Ammán', 35.93, 31.95, 3], ['Beirut', 35.5, 33.89, 3], ['Damasco', 36.29, 33.51, 3], ['El Cairo', 31.24, 30.05, 3], ['Gaza', 34.46, 31.5, 2], ['Puerto Saíd', 32.3, 31.26, 2], ['Hebrón', 35.1, 31.53, 2], ['Nablus', 35.26, 32.22, 2], ['Yenín', 35.3, 32.46, 1], ['Ramala', 35.2, 31.9, 1], ['Beerseba', 34.79, 31.25, 2], ['Tiberíades', 35.53, 32.79, 1], ['Jerusalén', 35.234, 31.777, 4], ['Belén', 35.2, 31.705, 2], ['Nazaret', 35.298, 32.702, 2], ['Roma', 12.49, 41.89, 3], ['Atenas', 23.73, 37.98, 3], ['Estambul', 28.98, 41.01, 3], ['Ankara', 32.85, 39.93, 3], ['Bagdad', 44.37, 33.31, 3], ['Teherán', 51.39, 35.69, 3]];
const ZONAS = { entonces: [['Mar Grande', 33.6, 32.3], ['Mar Muerto', 35.48, 31.45], ['Galilea', 35.3, 32.9], ['Samaría', 35.15, 32.3], ['Judea', 34.95, 31.5], ['Perea', 35.75, 32.0], ['Decápolis', 35.95, 32.55], ['Fenicia', 35.4, 33.4], ['Egipto', 31.4, 30.6]], hoy: [['Mar Mediterráneo', 33.6, 32.3], ['Mar Muerto', 35.48, 31.45], ['Israel', 34.85, 31.0], ['Cisjordania', 35.2, 32.05], ['Jordania', 36.2, 31.4], ['Líbano', 35.75, 33.85], ['Siria', 36.5, 32.95], ['Egipto', 33.0, 30.5]] };
// Names for the wide view, where the whole of Israel is a few pixels across.
const ZONAS_LEJOS = { entonces: [['Mar Grande', 19, 34.5], ['Macedonia', 22.6, 41.9], ['Asia', 29.3, 39.4], ['Galacia', 33.5, 39.7], ['Egipto', 29.5, 26.5], ['Asiria', 43.6, 36.9], ['Persia', 51, 30], ['Etiopía', 33, 18.5], ['Sabá', 45.3, 15.5]], hoy: [['Mar Mediterráneo', 19, 34.5], ['Italia', 14.5, 41.5], ['Grecia', 22, 39.3], ['Turquía', 35, 38.8], ['Egipto', 29.5, 26.5], ['Irak', 43, 33], ['Irán', 52, 32.5], ['Arabia Saudita', 44, 25], ['Sudán', 32, 17], ['España', -4, 40]] };
const CIUDADES_LEJOS = ['roma', 'efeso', 'corinto', 'antioquia', 'babilonia', 'ur', 'ninive', 'sinai', 'atenas', 'filipos', 'jaran', 'susa', 'tarso', 'malta', 'tesalonica', 'menfis', 'pafos', 'damasco', 'patmos', 'creta', 'iconio', 'troade', 'siracusa', 'tarsis'];
// Places that are only looked up: they are drawn when the map is close, the most named ones first.
const MENORES = LISTA.filter((i) => { const l = D.lugares[i]; return l.m && l.ll && l.t !== 'r' && !afuera(l) && Math.hypot(l.x - xy(35.234, 31.777)[0], l.y - xy(35.234, 31.777)[1]) > 9; }).sort((a, b) => (D.lugares[b].q || 0) - (D.lugares[a].q || 0));
const ANTES = LISTA.filter((i) => D.lugares[i].at && D.lugares[i].t !== 'r' && !afuera(D.lugares[i]));
const EXTRAS = ['siquem', 'jope', 'hebron', 'gerasa', 'gadara', 'sarepta', 'seforis', 'escit', 'cesmar', 'gaza'];
const JER = xy(35.234, 31.777);
const cam = { x: 1600, y: 800, k: 1 };
let epoca = 'entonces', foco = null, ruta = null, anim = 0, tocables = [];
const mosaico = crearMosaico($('#lienzo'), D, () => pintar());
const tam = () => [svg.clientWidth || 390, svg.clientHeight || 370];
function limitar() {
  const [w, h] = tam(), [X, Y, A, B] = D.mundo, min = Math.max(w / A, h / B);
  cam.k = Math.min(40, Math.max(min, cam.k));
  cam.x = Math.min(X + A - w / 2 / cam.k, Math.max(X + w / 2 / cam.k, cam.x));
  cam.y = Math.min(Y + B - h / 2 / cam.k, Math.max(Y + h / 2 / cam.k, cam.y));
}
const pantalla = (x, y) => { const [w, h] = tam(); return [(x - cam.x) * cam.k + w / 2, (y - cam.y) * cam.k + h / 2]; };
const linea = (P) => 'M' + P.map((p) => pantalla(...p).map((n) => n.toFixed(1)).join(' ')).join('L');
// The drawn names cannot take keyboard focus, so the same places are kept as links that show up when focused.
let espera = 0;
function enlaces() {
  const n = $('#enmapa');
  if (!n.contains(document.activeElement)) n.innerHTML = tocables.map((t) => `<a href="#lugar/${t.id}">${esc(D.lugares[t.id].n)}</a>`).join('');
}
function pintar() {
  limitar();
  const [w, h] = tam(), hoy = epoca === 'hoy';
  mosaico(cam, w, h, epoca);
  let r = '';
  if (ruta && !ruta.puntos) {
    r = `<path d="${linea(ruta.pts)}" fill="none" stroke="#fff" stroke-width="6" stroke-opacity=".55" stroke-linejoin="round"/><path d="${linea(ruta.pts)}" fill="none" stroke="#8C2F20" stroke-width="3.5" stroke-dasharray="${ruta.recta ? '14 9' : '2 8'}" stroke-linecap="round"/>`;
    if (ruta.hecho) r += `<path d="${linea(ruta.hecho)}" fill="none" stroke="#8C2F20" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>`;
  }
  $('#ruta').innerHTML = r;
  tocables = [];
  const usados = [], fin = [], lejos = cam.k < .3, halo = hoy ? '#F1F3EC' : '#F6EDD6';
  const rem = parseFloat(getComputedStyle(document.documentElement).fontSize) / 16;
  const marca = (a, b) => `<polygon points="${estrella(a, b, 11)}" fill="#8C2F20" stroke="#fff" stroke-width="4" stroke-linejoin="round" paint-order="stroke"/>`;
  const rot = (x, y, t, o) => {
    const [a, b] = pantalla(x, y), z = o.z * rem, an = t.length * z * .5;
    if (a < -40 || a > w + 40 || b < -20 || b > h + 20) return;
    const q = Math.max(o.fijo ? 24 : 12, (o.area || 0) + (o.fijo ? 13 : 5)), arriba = [a - an / 2, b - q - 2 - (o.fijo ? z * .3 : 0)], abajo = [a - an / 2, b + q + 2 + z * .85];
    // A minor town whose dot would sit under another label is left out until the map is closer.
    if (!o.fijo && !o.zona && !o.fav && t !== 'Jerusalén' && usados.some((u) => a > u[0] - 3 && a < u[2] + 3 && b > u[1] - 3 && b < u[3] + 3)) return;
    const pos = o.zona ? [[a - an / 2, b + z / 3]] : o.fijo ? [arriba, abajo, [a + q, b + z / 3], [a - q - an, b + z / 3]] : [[a + q, b + z / 3], [a - q - an, b + z / 3], arriba, abajo];
    const caja = (p) => o.fijo ? [p[0] - 10, p[1] - z * 1.02, p[0] + an + 10, p[1] + z * .44] : [p[0] - 3, p[1] - z * .85, p[0] + an + 3, p[1] + z * .3];
    const choca = (c) => usados.some((u) => c[0] < u[2] && c[2] > u[0] && c[1] < u[3] && c[3] > u[1]);
    const fuera = (c) => c[0] < 2 || c[2] > w - 2 || c[1] < 2 || c[3] > h - 2;
    let p = pos.find((c) => !choca(caja(c)) && !fuera(caja(c)));
    if (!p && o.fav) { fin.push(marca(a, b)); tocables.push({ id: o.id, a, b, c: [a - 9, b - 9, a + 9, b + 9] }); usados.push([a - 9, b - 9, a + 9, b + 9]); return; }
    if (!p) { if (!o.fijo) return; p = pos.find((c) => !fuera(caja(c))) || pos[0]; }
    usados.push(caja(p));
    const id = o.id || idDe(t);
    if (id) tocables.push({ id, a, b, zona: o.zona, c: caja(p) });
    // In the wide view dots are dense: extra room at the sides keeps a name from reading as its neighbour's.
    const m = lejos ? 20 : 6;
    if (!o.zona) usados.push([a - m, b - 6, a + m, b + 6]);
    let s = '';
    if (o.fav) s += marca(a, b);
    else if (o.area) s += `<circle cx="${a}" cy="${b}" r="${o.area}" fill="#8C2F20" fill-opacity=".2" stroke="#8C2F20" stroke-width="2" stroke-dasharray="4 5"/>`;
    else if (!o.zona) { const d = o.fijo ? 10 : 5; s += `<rect x="${a - d}" y="${b - d}" width="${2 * d}" height="${2 * d}" fill="#fff" stroke="${o.c}" stroke-width="${o.fijo ? 4 : 3}"/>${o.fijo ? `<rect x="${a - 4}" y="${b - 4}" width="8" height="8" fill="${o.c}"/>` : ''}`; }
    if (o.fijo) { const k = caja(p); fin.push(`${s}<rect x="${k[0]}" y="${k[1]}" width="${k[2] - k[0]}" height="${k[3] - k[1]}" fill="#fff" stroke="${o.c}" stroke-width="2.5"/><text x="${p[0] + an / 2}" y="${p[1]}" text-anchor="middle" font-size="${z}" font-weight="800" fill="${o.c}">${esc(t)}</text>`); return; }
    fin.push(s + `<text x="${(p[0] + an / 2).toFixed(1)}" y="${p[1].toFixed(1)}" text-anchor="${o.zona || p === arriba || p === abajo ? 'middle' : p[0] < a ? 'end" dx="' + (an / 2).toFixed(1) : 'start" dx="' + (-an / 2).toFixed(1)}" font-size="${z}" font-weight="${o.w}" ${o.zona ? 'font-style="italic" ' : ''}fill="${o.c}" stroke="${o.halo || halo}" stroke-width="4.5" stroke-linejoin="round" paint-order="stroke">${esc(t)}</text>`);
  };
  // Reserve the corners taken by the buttons so labels do not hide under them.
  for (const id of ['#volver', '#epoca', '#zoom', '#entero']) { const e = $(id); if (e.offsetWidth) usados.push([e.offsetLeft, e.offsetTop, e.offsetLeft + e.offsetWidth, e.offsetTop + e.offsetHeight]); }
  const dichos = new Set(); let extras = [];
  // Jerusalén is the landmark people look for: keep its dot clear of the main label.
  if (foco && foco.n !== 'Jerusalén') { const [a, b] = pantalla(...JER); usados.push([a - 7, b - 7, a + 7, b + 7]); }
  if (foco) { dichos.add(foco.n); rot(foco.x, foco.y, foco.n, { z: 20, w: 800, c: '#8C2F20', fijo: 1, area: foco.t === 'r' ? 46 : foco.s === 'm' ? 34 : foco.s === 'd' ? 22 : 0 }); }
  if (ruta) for (const [n, x, y] of ruta.paradas) { dichos.add(n); rot(x, y, n, { z: 18, w: 800, c: '#8C2F20', fijo: 1 }); }
  for (const id of misLugares()) { const p = D.lugares[id]; if (p.ll && !dichos.has(p.n)) { dichos.add(p.n); rot(p.x, p.y, p.n, { z: 18, w: 800, c: '#1B2F3A', fav: 1, id }); } }
  if (!hoy && cam.k > 1.2) extras = foco && foco.at || cam.k > 2.4 ? [...EXTRAS, ...ANTES] : EXTRAS;
  if (!hoy && cam.k > 3.5) extras = [...extras, ...MENORES.filter((i) => { const l = D.lugares[i]; return Math.abs(l.x - cam.x) * cam.k < w / 2 && Math.abs(l.y - cam.y) * cam.k < h / 2; })];
  if (hoy) for (const [n, lo, la, p] of [...HOY].sort((a, b) => b[3] - a[3])) { if (!dichos.has(n) && cam.k > [9, 1.5, .9, 0, 0][p]) rot(...xy(lo, la), n, { z: 17, w: 700, c: '#33454D' }); }
  else {
    for (const id of ['jer', 'naz', 'bel', 'caf', 'jerico', 'tiro', 'sidon', 'ces', 'naim', 'cana', 'sicar', 'tib', 'coroz', 'betania', 'efr', 'golg', 'templo', 'olivos', 'siloe', 'maq', ...(lejos ? CIUDADES_LEJOS : [])]) {
      const p = D.lugares[id];
      if (lejos && id !== 'jer' && !CIUDADES_LEJOS.includes(id)) continue;
      if (dichos.has(p.n) || (['golg', 'templo', 'siloe', 'olivos'].includes(id) && cam.k < 8)) continue;
      rot(p.x, p.y, p.n, { z: 17, w: 700, c: '#1B2F3A' });
    }
    for (const id of extras) { const p = D.lugares[id]; if (!dichos.has(p.n)) rot(p.x, p.y, p.n, { z: 17, w: 700, c: '#1B2F3A' }); }
    if (ruta && !ruta.recta) for (const [n, x, y] of D.pueblos) if (!dichos.has(n) && n !== 'Siquem') rot(x, y, n, { z: 17, w: 700, c: '#1B2F3A' });
  }
  for (const [n, lo, la] of (lejos ? ZONAS_LEJOS : ZONAS)[epoca]) if (!dichos.has(n) && cam.k < 6) { const mar = n.startsWith('Mar'); rot(...xy(lo, la), n, { z: 17, w: 700, zona: 1, c: mar ? '#fff' : hoy ? '#4B5B63' : '#6B4C14', halo: mar ? (hoy ? '#2C6A82' : '#17485F') : null }); }
  $('#rotulos').innerHTML = fin.reverse().join('');
  clearTimeout(espera); espera = setTimeout(enlaces, 400);
}
function volar(x, y, k) {
  cancelAnimationFrame(anim);
  const a = { ...cam };
  if (quieto.matches || document.hidden) { Object.assign(cam, { x, y, k }); pintar(); return; }
  const t0 = performance.now();
  const paso = (t) => {
    const u = Math.min(1, Math.max(0, (t - t0) / 700)), e = 1 - (1 - u) ** 3;
    cam.k = a.k * (k / a.k) ** e; cam.x = a.x + (x - a.x) * e; cam.y = a.y + (y - a.y) * e;
    pintar();
    if (u < 1) anim = requestAnimationFrame(paso);
  };
  anim = requestAnimationFrame(paso);
}
function encuadrar(P) {
  const X = P.map((p) => p[0]), Y = P.map((p) => p[1]), [w, h] = tam();
  const x0 = Math.min(...X), x1 = Math.max(...X), y0 = Math.min(...Y), y1 = Math.max(...Y);
  // Buttons cover about 80 px along the top and the right edge, so the route is fitted clear of them.
  const arriba = 92, abajo = 34, k = Math.min((w - 150) / Math.max(4, x1 - x0), (h - arriba - abajo) / Math.max(4, y1 - y0), P.length === 2 ? 30 : 5);
  volar((x0 + x1) / 2 + 20 / k, (y0 + y1) / 2 - (arriba - abajo) / 2 / k, k);
}

function enfocar(l) {
  ruta = null; foco = l && D.lugares[l].ll ? D.lugares[l] : null;
  if (!foco) return volar(...xy(35.3, 32.2), Math.min(tam()[1] / 900, 1));
  // A far place is shown together with Jerusalén, so it is clear which way it lies.
  if (afuera(foco)) return encuadrar([JER, [foco.x, foco.y]]);
  const cerca = Math.hypot(foco.x - JER[0], foco.y - JER[1]) < 9 && l !== 'jer';
  volar(foco.x, foco.y, l === 'egi' ? .7 : foco.t === 'r' || l === 'mmuerto' ? 1 : cerca ? 4.5 : 1.7);
}
function zoom(f, px, py) {
  cancelAnimationFrame(anim);
  const [w, h] = tam(), dx = (px ?? w / 2) - w / 2, dy = (py ?? h / 2) - h / 2, k0 = cam.k;
  cam.k *= f; limitar();
  cam.x += dx / k0 - dx / cam.k; cam.y += dy / k0 - dy / cam.k; pintar();
}
const dedos = new Map();
let toque = null; // a single finger that has not moved: a tap, not a drag
function tocar(x, y) {
  let m = null, md = 30;
  for (const t of tocables) {
    const c = t.c, en = x > c[0] - 6 && x < c[2] + 6 && y > c[1] - 8 && y < c[3] + 8;
    // Real places win over the region name printed behind them.
    const d = en ? (t.zona ? 20 : 0) : t.zona ? 99 : Math.hypot(x - t.a, y - t.b);
    if (d < md) { md = d; m = t; }
  }
  if (m) abrir(`#lugar/${m.id}`);
}
// Safari on iPhone shows :active styles only when the page listens for touches.
document.addEventListener('touchstart', () => {}, { passive: true });
svg.addEventListener('pointerdown', (e) => { cancelAnimationFrame(anim); svg.setPointerCapture(e.pointerId); dedos.set(e.pointerId, [e.offsetX, e.offsetY]);
  toque = dedos.size === 1 ? [e.offsetX, e.offsetY, e.timeStamp] : null; });
svg.addEventListener('pointermove', (e) => {
  const a = dedos.get(e.pointerId);
  if (!a) return;
  if (toque && Math.hypot(e.offsetX - toque[0], e.offsetY - toque[1]) > 10) toque = null;
  const b = [e.offsetX, e.offsetY], otro = [...dedos].find(([i]) => i !== e.pointerId);
  dedos.set(e.pointerId, b);
  if (otro) { const o = otro[1]; zoom(Math.hypot(b[0] - o[0], b[1] - o[1]) / Math.max(1, Math.hypot(a[0] - o[0], a[1] - o[1])), (b[0] + o[0]) / 2, (b[1] + o[1]) / 2); return; }
  cam.x -= (b[0] - a[0]) / cam.k; cam.y -= (b[1] - a[1]) / cam.k; pintar();
});
svg.addEventListener('pointerup', (e) => { if (toque && e.button === 0 && e.timeStamp - toque[2] < 600) tocar(toque[0], toque[1]); toque = null; });
for (const t of ['pointerup', 'pointercancel']) svg.addEventListener(t, (e) => dedos.delete(e.pointerId));
svg.addEventListener('wheel', (e) => { e.preventDefault(); zoom(e.deltaY < 0 ? 1.2 : 1 / 1.2, e.offsetX, e.offsetY); }, { passive: false });
// Full screen is a history entry of its own, so the phone's back gesture closes it.
const lleno = () => document.body.classList.contains('entero');
let altura = 0;
function llenar(si) {
  if (si) altura = panel.scrollTop;
  document.body.classList.toggle('entero', si);
  $('#entero').setAttribute('aria-pressed', si);
  if (!si) panel.scrollTop = altura;
}
$('#entero').addEventListener('click', () => { if (lleno()) history.back(); else { history.pushState({ ...history.state }, ''); llenar(true); } });
addEventListener('popstate', () => { if (lleno()) llenar(false); });
addEventListener('keydown', (e) => { if (e.key === 'Escape' && lleno()) history.back(); });
// A place opened from the full screen takes the place of that entry.
const abrir = (h) => { if (lleno()) location.replace(h); else location.hash = h; };
$('#enmapa').addEventListener('click', (e) => { const a = e.target.closest('a'); if (a && lleno()) { e.preventDefault(); abrir(a.getAttribute('href')); } });
$('#zoom').addEventListener('click', (e) => { const z = e.target.dataset.z; if (z) zoom(+z); });
function ponerEpoca(e) {
  epoca = e;
  document.querySelectorAll('#epoca button').forEach((b) => b.setAttribute('aria-pressed', b.dataset.e === e));
  pintar();
}
$('#epoca').addEventListener('click', (e) => { if (e.target.dataset.e) ponerEpoca(e.target.dataset.e); });
new ResizeObserver(() => pintar()).observe(svg);

/* ---------- Pantallas ---------- */
const CERT = { D: 'El texto dice dónde pasa.', I: 'El texto no lo dice aquí; se deduce del relato.', T: 'El lugar viene de la tradición.' };
const SEG = { s: 'Se sabe bien dónde queda.', d: 'El lugar exacto es discutido.', m: 'Nadie sabe con seguridad dónde quedaba.', r: 'Es una región, no un punto exacto.' };
const flecha = '<svg aria-hidden="true" viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg>';
// Text size is a choice inside the app because many phones do not apply their own setting to web pages.
const LETRAS = [['100', 'Normal'], ['120', 'Grande'], ['140', 'Muy grande']];
const letra = () => LETRAS.some((l) => l[0] === leer('letra')) ? leer('letra') : '100';
function ponerLetra(n) { document.documentElement.style.fontSize = n === '100' ? '' : `${n}%`; }
const eligeLetra = () => `<div id="letra" role="group" aria-labelledby="lt"><p id="lt">Tamaño de la letra</p><div class="par">${LETRAS.map(([n, t]) => `<button data-l="${n}" aria-pressed="${n === letra()}">${t}</button>`).join('')}</div></div>`;
panel.addEventListener('click', (e) => {
  const b = e.target.closest('[data-l]');
  if (!b) return;
  guardar('letra', b.dataset.l); ponerLetra(b.dataset.l);
  document.querySelectorAll('[data-l]').forEach((x) => x.setAttribute('aria-pressed', x === b));
  b.scrollIntoView({ block: 'nearest' }); pintar();
});
// Pinching the text enlarges the whole page, and a small accidental zoom stays without being noticed and shifts everything.
// Each new screen starts at its real size; a page cannot set the zoom, but a passing limit makes the browser undo it.
const vista = $('meta[name=viewport]'), vistaNormal = vista.content;
function sinLupa() {
  if (!window.visualViewport || visualViewport.scale < 1.005) return;
  vista.content = `${vistaNormal}, maximum-scale=1`;
  setTimeout(() => { vista.content = vistaNormal; }, 300);
}
let reloj = 0;
function mostrar(html, clase, titulo) {
  cancelAnimationFrame(reloj);
  sinLupa();
  document.body.className = clase || '';
  $('#entero').setAttribute('aria-pressed', false);
  panel.innerHTML = html;
  if (!clase) ([...panel.querySelectorAll('.acciones')].at(-1) || panel).insertAdjacentHTML('beforeend', '<a href="#">Ir al inicio</a>');
  panel.scrollTop = 0;
  svg.setAttribute('aria-label', `Mapa. ${$('#panel h1').textContent}`);
  document.title = titulo ? `${titulo} · Mapa de la Biblia` : 'Mapa de la Biblia';
}
function hoyISO(d = new Date()) { return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; }
const ICONO = {libro: 'M12 6c-2-1.5-5-2-8.5-2v14c3.5 0 6.5 .5 8.5 2 2-1.5 5-2 8.5-2V4c-3.5 0-6.5 .5-8.5 2zM12 6v14', pin: 'M12 21.5s-7-6.5-7-12a7 7 0 0114 0c0 5.5-7 12-7 12zM12 12a2.5 2.5 0 100-5 2.5 2.5 0 000 5z', camino: 'M6 19h8.5a3.5 3.5 0 000-7h-5a3.5 3.5 0 010-7H18M4 21a2 2 0 100-4 2 2 0 000 4zM20 7a2 2 0 100-4 2 2 0 000 4z'};
const icono = (n) => `<svg class="ic" aria-hidden="true" viewBox="0 0 24 24"><path d="${ICONO[n]}"/></svg>`;
const AUTORIA = '© 2026 macareen. Es gratis: podés usarlo y compartirlo.';
function inicio() {
  const f = new Date(), iso = hoyISO(f), ref = D.lecturas[iso], ult = leer('ultimo');
  const fecha = f.toLocaleDateString('es-AR', { weekday: 'long', day: 'numeric', month: 'long' }), u = ult && ult.match(/^(\w+)\.(\d+)\.(\d+)$/);
  const seguir = u && hay(u[1], +u[2], +u[3]) ? `<a class="b" href="#leer/${ult}">Volver a ${cita(u[1], u[2], u[3])}</a>` : '';
  const pie = `<div class="dos"><a class="b m" href="#buscar">${icono('libro')}<span>Buscar versículo</span></a><a class="b m" href="#lugares">${icono('pin')}<span>Buscar lugar</span></a><a class="b m" href="#viajes">${icono('camino')}<span>Ver viajes</span></a><a class="b m guarda" href="#mis"><svg aria-hidden="true" viewBox="0 0 24 24"><polygon points="${estrella(12, 12.6, 10.5)}"/></svg><span>Mis lugares</span></a></div><p class="s">También podés tocar un lugar en el mapa.</p><div class="acciones"><a href="#comparar">Comparar los Evangelios</a><a href="#distancia">Medir distancia</a><a href="${TEXTO}" target="_blank" rel="noopener">Leer la Biblia en vatican.va</a><a href="#acerca">Acerca de este mapa</a></div>${eligeLetra()}<p class="s">${AUTORIA}</p>`;
  if (!ref) {
    mostrar(`<h1 tabindex="-1">¿Qué estás leyendo?</h1><p>No tengo la lectura de hoy. Buscá el pasaje en tu Biblia y te muestro dónde pasa.</p><a class="b" href="#calendario">Elegir otro día</a>${seguir}${pie}`, 'inicio');
    return enfocar('');
  }
  mostrar(`<p class="s">Evangelio de hoy, ${fecha}</p>${evangelio(iso)}
<a class="b" href="#calendario">Elegir otro día</a>${seguir}${pie}${LOCAL}`, 'inicio');
  enfocar(escenaDeDia(iso).l);
}
// The day's Gospel opens in Vatican News because it reads well on a phone; vatican.va does not.
// Its pages appear about three months ahead, so later days get no link.
// DISTINTO: days on which it carries another Gospel than the Argentine calendar.
const DISTINTO = ['2026-12-25', '2027-01-26', '2027-02-05', '2027-03-27'];
let diaVisto = '';
const enNoticias = (iso) => !DISTINTO.includes(iso) && fechaDe(iso) - Date.now() < 60 * 864e5 ? `https://www.vaticannews.va/es/evangelio-de-hoy/${iso.replaceAll('-', '/')}.html` : '';
const LOCAL = '<p class="s">La lectura puede cambiar por una fiesta local.</p>';
function escenaDeDia(iso) { const p = deRef(D.lecturas[iso]); return escenaDe(p.b, p.c, p.v); }
function evangelio(iso) {
  diaVisto = iso;
  const ref = D.lecturas[iso], vn = enNoticias(iso), otras = [...D.otras[iso] || [], ...D.propias[iso.slice(5)] || []];
  return `<h1 tabindex="-1">${esc(larga(ref))}</h1><p>${esc(escenaDeDia(iso).t)}</p>
<a class="b r" href="${enlace(deRef(ref))}">Ver dónde pasa</a>
${vn ? `<a class="b" href="${vn}" target="_blank" rel="noopener">Leer en Vatican News</a>` : ''}
${otras.map(([n, r]) => `<a class="b" href="${enlace(deRef(r))}">${esc(n)}: ${esc(larga(r))}</a>`).join('')}`;
}
/* ---------- Calendario ---------- */
const DIAS = Object.keys(D.lecturas).sort();
const fechaDe = (iso) => { const [a, m, d] = iso.split('-'); return new Date(a, m - 1, d || 1); };
function calendario(mes) {
  const hoy = hoyISO(), meses = [...new Set(DIAS.map((d) => d.slice(0, 7)))];
  if (!meses.includes(mes)) mes = meses.includes(hoy.slice(0, 7)) ? hoy.slice(0, 7) : meses.at(-1);
  const f = fechaDe(mes), i = meses.indexOf(mes), nombre = f.toLocaleDateString('es-AR', { month: 'long' }), n = new Date(f.getFullYear(), f.getMonth() + 1, 0).getDate();
  const otro = (m, s) => m ? `<a class="b" href="#calendario/${m}">${s}</a>` : '<span class="b" aria-disabled="true"></span>';
  const dias = Array.from({ length: n }, (_, k) => {
    const iso = `${mes}-${String(k + 1).padStart(2, '0')}`, r = D.lecturas[iso], col = k ? '' : ` style="grid-column:${f.getDay() + 1}"`;
    return r ? `<a href="#dia/${iso}"${col}${iso === hoy ? ' aria-current="date"' : ''} aria-label="${k + 1} de ${nombre}${iso === hoy ? ', hoy' : ''}: ${esc(larga(r))}">${k + 1}</a>` : `<span${col}>${k + 1}</span>`;
  }).join('');
  mostrar(`<a class="volver" href="#">${flecha}Inicio</a><h1 tabindex="-1">${nombre[0].toUpperCase()}${nombre.slice(1)} ${f.getFullYear()}</h1><p>Elegí un día para ver su Evangelio.</p>
<div class="mes"><b aria-hidden="true">D</b><b aria-hidden="true">L</b><b aria-hidden="true">M</b><b aria-hidden="true">M</b><b aria-hidden="true">J</b><b aria-hidden="true">V</b><b aria-hidden="true">S</b>${dias}</div>
<div class="dos">${otro(meses[i - 1], 'Mes anterior')}${otro(meses[i + 1], 'Mes siguiente')}</div>`, 'sinmapa', 'Calendario');
}
function unDia(iso) {
  if (!D.lecturas[iso]) return calendario();
  const i = DIAS.indexOf(iso), fecha = fechaDe(iso).toLocaleDateString('es-AR', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' });
  const otro = (d, s) => d ? `<a class="b" href="#dia/${d}">${s}</a>` : '<span class="b" aria-disabled="true"></span>';
  mostrar(`<a class="volver" href="#calendario/${iso.slice(0, 7)}">${flecha}Calendario</a><p class="s">Evangelio del ${fecha}</p>${evangelio(iso)}
<div class="dos">${otro(DIAS[i - 1], 'Día anterior')}${otro(DIAS[i + 1], 'Día siguiente')}</div>${LOCAL}`, '', `Evangelio del ${fecha}`);
  enfocar(escenaDeDia(iso).l);
}
// The books outside the Gospels, grouped as in El Libro del Pueblo de Dios: [title, first book, last book].
const GRUPOS = [['Hechos, cartas y Apocalipsis', 'Hch', 'Ap'], ['Génesis a Deuteronomio', 'Gn', 'Dt'], ['Josué a Reyes', 'Jos', '2Re'], ['Profetas: Isaías a Malaquías', 'Is', 'Mal'], ['Salmos, Job, Rut, Daniel, Crónicas y otros', 'Sal', '2Cr'], ['Tobías, Judit, Macabeos, Sabiduría y otros', 'EstG', 'CJr']];
function buscar(b, c) {
  c = +c;
  if (!NOMBRE[b]) b = '';
  if (b && unico(b)) c = 1;
  if (!b || !D.versiculos[b][c - 1]) c = 0;
  const n = (k, h, desde = 1) => `<div class="num">${Array.from({ length: k }, (_, i) => i + 1).filter((i) => i >= desde && h(i)).map((i) => `<a class="b" href="${h(i)}">${i}</a>`).join('')}</div>`;
  const libros = (l) => `<div class="dos">${l.map((x) => `<a class="b m" href="#buscar/${x}">${NOMBRE[x]}</a>`).join('')}</div>`;
  const grupo = ([t, x, y]) => `<details><summary>${t}</summary>${libros(LIBROS.slice(LIBROS.indexOf(x), LIBROS.indexOf(y) + 1))}</details>`;
  const cuerpo = !b ? `<h1 tabindex="-1">¿Qué estás leyendo?</h1><p>Elegí el libro.</p><h2>Evangelios</h2>${libros(EVANGELIOS)}<h2>Resto del Nuevo Testamento</h2>${grupo(GRUPOS[0])}<h2>Antiguo Testamento</h2>${GRUPOS.slice(1).map(grupo).join('')}`
    : !c ? `<h1 tabindex="-1">${NOMBRE[b]}</h1><p>Elegí el ${b === 'Sal' ? 'salmo' : 'capítulo'}.</p>${n(D.versiculos[b].length, (i) => D.versiculos[b][i - 1] && `#buscar/${b}/${i}`)}${NOMBRE[`${b}G`] ? `<p><a href="#buscar/${b}G">Partes que están solo en griego</a></p>` : ''}`
      : `<h1 tabindex="-1">${unico(b) ? NOMBRE[b] : cita(b, c)}</h1><p>Elegí el versículo.</p>${n(D.versiculos[b][c - 1], (i) => `#leer/${b}.${c}.${i}`, primero(b, c))}`;
  mostrar(`<a class="volver" href="${!b ? '#' : !c || unico(b) ? '#buscar' : `#buscar/${b}`}">${flecha}${!b ? 'Inicio' : !c || unico(b) ? 'Libros' : NOMBRE[b]}</a>${cuerpo}`, 'sinmapa', 'Buscar');
}
function lectura(r) {
  const m = (r || '').match(/^(\w+)\.(\d+)\.(\d+)$/);
  if (!m || !hay(m[1], +m[2], +m[3])) return buscar();
  const b = m[1], c = +m[2], v = +m[3], e = escenaDe(b, c, v), L = D.lugares[e.l], t = viajeDe(e), an = ESC[e.i - 1], si = ESC[e.i + 1];
  guardar('ultimo', `${b}.${c}.${v}`);
  const dia = [diaVisto, hoyISO()].find((d) => { const p = D.lecturas[d] && deRef(D.lecturas[d]); return p && p.b === b && p.c === c && p.v === v; }), vn = dia && enNoticias(dia);
  const men = menciones(e), nav = (x, s) => x ? `<a class="b" href="${enlace(x)}">${s}</a>` : '<span class="b" aria-disabled="true"></span>';
  const donde = L ? `<h2>${esc(L.n)}</h2>${L.txt ? `<p>${esc(L.txt)}</p>` : ''}<p><b>Hoy:</b> ${esc(L.hoy)}.</p>${L.ll ? '' : '<div class="cert d"><i></i><span>No lo marco en el mapa porque no se sabe dónde quedaba.</span></div>'}
${e.l === 'cam' ? '' : `<div class="acciones"><a href="#lugar/${e.l}">Más sobre este lugar</a></div>`}`
    : '<div class="cert x"><i></i><span>Este pasaje no pasa en un lugar concreto.</span></div>';
  mostrar(`<p class="s">${cita(b, c, v)}</p><h1 tabindex="-1">${esc(e.t)}</h1>
<a class="b" href="${vn || enTexto(b, c, v)}" target="_blank" rel="noopener">${vn ? 'Leer en Vatican News' : `Leer ${cita(b, c, v)} en vatican.va`}</a>
${donde}
${t ? `<a class="b r" href="#viaje/${t.id}">Ver el viaje</a>` : ''}
${men.length ? `<p><b>${L ? 'También se nombra' : 'Se nombra'}:</b> ${men.slice(0, 12).map(nombrado).join('; ')}${men.length > 12 ? `; y ${men.length - 12} más` : ''}.</p>` : ''}
${otros(e)}
<div class="dos">${nav(an, 'Pasaje anterior')}${nav(si, 'Pasaje siguiente')}</div>
${si ? `<p class="s">Sigue: ${esc(si.t)} (${cita(si.b, si.c, si.v)})</p>` : ''}
${L ? `<p class="s"><b>¿Qué tan seguro es?</b> ${CERT[e.cert]} ${SEG[L.s]}${L.nota && EVANGELIOS.includes(e.b) ? ` ${esc(L.nota)}` : ''}</p>` : ''}
<div class="acciones"><a href="#buscar/${b}/${c}">Elegir otro versículo</a>${L && L.ll && L.t !== 'r' && L.s !== 'm' ? `<a href="https://www.google.com/maps/search/?api=1&query=${L.ll[1]},${L.ll[0]}" target="_blank" rel="noopener">Ver en Google Maps</a>` : ''}<button data-compartir="${esc(`${e.t} (${cita(b, c, v)})`)}">Compartir</button></div>`, '', e.t);
  enfocar(e.l);
}
const nombrado = (n) => idDe(n) ? `<a href="#lugar/${idDe(n)}">${esc(n)}</a>` : esc(n);
const CLAVES = Object.fromEntries(LISTA.map((i) => [i, [D.lugares[i].n, ...D.lugares[i].o, ...(D.lugares[i].k || [])].map(plano)]));
// Bibles spell the same name in several ways (Jesbón, Hesbón, Heshbon): letters that sound alike count as one.
const suena = (s) => s.replace(/[^a-z]/g, '').replace(/ch|sh/g, 's').replace(/qu|[kq]/g, 'c').replace(/c(?=[ei])|z/g, 's').replace(/^[hj]|h/g, '').replace(/j|g(?=[ei])/g, '').replace(/v/g, 'b').replace(/y/g, 'i').replace(/ph/g, 'f').replace(/(.)\1+/g, '$1');
function difiere(a, b) {
  let f = Array.from({ length: b.length + 1 }, (_, j) => j);
  for (let i = 1; i <= a.length; i++) { const g = [i]; for (let j = 1; j <= b.length; j++) g[j] = Math.min(f[j] + 1, g[j - 1] + 1, f[j - 1] + (a[i - 1] !== b[j - 1])); f = g; }
  return f[b.length];
}
function parecidos(x) {
  const s = suena(x);
  return LISTA.map((i) => [i, Math.min(...CLAVES[i].map((n) => { const m = suena(n); return m === s ? 0 : Math.min(difiere(m, s) / Math.max(m.length, s.length, 1), difiere(n, x) / Math.max(n.length, x.length)); }))])
    .filter((p) => p[1] <= .34).sort((a, b) => a[1] - b[1] || (D.lugares[b[0]].q || 0) - (D.lugares[a[0]].q || 0)).slice(0, 8).map((p) => p[0]);
}
// What people type besides the bare name: "el mar muerto", "Galilea.", "donde nació Jesús", "moisés".
const limpio = (s) => plano(s).replace(/[^a-z0-9ñ ,:-]/g, ' ').replace(/\s+/g, ' ').trim().replace(/^(el|la|los|las) (?=.)/, '');
const VACIAS = new Set('el la los las lo un una de del en con por para que y a al se su es fue donde quien cual como cuando esta estaba queda quedaba lugar pueblo ciudad san santo santa'.split(' '));
// Verb endings are dropped so "nació" also finds "nace".
const raiz = (p) => p.replace(/(io|ieron|aron)$/, '');
// Well-known events, in the words people use for them rather than the place's own description.
const TEMAS = { bel: 'nace nacimiento nino jesus pesebre navidad reyes magos pastores', jordan: 'bautismo bautizo bautizaron bautiza jesus juan bautista', golg: 'muere muerte murio crucifixion crucificado crucificaron cruz calvario via crucis entierro tumba sepultura resurreccion resucito pascua jesus', cen: 'ultima cena eucaristia lavatorio pies pentecostes espiritu santo jesus', naz: 'anunciacion angel gabriel virgen maria infancia sagrada familia jose casa', ain: 'visitacion visita maria isabel zacarias nacimiento juan bautista', ararat: 'arca noe diluvio', tabor: 'transfiguracion', get: 'agonia oracion huerto arresto judas beso jesus', cana: 'bodas boda agua vino primer milagro', sinai: 'diez mandamientos moises zarza', marrojo: 'cruce moises exodo', betania: 'lazaro resurreccion marta maria', olivos: 'ascension padre nuestro jesus', damasco: 'conversion pablo saulo', bien: 'bienaventuranzas sermon montana montaña', tabgha: 'multiplicacion panes peces', desierto: 'tentaciones cuarenta dias demonio jesus', gab: 'pilato juicio condena jesus', ela: 'david goliat', egi: 'huida sagrada familia jose faraon plagas', patmos: 'apocalipsis juan' };
const TEXTOS = Object.fromEntries(LISTA.map((i) => { const l = D.lugares[i]; return [i, ` ${plano(`${l.n} ${l.o.join(' ')} ${l.txt} ${l.hoy} ${TEMAS[i] || ''}`).replace(/[^a-zñ0-9]+/g, ' ')} `]; }));
function porPalabras(x) {
  const w = x.split(/[^a-z0-9ñ]+/).filter((p) => p.length > 2 && !VACIAS.has(p)).map(raiz);
  const tema = (i) => w.every((p) => ` ${TEMAS[i] || ''}`.includes(` ${p}`));
  return w.length ? LISTA.filter((i) => w.every((p) => TEXTOS[i].includes(` ${p}`))).sort((a, b) => tema(b) - tema(a) || (D.lugares[b].q || 0) - (D.lugares[a].q || 0)) : [];
}
// "Lucas 15", "Juan 4, 5" or "primera carta a los corintios 13" typed in the place search leads to the passage.
// An abbreviation needs a number after it, since "sal" may be the start of a place's name.
const sinVueltas = (x) => x.replace(/^(primer[ao]?|i) /, '1 ').replace(/^(segund[ao]|ii) /, '2 ').replace(/^(tercer[ao]?|iii) /, '3 ').split(' ').filter((p) => !/^(libros?|cartas?|epistolas?|evangelio|segun|profeta|san|santiago apostol|apostoles|a|al|de|del|los|las|la|el)$/.test(p)).join(' ').replace(/^([123]) (?=[a-z])/, '$1');
const TITULOS = Object.fromEntries([...LIBROS.map((b) => [sinVueltas(limpio(NOMBRE[b])), b]), ['salmo', 'Sal'], ['cantar', 'Cant'], ['hechos', 'Hch'], ['siracida', 'Eclo'], ['qohelet', 'Ecl']]);
const SIGLAS = Object.fromEntries(LIBROS.map((b) => [plano(b), b]));
function pasaje(x) {
  const m = sinVueltas(x).match(/^(.+?)(?: (\d+)(?:[ ,:]+(\d+))?.*)?$/), B = m && (TITULOS[m[1]] || (m[2] || EVANGELIOS.includes(SIGLAS[m[1]])) && SIGLAS[m[1]]);
  if (!B) return '';
  // Other Bibles print the Greek chapters of Daniel (Susana, Bel) as Daniel 13 and 14.
  const b = B === 'Dn' && m[2] > D.versiculos.Dn.length ? 'DnG' : B, solo = unico(b), c = solo ? 1 : D.versiculos[b][m[2] - 1] ? +m[2] : 0, n = +(solo ? m[3] || m[2] : m[3]), v = c && hay(b, c, n) ? n : 0;
  return `<a class="fila" href="#${v ? `leer/${b}.${c}.${v}` : `buscar/${b}${c ? `/${c}` : ''}`}"><span><strong>${c && !(solo && !v) ? cita(b, c, v) : NOMBRE[b]}</strong><span class="s">Ir al pasaje</span></span></a>`;
}
// One list for looking up a place and for choosing either end of a distance.
function listaLugares({ titulo, texto, volver, ir, sin, conPunto }) {
  let todos = false;
  mostrar(`<a class="volver" href="${volver[0]}">${flecha}${volver[1]}</a><h1 tabindex="-1">${titulo}</h1>
<label class="busca">${texto}<input id="q" type="search" autocomplete="off" autocapitalize="off" spellcheck="false" enterkeyhint="search"></label>
<p id="nada" role="status"></p><div id="lista"></div>`, 'sinmapa', titulo);
  const q = $('#q'), pone = () => {
    const x = limpio(q.value), ev = conPunto ? '' : pasaje(x), r = LISTA.filter((i) => i !== sin).map((i) => {
      const l = D.lugares[i], n = CLAVES[i];
      return [i, !x ? (l.m && !todos ? 9 : 0) : n.includes(x) ? 0 : n.some((m) => m.startsWith(x)) ? 1 : n.some((m) => m.includes(x)) ? 2 : plano(l.hoy).includes(x) ? 3 : 9];
    }).filter((p) => p[1] < 9 && (!conPunto || D.lugares[p[0]].ll)).sort((a, b) => a[1] - b[1] || (x ? (D.lugares[b[0]].q || 0) - (D.lugares[a[0]].q || 0) : 0));
    // Nothing matches as written: the places whose description has those words, then the names that sound or look closest.
    const palabras = !r.length && !ev && x.length > 2 ? porPalabras(x).filter((i) => i !== sin && (!conPunto || D.lugares[i].ll)) : [];
    r.push(...palabras.map((i) => [i]));
    const cerca = !r.length && !ev && x.length > 2 ? parecidos(x).filter((i) => i !== sin && (!conPunto || D.lugares[i].ll)) : [];
    r.push(...cerca.map((i) => [i]));
    $('#lista').innerHTML = ev + r.slice(0, x ? 60 : 2000).map(([i]) => { const l = D.lugares[i]; return `<a class="fila" href="${ir(i)}"><span><strong>${esc(l.n)}</strong><span class="s">${esc(l.o.length && x ? `${l.o.join(', ')}. ${l.hoy}` : l.hoy)}</span></span></a>`; }).join('') + (!x && !todos ? `<button class="b" id="todos">Ver todos los lugares (${LISTA.length})</button>` : '');
    if ($('#todos')) $('#todos').onclick = () => { todos = true; pone(); };
    $('#nada').textContent = ev ? 'Eso es un libro de la Biblia. Tocá para ir:' : cerca.length ? 'No encuentro ese nombre exacto. Quizás sea uno de estos:' : palabras.length ? palabras.length === 1 ? 'Quizás sea este lugar:' : 'Estos lugares tienen que ver con lo que escribiste:' : r.length ? x ? r.length === 1 ? 'Encontré 1 lugar.' : r.length > 60 ? `Encontré ${r.length} lugares. Estos son los primeros 60.` : `Encontré ${r.length} lugares.` : todos ? '' : `Estos son los ${r.length} más conocidos. Para buscar entre los ${LISTA.length}, escribí el nombre.` : 'No encuentro ese lugar. Probá con otro nombre o con menos letras.';
  };
  q.oninput = pone;
  // The keyboard takes half the screen: the box goes to the top so the results show above it.
  q.onfocus = () => setTimeout(() => { panel.scrollTop += q.closest('label').getBoundingClientRect().top - panel.getBoundingClientRect().top - 12; }, 350);
  q.onkeydown = (e) => { if (e.key === 'Enter' && q.value.trim()) { const a = $('#lista a'); if (a) location.hash = a.getAttribute('href'); } };
  pone();
}
const lugares = () => listaLugares({ titulo: 'Lugares', texto: 'Escribí el nombre, de antes o de hoy', volver: ['#', 'Inicio'], ir: (i) => `#lugar/${i}` });
// Every passage that names the place, by book.
function citas(L) {
  if (!L.c) return '';
  const f = L.c.map(([b, v]) => `<p class="cita"><b>${D.libros[b]}</b> ${v}</p>`), aviso = L.cerca ? '<p class="s">En estos pasajes tu Biblia puede traer el nombre escrito de otra manera.</p>' : '';
  if (L.m && f.length < 6) return `<h2>Dónde se nombra en la Biblia</h2>${f.join('')}${aviso}`;
  return `<details class="citas"><summary>Dónde se nombra en la Biblia (${L.q})</summary>${f.join('')}${aviso}</details>`;
}
function lugar(id) {
  if (!LISTA.includes(id)) return lugares();
  const L = D.lugares[id], es = ESC.filter((e) => e.l === id && EVANGELIOS.includes(e.b)), nombres = [L.n, ...L.o].map(plano);
  // Passages that name the place but happen elsewhere.
  const nom = es.length ? [] : Object.keys(D.menciones).filter((k) => D.menciones[k].some((n) => nombres.includes(plano(n)))).map((k) => { const m = k.match(/(\w+) (\d+):(\d+)/); return { b: m[1], c: +m[2], v: +m[3] }; }).sort((a, b) => orden(a.b, a.c, a.v) - orden(b.b, b.c, b.v));
  // The other books: what happens there, plus the passages picked for this place that the map shows somewhere else.
  const resto = ESC.filter((e) => e.l === id && !EVANGELIOS.includes(e.b)).concat((L.b || []).map(([b, c, v, t]) => ({ b, c, v, t, o: orden(b, c, v) })).filter((x) => escenaDe(x.b, x.c, x.v).l !== id)).sort((x, y) => x.o - y.o);
  const fila = (e) => `<a class="fila" href="${enlace(e)}"><span><strong>${esc(e.t || escenaDe(e.b, e.c, e.v).t)}</strong><span class="s">${cita(e.b, e.c, e.v)}</span></span></a>`;
  const lista = (t, l) => { const k = l.length === 5 ? 5 : 4, mas = l.slice(k); return l.length ? `<h2>${t}</h2><div>${l.slice(0, k).map(fila).join('')}${mas.length ? `<details><summary>Ver ${mas.length} más</summary>${mas.map(fila).join('')}</details>` : ''}</div>` : ''; };
  mostrar(`<h1 tabindex="-1">${esc(L.n)}</h1>${L.o.length ? `<p class="s">También: ${esc(L.o.join(', '))}</p>` : ''}
<p>${esc(L.txt)}</p><p><b>Hoy:</b> ${esc(L.hoy)}.</p>
${L.s === 's' ? '' : `<div class="cert d"><i></i><span>${L.ll ? SEG[L.s] : 'No lo marco en el mapa porque no se sabe dónde quedaba.'}</span></div>`}${L.nota ? `<p class="s">${esc(L.nota)}</p>` : ''}
<div class="dos"><button class="b guarda" id="fav"></button>${L.ll ? `<a class="b" href="#distancia/${id}">Medir distancia</a>` : '<a class="b" href="#lugares">Buscar otro</a>'}</div>
<p class="s" id="favdice" role="status"></p>
${es.length ? lista('Qué pasa en este lugar, en los Evangelios', es) : lista('Dónde lo nombran los Evangelios', nom)}
${lista(es.length || nom.length ? 'En otros libros de la Biblia' : 'Qué pasa en este lugar', resto)}
${citas(L)}
<div class="acciones"><a href="#lugares">Buscar otro lugar</a>${L.ll && L.t !== 'r' && L.s !== 'm' ? `<a href="https://www.google.com/maps/search/?api=1&query=${L.ll[1]},${L.ll[0]}" target="_blank" rel="noopener">Ver en Google Maps</a>` : ''}<button data-compartir="${esc(L.n)}">Compartir</button></div>`, '', L.n);
  const fav = $('#fav'), pone = (si) => { fav.setAttribute('aria-pressed', si); fav.innerHTML = `<svg aria-hidden="true" viewBox="0 0 24 24"><polygon points="${estrella(12, 12.6, 10.5)}"/></svg>${si ? 'Guardado' : 'Guardar'}`; };
  pone(misLugares().includes(id));
  fav.onclick = () => {
    const antes = misLugares().includes(id), si = cambiarGuardado(id);
    pone(si); pintar();
    $('#favdice').innerHTML = si === antes ? 'Este navegador no permite guardar lugares.' : si ? 'Lo guardé en <a href="#mis">Mis lugares</a>.' : 'Lo saqué de Mis lugares.';
  };
  enfocar(id);
}
function mis() {
  const l = misLugares();
  mostrar(`${l.length ? '' : `<a class="volver" href="#">${flecha}Inicio</a>`}<h1 tabindex="-1">Mis lugares</h1>${l.length ? `<div>${l.map((i) => `<a class="fila" href="#lugar/${i}"><span><strong>${esc(D.lugares[i].n)}</strong><span class="s">${esc(D.lugares[i].hoy)}</span></span></a>`).join('')}</div>
<p class="s">Para sacar un lugar, abrilo y tocá “Guardado”. La lista queda solo en este teléfono o computadora.</p>`
    : '<p>Todavía no guardaste ningún lugar.</p><p>Abrí un lugar y tocá “Guardar”. Después lo encontrás acá, y en el mapa aparece con una estrella.</p>'}
<a class="b" href="#lugares">Buscar un lugar</a>`, l.length ? '' : 'sinmapa', 'Mis lugares');
  if (!l.length) return;
  const P = l.map((i) => D.lugares[i]).filter((p) => p.ll);
  foco = null; ruta = null;
  if (P.length < 2) return enfocar(P.length ? D.lugares[l[0]].ll ? l[0] : l.find((i) => D.lugares[i].ll) : '');
  encuadrar(P.map((p) => [p.x, p.y]));
}
function distancia(a, b) {
  if (!LISTA.includes(a) || !D.lugares[a].ll) return listaLugares({ titulo: '¿Desde dónde?', texto: 'Escribí el primer lugar', volver: ['#', 'Inicio'], ir: (i) => `#distancia/${i}`, conPunto: true });
  const A = D.lugares[a], B = D.lugares[b];
  if (!LISTA.includes(b) || !D.lugares[b].ll || a === b) return listaLugares({ titulo: '¿Hasta dónde?', texto: `Primer lugar: ${esc(A.n)}. Escribí el segundo`, volver: ['#distancia', 'Cambiar el primer lugar'], ir: (i) => `#distancia/${a}/${i}`, sin: a, conPunto: true });
  const km = recta(A.ll, B.ll), cam = D.km[`${a}-${b}`] || D.km[`${b}-${a}`], lejos = afuera(A) || afuera(B), centro = [a, b].filter(extenso), dudoso = [A, B].filter((l) => l.s === 'm' || l.s === 'd');
  const largo = (k) => k < 1 ? `${Math.max(50, Math.round(k * 20) * 50)} m` : k < 3 ? `${k.toFixed(1).replace('.', ',')} km` : `${redondo(Math.round(k)).toLocaleString('es-AR')} km`;
  // Without a recorded road, a walk is taken as a third longer than the straight line.
  const pie = cam || km * 1.35, corto = km < 3, mide = !lejos && !centro.length;
  const t = D.viajes.find((x) => { const p = x.v[0].p; return (p[0] === a && p.at(-1) === b) || (p[0] === b && p.at(-1) === a); });
  mostrar(`<p class="s">Distancia entre</p><h1 tabindex="-1">${esc(A.n)} y ${esc(B.n)}</h1>
<div class="lugar"><strong>${largo(km)}</strong>en línea recta</div>
${mide ? `${cam ? `<div class="lugar"><strong>Unos ${largo(cam)}</strong>por los caminos de entonces</div>` : ''}
${corto ? `<p>A pie se tarda unos ${Math.max(5, Math.round(pie / 4.6 * 12) * 5)} minutos.</p>` : `<div class="tres"><div><b>${tiempo(pie, A_PIE)}</b>a pie</div><div><b>${tiempo(pie, A_PIE)}</b>con burro</div><div><b>${tiempo(pie, EN_CARRO)}</b>en carro</div></div>`}` : ''}
${centro.length ? `<p class="s">Las zonas grandes se miden desde el centro: ${esc(centro.map((i) => D.lugares[i].n).join('; '))}.</p>` : ''}
${dudoso.length ? `<p class="s">No se sabe con seguridad el punto exacto de: ${esc(dudoso.map((l) => l.n).join('; '))}. La distancia puede cambiar.</p>` : ''}
${mide && !corto ? `<p class="s">${cam ? 'La distancia por camino es aproximada y sigue rutas romanas.' : 'No tengo un camino romano entre estos lugares. El tiempo es una estimación.'} Tiempos calculados a unos ${A_PIE} km por día a pie y ${EN_CARRO} en carro.</p>` : ''}
${lejos ? '<p class="s">Para viajes tan largos muestro solo la línea recta. Muchas veces había que ir en barco.</p>' : ''}
${t ? `<a class="b r" href="#viaje/${t.id}">Ver el viaje</a>` : ''}
<div class="dos"><a class="b" href="#lugar/${a}">${esc(A.n)}</a><a class="b" href="#lugar/${b}">${esc(B.n)}</a></div>
<a class="b" href="#distancia/${a}">Cambiar el segundo lugar</a>
<div class="acciones"><a href="#distancia">Medir otra distancia</a><button data-compartir="${esc(`${A.n} y ${B.n}: ${largo(km)} en línea recta`)}">Compartir</button></div>`, '', `${A.n} y ${B.n}`);
  foco = null; ruta = { pts: [[A.x, A.y], [B.x, B.y]], paradas: [[A.n, A.x, A.y], [B.n, B.x, B.y]], recta: true };
  encuadrar(ruta.pts);
}
// The same event in other Gospels. Each keeps the place its own text gives.
const filaEvangelio = (x) => `<a class="fila" href="${enlace(x)}"><span><strong>${NOMBRE[x.b]} ${x.c}, ${x.v}</strong><span class="s">${esc(x.t)}. ${x.l === 'cam' ? 'En el camino' : x.l ? `${{ I: 'Se deduce: ', T: 'Según la tradición: ' }[x.cert] || ''}${esc(D.lugares[x.l].n)}` : 'No dice dónde'}</span></span></a>`;
function otros(e) {
  const G = D.paralelos.map((g, n) => [...g, n]).filter((g) => g[0].includes(e.i)), F = [...new Set(G.flatMap((g) => g[0]))].map((i) => ESC[i]).filter((x) => x.b !== e.b).sort((a, b) => a.o - b.o);
  if (!F.length) return '';
  const fila = (g) => `<p>${esc(g[1])}${g[2] ? ` <a href="#comparar/${g[3]}">Comparar en el mapa</a>` : ''}</p>`;
  return `<h2>En los otros Evangelios</h2>${G.filter((g) => g[1]).map((g) => (G.length > 1 && g[2] ? fila([g[0], `${g[2]}: ${g[1][0].toLowerCase() === 'e' ? g[1][0].toLowerCase() + g[1].slice(1) : g[1]}`, g[2], g[3]]) : fila(g))).join('')}<div>${F.map(filaEvangelio).join('')}</div>`;
}
function comparar(n) {
  const g = D.paralelos[n];
  if (!g || !g[2]) {
    mostrar(`<a class="volver" href="#">${flecha}Inicio</a><h1 tabindex="-1">Comparar los Evangelios</h1>
<p>Los cuatro cuentan la misma historia, pero cada uno la ordena a su manera. A veces cambia el lugar o el momento, y a veces uno no dice dónde fue.</p>
<p>El mapa sigue siempre al Evangelio que estás leyendo. Cuando el lugar no está en el texto, dice “Se deduce” o “Según la tradición”. Acá podés ver las diferencias más importantes.</p>
<div>${D.paralelos.map((x, i) => x[2] ? `<a class="fila" href="#comparar/${i}"><span><strong>${esc(x[2])}</strong><span class="s">${[...new Set(x[0].map((j) => NOMBRE[ESC[j].b]))].join(', ')}</span></span></a>` : '').join('')}</div>`, 'sinmapa', 'Comparar los Evangelios');
    return;
  }
  const F = g[0].map((i) => ESC[i]), L = [...new Set(F.map((x) => x.l).filter((l) => l && l !== 'cam'))];
  mostrar(`<h1 tabindex="-1">${esc(g[2])}</h1><p>${esc(g[1])}</p><div>${F.map(filaEvangelio).join('')}</div>
<div class="acciones"><a href="#comparar">Ver otras diferencias</a><button data-compartir="${esc(`${g[2]}: comparar los Evangelios`)}">Compartir</button></div>`, '', g[2]);
  if (L.length < 2) return enfocar(L[0]);
  const P = L.map((l) => D.lugares[l]);
  foco = null; ruta = { pts: P.map((p) => [p.x, p.y]), paradas: P.map((p) => [p.n, p.x, p.y]), recta: true, puntos: true };
  encuadrar(ruta.pts);
}
function viajes() {
  mostrar(`<a class="volver" href="#">${flecha}Inicio</a><h1 tabindex="-1">Viajes</h1><div>${D.viajes.map((t) => `<a class="fila" href="#viaje/${t.id}"><span><strong>${esc(t.t)}</strong><span class="s">${esc(larga(t.ref))}</span></span><b>${t.id === 'emaus' ? 'Dudoso' : `${redondo(t.v[0].km)} km`}</b></a>`).join('')}</div>`, 'sinmapa', 'Viajes');
}
const redondo = (k) => k < 50 ? k : Math.round(k / 5) * 5;
const A_PIE = 30, EN_CARRO = 22; // km por día
function tiempo(km, dia) {
  const d = km / dia;
  if (d > 1.35) return `${Math.ceil(d)} días`;
  const h = Math.max(1, Math.round(km / (dia / 6.5)));
  return h === 1 ? '1 hora' : `${h} horas`;
}
const CONOCIDOS = [...D.pueblos, ...['naz', 'bel', 'jer', 'caf', 'jerico', 'sicar', 'cana', 'naim', 'efr', 'betania', 'ces'].map((i) => [D.lugares[i].n, D.lugares[i].x, D.lugares[i].y])].filter((p) => p[0] !== 'Siquem');
function viaje(id) {
  const t = D.viajes.find((x) => x.id === id);
  if (!t) return viajes();
  let v = t.v[0], u = 0, on = false;
  mostrar(`<p class="s">${esc(larga(t.ref))}</p><h1 tabindex="-1">${esc(t.t)}</h1><p>${esc(t.txt)}</p>
${t.v.length > 1 ? `<div class="par" id="var">${t.v.map((x, i) => `<button data-i="${i}">${esc(x.n)}</button>`).join('')}</div>` : ''}
<div class="play"><button id="play"></button><div><strong id="dia"></strong><span class="s" id="km"></span></div></div>
<svg class="perfil" id="perfil" role="img" aria-label="Subidas y bajadas del camino" viewBox="0 0 350 66" preserveAspectRatio="none"></svg>
<input type="range" id="av" min="0" max="1" step="0.005" value="0" aria-label="Avanzar en el viaje">
<div class="tres"><div><b id="pie"></b>a pie</div><div><b id="burro"></b>con burro</div><div><b id="carro"></b>en carro</div></div>
<p class="s">${esc(t.nota)}</p><p class="s">Distancias aproximadas por caminos romanos. Tiempos calculados a unos ${A_PIE} km por día a pie y ${EN_CARRO} en carro.</p>
<a class="b" href="#leer/${t.sc[0].replace(/[ :]/g, '.')}">Ver el pasaje</a>
<div class="acciones"><a href="#viajes">Todos los viajes</a><button data-compartir="${esc(`${t.t} (${larga(t.ref)})`)}">Compartir</button></div>`, '', t.t);
  const paradas = () => v.p.map((k) => D.lugares[k] ? [D.lugares[k].n, D.lugares[k].x, D.lugares[k].y] : D.pueblos.find((p) => p[0] === k));
  const pinta = () => {
    const n = v.pts.length - 1, f = u * n, i = Math.min(n - 1, Math.floor(f)), g = f - i, mez = (a, b) => a + (b - a) * g;
    const pos = [mez(v.pts[i][0], v.pts[i + 1][0]), mez(v.pts[i][1], v.pts[i + 1][1])], h = Math.round(mez(v.h[i], v.h[i + 1]) / 10) * 10;
    ruta.hecho = [...v.pts.slice(0, i + 1), pos]; pintar();
    const [px, py] = pantalla(...pos);
    $('#ruta').insertAdjacentHTML('beforeend', `<circle cx="${px}" cy="${py}" r="10" fill="#fff" stroke="#8C2F20" stroke-width="5"/>`);
    const cerca = CONOCIDOS.map((p) => [Math.hypot(p[1] - pos[0], p[2] - pos[1]), p[0]]).sort((a, b) => a[0] - b[0])[0], P = paradas();
    const lugar = cerca[0] < 25 ? `cerca de ${cerca[1]}` : 'en camino', largo = v.km > A_PIE;
    $('#dia').textContent = u <= 0 ? `Salida: ${P[0][0]}` : u >= 1 ? `Llegada: ${P.at(-1)[0]}` : largo ? `Día ${Math.floor(v.km * u / A_PIE) + 1}, ${lugar}` : lugar[0].toUpperCase() + lugar.slice(1);
    $('#km').textContent = `${Math.round(redondo(v.km) * u)} de ${redondo(v.km)} km, ${h < 0 ? `${-h} m bajo el nivel del mar` : `a ${h} m de altura`}`;
    const lo = Math.min(...v.h), hi = Math.max(...v.h, lo + 300), y = (q) => 62 - (q - lo) / (hi - lo) * 54;
    $('#perfil').innerHTML = `<path d="M0 66${v.h.map((q, j) => `L${(j / n * 350).toFixed(1)} ${y(q).toFixed(1)}`).join('')}L350 66Z" fill="#EACDA0"/><path d="M${2 + u * 346} 0V66" stroke="#8C2F20" stroke-width="3" vector-effect="non-scaling-stroke"/>`;
    $('#av').value = u;
    const b = $('#play'), et = on ? 'Pausar' : 'Reproducir el viaje';
    if (b.getAttribute('aria-label') !== et) { b.setAttribute('aria-label', et); b.innerHTML = `<svg aria-hidden="true" viewBox="0 0 24 24"><path d="${on ? 'M6 4h4v16H6zM14 4h4v16h-4z' : 'M7 4l13 8-13 8z'}"/></svg>`; }
  };
  const elegir = (i) => {
    v = t.v[i]; u = 0; on = false; foco = null; ruta = { pts: v.pts, paradas: paradas() };
    document.querySelectorAll('#var button').forEach((b) => b.setAttribute('aria-pressed', +b.dataset.i === i));
    $('#pie').textContent = $('#burro').textContent = tiempo(v.km, A_PIE); $('#carro').textContent = tiempo(v.km, EN_CARRO);
    pinta(); encuadrar(v.pts);
  };
  ruta = { pts: v.pts, paradas: paradas() }; elegir(0);
  if ($('#var')) $('#var').onclick = (e) => { if (e.target.dataset.i) { cancelAnimationFrame(reloj); elegir(+e.target.dataset.i); } };
  $('#av').oninput = (e) => { on = false; cancelAnimationFrame(reloj); u = +e.target.value; pinta(); };
  $('#play').onclick = () => {
    cancelAnimationFrame(reloj); on = !on;
    if (!on) return pinta();
    if (quieto.matches) { on = false; u = 1; return pinta(); }
    if (u >= 1) u = 0;
    let t0 = performance.now();
    const paso = (x) => {
      u = Math.min(1, u + Math.max(0, x - t0) / 10000); t0 = x;
      if (u >= 1) on = false;
      pinta();
      if (on) reloj = requestAnimationFrame(paso);
    };
    reloj = requestAnimationFrame(paso); pinta();
  };
}
function acerca() {
  const ult = Object.keys(D.lecturas).sort().at(-1).split('-');
  mostrar(`<a class="volver" href="#">${flecha}Inicio</a><h1 tabindex="-1">Acerca de este mapa</h1>
<p>Muestra dónde pasa cada pasaje de la Biblia, del Génesis al Apocalipsis. Sirve para seguir la lectura con tu Biblia al lado.</p>
<p>La mayoría de los versículos no nombra un lugar. En esos casos, el lugar se deduce del relato o viene de la tradición, y la página lo aclara.</p>
<p>Los mensajes de los profetas muestran el lugar al que se dirigen, y las cartas, la ciudad o la región que las recibe. Muchos salmos y proverbios no pasan en ningún lugar.</p>
<p>Cuando dos Evangelios cuentan el mismo hecho en lugares distintos, el mapa respeta a cada uno. Las diferencias están en <a href="#comparar">Comparar los Evangelios</a>.</p>
<p>Hay ${LISTA.length} lugares. Los libros, los capítulos y los versículos siguen los números de El Libro del Pueblo de Dios. En otras Biblias pueden variar un poco, sobre todo en los Salmos.</p>
<p>Los caminos siguen la red de rutas romanas. En algunos tramos el trazado es una suposición, y ningún Evangelio describe el camino exacto.</p>
<p>Las distancias son aproximadas, sobre todo cuando no se sabe bien dónde quedaba un lugar. Los tiempos no cuentan descansos ni desvíos.</p>
<p>El Evangelio del día sigue el calendario litúrgico de la Argentina, así que puede variar en otros países. Está cargado hasta el ${+ult[2]}/${+ult[1]}/${ult[0]}.</p>
${eligeLetra()}
<p>${AUTORIA} Si lo mostrás en otro lado, contá quién lo hizo y poné el enlace.</p>
<p class="s">Licencias: el código es MIT; los textos y dibujos propios, <a href="https://creativecommons.org/licenses/by/4.0/deed.es" target="_blank" rel="noopener">CC BY 4.0</a>. Los datos de las fuentes conservan las suyas.</p>
<p class="s">Fuentes: lugares de OpenBible.info (CC BY 4.0), con datos de OpenStreetMap (ODbL). Caminos de Itiner-e (CC BY 4.0), simplificados. Costas de Natural Earth. Relieve de Terrain Tiles de Mapzen, con datos SRTM y otros. Lecturas del calendario litúrgico de la Conferencia Episcopal Argentina. Letra Alegreya Sans (OFL).</p>`, 'sinmapa', 'Acerca');
}
document.addEventListener('click', async (e) => {
  const b = e.target.closest('[data-compartir]');
  if (!b) return;
  const d = { title: 'Mapa de la Biblia', text: b.dataset.compartir, url: location.href };
  try {
    if (navigator.share) await navigator.share(d);
    else { await navigator.clipboard.writeText(`${d.text}\n${d.url}`); b.textContent = 'Enlace copiado'; }
  } catch (x) { if (x.name !== 'AbortError') b.textContent = 'No se pudo compartir'; }
});
// The browser would otherwise put back an old scroll position under a new screen.
history.scrollRestoration = 'manual';
let primera = true;
// The map's arrow returns to the screen the person came from. Verses read one after another count as a single step.
// Each history entry carries its position, so the phone's own back gesture and the arrow stay in agreement.
let pasos = [], aqui = 0;
try { pasos = JSON.parse(sessionStorage.getItem('pasos')) || []; } catch { /* sin memoria */ }
function anotar() {
  const q = $('#q');
  if (!primera && pasos[aqui]) Object.assign(pasos[aqui], { y: panel.scrollTop, q: q ? q.value : '', t: !!q && !q.value && !$('#todos') });
  const i = history.state && history.state.i, h = location.hash.slice(1), vuelve = i != null && pasos[i] && pasos[i].h === h;
  if (i == null) { aqui = primera ? 0 : aqui + 1; pasos.length = aqui; history.replaceState({ i: aqui }, ''); } else aqui = i;
  if (!vuelve) pasos[aqui] = { h };
  try { sessionStorage.setItem('pasos', JSON.stringify(pasos)); } catch { /* sin memoria */ }
  return vuelve ? pasos[aqui] : null;
}
$('#volver').addEventListener('click', (e) => {
  const lee = (j) => pasos[j] && pasos[j].h.startsWith('leer/');
  let j = aqui - 1;
  if (lee(aqui)) while (lee(j)) j--;
  if (pasos[j]) { e.preventDefault(); history.go(j - aqui); }
});
function ir() {
  const antes = anotar();
  const [p, a, b] = location.hash.slice(1).split('/');
  ({ calendario: () => calendario(a), dia: () => unDia(a), buscar: () => buscar(a, b), leer: () => lectura(a), viajes, viaje: () => viaje(a), comparar: () => comparar(a), lugares, lugar: () => lugar(a), mis, distancia: () => distancia(a, b), acerca }[p] || inicio)();
  if (antes) {
    const q = $('#q');
    if (q && antes.q) { q.value = antes.q; q.oninput(); } else if (q && antes.t && $('#todos')) $('#todos').click();
    panel.scrollTop = antes.y || 0;
  }
  if (!primera) $('#panel h1').focus({ preventScroll: true });
  primera = false;
}
addEventListener('hashchange', ir);
ponerLetra(letra()); ponerEpoca('entonces'); ir();
// Phones keep an installed app open for days: loading it again after an hour away brings new versions and the new day's Gospel.
let dia = hoyISO(), ido = Date.now();
document.addEventListener('visibilitychange', () => {
  if (document.hidden) { ido = Date.now(); return; }
  if (navigator.onLine && Date.now() - ido > 36e5) return location.reload();
  if (dia !== hoyISO()) { dia = hoyISO(); if (!location.hash.slice(1)) ir(); }
});
if ('serviceWorker' in navigator && location.protocol.startsWith('http')) navigator.serviceWorker.register('sw.js').catch(() => {});
