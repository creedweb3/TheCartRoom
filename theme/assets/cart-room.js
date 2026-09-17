/* The Cart Room — interaction layer. No dependencies. Everything here is decoration:
   the page works exactly the same with JS off. */
(function () {
  'use strict';
  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var canHover = window.matchMedia('(hover: hover)').matches;

  /* 1. Hero mascot. The eye slits are the logo's own shapes; the expression system
     signed off on the concept board:
     - a dead zone around centre where the face is exactly the resting logo
       (no pupils, no morph) — "not looking anywhere" is a region, not a pixel;
     - beyond it, both slits open wide the SAME way whether you look up or down
       (shape says how far, the pupil says which way);
     - pupils are dots clipped inside the slits, radius 0 at rest, growing with
       distance so they fade in instead of popping. */
  function initMascot() {
    var mascot = document.querySelector('.cr-hero__mascot');
    if (!mascot) return;
    var look = mascot.querySelector('.cr-hero__look');
    var eyeL = mascot.querySelector('.cr-eye--l'), eyeR = mascot.querySelector('.cr-eye--r');
    var clipL = mascot.querySelector('.cr-eyec--l'), clipR = mascot.querySelector('.cr-eyec--r');
    var pupL = mascot.querySelector('.cr-pupil--l'), pupR = mascot.querySelector('.cr-pupil--r');

    function quad(oX, iX, cO, hO, cI, hI) {
      return 'M' + oX + ' ' + (cO - hO).toFixed(1) +
             ' L' + iX + ' ' + (cI - hI).toFixed(1) +
             ' L' + iX + ' ' + (cI + hI).toFixed(1) +
             ' L' + oX + ' ' + (cO + hO).toFixed(1) + ' Z';
    }

    function setEyes(rawDx, rawDy) {
      if (!eyeL || !eyeR || !look) return;
      /* dead zone: inner 28% of the range = fully at rest */
      var dist = Math.hypot(rawDx, rawDy) || 1e-9;
      var t = Math.max(0, Math.min(1, (dist - 0.28) / 0.72));
      var k = t / dist, dx = rawDx * k, dy = rawDy * k;
      /* symmetric morph: reacts to how far you look, not which way vertically */
      var m = Math.abs(dy);
      var tilt = 20 - m * 22 * (1 - Math.abs(dx) * 0.45);
      var open = 1 + m * 0.5;
      var oL = open * (1 - dx * 0.08), oR = open * (1 + dx * 0.08);
      var cI0 = 162 + tilt * 0.85;
      var dL = quad(112, 158, 162, 14 * oL, cI0, 11 * oL);
      var dR = quad(208, 162, 162, 14 * oR, cI0, 11 * oR);
      eyeL.setAttribute('d', dL); eyeR.setAttribute('d', dR);
      if (clipL && clipR) { clipL.setAttribute('d', dL); clipR.setAttribute('d', dR); }
      if (pupL && pupR) {
        var pr = (8 * Math.min(1, t * 1.7)).toFixed(1);
        var yC = (162 + cI0) / 2 + dy * 5.5;
        pupL.setAttribute('cx', (135 + dx * 10).toFixed(1)); pupL.setAttribute('cy', yC.toFixed(1)); pupL.setAttribute('r', pr);
        pupR.setAttribute('cx', (185 + dx * 10).toFixed(1)); pupR.setAttribute('cy', yC.toFixed(1)); pupR.setAttribute('r', pr);
      }
      look.setAttribute('transform', 'translate(' + (dx * 18).toFixed(1) + ' ' + (dy * 12).toFixed(1) + ')');
    }

    if (!reduceMotion) {
      if (canHover) {
        var raf = null, mx = 0, my = 0;
        window.addEventListener('mousemove', function (e) {
          mx = e.clientX; my = e.clientY;
          if (raf) return;
          raf = requestAnimationFrame(function () {
            raf = null;
            var r = mascot.getBoundingClientRect();
            var dx = Math.max(-1, Math.min(1, (mx - (r.left + r.width / 2)) / 300));
            var dy = Math.max(-1, Math.min(1, (my - (r.top + r.height * 0.45)) / 240));
            setEyes(dx, dy);
          });
        }, { passive: true });
      } else {
        /* no cursor to follow: cycle through little expressions, resting in between */
        var seq = [[0.7, -0.5], [0, 0], [-0.7, 0.5], [0.8, 0.4], [0, 0], [0, -0.9]];
        var cur = { x: 0, y: 0 }, step = -1;
        setInterval(function () {
          var target = seq[step = (step + 1) % seq.length];
          var from = { x: cur.x, y: cur.y }, t0 = null;
          function tween(ts) {
            if (t0 === null) t0 = ts;
            var p = Math.min(1, (ts - t0) / 600);
            p = 1 - Math.pow(1 - p, 3);
            cur.x = from.x + (target[0] - from.x) * p;
            cur.y = from.y + (target[1] - from.y) * p;
            setEyes(cur.x, cur.y);
            if (p < 1) requestAnimationFrame(tween);
          }
          requestAnimationFrame(tween);
        }, 2600);
      }
    }

    mascot.addEventListener('click', function () {
      if (reduceMotion) return;
      mascot.classList.remove('is-wiggling');
      void mascot.offsetWidth; // restart the animation
      mascot.classList.add('is-wiggling');
    });
    mascot.addEventListener('animationend', function (e) {
      if (e.animationName === 'cr-wiggle') mascot.classList.remove('is-wiggling');
    });
  }

  /* 2. Basket pill bumps whenever the cart contents change (Origin re-renders the bubble). */
  function initBasketBump() {
    var pill = document.getElementById('cart-icon-bubble');
    if (!pill || !('MutationObserver' in window)) return;
    var last = pill.textContent.trim();
    new MutationObserver(function () {
      var now = pill.textContent.trim();
      if (now === last) return;
      last = now;
      if (reduceMotion) return;
      pill.classList.remove('is-bumping');
      void pill.offsetWidth;
      pill.classList.add('is-bumping');
    }).observe(pill, { childList: true, subtree: true, characterData: true });
    pill.addEventListener('animationend', function () { pill.classList.remove('is-bumping'); });
  }

  /* 3. Section titles and big stickers "stamp" into place as they scroll in. */
  function initStamps() {
    var els = document.querySelectorAll('.cr-section__title, .cr-colhead__title, .cr-join__title, .cr-deal, .cr-receipt, .cr-eyebrow');
    if (!els.length) return;
    if (reduceMotion || !('IntersectionObserver' in window)) {
      els.forEach(function (el) { el.classList.add('cr-stamp', 'is-in'); });
      return;
    }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add('is-in'); io.unobserve(en.target); }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.2 });
    els.forEach(function (el) {
      var r = el.getBoundingClientRect();
      el.classList.add('cr-stamp');
      // already on screen at load: settle immediately, never hide first-paint content
      if (r.top < window.innerHeight && r.bottom > 0) el.classList.add('is-in'); else io.observe(el);
    });
  }

  /* 4. Deal countdown: nudge a digit when it changes. */
  function initTimerTicks() {
    var timers = document.querySelectorAll('[data-cr-timer]');
    if (!timers.length || reduceMotion || !('MutationObserver' in window)) return;
    timers.forEach(function (t) {
      t.querySelectorAll('.cr-timer__num').forEach(function (num) {
        new MutationObserver(function () {
          num.classList.remove('is-tick'); void num.offsetWidth; num.classList.add('is-tick');
        }).observe(num, { childList: true, characterData: true, subtree: true });
      });
    });
  }


  /* 5. Nicknames. Every department label is a .cr-flip (snippets/cart-room-dept-name.liquid):
     the real title and an aria-hidden nickname sticker in one grid cell. This schedules the
     swaps so the page feels alive without blinking in unison:
     - each group (header strip, departments grid, scrolling strip, phone menu) flips at most
       a couple of labels at once, picked at random, held 2.5–4s, then put back, then rested 9s;
     - the switch is weighted: shake & pop (CSS) most of the time, typewriter and scramble
       (JS text edits) now and then, and never two text-churn effects at the same moment;
     - the collection H1 is in the same rotation, just on a slower clock. */
  function initNicknames() {
    if (reduceMotion) return;
    var CHARS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ&!?#';
    var textBusy = 0;
    function rnd(lo, hi) { return lo + Math.random() * (hi - lo); }
    function caret() { var c = document.createElement('span'); c.className = 'cr-caret'; c.textContent = '|'; return c; }
    function wait(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }

    function runPop(f, toB) {
      var fit = f.classList.contains('cr-flip--fit');
      return new Promise(function (res) {
        /* a fitted flip (the collection H1) eases its box to the incoming word first so the count badge
           settles before the word lands; the CSS delays the incoming word by the same 0.45s */
        if (fit) { var to = f.querySelector(toB ? '.cr-flip__b' : '.cr-flip__a'); f.style.setProperty('--cr-w', to.getBoundingClientRect().width + 'px'); }
        f.classList.remove('is-b'); f.classList.add(toB ? 'cr-go-pop' : 'cr-back-pop');
        setTimeout(function () { f.classList.remove('cr-go-pop', 'cr-back-pop'); f.classList.toggle('is-b', toB); res(); }, fit ? 1050 : 720);
      });
    }
    function runType(f, toB) {
      var fa = f.querySelector('.cr-flip__a'), fb = f.querySelector('.cr-flip__b');
      var from = toB ? fa : fb, to = toB ? fb : fa, src = from.textContent, dst = to.textContent;
      textBusy++;
      return new Promise(function (res) {
        var i = src.length; from.style.opacity = 1; to.style.opacity = 0;
        var del = setInterval(function () {
          i--; from.textContent = src.slice(0, i); if (i > 0) from.appendChild(caret());
          if (i <= 0) {
            clearInterval(del); from.textContent = ''; from.style.opacity = 0; to.style.opacity = 1; to.textContent = '';
            var j = 0; var typ = setInterval(function () {
              j++; to.textContent = dst.slice(0, j); if (j < dst.length) to.appendChild(caret());
              if (j >= dst.length) { clearInterval(typ); to.textContent = dst; from.textContent = src; done(); }
            }, 55);
          }
        }, 40);
        function done() { fa.style.opacity = ''; fb.style.opacity = ''; f.classList.toggle('is-b', toB); textBusy--; res(); }
      });
    }
    function runScramble(f, toB) {
      var fa = f.querySelector('.cr-flip__a'), fb = f.querySelector('.cr-flip__b');
      var from = toB ? fa : fb, to = toB ? fb : fa, dst = to.textContent, n = dst.length, t = 0;
      textBusy++;
      return new Promise(function (res) {
        from.style.opacity = 0; to.style.opacity = 1;
        var iv = setInterval(function () {
          t++; var out = '';
          for (var k = 0; k < n; k++) out += (k < t - 3) ? dst[k] : (dst[k] === ' ' ? ' ' : CHARS[Math.floor(Math.random() * CHARS.length)]);
          to.textContent = out;
          if (t - 3 >= n) { clearInterval(iv); to.textContent = dst; fa.style.opacity = ''; fb.style.opacity = ''; f.classList.toggle('is-b', toB); textBusy--; res(); }
        }, 45);
      });
    }
    /* the fitted collection title types: letters are deleted then typed, and after every letter the box is
       re-measured to the visible text, so the count badge is pulled back and pushed out by the letters
       themselves — no box moving ahead of the word */
    function runTypeFit(f, toB) {
      var fa = f.querySelector('.cr-flip__a'), fb = f.querySelector('.cr-flip__b');
      var from = toB ? fa : fb, to = toB ? fb : fa, src = from.textContent, dst = to.textContent;
      var measure = function (el) { f.style.setProperty('--cr-w', el.getBoundingClientRect().width + 'px'); };
      textBusy++; f.classList.add('cr-typing');
      return new Promise(function (res) {
        var i = src.length; from.style.opacity = 1; to.style.opacity = 0;
        var del = setInterval(function () {
          i--; from.textContent = src.slice(0, i); if (i > 0) from.appendChild(caret()); measure(from);
          if (i <= 0) {
            clearInterval(del); from.textContent = ''; from.style.opacity = 0; to.style.opacity = 1; to.textContent = '';
            var j = 0; var typ = setInterval(function () {
              j++; to.textContent = dst.slice(0, j); if (j < dst.length) to.appendChild(caret()); measure(to);
              if (j >= dst.length) { clearInterval(typ); to.textContent = dst; from.textContent = src; measure(to); done(); }
            }, 58);
          }
        }, 42);
        function done() { setTimeout(function () { fa.style.opacity = ''; fb.style.opacity = ''; f.classList.remove('cr-typing'); f.classList.toggle('is-b', toB); textBusy--; res(); }, 100); }
      });
    }
    function pickSwitch(f) {
      if (f && f.classList.contains('cr-flip--fit')) return runTypeFit;
      if (textBusy > 0) return runPop;
      var r = Math.random();
      return r < 0.6 ? runPop : r < 0.85 ? runType : runScramble;
    }

    /* one scheduler per group */
    function schedule(flips, maxOn, pace) {
      if (!flips.length) return;
      var busy = 0, cooldown = new Map();
      function tick() {
        if (document.visibilityState === 'visible' && busy < maxOn) {
          var now = Date.now(), pool = flips.filter(function (f) { return !f._crBusy && (cooldown.get(f) || 0) < now; });
          if (pool.length) {
            var f = pool[Math.floor(Math.random() * pool.length)], go = pickSwitch(f), back = pickSwitch(f);
            f._crBusy = true; busy++;
            go(f, true)
              .then(function () { return wait(rnd(2500, 4000)); })
              .then(function () { return back(f, false); })
              .then(function () { f._crBusy = false; busy--; cooldown.set(f, Date.now() + 9000); });
          }
        }
        setTimeout(tick, rnd(pace[0], pace[1]));
      }
      setTimeout(tick, rnd(600, 1800));
    }
    var phone = window.matchMedia('(max-width: 749px)').matches;
    var flipsIn = function (sel) { return Array.prototype.slice.call(document.querySelectorAll(sel)); };
    schedule(flipsIn('.cr-depts__list .cr-flip'), phone ? 1 : 2, [1600, 3600]);
    schedule(flipsIn('.cr-depts-grid .cr-flip'), 1, [2400, 5000]);
    schedule(flipsIn('.cr-strip__group:not([aria-hidden]) .cr-flip'), 1, [2400, 5000]);

    /* phone menu: Origin's drawer prints plain link titles, so wrap them here from the JSON map */
    var mapEl = document.getElementById('cr-nicknames'), map = null;
    try { map = mapEl && JSON.parse(mapEl.textContent); } catch (e) { map = null; }
    if (map) {
      var wallFlips = [];
      var handleOf = function (href) { var m = href && href.match(/collections\/([^/?#]+)/); return m ? m[1] : null; };
      document.querySelectorAll('.menu-drawer__menu a[href*="collections/"], .menu-drawer__menu summary').forEach(function (el) {
        var a = el.tagName === 'A' ? el : el.parentElement.querySelector('.menu-drawer__submenu a[href*="collections/"]');
        var h = a && handleOf(a.getAttribute('href')); if (!h) return;
        /* a summary's first child link is a subcategory (dept-sub); walk back to the department key */
        if (!map[h]) { h = Object.keys(map).filter(function (k) { return h.indexOf(k + '-') === 0; })[0]; if (!h) return; }
        var textNode = null;
        for (var i = 0; i < el.childNodes.length; i++) { var n = el.childNodes[i]; if (n.nodeType === 3 && n.textContent.trim()) textNode = n; }
        var host = textNode || el.querySelector('span:not([class*="icon"])'); if (!host) return;
        var title = host.textContent.trim(); if (!title) return;
        var f = document.createElement('span'); f.className = 'cr-flip'; f.setAttribute('data-alt', map[h].alt);
        var sa = document.createElement('span'); sa.className = 'cr-flip__a'; sa.textContent = title;
        var sb = document.createElement('span'); sb.className = 'cr-flip__b cr-sk cr-sk--' + map[h].sk; sb.setAttribute('aria-hidden', 'true'); sb.textContent = map[h].alt;
        f.appendChild(sa); f.appendChild(sb);
        if (textNode) { el.replaceChild(f, textNode); } else { host.textContent = ''; host.appendChild(f); }
        wallFlips.push(f);
      });
      schedule(wallFlips, 1, [1800, 3800]);
    }

    /* collection H1: same flip as the nav pills, on a slower clock. The box is sized to the visible word
       (both children are absolute) so the product-count badge stays put beside whichever word is showing. */
    var h1 = document.querySelector('.cr-colhead__title .cr-flip--fit');
    if (h1) {
      var sizeH1 = function () { var el = h1.classList.contains('is-b') ? h1.querySelector('.cr-flip__b') : h1.querySelector('.cr-flip__a'); h1.style.setProperty('--cr-w', el.getBoundingClientRect().width + 'px'); };
      sizeH1(); window.addEventListener('resize', sizeH1);
      new MutationObserver(sizeH1).observe(h1, { attributes: true, attributeFilter: ['class'] });
      if (document.fonts && document.fonts.ready) document.fonts.ready.then(sizeH1);
      schedule([h1], 1, [7000, 14000]);
    }
  }

  function start() { initMascot(); initBasketBump(); initStamps(); initTimerTicks(); initNicknames(); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
