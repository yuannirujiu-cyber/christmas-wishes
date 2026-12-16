'use strict';

// All positions are in CSS pixels. The tree image and its lights share a 1200-unit grid.
const night = (() => {
  const scene = document.querySelector('#scene');
  const tree = document.querySelector('#pine');
  const canvas = document.querySelector('#sky');
  const pen = canvas.getContext('2d');
  const quiet = matchMedia('(prefers-reduced-motion: reduce)');
  let width,
    height,
    treeX,
    treeY,
    size,
    snow = !quiet.matches,
    lastFrame = 0;
  let flakes = [],
    sparks = [],
    frame = 0,
    wishStars = [],
    flying = null;
  const rand = (a, b) => a + (b - a) * Math.random();

  function sprite(color, star = false) {
    const tile = document.createElement('canvas');
    tile.width = tile.height = 88;
    const ctx = tile.getContext('2d');
    const glow = ctx.createRadialGradient(44, 44, 0, 44, 44, 44);
    glow.addColorStop(0, 'white');
    glow.addColorStop(star ? 0.08 : 0.24, color + 'ea');
    glow.addColorStop(0.47, color + (star ? '36' : '58'));
    glow.addColorStop(1, color + '00');
    ctx.fillStyle = glow;
    ctx.fillRect(0, 0, 88, 88);
    if (star) {
      ctx.fillStyle = '#fffeed';
      ctx.beginPath();
      for (const [x, y] of [
        [44, 0],
        [47, 40],
        [84, 44],
        [47, 48],
        [44, 88],
        [41, 48],
        [4, 44],
        [41, 40],
      ])
        ctx.lineTo(x, y);
      ctx.fill();
    }
    return tile;
  }
  const snowDot = sprite('#edf5ff');
  const flares = ['#ffbd5c', '#88eaff', '#ff8fa2'].map((color) => sprite(color, true));
  const treeLights = Array.from({ length: 62 }, () => {
    const t = Math.random();
    return {
      x: 0.5 + rand(-1, 1) * (0.025 + 0.27 * t),
      y: 0.149 + 0.684 * t,
      r: rand(0.005, 0.018),
      rate: rand(0.0008, 0.002),
      phase: rand(0, 8),
    };
  });

  function resize() {
    const box = scene.getBoundingClientRect();
    const fir = tree.getBoundingClientRect();
    width = box.width;
    height = box.height;
    size = fir.width;
    treeX = fir.left - box.left;
    treeY = fir.top - box.top;
    const ratio = Math.min(1.65, devicePixelRatio, Math.sqrt(3500000 / (width * height)));
    canvas.width = Math.round(width * ratio);
    canvas.height = Math.round(height * ratio);
    pen.setTransform(ratio, 0, 0, ratio, 0, 0);
    flakes = Array.from({ length: Math.min(230, Math.ceil((width * height) / 6000)) }, () => {
      const depth = Math.random() ** 3;
      return {
        x: rand(0, width),
        y: rand(0, height),
        r: 0.83 + depth * 4.2,
        vy: rand(9, 20) + depth * 30,
        phase: rand(0, 6),
        alpha: rand(0.35, 0.91) - depth * 0.12,
      };
    });
    redraw();
  }

  function redraw() {
    if (!frame && !document.hidden) frame = requestAnimationFrame(paint);
  }

  function burst(x, y, n = 42, strength = 1) {
    if (quiet.matches) return;
    for (let i = 0; i < n; i++) {
      const angle = rand(0, Math.PI * 2),
        speed = rand(40, 248) * strength;
      sparks.push({
        x,
        y,
        dx: Math.cos(angle) * speed,
        dy: Math.sin(angle) * speed - 24,
        life: 1,
        rate: rand(0.42, 1.1),
        r: rand(3, 14),
        star: i % 4 === 0,
      });
    }
    if (sparks.length > 300) sparks = sparks.slice(-300);
    redraw();
  }

  function paint(now) {
    frame = 0;
    const dt = Math.min((now - lastFrame) / 1000, 0.055);
    if (dt < 0.025 && !quiet.matches) return redraw();
    lastFrame = now;
    const lamp = flares[Number(scene.dataset.palette)];
    pen.clearRect(0, 0, width, height);
    function draw(image, x, y, r, alpha) {
      pen.globalAlpha = Math.max(0, Math.min(1, alpha));
      pen.drawImage(image, x - r, y - r, r * 2, r * 2);
    }
    if (!quiet.matches) {
      for (const l of treeLights) {
        const k = Math.max(0, Math.sin(l.phase + now * l.rate)) ** 6;
        if (k > 0.03)
          draw(lamp, treeX + size * l.x, treeY + size * l.y, size * l.r * (0.6 + k * 0.6), k * 0.88);
      }
    }
    for (const p of wishStars) {
      const pulse = quiet.matches ? 0.9 : 0.8 + Math.cos(now * 0.002 + p.x * 45) * 0.19;
      draw(lamp, treeX + size * p.x, treeY + p.y * size, size * 0.038 * pulse, 0.94);
    }
    if (snow)
      for (const f of flakes) {
        f.x += (Math.sin(now * 0.0008 + f.phase) * 10 + 4) * dt;
        f.y += dt * f.vy;
        if (f.y > height + 6) {
          f.y = -6;
          f.x = rand(0, width);
        }
        if (f.x > width + 6) f.x = -6;
        draw(snowDot, f.x, f.y, f.r, f.alpha);
      }
    if (flying) {
      const t = Math.min(1, (now - flying.start) / 1000);
      const x = (1 - t) * width * 0.5 + t * (treeX + 0.5 * size) + Math.sin(t * Math.PI) * size * 0.15;
      const y = (1 - t) * height * 0.55 + t * (treeY + 0.098 * size);
      draw(lamp, x, y, 24, 0.98);
      for (let i = 0; i < 3; i++)
        sparks.push({
          x,
          y,
          dx: rand(-10, 10),
          dy: rand(4, 27),
          r: rand(4, 10),
          life: 1,
          rate: 2,
          star: false,
        });
      if (t === 1) {
        flying = null;
        burst(x, y, 97);
      }
    }
    for (const p of sparks) {
      p.life -= dt * p.rate;
      p.x += p.dx * dt;
      p.y += p.dy * dt;
      p.dy += dt * 87;
      draw(p.star ? lamp : snowDot, p.x, p.y, p.r * (p.star ? 1 : 0.38), p.life);
    }
    sparks = sparks.filter((p) => p.life > 0);
    if (!quiet.matches || snow || sparks.length) redraw();
  }

  function setStars(count) {
    // Show at most twelve lights, without storing any wish text in the animation.
    wishStars = Array.from({ length: Math.min(12, count) }, (_, i) => {
      const t = 0.31 + ((i * 7 + 3) % 12) / 20;
      return { x: 0.5 + Math.sin(i * 4.2 + 0.9) * 0.25 * (t - 0.06), y: t };
    });
    redraw();
  }
  function makeWish() {
    if (!quiet.matches) {
      flying = { start: performance.now() };
      redraw();
    }
  }
  function celebrate() {
    burst(treeX + 0.5 * size, treeY + 0.47 * size, 100, 0.9);
  }
  function setSnow(on) {
    snow = on;
    redraw();
  }
  scene.addEventListener('pointerdown', (event) => {
    if (event.target.closest('button')) return;
    const bounds = scene.getBoundingClientRect();
    burst(event.clientX - bounds.left, event.clientY - bounds.top, 18, 0.35);
  });
  document.addEventListener('visibilitychange', redraw);
  new ResizeObserver(resize).observe(scene);
  window.addEventListener('resize', resize);
  resize();
  return { setStars, makeWish, celebrate, setSnow, quiet };
})();

// The browser loads the local recording only after an explicit user gesture.
const musicBox = (() => {
  const sound = new Audio();
  sound.preload = 'none';
  sound.loop = true;
  sound.src = 'assets/music-box.mp3';
  sound.addEventListener('pause', () => setTool(document.querySelector('#music'), '播放音乐', false));
  async function toggle() {
    if (sound.paused) await sound.play();
    else sound.pause();
    return !sound.paused;
  }
  return { toggle };
})();
