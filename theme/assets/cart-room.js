/* The Cart Room — interaction layer. No dependencies. Everything here is decoration:
   the page works exactly the same with JS off. */
(function () {
  'use strict';
  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var canHover = window.matchMedia('(hover: hover)').matches;

  /* 1. Hero mascot: pupils follow the cursor; tap/click makes it wiggle. */
  function initMascot() {
    var mascot = document.querySelector('.cr-hero__mascot');
    if (!mascot) return;
    var look = mascot.querySelector('.cr-hero__look');
    var browL = mascot.querySelector('.cr-hero__brow--l'), browR = mascot.querySelector('.cr-hero__brow--r');
    if (look && canHover && !reduceMotion) {
      var raf = null, mx = 0, my = 0;
      function paint() {
        raf = null;
        var r = mascot.getBoundingClientRect();
        var cx = r.left + r.width / 2, cy = r.top + r.height * 0.45;
        // normalise against a short radius so small moves near the cart read as a sharp glance
        var dx = Math.max(-1, Math.min(1, (mx - cx) / 320));
        var dy = Math.max(-1, Math.min(1, (my - cy) / 260));
        look.setAttribute('transform', 'translate(' + (dx * 20).toFixed(1) + ' ' + (dy * 13).toFixed(1) + ')');
        if (browL && browR) {
          // cursor above: brows lift (surprised); below: brows drop (frown); to the side: one brow cocked
          var lift = -dy * 12;
          var tiltL = (-dy * 10) + (dx * 6), tiltR = (dy * 10) + (dx * 6);
          var yL = lift + dx * 5, yR = lift - dx * 5;
          browL.setAttribute('transform', 'translate(' + (dx * 6).toFixed(1) + ' ' + yL.toFixed(1) + ') rotate(' + tiltL.toFixed(1) + ' 132 134)');
          browR.setAttribute('transform', 'translate(' + (dx * 6).toFixed(1) + ' ' + yR.toFixed(1) + ') rotate(' + tiltR.toFixed(1) + ' 188 134)');
        }
      }
      window.addEventListener('mousemove', function (e) {
        mx = e.clientX; my = e.clientY;
        if (!raf) raf = requestAnimationFrame(paint);
      }, { passive: true });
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
