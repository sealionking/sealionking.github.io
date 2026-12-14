/* dev.wangjueju.cn — 交互脚本（照搬 pubentry：Matrix 雨 + 终端打字 + 滚动 reveal） */
(function () {
  'use strict';

  /* ── Matrix 雨（纯 canvas，绿色片假名列，照搬 founder-hero） ── */
  var canvas = document.querySelector('.hero-matrix');
  if (canvas && canvas.getContext) {
    var ctx = canvas.getContext('2d');
    var KATAKANA = 'アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲン0123456789ABCDEF';
    var cols = [];

    function resize() {
      var parent = canvas.parentElement;
      if (!parent) return;
      canvas.width = parent.clientWidth;
      canvas.height = parent.clientHeight;
      var fontSize = 14;
      var count = Math.floor(canvas.width / fontSize);
      cols = [];
      for (var i = 0; i < count; i++) {
        cols.push({
          x: i * fontSize,
          y: Math.random() * canvas.height * -1,
          speed: 2 + Math.random() * 4,
          opacity: 0.03 + Math.random() * 0.12,
        });
      }
    }
    resize();
    window.addEventListener('resize', resize);

    (function draw() {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      ctx.font = '14px monospace';
      for (var i = 0; i < cols.length; i++) {
        var c = cols[i];
        var ch = KATAKANA[Math.floor(Math.random() * KATAKANA.length)];
        ctx.fillStyle = 'rgba(0, 255, 65, ' + c.opacity + ')';
        ctx.fillText(ch, c.x, c.y);
        c.y += c.speed * 7;
        if (c.y > canvas.height) {
          c.y = Math.random() * -100;
          c.speed = 2 + Math.random() * 4;
        }
      }
      requestAnimationFrame(draw);
    })();
  }

  /* ── 终端打字（逐字 + 逐行，数据由 <script type="application/json" id="terminal-data"> 注入） ── */
  var dataEl = document.getElementById('terminal-data');
  var bodyEl = document.querySelector('.terminal-body');
  if (dataEl && bodyEl) {
    try {
      var lines = JSON.parse(dataEl.textContent);
    } catch (e) { lines = []; }

    var phase = 0, charIdx = 0;

    function lineClass(text) {
      if (text.indexOf('ACCESS GRANTED') !== -1) return 't-line-granted';
      if (text.indexOf('INITIALIZING') === 0) return 't-line-header';
      if (text.charAt(0) === '>') return 't-line-prompt';
      return 't-line-plain';
    }

    function render() {
      var html = '';
      for (var i = 0; i < lines.length; i++) {
        if (i > phase) break;
        var full = i < phase;
        var text = full ? lines[i] : lines[i].slice(0, charIdx);
        if (!text) continue;
        var cls = lineClass(lines[i]);
        html += '<div class="' + cls + '">';
        if (lines[i].charAt(0) === '>') html += '<span class="t-prompt-mark">❯</span>';
        html += text;
        if (i === phase && charIdx < lines[i].length) html += '<span class="t-caret"></span>';
        html += '</div>';
      }
      bodyEl.innerHTML = html;
    }

    function tick() {
      var line = lines[phase];
      if (!line) return; /* 全部打完，静默停在最后一行 */
      if (charIdx < line.length) {
        charIdx += 1;
        render();
        setTimeout(tick, 40 + Math.random() * 30);
      } else {
        phase += 1;
        charIdx = 0;
        render();
        if (phase < lines.length) setTimeout(tick, 600);
      }
    }
    if (lines.length) { render(); setTimeout(tick, 500); }
  }

  /* ── Follow-the-rabbit 箭头：平滑滚到 portal ── */
  var arrow = document.querySelector('.follow-arrow');
  var portal = document.getElementById('portal');
  if (arrow && portal) {
    arrow.addEventListener('click', function () {
      portal.scrollIntoView({ behavior: 'smooth' });
    });
  }

  /* ── reveal-on-scroll（IntersectionObserver，照搬 pubentry） ── */
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (en) {
          if (en.isIntersecting) {
            en.target.classList.add('is-visible');
            io.unobserve(en.target);
          }
        });
      },
      { threshold: 0.08 }
    );
    document.querySelectorAll('.reveal').forEach(function (el) { io.observe(el); });
  } else {
    document.querySelectorAll('.reveal').forEach(function (el) { el.classList.add('is-visible'); });
  }
})();
