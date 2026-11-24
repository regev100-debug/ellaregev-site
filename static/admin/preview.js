/* Live preview in the editor: shows the page text roughly as it looks on the site (Hebrew, right-to-left, site fonts). */
(function () {
  if (!window.CMS) return;
  var h = window.h || (window.React && window.React.createElement);
  CMS.registerPreviewStyle('/assets/css/site.css');
  CMS.registerPreviewStyle('/admin/preview.css');

  function get(entry, k) { var v = entry.getIn(['data', k]); return v == null ? '' : v; }
  function list(entry, k) { var v = entry.getIn(['data', k]); return v && v.toJS ? v.toJS() : []; }

  function Page(props) {
    var e = props.entry, faq = list(e, 'faq'), summary = list(e, 'summary');
    return h('div', { dir: 'rtl', className: 'pv' },
      h('p', { className: 'eyebrow' }, get(e, 'nav') || 'תצוגה מקדימה'),
      h('h1', null, get(e, 'h1')),
      h('p', { className: 'lead' }, get(e, 'lead')),
      summary.length ? h('div', { className: 'tldr' }, h('p', { className: 'tldr-t' }, 'בקצרה'),
        h('ul', null, summary.map(function (s, i) { return h('li', { key: i }, s); }))) : null,
      h('div', { className: 'prose' }, props.widgetFor('body')),
      faq.length ? h('div', null, h('h2', null, 'שאלות נפוצות'),
        faq.map(function (f, i) { return h('details', { key: i, open: true, className: 'pv-faq' }, h('summary', null, f.q), h('p', null, f.a)); })) : null,
      h('div', { className: 'pv-seo' }, h('b', null, 'כך זה ייראה בגוגל:'),
        h('div', { className: 'pv-g-t' }, get(e, 'title')), h('div', { className: 'pv-g-d' }, get(e, 'description')))
    );
  }
  CMS.registerPreviewTemplate('practices', Page);
  CMS.registerPreviewTemplate('guides', Page);
  CMS.registerPreviewTemplate('about', Page);
})();
