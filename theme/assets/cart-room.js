/* The Cart Room — interaction layer. No dependencies. Everything here is decoration:
   the page works exactly the same with JS off. */
(function () {
  'use strict';
  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var canHover = window.matchMedia('(hover: hover)').matches;

  /* 1. Hero mascot: the eye slits themselves aim, morph and emote — they double as
     eyes and eyebrows, so the expression lives in the shapes, not extra parts. */
  function initMascot() {
    var mascot = document.querySelector('.cr-hero__mascot');
    if (!mascot) return;
    var look = mascot.querySelector('.cr-hero__look');
    var eyeL = mascot.querySelector('.cr-eye--l');
    var eyeR = mascot.querySelector('.cr-eye--r');

    /* Each slit is a quad: an outer edge and an inner edge (base, left eye:
       outer x112 y148–176, inner x158 y168–190). dx/dy in [-1,1] reshape it:
       look up   -> inner corners lift past level (upturned) and both open wide;
       look down -> inner corners drop hard and the slits squeeze (glower);
       sideways  -> the near slit narrows while the far one opens (cocked brow). */
    function quad(outerX, innerX, tilt, open) {
      var hO = 14 * open, hI = 11 * open;      /* half-heights of the two edges */
      var cO = 162, cI = 162 + tilt * 0.85;    /* centre line of each edge */
      return 'M' + outerX + ' ' + (cO - hO).toFixed(1) +
             ' L' + innerX + ' ' + (cI - hI).toFixed(1) +
             ' L' + innerX + ' ' + (cI + hI).toFixed(1) +
             ' L' + outerX + ' ' + (cO + hO).toFixed(1) + ' Z';
    }
    function setEyes(dx, dy) {
      if (!eyeL || !eyeR) return;
      var tilt = 20 + dy * 26;                                   /* -6 upturned .. 46 glower */
      var open = 1 + Math.max(0, -dy) * 0.5 - Math.max(0, dy) * 0.45; /* 0.55 .. 1.5 */
      eyeL.setAttribute('d', quad(112, 158, tilt, open * (1 - dx * 0.22)));
      eyeR.setAttribute('d', quad(208, 162, tilt, open * (1 + dx * 0.22)));
      if (look) look.setAttribute('transform', 'translate(' + (dx * 18).toFixed(1) + ' ' + (dy * 12).toFixed(1) + ')');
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
        /* no cursor to follow: cycle through little expressions instead */
        var seq = [[0.7, -0.4], [0, -0.8], [-0.7, 0.3], [0.2, 0.7], [0, 0]];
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

  function start() { initMascot(); initBasketBump(); initStamps(); initTimerTicks(); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
