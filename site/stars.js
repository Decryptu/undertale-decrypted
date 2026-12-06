// Slow twinkling pixel stars behind the page, like a cavern ceiling. Static when motion is reduced.
(() => {
  const canvas = document.getElementById("stars");
  if (!canvas) return;
  const ctx = canvas.getContext("2d");
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  let stars = [], w = 0, h = 0;
  function resize() {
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
    ctx.clearRect(0, 0, w, h);
    for (const s of stars) {
      const a = still ? 0.35 : 0.15 + 0.35 * (0.5 + 0.5 * Math.sin(s.p + (t / 1000) * s.v));
      ctx.fillStyle = `rgba(${s.c},${a.toFixed(2)})`;
      ctx.fillRect(Math.round(s.x), Math.round(s.y), s.s, s.s);
    }
    if (!still) requestAnimationFrame(draw);
  }
  addEventListener("resize", () => { resize(); if (still) draw(0); });
  resize();
  requestAnimationFrame(draw);
})();
