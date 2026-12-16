/* Ella Regev Law — progressive enhancement only. The site works fully without JS. */
(function () {
  var d = document, root = d.documentElement;
  var cm = d.querySelector('meta[name="site-cfg"]');
  var cfg = { pixel: cm ? cm.getAttribute('data-pixel') : '', ga4: cm ? cm.getAttribute('data-ga4') : '' };

  // Missing images (e.g. portrait not uploaded yet): remove so the monogram background shows. No inline handlers (CSP).
  d.querySelectorAll('img[data-fallback]').forEach(function (img) {
    var drop = function () { img.remove(); };
    if (img.complete && img.naturalWidth === 0) drop(); else img.addEventListener('error', drop);
  });
  root.classList.add('js');

  // ---------- safe storage ----------
  function sget(store, k) { try { return window[store].getItem(k); } catch (e) { return null; } }
  function sset(store, k, v) { try { window[store].setItem(k, v); } catch (e) {} }

  // ---------- header / menu ----------
  var top = d.querySelector('.top');
  var onScroll = function () { if (top) top.classList.toggle('is-scrolled', window.scrollY > 8); };
  window.addEventListener('scroll', onScroll, { passive: true }); onScroll();

  var burger = d.querySelector('.burger'), nav = d.getElementById('nav');
  if (burger && nav) {
    var setOpen = function (open) { burger.setAttribute('aria-expanded', open ? 'true' : 'false'); nav.classList.toggle('is-open', open); };
    burger.addEventListener('click', function () { setOpen(burger.getAttribute('aria-expanded') !== 'true'); });
    d.addEventListener('keydown', function (e) { if (e.key === 'Escape') setOpen(false); });
    nav.addEventListener('click', function (e) { if (e.target.closest('a')) setOpen(false); });
  }

  // ---------- reveal on scroll ----------
  var els = d.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window && els.length) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('is-in'); io.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    els.forEach(function (el) { io.observe(el); });
  } else { els.forEach(function (el) { el.classList.add('is-in'); }); }

  // ---------- testimonials carousel ----------
  var qTrack = d.querySelector('.quotes');
  d.querySelectorAll('[data-q]').forEach(function (b) {
    b.addEventListener('click', function () {
      if (!qTrack) return;
      var step = qTrack.firstElementChild ? qTrack.firstElementChild.getBoundingClientRect().width + 18 : 400;
      qTrack.scrollBy({ left: (b.getAttribute('data-q') === 'next' ? -1 : 1) * step, behavior: 'smooth' });
    });
  });

  // ---------- attribution: first-touch UTM / click IDs (kept on this device, sent only with the form) ----------
  (function captureSource() {
    var q = new URLSearchParams(location.search), src = {};
    var tagged = q.get('utm_source') || q.get('fbclid') || q.get('gclid');
    // Keep the first source of the session, unless this visit comes from a tagged campaign link (last campaign wins).
    if (sget('sessionStorage', 'er_src') && !tagged) return;
    ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content'].forEach(function (k) { if (q.get(k)) src[k] = q.get(k).slice(0, 80); });
    if (!src.utm_source && q.get('fbclid')) { src.utm_source = 'facebook'; src.utm_medium = 'paid_or_social'; }
    if (!src.utm_source && q.get('gclid')) { src.utm_source = 'google'; src.utm_medium = 'cpc'; }
    src.landing_page = location.pathname;
    src.referrer = d.referrer ? (function () { try { return new URL(d.referrer).hostname; } catch (e) { return ''; } })() : '';
    sset('sessionStorage', 'er_src', JSON.stringify(src));
  })();
  function fillSource(form) {
    var src = {}; try { src = JSON.parse(sget('sessionStorage', 'er_src') || '{}'); } catch (e) {}
    Object.keys(src).forEach(function (k) { var i = form.querySelector('input[name="' + k + '"]'); if (i) i.value = src[k]; });
  }

  // ---------- consent + analytics / Meta Pixel (loaded only after opt-in) ----------
  var hasTrackers = !!(cfg.pixel || cfg.ga4), loaded = false;
  var banner = d.querySelector('.consent');
  function loadTrackers() {
    if (loaded || !hasTrackers) return; loaded = true;
    if (cfg.pixel) {
      /* Meta Pixel base code */
      !function (f, b, e, v, n, t, s) { if (f.fbq) return; n = f.fbq = function () { n.callMethod ? n.callMethod.apply(n, arguments) : n.queue.push(arguments) };
        if (!f._fbq) f._fbq = n; n.push = n; n.loaded = !0; n.version = '2.0'; n.queue = []; t = b.createElement(e); t.async = !0;
        t.src = v; s = b.getElementsByTagName(e)[0]; s.parentNode.insertBefore(t, s) }(window, d, 'script', 'https://connect.facebook.net/en_US/fbevents.js');
      window.fbq('init', cfg.pixel); window.fbq('track', 'PageView');
    }
    if (cfg.ga4) {
      var g = d.createElement('script'); g.async = true; g.src = 'https://www.googletagmanager.com/gtag/js?id=' + cfg.ga4; d.head.appendChild(g);
      window.dataLayer = window.dataLayer || []; window.gtag = function () { window.dataLayer.push(arguments); };
      window.gtag('js', new Date()); window.gtag('config', cfg.ga4, { anonymize_ip: true });
    }
  }
  function setConsent(v) { sset('localStorage', 'er_consent', v); if (banner) banner.hidden = true; if (v === 'granted') loadTrackers(); }
  if (hasTrackers) {
    var c = sget('localStorage', 'er_consent');
    if (c === 'granted') loadTrackers(); else if (!c && banner) banner.hidden = false;
  }
  d.querySelectorAll('[data-consent]').forEach(function (b) { b.addEventListener('click', function () { setConsent(b.getAttribute('data-consent')); }); });
  d.querySelectorAll('[data-consent-open]').forEach(function (b) {
    b.addEventListener('click', function () { if (banner) { banner.hidden = false; var f = banner.querySelector('button'); f && f.focus(); } });
  });

  // Conversion events: generic only — no form content, topic or personal data is sent to Meta/Google.
  function track(fbEvent, gaEvent, params) {
    if (!loaded) return;
    try { if (window.fbq && fbEvent) window.fbq('track', fbEvent); } catch (e) {}
    try { if (window.gtag && gaEvent) window.gtag('event', gaEvent, params || {}); } catch (e) {}
  }
  d.addEventListener('click', function (e) {
    var a = e.target.closest('a'); if (!a) return;
    var h = a.getAttribute('href') || '';
    if (h.indexOf('tel:') === 0) track('Contact', 'click_to_call', { method: 'phone' });
    else if (h.indexOf('wa.me/972') > -1) track('Contact', 'click_on_whatsapp', { method: 'whatsapp' });
    else if (h.indexOf('mailto:') === 0) track('Contact', 'click_email', { method: 'email' });
    else if (a.hasAttribute('data-share')) track(null, 'share', { method: a.getAttribute('data-share') });
  });

  // ---------- copy link ----------
  d.querySelectorAll('[data-copy]').forEach(function (b) {
    b.addEventListener('click', function () {
      var u = b.getAttribute('data-copy');
      var done = function () { b.classList.add('is-copied'); b.setAttribute('aria-label', 'הקישור הועתק'); setTimeout(function () { b.classList.remove('is-copied'); b.setAttribute('aria-label', 'העתקת קישור'); }, 1800); };
      if (navigator.clipboard) navigator.clipboard.writeText(u).then(done, function () {});
      track(null, 'share', { method: 'copy' });
    });
  });

  // ---------- contact forms: AJAX submit (Netlify Forms), graceful fallback ----------
  d.querySelectorAll('form[data-ajax]').forEach(function (form) {
    fillSource(form);
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var msg = form.querySelector('.form-msg'), btn = form.querySelector('button[type="submit"]');
      if (!form.checkValidity()) { form.reportValidity(); return; }
      var isLive = /ellaregev\.co\.il$|ellaregevlaw\.co\.il$|ellaregev\.com$|netlify\.app$/.test(location.hostname);
      if (!isLive) { msg.className = 'form-msg is-ok'; msg.textContent = 'תצוגה מקדימה: באתר החי הפנייה תישלח לתיבת הדוא״ל של המשרד.'; return; }
      btn.disabled = true;
      fillSource(form);
      fetch('/', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: new URLSearchParams(new FormData(form)).toString() })
        .then(function (r) { if (!r.ok) throw new Error(r.status); })
        .then(function () {
          form.reset(); msg.className = 'form-msg is-ok'; msg.textContent = 'תודה! הפנייה התקבלה ונחזור אליך בהקדם.';
          track('Lead', 'generate_lead', { form_type: form.getAttribute('name') === 'lecture' ? 'lecture' : 'consultation' });
        })
        .catch(function () {
          msg.className = 'form-msg is-err';
          msg.innerHTML = 'לא הצלחנו לשלוח את הטופס כרגע. אפשר לפנות ישירות בטלפון <a class="ltr" href="tel:+97225440044">02-5440044</a> או ב<a href="https://wa.me/972544868119">וואטסאפ</a>.';
        })
        .finally(function () { btn.disabled = false; msg.focus && msg.focus(); });
    });
  });

  var y = d.getElementById('year'); if (y) y.textContent = new Date().getFullYear();
  // years of experience (lawyer since data-since) stay current without a rebuild
  d.querySelectorAll('[data-since]').forEach(function (e) { var n = new Date().getFullYear() - (+e.getAttribute('data-since')); if (n > 0) e.textContent = n; });
})();
