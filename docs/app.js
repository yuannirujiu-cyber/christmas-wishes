'use strict';

const $ = (selector, parent = document) => parent.querySelector(selector);
const scene = $('#scene');
const dialog = $('#dialog');
const panel = $('#inside');
const themes = ['鎏金星夜', '冰雪晴蓝', '玫瑰暮雪'];
const gifts = [
  ['平安夜的灯火', '愿你每次晚归，都有一盏为你亮着的灯。每次出发，都有一个安心的拥抱。'],
  ['一场初雪', '愿你还会为一场初雪雀跃，也会在一个普通的清晨，遇见意料之外的好消息。'],
  ['口袋里的星星', '送你一颗可以随身携带的星星。在没有月亮的晚上，记得你自己也会发光。'],
  ['冬日暂停键', '今天，可以心安理得地慢一点。把烦恼留给风，把时间留给喜欢的人和事。'],
  ['热可可的拥抱', '愿你的冬天，有刚刚好的甜，有握在手心的暖，还有一句恰好说出口的想念。'],
  ['一张勇气券', '愿你有勇气去敲那扇一直想敲的门，也有运气在门后遇见温柔的人。'],
  ['往春天的车票', '冬天的路会经过春天。愿你种下的每一个小心愿，都在自己的花期里盛开。'],
  ['一封回信', '愿你念念不忘的，有一天也向你奔来。圣诞快乐，明年还想和你一起看雪。'],
];
const wishesKey = 'noel.wishes.v1';
const storage = {
  read(key, fallback) {
    try {
      return JSON.parse(localStorage.getItem(key)) ?? fallback;
    } catch {
      return fallback;
    }
  },
  write(key, value) {
    try {
      localStorage.setItem(key, JSON.stringify(value));
      return true;
    } catch {
      return false;
    }
  },
};
let noticeTimer;
function notify(message, delay = 2500) {
  clearTimeout(noticeTimer);
  document.querySelectorAll('.notice').forEach((el) => el.classList.remove('show'));
  const notice = dialog.open ? $('.notice', dialog) : $('#notice');
  notice.textContent = message;
  notice.classList.add('show');
  noticeTimer = setTimeout(() => notice.classList.remove('show'), delay);
}

function countdown(now = new Date()) {
  const year = now.getFullYear();
  const christmas = new Date(year, 11, 25);
  const today = now.getMonth() === 11 && now.getDate() === 25;
  $('#counterLabel').textContent = today ? '今天是圣诞节，圣诞快乐！' : '圣诞倒计时';
  $('#clock').hidden = today;
  if (today) return;
  if (now > christmas) christmas.setFullYear(year + 1);
  const left = Math.floor((christmas - now) / 1000);
  const units = {
    days: Math.floor(left / 86400),
    hours: Math.floor(left / 3600) % 24,
    minutes: Math.floor(left / 60) % 60,
    seconds: left % 60,
  };
  for (const [id, value] of Object.entries(units)) {
    const el = $('#' + id),
      text = String(value).padStart(2, '0');
    if (el.textContent !== text) el.textContent = text;
  }
}
countdown();
setInterval(countdown, 1000);

function setTool(el, title, state) {
  el.title = title;
  el.setAttribute('aria-label', title);
  el.setAttribute('aria-pressed', String(state));
}
function initMusic() {
  const sound = $('#musicBox');
  const button = $('#music');
  const prompt = $('#musicPrompt');
  const gestures = ['click', 'touchend', 'keydown'];
  let waiting = true;
  let hintTimer;

  function offerMusic() {
    if (!waiting || document.hidden) return;
    scene.classList.add('await-music');
    prompt.hidden = false;
  }

  function stopWaiting() {
    waiting = false;
    sound.autoplay = false;
    clearTimeout(hintTimer);
    prompt.hidden = true;
    scene.classList.remove('await-music');
    for (const type of gestures) document.removeEventListener(type, onGesture, true);
    document.removeEventListener('visibilitychange', tryAutoplay);
    document.removeEventListener('WeixinJSBridgeReady', tryAutoplay);
  }

  function syncPlaying() {
    if (sound.paused) return;
    stopWaiting();
    setTool(button, '暂停音乐', true);
  }

  async function play(manual = false) {
    try {
      await sound.play();
    } catch (error) {
      if (error.name === 'AbortError') return;
      if (manual) notify('未能播放音乐，请检查媒体音量和浏览器的声音设置。');
      else offerMusic();
    }
  }

  function tryAutoplay() {
    if (!waiting || document.hidden) return;
    clearTimeout(hintTimer);
    // Some webviews leave the first play() pending instead of rejecting it.
    hintTimer = setTimeout(offerMusic, 1500);
    play();
  }

  function onGesture(event) {
    if (!waiting || !event.isTrusted || button.contains(event.target)) return;
    if (
      event.type === 'keydown' &&
      (event.key === 'Escape' || event.metaKey || event.ctrlKey || event.altKey)
    )
      return;
    // Call directly inside the gesture, even when the initial play promise is still pending.
    play(prompt.contains(event.target));
  }

  sound.addEventListener('playing', syncPlaying);
  sound.addEventListener('pause', () => setTool(button, '播放音乐', false));
  button.onclick = () => {
    if (sound.paused || waiting) {
      play(true);
    } else {
      sound.pause();
      notify('音乐已暂停');
    }
  };
  if (!sound.paused && sound.readyState >= 3) {
    syncPlaying();
    return;
  }
  // Register before attempting playback; keep listening until audio really starts.
  for (const type of gestures)
    document.addEventListener(type, onGesture, { capture: true, passive: true });
  document.addEventListener('visibilitychange', tryAutoplay);
  document.addEventListener('WeixinJSBridgeReady', tryAutoplay, { once: true });
  tryAutoplay();
}
initMusic();

function snowing(on) {
  night.setSnow(on);
  setTool($('#snow'), on ? '关闭飘雪' : '开启飘雪', on);
}
snowing(!night.quiet.matches && storage.read('noel.snow', true));
night.quiet.addEventListener('change', (e) => snowing(!e.matches && storage.read('noel.snow', true)));
$('#snow').onclick = () => {
  const next = $('#snow').getAttribute('aria-pressed') !== 'true';
  snowing(next);
  storage.write('noel.snow', next);
  notify(next ? '已开启飘雪' : '已关闭飘雪', 1500);
};
if (document.fullscreenEnabled) {
  const btn = $('#full');
  btn.hidden = false;
  btn.onclick = async () => {
    try {
      if (document.fullscreenElement) await document.exitFullscreen();
      else await document.documentElement.requestFullscreen();
    } catch {
      notify('当前浏览器不支持全屏显示。');
    }
  };
  document.addEventListener('fullscreenchange', () => {
    const active = !!document.fullscreenElement;
    setTool(btn, active ? '退出全屏' : '进入全屏', active);
    $('use', btn).setAttribute('href', active ? '#i-shrink' : '#i-expand');
  });
}

let theme = 0;
function setTheme(index, interactive = false) {
  theme = Number.isInteger(index) ? ((index % themes.length) + themes.length) % themes.length : 0;
  scene.dataset.palette = String(theme);
  $('#themeName').textContent = themes[theme];
  if (interactive) {
    storage.write('noel.palette', theme);
    night.celebrate();
    if (getComputedStyle($('#themeName')).position === 'absolute') notify(themes[theme], 1400);
  }
}
setTheme(storage.read('noel.palette', 0));
$('#prev').onclick = () => setTheme(theme - 1, true);
$('#next').onclick = () => setTheme(theme + 1, true);
let dragX = null,
  lastSwipe = -Infinity;
const treeTouch = $('#treeTouch');
treeTouch.onpointerdown = (event) => {
  dragX = event.clientX;
  treeTouch.setPointerCapture(event.pointerId);
};
treeTouch.onpointerup = (event) => {
  if (dragX !== null && Math.abs(dragX - event.clientX) > 45) {
    setTheme(theme + Math.sign(dragX - event.clientX), true);
    lastSwipe = performance.now();
  }
  dragX = null;
};
treeTouch.onpointercancel = () => {
  dragX = null;
};
treeTouch.onclick = () => {
  if (performance.now() - lastSwipe > 320) showWish();
};

function show(template) {
  panel.replaceChildren($('#' + template).content.cloneNode(true));
  $('.notice', dialog).classList.remove('show');
  if (!dialog.open) dialog.showModal();
  dialog.scrollTop = 0;
  const title = $('h2', panel);
  title.tabIndex = -1;
  title.focus({ preventScroll: true });
  const field = $('textarea', panel);
  if (field) {
    field.oninput = () => {
      $('.amount', panel).textContent = field.value.length;
      field.setCustomValidity('');
    };
    field.oninput();
  }
}
$('.close', dialog).onclick = () => dialog.close();
dialog.addEventListener('click', (event) => {
  if (event.target !== dialog) return;
  const rect = dialog.getBoundingClientRect();
  if (
    event.clientX < rect.left ||
    event.clientX > rect.right ||
    event.clientY < rect.top ||
    event.clientY > rect.bottom
  )
    dialog.close();
});
dialog.addEventListener('close', () => {
  if (location.hash.startsWith('#card='))
    history.replaceState(null, '', location.pathname + location.search);
});
function notBlank(field) {
  if (field.value.trim()) return true;
  field.setCustomValidity('请写点内容再继续。');
  field.reportValidity();
  return false;
}

// Wishes stay on the device. Fallback to memory if storage is unavailable.
let wishes = storage.read(wishesKey, []);
if (!Array.isArray(wishes)) wishes = [];
wishes = wishes.filter((entry) => typeof entry?.text === 'string' && Number.isFinite(entry.date));
night.setStars(wishes.length);
function showWish() {
  show('wishForm');
  const form = $('form', panel);
  if (wishes.length) {
    const historyButton = $('#historyBtn');
    historyButton.hidden = false;
    historyButton.textContent = `我的心愿 · ${wishes.length}`;
    historyButton.onclick = showHistory;
  }
  form.onsubmit = (event) => {
    event.preventDefault();
    const field = form.elements.wish;
    if (!notBlank(field)) return;
    wishes.unshift({ text: field.value.trim(), date: Date.now() });
    const saved = storage.write(wishesKey, wishes);
    dialog.close();
    night.makeWish();
    night.setStars(wishes.length);
    notify(saved ? '你的心愿已挂上圣诞树' : '心愿已点亮，但浏览器只能暂时保存到本页关闭。', 3300);
  };
}
function showHistory() {
  show('historyPanel');
  const saved = $('.saved');
  wishes.forEach((item, index) => {
    const row = document.createElement('article');
    const date = document.createElement('time');
    date.textContent = new Date(item.date).toLocaleDateString('zh-CN', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
    });
    const remove = $('.close', dialog).cloneNode(true);
    remove.classList.remove('close');
    remove.setAttribute('aria-label', '删除这条心愿');
    remove.onclick = () => {
      if (!remove.classList.contains('confirm')) {
        const original = remove.firstElementChild;
        remove.classList.add('confirm');
        remove.textContent = '确认删除';
        remove.setAttribute('aria-label', '确认删除');
        setTimeout(() => {
          remove.classList.remove('confirm');
          remove.replaceChildren(original);
          remove.setAttribute('aria-label', '删除这条心愿');
        }, 3000);
        return;
      }
      wishes.splice(index, 1);
      const stored = storage.write(wishesKey, wishes);
      night.setStars(wishes.length);
      if (wishes.length) showHistory();
      else showWish();
      if (!stored) notify('当前浏览器无法更新本地记录。');
    };
    row.append(date, document.createTextNode(item.text), remove);
    saved.append(row);
  });
  $('#again').onclick = showWish;
}
$('#wish').onclick = showWish;

let giftIndex = -1;
function gift() {
  const offset =
    giftIndex < 0
      ? Math.floor(Math.random() * gifts.length)
      : 1 + Math.floor(Math.random() * (gifts.length - 1));
  giftIndex = giftIndex < 0 ? offset : (giftIndex + offset) % gifts.length;
  return gifts[giftIndex];
}
function openGift() {
  const [name, quote] = gift();
  show('fortunePanel');
  $('#panelTitle').textContent = name;
  $('.quote').textContent = quote;
  $('#sendGift').onclick = () => writeCard({ message: quote });
  $('#moreGift').onclick = openGift;
  $('#gift i').hidden = true;
  night.celebrate();
}
$('#gift').onclick = () => {
  show('giftPanel');
  $('#openGift').onclick = openGift;
  $('.box').onclick = openGift;
};

function writeCard(draft = {}) {
  show('writeForm');
  const form = $('form', panel);
  const { dear, greeting, signed } = form.elements;
  dear.value = draft.to ?? '';
  signed.value = draft.from ?? '';
  greeting.value =
    draft.message ?? '圣诞快乐！愿你眼里有星光，身边有温暖。新的一年，去见想见的人，去过喜欢的生活。';
  greeting.oninput();
  $('.shuffle').onclick = () => {
    greeting.value = gift()[1];
    greeting.oninput();
  };
  form.onsubmit = (event) => {
    event.preventDefault();
    if (!notBlank(greeting)) return;
    const data = {
      to: dear.value.trim(),
      from: signed.value.trim(),
      message: greeting.value.trim(),
      theme,
    };
    preview(data, false);
  };
}
$('#write').onclick = () => writeCard();

// The URL fragment is not included in HTTP requests. It is not encryption.
function shareLink(data) {
  const bytes = new TextEncoder().encode(JSON.stringify(data));
  const encoded = btoa(String.fromCharCode(...bytes))
    .replaceAll('+', '-')
    .replaceAll('/', '_')
    .replace(/=+$/, '');
  const base =
    location.protocol === 'file:'
      ? 'https://yuannirujiu-cyber.github.io/christmas-wishes/'
      : location.origin + location.pathname;
  return base + '#card=' + encoded;
}
function receive() {
  if (!location.hash.startsWith('#card=')) return;
  try {
    if (location.hash.length > 1800) throw new Error();
    const str = atob(location.hash.slice(6).replaceAll('-', '+').replaceAll('_', '/'));
    const { to, from, message, theme } = JSON.parse(
      new TextDecoder().decode(Uint8Array.from(str, (c) => c.charCodeAt(0))),
    );
    if (
      ![to, from, message].every((v) => typeof v === 'string') ||
      !message.trim() ||
      message.length > 72 ||
      to.length > 16 ||
      from.length > 16 ||
      !Number.isInteger(theme) ||
      !themes[theme]
    )
      throw new Error();
    setTheme(theme);
    preview({ to, from, message, theme }, true);
  } catch {
    notify('贺卡链接不完整，请让朋友重新复制链接。', 4000);
  }
}

// Draw the preview and the exported PNG from the same canvas for identical line wrapping.
async function makeCard(data) {
  const surface = document.createElement('canvas');
  surface.width = 1080;
  surface.height = 1620;
  const ctx = surface.getContext('2d');
  const [valley, fir] = await Promise.all(
    ['assets/midnight.webp', 'assets/fir.webp'].map(async (path) => {
      const image = new Image();
      image.src = path;
      await image.decode();
      return image;
    }),
  );
  await document.fonts.load('120px Vibes', 'Merry Christmas').catch(() => {});
  // Recolor without CanvasRenderingContext2D.filter, which is absent on older iOS versions.
  function tint() {
    if (!data.theme) return;
    const picture = ctx.getImageData(0, 0, 1080, 1060);
    const pixels = picture.data;
    for (let i = 0; i < pixels.length; i += 4) {
      const r = pixels[i],
        g = pixels[i + 1],
        b = pixels[i + 2];
      if (data.theme === 1) {
        pixels[i] = 0.55 * r + 0.36 * b;
        pixels[i + 1] = g * 0.8 + 0.35 * r + 0.13 * b;
        pixels[i + 2] = 0.92 * b + 0.8 * r;
      } else {
        pixels[i] = r * 0.9 + b * 0.46;
        pixels[i + 1] = g * 0.79;
        pixels[i + 2] = b * 0.9 + 0.43 * r;
      }
    }
    ctx.putImageData(picture, 0, 0);
  }
  ctx.fillStyle = '#061021';
  ctx.fillRect(0, 0, 1080, 1620);
  ctx.drawImage(valley, -140, 0, 1680, 1050);
  ctx.drawImage(fir, 111, 163, 858, 858);
  tint();
  const fade = ctx.createLinearGradient(0, 882, 0, 1060);
  fade.addColorStop(0, '#06102100');
  fade.addColorStop(1, '#061021');
  ctx.fillStyle = fade;
  ctx.fillRect(0, 882, 1080, 178);
  const gold = ['#ffdda1', '#bfeaff', '#ffcccd'][data.theme];
  ctx.strokeStyle = gold;
  ctx.lineWidth = 2;
  ctx.globalAlpha = 0.54;
  ctx.strokeRect(32, 32, 1016, 1556);
  ctx.globalAlpha = 1;
  ctx.fillStyle = gold;
  for (const x of [32, 1048])
    for (const y of [32, 1588]) {
      ctx.save();
      ctx.translate(x, y);
      ctx.rotate(Math.PI / 4);
      ctx.fillRect(-7, -7, 14, 14);
      ctx.restore();
    }
  ctx.textAlign = 'center';
  ctx.font = '141px Vibes, cursive';
  ctx.fillText('Merry Christmas', 540, 195, 925);
  ctx.font = '600 44px "Songti SC", SimSun, serif';
  ctx.fillText('致  ' + (data.to || '亲爱的朋友'), 540, 1060, 870);
  const bodyFace = '"PingFang SC", "Microsoft YaHei", sans-serif';
  const split =
    typeof Intl.Segmenter === 'function'
      ? Array.from(
          new Intl.Segmenter('zh', { granularity: 'grapheme' }).segment(data.message),
          (s) => s.segment,
        )
      : Array.from(data.message);
  // Collapse excessive manual breaks and reflow long text without losing characters.
  function wrap(keepLines) {
    let line = '';
    const lines = [];
    for (const ch of split) {
      if (ch === '\n') {
        if (keepLines && line) {
          lines.push(line);
          line = '';
        } else if (!keepLines) line += ' ';
        continue;
      }
      if (ctx.measureText(line + ch).width > 880) {
        lines.push(line);
        line = '';
      }
      line += ch;
    }
    if (line) lines.push(line);
    return lines;
  }
  ctx.font = '40px ' + bodyFace;
  let lines = wrap(true);
  if (lines.length > 5) lines = wrap(false);
  ctx.fillStyle = '#fff6e6';
  lines.forEach((line, i) => ctx.fillText(line, 540, 1255 + (i - (lines.length - 1) / 2) * 66, 894));
  ctx.font = '36px ' + bodyFace;
  ctx.fillStyle = gold;
  ctx.fillText('—  ' + (data.from || '一位想念你的人') + '  —', 540, 1494, 884);
  return surface.toDataURL('image/png');
}
let generation = 0;
async function preview(data, incoming) {
  const id = ++generation;
  show('previewPanel');
  const title = $('#panelTitle'),
    img = $('.postcard img'),
    save = $('#save'),
    copy = $('#copy'),
    revise = $('.revise');
  title.textContent = '正在绘制贺卡…';
  const link = shareLink(data);
  copy.onclick = async () => {
    try {
      await navigator.clipboard.writeText(link);
      notify('贺卡链接已复制，可以发给朋友啦');
    } catch {
      const field = $('.fallback');
      field.hidden = false;
      field.value = link;
      field.focus();
      field.select();
      notify('请长按或手动复制下方链接');
    }
  };
  revise.textContent = incoming ? '我也要写一张' : '返回修改';
  revise.onclick = () => writeCard(incoming ? {} : data);
  img.hidden = true;
  save.disabled = true;
  try {
    const url = await makeCard(data);
    if (id !== generation || !img.isConnected) return;
    title.textContent = incoming ? '你收到一张圣诞贺卡' : '你的圣诞贺卡';
    img.src = url;
    img.alt = `致${data.to || '亲爱的朋友'}：${data.message} —— ${data.from || '一位想念你的人'}`;
    img.hidden = false;
    save.disabled = false;
    save.onclick = () => {
      const a = document.createElement('a');
      a.download = '星愿圣诞.png';
      a.href = url;
      dialog.append(a);
      a.click();
      a.remove();
      if (navigator.maxTouchPoints) notify('也可以长按贺卡图片保存');
    };
  } catch {
    if (id !== generation || !img.isConnected) return;
    title.textContent = '圣诞快乐';
    $('.postcard', title.parentElement)?.replaceChildren(
      document.createTextNode(
        `致${data.to || '亲爱的朋友'}：${data.message} —— ${data.from || '一位想念你的人'}`,
      ),
    );
    save.hidden = true;
    notify('暂时无法绘图，可复制链接分享文字祝福。', 3800);
  }
}
window.addEventListener('hashchange', receive);
receive();
