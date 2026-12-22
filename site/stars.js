// Slow twinkling pixel stars behind the page, like a cavern ceiling. Static when motion is reduced.
(() => {
  const canvas = document.getElementById("stars");
  if (!canvas) return;
  const ctx = canvas.getContext("2d");
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const FRAME_MS = 80; // The twinkle is slow: a full 60 fps redraw would only cost battery.
  let stars = [], w = 0, h = 0, last = -FRAME_MS;
  function resize() {
    // Phones resize the page when the address bar hides. Keep the same stars then.
    if (innerWidth === w && innerHeight <= h) return;
    w = canvas.width = innerWidth;
    h = canvas.height = innerHeight;
    const n = Math.round((w * h) / 9000);
    stars = Array.from({ length: n }, () => ({
      x: Math.random() * w, y: Math.random() * h,
      s: Math.random() < 0.15 ? 3 : 2,
      p: Math.random() * Math.PI * 2, v: 0.4 + Math.random() * 0.9,
      c: Math.random() < 0.12 ? "66,252,255" : "255,255,255",
    }));
  }
  function draw(t) {
    if (!still) requestAnimationFrame(draw);
    if (!still && t - last < FRAME_MS) return;
    last = t;
    ctx.clearRect(0, 0, w, h);
    for (const s of stars) {
      const a = still ? 0.35 : 0.15 + 0.35 * (0.5 + 0.5 * Math.sin(s.p + (t / 1000) * s.v));
      ctx.fillStyle = `rgba(${s.c},${a.toFixed(2)})`;
      ctx.fillRect(Math.round(s.x), Math.round(s.y), s.s, s.s);
    }
  }
  addEventListener("resize", () => { resize(); if (still) draw(0); });
  resize();
  requestAnimationFrame(draw);
})();
