/* EPOA self-check. Runs entirely in the browser: answers are never stored or sent anywhere. */
(function () {
  var form = document.getElementById('epoa-check');
  if (!form) return;
  var out = document.getElementById('check-result');
  var bar = form.querySelector('.check-progress span');
  var total = form.querySelectorAll('fieldset').length;

  function val(name) { var r = form.querySelector('input[name="' + name + '"]:checked'); return r ? r.value : null; }
  function answered() { var n = 0; form.querySelectorAll('fieldset').forEach(function (f) { if (f.querySelector('input:checked')) n++; }); return n; }

  form.addEventListener('change', function () {
    var n = answered();
    if (bar) { bar.style.width = (n / total * 100) + '%'; bar.parentNode.setAttribute('aria-valuenow', String(n)); }
  });

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    if (answered() < total) {
      var first = Array.prototype.find.call(form.querySelectorAll('fieldset'), function (f) { return !f.querySelector('input:checked'); });
      out.hidden = false;
      out.innerHTML = '<p class="check-missing">נשארו שאלות בלי תשובה. אפשר לבחור "לא בטוח/ה" אם אין תשובה ברורה.</p>';
      if (first) first.querySelector('input').focus();
      return;
    }
    var key;
    if (val('q1') === 'yes') key = 'have';
    else if (val('q2') !== 'yes') key = 'urgent';
    else {
      var score = (val('q3') === 'yes') + (val('q4') === 'yes') + (val('q5') !== 'yes') + (val('q6') === 'yes');
      key = score >= 2 ? 'now' : 'plan';
    }
    var tpl = document.getElementById('res-' + key);
    out.hidden = false;
    out.innerHTML = tpl.innerHTML;
    var h = out.querySelector('h2'); if (h) { h.setAttribute('tabindex', '-1'); h.focus(); }
    out.scrollIntoView({ behavior: 'smooth', block: 'start' });
    // Generic completion signal only (no answers, no result) — counted only if the visitor accepted analytics
    // (gtag/fbq exist only after consent). Meta gets a custom event so a "completed the check" audience can be built.
    try { if (window.gtag) window.gtag('event', 'self_check_complete'); } catch (err) {}
    try { if (window.fbq) window.fbq('trackCustom', 'SelfCheckComplete'); } catch (err) {}
  });

  form.addEventListener('reset', function () {
    out.hidden = true; out.innerHTML = '';
    if (bar) { bar.style.width = '0%'; bar.parentNode.setAttribute('aria-valuenow', '0'); }
  });
})();
