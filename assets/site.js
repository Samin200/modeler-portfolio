/* ============================================================
   SAITREX — site behaviour
   No dependencies. Everything degrades gracefully.
   ============================================================ */
(function () {
  'use strict';

  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $  = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };

  /* ---------- footer year ---------- */
  var year = $('#year');
  if (year) year.textContent = new Date().getFullYear();

  /* ---------- sticky header state ---------- */
  var header = $('#siteHeader');
  if (header) {
    var onScroll = function () {
      header.classList.toggle('is-stuck', window.scrollY > 8);
    };
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
  }

  /* ---------- mobile nav ---------- */
  var toggle = $('#navToggle');
  var links  = $('#navLinks');
  if (toggle && links) {
    var setOpen = function (open) {
      links.classList.toggle('is-open', open);
      toggle.setAttribute('aria-expanded', String(open));
      toggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    };
    toggle.addEventListener('click', function () {
      setOpen(!links.classList.contains('is-open'));
    });
    $$('#navLinks a').forEach(function (a) {
      a.addEventListener('click', function () { setOpen(false); });
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') setOpen(false);
    });
  }

  /* ---------- scroll reveal ---------- */
  var reveals = $$('[data-reveal]');
  if (!reduceMotion && 'IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        entry.target.classList.add('is-in');
        io.unobserve(entry.target);
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -8% 0px' });
    reveals.forEach(function (el) { io.observe(el); });
  } else {
    reveals.forEach(function (el) { el.classList.add('is-in'); });
  }

  /* ============================================================
     CARD SLIDESHOWS
     Cycles images inside multi-image cards on a timer, pauses on
     hover/focus, and keeps the dots in sync. Clicking a dot jumps
     to that frame rather than opening the lightbox.
     ============================================================ */
  $$('.card, .callout').forEach(function (card) {
    var media = card.matches('.callout') ? $('.callout__media', card) : $('.card__media', card);
    if (!media) return;
    var imgs = $$('img', media);
    if (imgs.length < 2) return;

    var dots = $$('.card__dots i', card);
    var index = 0;
    var timer = null;
    var INTERVAL = 4200;

    function paint(next) {
      index = (next + imgs.length) % imgs.length;
      imgs.forEach(function (img, i) {
        img.classList.toggle('is-active', i === index);
      });
      dots.forEach(function (dot, i) {
        dot.classList.toggle('is-active', i === index);
      });
    }

    function play() {
      if (reduceMotion) return;
      stop();
      timer = window.setInterval(function () { paint(index + 1); }, INTERVAL);
    }
    function stop() {
      if (timer) { window.clearInterval(timer); timer = null; }
    }

    dots.forEach(function (dot, i) {
      dot.addEventListener('click', function (e) {
        e.stopPropagation();
        e.preventDefault();
        paint(i);
        play();
      });
    });

    card.addEventListener('mouseenter', stop);
    card.addEventListener('mouseleave', play);
    card.addEventListener('focusin', stop);
    card.addEventListener('focusout', play);
    document.addEventListener('visibilitychange', function () {
      document.hidden ? stop() : play();
    });

    paint(0);
    play();
  });

  /* ============================================================
     LIGHTBOX
     ============================================================ */
  var lb      = $('#lb');
  var lbImg   = $('#lbImg');
  var lbCount = $('#lbCount');
  var lbTitle = $('#lbTitle');
  var lbPrev  = $('#lbPrev');
  var lbNext  = $('#lbNext');
  var lbClose = $('#lbClose');

  var gallery = [];      // [{src, alt}]
  var cursor  = 0;
  var lastFocus = null;

  function renderLb() {
    var item = gallery[cursor];
    if (!item) return;
    lbImg.src = item.src;
    lbImg.alt = item.alt || '';
    lbCount.textContent = (cursor + 1) + ' / ' + gallery.length;
    var multi = gallery.length > 1;
    lbPrev.style.display = multi ? '' : 'none';
    lbNext.style.display = multi ? '' : 'none';
  }

  function openLb(media, card) {
    var imgs = $$('img', media);
    if (!imgs.length) return;

    // start on whichever frame the card is currently showing
    var active = imgs.findIndex(function (i) { return i.classList.contains('is-active'); });

    gallery = imgs.map(function (img) {
      return { src: img.currentSrc || img.src, alt: img.alt };
    });
    cursor = active > -1 ? active : 0;

    lbTitle.textContent = (card && card.dataset.title) || '';
    lastFocus = document.activeElement;

    lb.setAttribute('open', '');
    document.body.style.overflow = 'hidden';
    renderLb();
    lbClose.focus();
  }

  function closeLb() {
    lb.removeAttribute('open');
    document.body.style.overflow = '';
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }

  function step(dir) {
    if (gallery.length < 2) return;
    cursor = (cursor + dir + gallery.length) % gallery.length;
    renderLb();
  }

  $$('.card, .callout').forEach(function (card) {
    var media = card.matches('.callout') ? $('.callout__media', card) : $('.card__media', card);
    if (!media || !$$('img', media).length) return;

    card.addEventListener('click', function (e) {
      if (e.target.closest('.card__dots')) return;   // dots handle themselves
      openLb(media, card);
    });

    card.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        openLb(media, card);
      }
    });
  });

  if (lb) {
    lbClose.addEventListener('click', closeLb);
    lbPrev.addEventListener('click', function () { step(-1); });
    lbNext.addEventListener('click', function () { step(1); });

    // click the backdrop (not the image) to close
    lb.addEventListener('click', function (e) {
      if (e.target === lb || e.target.classList.contains('lb__stage')) closeLb();
    });

    document.addEventListener('keydown', function (e) {
      if (!lb.hasAttribute('open')) return;
      if (e.key === 'Escape') closeLb();
      if (e.key === 'ArrowLeft')  step(-1);
      if (e.key === 'ArrowRight') step(1);
    });

    // swipes
    var startX = null;
    lb.addEventListener('touchstart', function (e) {
      startX = e.changedTouches[0].clientX;
    }, { passive: true });
    lb.addEventListener('touchend', function (e) {
      if (startX === null) return;
      var dx = e.changedTouches[0].clientX - startX;
      if (Math.abs(dx) > 55) step(dx > 0 ? -1 : 1);
      startX = null;
    }, { passive: true });
  }

  /* ---------- copy discord handle ---------- */
  var copyBtn = $('#copyDiscord');
  if (copyBtn) {
    var copyLabel = $('#copyLabel');
    var original = copyLabel ? copyLabel.textContent : '';
    copyBtn.addEventListener('click', function () {
      var handle = 'saitodsora';
      var done = function () {
        if (!copyLabel) return;
        copyLabel.textContent = 'Copied';
        copyBtn.classList.add('is-copied');
        window.setTimeout(function () {
          copyLabel.textContent = original;
          copyBtn.classList.remove('is-copied');
        }, 1900);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(handle).then(done, done);
      } else {
        var ta = document.createElement('textarea');
        ta.value = handle;
        ta.style.position = 'fixed';
        ta.style.opacity = '0';
        document.body.appendChild(ta);
        ta.select();
        try { document.execCommand('copy'); } catch (err) {}
        document.body.removeChild(ta);
        done();
      }
    });
  }

  /* ---------- smooth anchor offset for sticky header ---------- */
  $$('a[href^="#"]').forEach(function (a) {
    a.addEventListener('click', function (e) {
      var id = a.getAttribute('href');
      if (id === '#' || id.length < 2) return;
      var target = document.querySelector(id);
      if (!target) return;
      e.preventDefault();
      var top = target.getBoundingClientRect().top + window.scrollY - 68;
      window.scrollTo({ top: top, behavior: reduceMotion ? 'auto' : 'smooth' });
      history.replaceState(null, '', id);
    });
  });

  /* ---------- hero parallax ----------
     The vehicle render drifts and settles as you scroll away from the top.
     Transform only, rAF-throttled, and switched off for reduced motion. */
  var heroFig = document.querySelector('.hero__figure img');
  if (heroFig && !reduceMotion) {
    var heroTarget = null;
    var heroSection = document.querySelector('.hero');
    var lastY = -1;
    var paint = function () {
      heroTarget = null;
      var y = window.scrollY;
      if (y === lastY) return;
      lastY = y;
      var limit = (heroSection ? heroSection.offsetHeight : 700) + 200;
      if (y > limit) return;           // out of view — stop doing work
      var t = Math.min(y / 620, 1);    // normalised 0..1 over the first screen
      // subtle: the frame lifts, the image inside drifts the other way
      heroFig.style.transform =
        'translate3d(0,' + (t * -14).toFixed(2) + 'px,0) scale(' + (1 + t * 0.045).toFixed(4) + ')';
    };
    var onHeroScroll = function () {
      if (heroTarget) return;
      heroTarget = window.requestAnimationFrame(paint);
    };
    window.addEventListener('scroll', onHeroScroll, { passive: true });
    paint();
  }

  /* ---------- DM screenshots open in the same viewer ---------- */
  var dmWrap = document.querySelector('[data-dm-gallery]');
  if (dmWrap) {
    var dmButtons = $$('.dm', dmWrap);
    var dmShots = $$('.dm img', dmWrap).map(function (img) {
      return { src: img.currentSrc || img.src, alt: img.alt };
    });
    dmButtons.forEach(function (btn, idx) {
      btn.addEventListener('click', function () {
        gallery = dmShots;
        cursor = idx;
        lbTitle.textContent = 'Client feedback';
        lastFocus = document.activeElement;
        lb.setAttribute('open', '');
        document.body.style.overflow = 'hidden';
        renderLb();
        lbClose.focus();
      });
    });
  }

})();
