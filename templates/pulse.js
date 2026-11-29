/* Cheetah Pulse client. Privacy notes: pulse/PRIVACY.md. Never throws, never blocks.
   <script async src=".../pulse.js" data-app="ID" data-endpoint="https://cheetah-pulse.SUB.workers.dev"></script>
   Counters: <span data-pulse="visits" hidden><b data-pulse-value></b> visits</span> (visitors, visits, live) */
(function (w) {
  var q = (w.pulse && w.pulse.q) || [];
  var off = true, send = function () {};
  w.pulse = { track: function (name) { try { if (!off) send('/v1/event', { name: String(name).slice(0, 40) }); } catch (e) {} } };
  try {
    var d = w.document, n = w.navigator || {}, loc = w.location, s = d.currentScript;
    var app = s && s.getAttribute('data-app');
    var ep = s && (s.getAttribute('data-endpoint') || '').replace(/\/+$/, '');
    if (!app || !ep) return;
    var ls = null;
    try { ls = w.localStorage; } catch (e) {}
    var get = function (k) { try { return ls ? ls.getItem(k) : null; } catch (e) { return null; } };
    var put = function (k, v) { try { if (!ls) return; if (v === null) ls.removeItem(k); else ls.setItem(k, v); } catch (e) {} };
    var p;
    try { p = new w.URLSearchParams(loc.search); } catch (e) { p = new w.URLSearchParams(''); }
    var mode = p.get('pulse');
    if (mode === 'optout') put('pulse:optout', '1');
    if (mode === 'optin') put('pulse:optout', null);
    var respect = s.getAttribute('data-respect-signals') !== 'false';
    off = get('pulse:optout') === '1' || mode === 'optout' || n.webdriver === true ||
      d.visibilityState === 'prerender' || loc.protocol === 'file:' ||
      /^(localhost|127\.|0\.0\.0\.0|\[::1\])/.test(loc.hostname || '') ||
      (respect && (n.globalPrivacyControl === true || n.doNotTrack === '1'));

    send = function (route, body) {
      try {
        body.app = app;
        if (mode === 'test') body.test = 1;
        var data = JSON.stringify(body), url = ep + route;
        if (n.sendBeacon && n.sendBeacon(url, new w.Blob([data], { type: 'text/plain' }))) return;
        if (w.fetch) w.fetch(url, { method: 'POST', body: data, keepalive: true, mode: 'no-cors', credentials: 'omit' })['catch'](function () {});
      } catch (e) {}
    };

    if (!off) {
      var seenKey = 'pulse:seen:' + app;
      var hit = { path: String(loc.pathname || '/').slice(0, 200), ref: String(d.referrer || '').slice(0, 300), 'new': get(seenKey) ? 0 : 1 };
      ['src', 'utm_source', 'utm_medium', 'utm_campaign'].forEach(function (k) { var v = p.get(k); if (v) hit[k] = String(v).slice(0, 60); });
      send('/v1/hit', hit);
      put(seenKey, '1');
      var beats = 0, timer = w.setInterval(function () {
        if (d.visibilityState !== 'visible') return;
        if (++beats > 15) { w.clearInterval(timer); return; }
        send('/v1/beat', {});
      }, 120000);
      for (var i = 0; i < q.length; i++) w.pulse.track(q[i]);
    }

    var els = d.querySelectorAll ? d.querySelectorAll('[data-pulse]') : [];
    if (els.length && w.fetch) {
      var ctl = w.AbortController ? new w.AbortController() : null;
      var t = w.setTimeout(function () { if (ctl) ctl.abort(); }, 3000);
      w.fetch(ep + '/v1/count?app=' + encodeURIComponent(app), { credentials: 'omit', signal: ctl ? ctl.signal : undefined })
        .then(function (r) { return r && r.ok ? r.json() : null; })
        .then(function (c) {
          w.clearTimeout(t);
          if (!c) return;
          for (var j = 0; j < els.length; j++) {
            var el = els[j], v = c[el.getAttribute('data-pulse')];
            if (typeof v !== 'number') continue;
            (el.querySelector('[data-pulse-value]') || el).textContent = v.toLocaleString();
            el.removeAttribute('hidden');
          }
        })['catch'](function () {});
    }
  } catch (e) {}
})(window);
