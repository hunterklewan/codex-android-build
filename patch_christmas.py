#!/usr/bin/env python3
"""Inject a professional Christmas theme into the Codex app WebView boot script.

The app UI is Tailwind-4 based and exposes a semantic token layer
(--bg-primary/-secondary/-tertiary, --bg-elevated-*, --border-default/-subtle,
--color-accent), so the theme re-maps those tokens instead of fighting class names,
then adds depth layers (window glow, noise, metal hairlines) and one hand-built SVG
garland. Everything is toggleable and honours prefers-reduced-motion.

usage: patch_christmas.py <repo-src-dir>
"""
import os
import sys

MARK = "/* CE_CHRISTMAS_THEME_V2 */"

THEME = r"""
/* CE_CHRISTMAS_THEME_V2 */
(function () {
  if (window.__ceXmas) return;
  window.__ceXmas = true;

  var KEY = "ce.xmas";                 // "off" | "soft" | "full"
  var mode = (function () { try { return localStorage.getItem(KEY) || "full"; } catch (e) { return "full"; } })();

  /* ---------------------------------------------------------------- tokens */
  var css = `
  :root{
    --x-pine-950:#07130E; --x-pine-900:#0A1A13; --x-pine-800:#0E231A; --x-pine-700:#123026;
    --x-pine-600:#173C2E; --x-gold-500:#C9A45B; --x-gold-400:#E3C173; --x-gold-line:rgba(227,193,115,.22);
    --x-cran-500:#B4292F; --x-cran-400:#D64545; --x-cream-100:#F6F1E6; --x-cream-300:#DCD6C8;
    --x-muted:#9DB2A5; --x-noise:none;
  }
  html.ce-xmas{
    --bg-primary:var(--x-pine-900);
    --bg-secondary:var(--x-pine-800);
    --bg-tertiary:var(--x-pine-700);
    --bg-elevated-primary:var(--x-pine-600);
    --bg-elevated-secondary:var(--x-pine-800);
    --bg-tooltip:var(--x-pine-950);
    --border-default:var(--x-gold-line);
    --border-light:rgba(227,193,115,.10);
    --border-subtle:rgba(227,193,115,.10);
    --color-accent:var(--x-gold-400);
    --color-text-primary:var(--x-cream-100);
    --color-text-secondary:var(--x-cream-300);
    --color-text-tertiary:var(--x-muted);
    --scrollbar-color:rgba(227,193,115,.30);
  }
  /* depth: window glow + faint snow-lit vignette + paper grain */
  html.ce-xmas body{
    background-image:
      radial-gradient(120% 70% at 50% -18%, rgba(23,60,46,.55), transparent 62%),
      radial-gradient(90% 60% at 50% 118%, rgba(180,41,47,.16), transparent 66%),
      url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='140' height='140'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='2'/%3E%3CfeColorMatrix values='0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 0 0 0 .035 0'/%3E%3C/filter%3E%3Crect width='140' height='140' filter='url(%23n)'/%3E%3C/svg%3E");
    background-attachment:fixed,fixed,fixed;
    background-color:var(--x-pine-900);
  }
  html.ce-xmas ::selection{background:rgba(227,193,115,.28);color:#fff}
  html.ce-xmas :focus-visible{outline:2px solid var(--x-gold-400);outline-offset:2px}
  html.ce-xmas ::-webkit-scrollbar-thumb{background:linear-gradient(180deg,var(--x-gold-500),#8E6F32);border-radius:8px}
  html.ce-xmas ::-webkit-scrollbar{width:8px;height:8px}

  /* garland: layered rope, metal caps, glass baubles, contact shadows */
  #ce-xmas-garland{position:fixed;top:0;left:0;right:0;height:56px;z-index:2147483000;pointer-events:none;
    filter:drop-shadow(0 6px 10px rgba(0,0,0,.45));opacity:0;transition:opacity .35s ease}
  #ce-xmas-garland.on{opacity:1}
  #ce-xmas-bell{position:fixed;right:12px;bottom:96px;width:40px;height:40px;border-radius:999px;border:1px solid rgba(227,193,115,.45);
    background:radial-gradient(circle at 32% 26%,#FFF0BF,var(--x-gold-400) 55%,#7E621F);color:#2A1F06;font-size:17px;z-index:2147483001;
    box-shadow:0 8px 20px rgba(0,0,0,.5),inset 0 1px 0 rgba(255,255,255,.75);opacity:.9}
  #ce-xmas-bell:active{transform:scale(.95)}
  #ce-xmas-snow{position:fixed;inset:0;z-index:2147482999;pointer-events:none}
  @media (prefers-reduced-motion:reduce){#ce-xmas-snow{display:none}}
  `;

  var style = document.createElement("style");
  style.id = "ce-xmas-style";
  style.textContent = css;

  /* --------------------------------------------------------------- garland */
  function garlandSVG() {
    var swags = 3, w = 400, h = 56, pts = [];
    for (var i = 0; i <= swags; i++) pts.push({ x: (w / swags) * i, y: 10 });
    var d = "M" + pts[0].x + " " + pts[0].y;
    for (var s = 0; s < swags; s++) {
      var x0 = pts[s].x, x1 = pts[s + 1].x, mx = (x0 + x1) / 2;
      d += " Q" + mx + " " + (h - 14) + " " + x1 + " " + 10;
    }
    var baubles = [];
    for (var b = 0; b < 15; b++) {
      var bx = 12 + b * 26 + (b % 2 ? 4 : 0);
      var by = 16 + Math.abs(Math.sin((b / 14) * Math.PI * swags)) * 22;
      var pal = ["uR", "uG", "uW"][b % 3];
      baubles.push(
        '<g><line x1="' + bx + '" y1="10" x2="' + bx + '" y2="' + (by - 6) + '" stroke="#C9A45B" stroke-width="1"/>' +
        '<circle cx="' + bx + '" cy="' + by + '" r="5.6" fill="url(#' + pal + ')"/>' +
        '<rect x="' + (bx - 1.7) + '" y="' + (by - 8) + '" width="3.4" height="2.6" rx="1" fill="#EAD79F"/>' +
        '<circle cx="' + (bx - 1.8) + '" cy="' + (by - 2) + '" r="1.3" fill="#fff" opacity=".55"/></g>'
      );
    }
    return '<svg viewBox="0 0 ' + w + ' ' + h + '" preserveAspectRatio="none" style="width:100%;height:100%;display:block">' +
      '<defs>' +
      '<linearGradient id="rope" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1F6B49"/><stop offset=".55" stop-color="#123F2D"/><stop offset="1" stop-color="#0A2A1E"/></linearGradient>' +
      '<radialGradient id="uR" cx="34%" cy="26%" r="78%"><stop offset="0" stop-color="#FFB3B3"/><stop offset=".5" stop-color="#C0303A"/><stop offset="1" stop-color="#69131A"/></radialGradient>' +
      '<radialGradient id="uG" cx="34%" cy="26%" r="78%"><stop offset="0" stop-color="#FFF4CE"/><stop offset=".5" stop-color="#D9B45A"/><stop offset="1" stop-color="#7E621F"/></radialGradient>' +
      '<radialGradient id="uW" cx="34%" cy="26%" r="78%"><stop offset="0" stop-color="#FFFFFF"/><stop offset=".55" stop-color="#E7F1E9"/><stop offset="1" stop-color="#A7C2B4"/></radialGradient>' +
      '<linearGradient id="needle" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2C8A5F"/><stop offset="1" stop-color="#0E3A28"/></linearGradient>' +
      '</defs>' +
      '<path d="' + d + '" fill="none" stroke="url(#rope)" stroke-width="7.5" stroke-linecap="round"/>' +
      '<path d="' + d + '" fill="none" stroke="url(#needle)" stroke-width="2.5" stroke-dasharray="1.5 4.5" opacity=".85"/>' +
      '<path d="' + d + '" fill="none" stroke="rgba(255,255,255,.20)" stroke-width="1" stroke-dasharray="6 10"/>' +
      baubles.join("") + '</svg>';
  }

  /* ------------------------------------------------------------------ snow */
  var flakes = [], raf = 0, canvas, ctx, dpr = Math.min(devicePixelRatio || 1, 2);
  function makeCanvas() {
    canvas = document.createElement("canvas");
    canvas.id = "ce-xmas-snow";
    ctx = canvas.getContext("2d");
    resize();
    addEventListener("resize", resize);
  }
  function resize() {
    if (!canvas) return;
    canvas.width = innerWidth * dpr;
    canvas.height = innerHeight * dpr;
    canvas.style.width = innerWidth + "px";
    canvas.style.height = innerHeight + "px";
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }
  function seed() {
    var density = mode === "full" ? 26000 : 42000;
    var n = Math.max(18, Math.min(80, Math.round((innerWidth * innerHeight) / density)));
    flakes = [];
    for (var i = 0; i < n; i++) {
      var layer = i % 3;
      flakes.push({
        x: Math.random() * innerWidth, y: Math.random() * innerHeight,
        r: [0.9, 1.7, 2.7][layer] + Math.random() * 0.8,
        v: [0.16, 0.4, 0.8][layer] + Math.random() * 0.3,
        d: Math.random() * 6.28, sw: [0.3, 0.6, 1.05][layer],
        a: [0.22, 0.4, 0.62][layer] * (mode === "full" ? 1 : 0.7)
      });
    }
  }
  function tick() {
    ctx.clearRect(0, 0, innerWidth, innerHeight);
    for (var i = 0; i < flakes.length; i++) {
      var f = flakes[i];
      f.y += f.v; f.d += 0.012; f.x += Math.sin(f.d) * f.sw;
      if (f.y > innerHeight + 6) { f.y = -6; f.x = Math.random() * innerWidth; }
      if (f.x < -10) f.x = innerWidth + 10;
      if (f.x > innerWidth + 10) f.x = -10;
      ctx.globalAlpha = f.a;
      ctx.beginPath(); ctx.arc(f.x, f.y, f.r, 0, 6.2832);
      ctx.fillStyle = "#fff"; ctx.fill();
    }
    ctx.globalAlpha = 1;
    raf = requestAnimationFrame(tick);
  }

  /* -------------------------------------------------------------- install */
  var garland, bell;
  function ensureNodes() {
    if (!garland) {
      garland = document.createElement("div");
      garland.id = "ce-xmas-garland";
      garland.innerHTML = garlandSVG();
    }
    if (!bell) {
      bell = document.createElement("button");
      bell.id = "ce-xmas-bell";
      bell.title = "Christmas theme";
      bell.textContent = "\uD83D\uDD14";
      bell.onclick = function () { apply(mode === "off" ? "full" : "off"); };
    }
    if (!canvas) makeCanvas();
  }

  function apply(m) {
    mode = m;
    try { localStorage.setItem(KEY, m); } catch (e) {}
    var html = document.documentElement;
    html.classList.toggle("ce-xmas", m !== "off");
    if (!document.getElementById("ce-xmas-style")) document.head.appendChild(style);
    ensureNodes();
    if (m === "off") {
      cancelAnimationFrame(raf);
      if (garland.isConnected) garland.classList.remove("on");
      if (bell.isConnected) bell.remove();
      if (canvas.isConnected) canvas.remove();
      return;
    }
    if (!garland.isConnected) document.body.appendChild(garland);
    requestAnimationFrame(function () { garland.classList.add("on"); });
    if (!bell.isConnected) document.body.appendChild(bell);
    if (!canvas.isConnected) document.body.appendChild(canvas);
    resize(); seed(); cancelAnimationFrame(raf); tick();
  }

  function boot() {
    apply(mode);
    // re-assert after the SPA re-renders its shell
    var t = setInterval(function () {
      if (!document.getElementById("ce-xmas-style")) document.head.appendChild(style);
      if (mode !== "off" && garland && !garland.isConnected) {
        document.body.appendChild(garland); garland.classList.add("on");
        document.body.appendChild(bell); document.body.appendChild(canvas);
      }
    }, 4000);
    setTimeout(function () { clearInterval(t); }, 60000);
  }
  if (document.body) boot();
  else addEventListener("DOMContentLoaded", boot);
})();
"""


def main():
    src = sys.argv[1]
    p = os.path.join(src, "web/__ce_android_boot.js")
    if not os.path.isfile(p):
        print("ERROR: boot script not found:", p)
        sys.exit(1)
    text = open(p, encoding="utf-8").read()
    if "CE_CHRISTMAS_THEME_V2" in text:
        print("already patched (v2)")
        return
    if MARK in text:
        print("already patched")
        return
    open(p, "w", encoding="utf-8").write(text + "\n" + THEME)
    print("christmas theme v2 injected (token-level + garland + depth)")


if __name__ == "__main__":
    main()
