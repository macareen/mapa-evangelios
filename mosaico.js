// The map under the labels, drawn on a canvas as a mosaic. Tiles keep about the same size on screen at every zoom.
// A picture somewhat larger than the view is kept, and dragging only slides it; a full drawing happens when the
// view leaves that picture or the zoom settles, which keeps old phones smooth.
const TONOS = {
  entonces: { tierra: 'tierra.webp', mundo: 'tierra-mundo.webp', junta: '#D9CDAA', costa: '#96432F', mar: '#23627F', orilla: '#5F9FB0', borde: '#C9C2AA', blanco: '#F6F1E2', rio: '#2A6E8C', camino: '#8A4B2A' },
  hoy: { tierra: 'tierra-hoy.webp', mundo: 'tierra-mundo-hoy.webp', junta: '#DDDED3', costa: '#6F8791', mar: '#4C8FA8', orilla: '#8FC0CE', borde: '#C6CFCB', blanco: '#F7F8F4', rio: '#4C8FA8' },
};
function crearMosaico(lienzo, D, avisar) {
  const W = D.w, H = D.h, [X, Y, A, B] = D.mundo, MARGEN = .3, T = 384, img = {};
  for (const n of ['teselas.webp', ...Object.values(TONOS).flatMap((t) => [t.tierra, t.mundo])]) { const i = new Image(); i.onload = () => { img[n] = i; avisar(); }; i.src = n; }
  // The wide outlines have few points, so their corners are rounded to look like a coast when seen close.
  const trazo = (d, suave) => {
    const p = new Path2D();
    for (const s of d.split('M').slice(1)) {
      const z = s.endsWith('Z'), P = s.replace('Z', '').split('L').map((a) => a.trim().split(' ').map(Number)), n = P.length;
      const medio = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
      if (!suave || n < 4) { P.forEach((q, i) => i ? p.lineTo(...q) : p.moveTo(...q)); if (z) p.closePath(); continue; }
      if (z) { p.moveTo(...medio(P[n - 1], P[0])); P.forEach((q, i) => p.quadraticCurveTo(...q, ...medio(q, P[(i + 1) % n]))); p.closePath(); }
      else { p.moveTo(...P[0]); for (let i = 1; i < n - 1; i++) p.quadraticCurveTo(...P[i], ...medio(P[i], P[i + 1])); p.lineTo(...P[n - 1]); }
    }
    return p;
  };
  // The outer frame of the sea is a plain rectangle written with H and V.
  const capa = (v, suave) => {
    const m = v.sea.match(/^M(\S+) (\S+?)H(\S+?)V(\S+?)H\S+?Z/), [x0, y0, x1, y1] = m.slice(1).map(Number), mar = new Path2D();
    mar.rect(x0, y0, x1 - x0, y1 - y0); mar.addPath(trazo(v.sea.slice(m[0].length), suave));
    return { mar, lagos: trazo(v.lak, suave), rio: trazo(v.rio, suave) };
  };
  const cerca = capa(LINEAS.near), lejos = capa(LINEAS.far, 1), caminos = new Path2D(D.caminos);
  const c = lienzo.getContext('2d', { alpha: false });
  let hecho = null, reloj = 0;
  function dibujar(cam, w, h, epoca) {
    const t = TONOS[epoca], dpr = Math.min(2, devicePixelRatio || 1), z = cam.k, bw = Math.ceil(w * (1 + 2 * MARGEN)), bh = Math.ceil(h * (1 + 2 * MARGEN));
    if (lienzo.width !== Math.round(bw * dpr) || lienzo.height !== Math.round(bh * dpr)) { lienzo.width = Math.round(bw * dpr); lienzo.height = Math.round(bh * dpr); lienzo.style.width = bw + 'px'; lienzo.style.height = bh + 'px'; }
    const tx = bw / 2 - cam.x * z, ty = bh / 2 - cam.y * z, s = z / 2 ** Math.round(Math.log2(z)) * .82;
    const plano = () => c.setTransform(dpr, 0, 0, dpr, 0, 0), mundo = () => c.setTransform(dpr * z, 0, 0, dpr * z, dpr * tx, dpr * ty);
    let trama = null;
    if (img['teselas.webp']) { trama = c.createPattern(img['teselas.webp'], 'repeat'); const f = T * s, g = s * T / img['teselas.webp'].width; trama.setTransform(new DOMMatrix([g, 0, 0, g, tx % f, ty % f])); }
    const teselas = (op) => { if (!trama) return; plano(); c.globalAlpha = op; c.fillStyle = trama; c.fillRect(0, 0, bw, bh); c.globalAlpha = 1; mundo(); };
    const linea = (P, col, ancho, raya) => { c.strokeStyle = col; c.lineWidth = ancho / z; c.setLineDash(raya ? raya.map((n) => n / z) : []); for (const p of P) c.stroke(p); };
    const pieza = (V, foto, x, y, a, b, q, conCaminos) => {
      const an = 6.2 * q, raya = [5.4 * q + .6, 1.1], agua = [V.mar, V.lagos];
      mundo();
      if (img[foto]) c.drawImage(img[foto], x, y, a, b); else { c.fillStyle = t.junta; c.fillRect(x, y, a, b); }
      teselas(.8);
      if (conCaminos && t.camino) { c.globalAlpha = Math.min(.75, .3 + z * .45); linea([caminos], t.camino, 2, [5, 3]); c.globalAlpha = 1; }
      linea([V.rio], t.junta, an * 1.25); linea([V.rio], t.rio, an * .95, raya);
      linea(agua, t.junta, 2 * an + 2.4); linea(agua, t.costa, 2 * an, raya);
      for (const [p, regla] of [[V.mar, 'evenodd'], [V.lagos, 'nonzero']]) {
        c.save(); c.fillStyle = t.mar; c.fill(p, regla); c.clip(p, regla); teselas(1);
        linea([p], t.mar, 4 * an + 3); linea([p], t.orilla, 4 * an + 1.6, raya); linea([p], t.borde, 2 * an + 1.6); linea([p], t.blanco, 2 * an, raya); c.restore();
      }
    };
    const x0 = cam.x - bw / 2 / z, x1 = cam.x + bw / 2 / z, y0 = cam.y - bh / 2 / z, y1 = cam.y + bh / 2 / z, solo = z < .2;
    plano(); c.fillStyle = t.mar; c.fillRect(0, 0, bw, bh);
    if (solo || x0 < 0 || y0 < 0 || x1 > W || y1 > H) pieza(lejos, t.mundo, X, Y, A, B, solo ? .34 : Math.min(1, .62 + z * .28));
    if (!solo && x1 > 0 && y1 > 0 && x0 < W && y0 < H) { mundo(); c.save(); c.beginPath(); c.rect(0, 0, W, H); c.clip(); pieza(cerca, t.tierra, 0, 0, W, H, Math.min(1, .62 + z * .28), 1); c.restore(); }
    hecho = { x: cam.x, y: cam.y, k: z, w, h, epoca, bw, bh, n: Object.keys(img).length };
  }
  return (cam, w, h, epoca) => {
    const n = Object.keys(img).length;
    if (hecho && hecho.epoca === epoca && hecho.w === w && hecho.h === h && hecho.n === n) {
      const f = cam.k / hecho.k, dx = (hecho.x - cam.x) * cam.k, dy = (hecho.y - cam.y) * cam.k;
      const cubre = Math.abs(dx) + w / 2 <= hecho.bw / 2 * f + .5 && Math.abs(dy) + h / 2 <= hecho.bh / 2 * f + .5;
      if (cubre && f < 1.8) {
        lienzo.style.transform = `translate(${w / 2 + dx - hecho.bw / 2 * f}px, ${h / 2 + dy - hecho.bh / 2 * f}px) scale(${f})`;
        clearTimeout(reloj);
        if (Math.abs(f - 1) > .001) reloj = setTimeout(() => { dibujar(cam, w, h, epoca); colocar(w, h); }, 120);
        return;
      }
    }
    clearTimeout(reloj); dibujar(cam, w, h, epoca); colocar(w, h);
  };
  function colocar(w, h) { lienzo.style.transform = `translate(${(w - hecho.bw) / 2}px, ${(h - hecho.bh) / 2}px)`; }
}
