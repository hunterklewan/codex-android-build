#!/usr/bin/env python3
"""Inject a 2D Christmas theme (snow + garland + hats) into the app WebView boot script.

usage: patch_christmas.py <repo-src-dir>
"""
import os
import sys

MARK = "/* CE_CHRISTMAS_THEME */"

THEME = r"""
/* CE_CHRISTMAS_THEME */
(function () {
  if (window.__ceChristmas) return;
  window.__ceChristmas = true;

  var KEY = "ce.christmas";
  function enabled() { try { return localStorage.getItem(KEY) !== "off"; } catch (e) { return true; } }

  var css = `
  .ce-xmas-garland{position:fixed;top:0;left:0;right:0;height:26px;z-index:2147483000;pointer-events:none;
    background:linear-gradient(90deg,#0f7a3d 0%,#16a34a 18%,#dc2626 38%,#ffffff 50%,#dc2626 62%,#16a34a 82%,#0f7a3d 100%);
    opacity:.9;mask-image:linear-gradient(180deg,#000 0 55%,transparent 100%);
    -webkit-mask-image:linear-gradient(180deg,#000 0 55%,transparent 100%)}
  .ce-xmas-balls{position:fixed;top:0;left:0;right:0;height:34px;z-index:2147483001;pointer-events:none;display:flex;
    justify-content:space-around;align-items:flex-start;padding:2px 6px 0}
  .ce-xmas-balls i{width:10px;height:10px;border-radius:50%;display:block;box-shadow:0 0 6px rgba(0,0,0,.35) inset}
  .ce-xmas-balls i:nth-child(3n){background:#dc2626}
  .ce-xmas-balls i:nth-child(3n+1){background:#f8fafc}
  .ce-xmas-balls i:nth-child(3n+2){background:#facc15}
  .ce-xmas-snow{position:fixed;inset:0;z-index:2147482999;pointer-events:none}
  .ce-xmas-toggle{position:fixed;right:10px;bottom:10px;z-index:2147483002;border:0;border-radius:999px;
    width:34px;height:34px;font-size:16px;line-height:1;cursor:pointer;background:#0f7a3d;color:#fff;
    box-shadow:0 2px 8px rgba(0,0,0,.35);opacity:.75}
  .ce-xmas-toggle:active{transform:scale(.94)}
  .ce-xmas-hat{position:absolute;width:22px;height:22px;z-index:2147483003;pointer-events:none;
    transform:translate(-6px,-14px) rotate(-18deg)}
  @media (prefers-reduced-motion:reduce){.ce-xmas-snow{display:none}}
  `;

  var style = document.createElement("style");
  style.textContent = css;
  document.head.appendChild(style);

  var garland = document.createElement("div");
  garland.className = "ce-xmas-garland";
  var balls = document.createElement("div");
  balls.className = "ce-xmas-balls";
  var n = Math.max(12, Math.min(28, Math.floor(innerWidth / 26)));
  for (var i = 0; i < n; i++) balls.appendChild(document.createElement("i"));

  var canvas = document.createElement("canvas");
  canvas.className = "ce-xmas-snow";

  var btn = document.createElement("button");
  btn.className = "ce-xmas-toggle";
  btn.title = "Christmas theme";
  btn.textContent = "\uD83C\uDF84";
  btn.onclick = function () {
    var on = enabled();
    try { localStorage.setItem(KEY, on ? "off" : "on"); } catch (e) {}
    paint(!on);
  };

  var HAT = '<svg class="ce-xmas-hat" viewBox="0 0 24 24"><path d="M3 18c0-7 6-13 14-13 1.6 0 3 .3 4 .9-1.7 1-2.8 2.5-3.2 4.2.9-.3 1.9-.4 3-.3C19.4 15 16 19 10 19c-3 0-5-.3-7-1z" fill="#dc2626"/><circle cx="21" cy="5.5" r="2.4" fill="#f8fafc"/><rect x="2" y="17.4" width="20" height="3.2" rx="1.6" fill="#f8fafc"/></svg>';

  function decorateLogos() {
    var cands = document.querySelectorAll('img,svg,[class*="logo"],[class*="brand"],[id*="logo"]');
    var added = 0;
    for (var i = 0; i < cands.length && added < 2; i++) {
      var el = cands[i];
      var r = el.getBoundingClientRect();
      if (r.width < 16 || r.height < 16) continue;
      if (r.top > 120 || el.querySelector(".ce-xmas-hat")) continue;
      if (getComputedStyle(el).position === "static") el.style.position = "relative";
      var wrap = document.createElement("span");
      wrap.innerHTML = HAT;
      el.appendChild(wrap.firstChild);
      added++;
    }
  }

  var flakes = [], raf = 0;
  function startSnow() {
    var ctx = canvas.getContext("2d"), dpr = Math.min(devicePixelRatio || 1, 2);
    function size() {
      canvas.width = innerWidth * dpr; canvas.height = innerHeight * dpr;
      canvas.style.width = innerWidth + "px"; canvas.style.height = innerHeight + "px";
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
    size();
    addEventListener("resize", size);
    var count = Math.max(24, Math.min(90, Math.floor(innerWidth * innerHeight / 22000)));
    flakes = [];
    for (var i = 0; i < count; i++) {
      flakes.push({ x: Math.random() * innerWidth, y: Math.random() * innerHeight,
        r: 1 + Math.random() * 2.4, s: .25 + Math.random() * .9,
        d: Math.random() * Math.PI * 2, o: .35 + Math.random() * .55 });
    }
    function tick() {
      ctx.clearRect(0, 0, innerWidth, innerHeight);
      for (var i = 0; i < flakes.length; i++) {
        var f = flakes[i];
        f.y += f.s; f.d += .01;
        f.x += Math.sin(f.d) * .6;
        if (f.y > innerHeight + 4) { f.y = -4; f.x = Math.random() * innerWidth; }
        ctx.globalAlpha = f.o;
        ctx.beginPath(); ctx.arc(f.x, f.y, f.r, 0, 6.2832);
        ctx.fillStyle = "#ffffff"; ctx.fill();
      }
      ctx.globalAlpha = 1;
      raf = requestAnimationFrame(tick);
    }
    cancelAnimationFrame(raf); tick();
  }

  function paint(on) {
    if (on) {
      if (!garland.isConnected) { document.body.appendChild(garland); document.body.appendChild(balls); document.body.appendChild(canvas); }
      if (!btn.isConnected) document.body.appendChild(btn);
      startSnow();
      setTimeout(decorateLogos, 800);
      setTimeout(decorateLogos, 2500);
    } else {
      cancelAnimationFrame(raf);
      [garland, balls, canvas, btn].forEach(function (e) { if (e.isConnected) e.remove(); });
      document.querySelectorAll(".ce-xmas-hat").forEach(function (e) { e.remove(); });
    }
  }

  function boot() { paint(enabled()); }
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
    with open(p, "r", encoding="utf-8") as f:
        text = f.read()
    if MARK in text:
        print("already patched")
        return
    with open(p, "w", encoding="utf-8") as f:
        f.write(text + "\n" + THEME)
    print("christmas theme injected into web/__ce_android_boot.js")


if __name__ == "__main__":
    main()
