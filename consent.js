/*
 * Sideflow Games - cookie notice and analytics loader.
 *
 * Google Tag Manager (and so Google Analytics) is only loaded after consent:
 *   - EEA, UK, Switzerland, and anywhere the country cannot be determined:
 *     analytics stays OFF until the visitor clicks Accept.
 *   - Everywhere else: analytics runs, a small notice is shown once, and the
 *     visitor can click Decline at any time. A Global Privacy Control signal
 *     is treated as a decline.
 *
 * Country comes from IPinfo Lite (api.ipinfo.io). The token below is a public
 * browser token; restrict it to sideflowgames.com in the IPinfo dashboard.
 */
(function () {
  'use strict';

  var GTM_ID = 'GTM-P65GZXJW';
  var GA_ID = 'G-R6BKC3Z4EB';
  var IPINFO_TOKEN = 'ef5a532ad73594';
  var POLICY_URL = '/home/privacy';
  var CHOICE_KEY = 'sf_consent';
  var GEO_KEY = 'sf_geo';
  var CHOICE_DAYS = 365;
  var GEO_HOURS = 24;
  var LOOKUP_TIMEOUT_MS = 3000;
  var NOTICE_AUTOHIDE_MS = 15000;

  // EU 27 + Iceland, Liechtenstein, Norway + UK + Switzerland + crown dependencies.
  var STRICT = {};
  ('AT BE BG HR CY CZ DK EE FI FR DE GR HU IE IT LV LT LU MT NL PL PT RO SK SI ES SE ' +
   'IS LI NO GB CH GG JE IM').split(' ').forEach(function (c) { STRICT[c] = true; });

  window.dataLayer = window.dataLayer || [];
  function gtag() { window.dataLayer.push(arguments); }

  var gtmLoaded = false;
  var bannerEl = null;
  var hideTimer = null;

  /* ---------- storage helpers (never throw) ---------- */
  function read(key) {
    try { return JSON.parse(window.localStorage.getItem(key)); } catch (e) { return null; }
  }
  function write(key, value) {
    try { window.localStorage.setItem(key, JSON.stringify(value)); } catch (e) { /* ignore */ }
  }
  function ageMs(rec) { return rec && rec.t ? Date.now() - rec.t : Infinity; }

  /* ---------- analytics on / off ---------- */
  function loadGTM() {
    if (gtmLoaded) return;
    gtmLoaded = true;
    window['ga-disable-' + GA_ID] = false;
    gtag('consent', 'default', {
      analytics_storage: 'granted',
      ad_storage: 'denied',
      ad_user_data: 'denied',
      ad_personalization: 'denied'
    });
    (function (w, d, s, l, i) {
      w[l] = w[l] || [];
      w[l].push({ 'gtm.start': new Date().getTime(), event: 'gtm.js' });
      var f = d.getElementsByTagName(s)[0];
      var j = d.createElement(s);
      j.async = true;
      j.src = 'https://www.googletagmanager.com/gtm.js?id=' + i;
      if (f && f.parentNode) { f.parentNode.insertBefore(j, f); } else { d.head.appendChild(j); }
    })(window, document, 'script', 'dataLayer', GTM_ID);
  }

  function clearAnalyticsCookies() {
    var host = location.hostname;
    var parts = host.split('.');
    var domains = ['', host, '.' + host];
    if (parts.length > 2) { domains.push('.' + parts.slice(-2).join('.')); }
    document.cookie.split(';').forEach(function (c) {
      var name = c.split('=')[0].replace(/^\s+/, '');
      if (/^_ga/.test(name) || /^_gid/.test(name) || /^_gat/.test(name)) {
        domains.forEach(function (dom) {
          document.cookie = name + '=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/' +
            (dom ? '; domain=' + dom : '');
        });
      }
    });
  }

  function turnAnalyticsOn() { loadGTM(); window['ga-disable-' + GA_ID] = false; gtag('consent', 'update', { analytics_storage: 'granted' }); }
  function turnAnalyticsOff() {
    window['ga-disable-' + GA_ID] = true;
    if (gtmLoaded) { gtag('consent', 'update', { analytics_storage: 'denied' }); }
    clearAnalyticsCookies();
  }

  /* ---------- country lookup ---------- */
  function lookupCountry() {
    var cached = read(GEO_KEY);
    if (cached && /^[A-Z]{2}$/.test(cached.c) && ageMs(cached) < GEO_HOURS * 3600 * 1000) {
      return Promise.resolve(cached.c);
    }
    if (typeof fetch !== 'function') { return Promise.resolve(null); }
    var ctrl = typeof AbortController === 'function' ? new AbortController() : null;
    var timer = setTimeout(function () { if (ctrl) ctrl.abort(); }, LOOKUP_TIMEOUT_MS);
    var timeout = new Promise(function (resolve) { setTimeout(function () { resolve(null); }, LOOKUP_TIMEOUT_MS + 200); });
    var request = fetch('https://api.ipinfo.io/lite/me?token=' + encodeURIComponent(IPINFO_TOKEN), {
      signal: ctrl ? ctrl.signal : undefined,
      credentials: 'omit',
      referrerPolicy: 'strict-origin-when-cross-origin'
    }).then(function (r) { return r.ok ? r.json() : null; })
      .then(function (j) {
        clearTimeout(timer);
        var cc = j && typeof j.country_code === 'string' ? j.country_code.toUpperCase() : null;
        if (cc && /^[A-Z]{2}$/.test(cc)) { write(GEO_KEY, { c: cc, t: Date.now() }); return cc; }
        return null;
      })
      .catch(function () { clearTimeout(timer); return null; });
    return Promise.race([request, timeout]);
  }

  /* ---------- banner UI ---------- */
  var CSS =
    '#sf-consent{position:fixed;left:12px;right:12px;bottom:12px;z-index:2147483000;' +
    'max-width:980px;margin:0 auto;box-sizing:border-box;padding:16px 18px;' +
    'padding-bottom:calc(16px + env(safe-area-inset-bottom,0px));' +
    'background:#0B0B1A;color:#F2F0FF;border:1px solid rgba(25,240,255,.55);border-radius:14px;' +
    'box-shadow:0 0 0 1px rgba(255,43,214,.25),0 12px 40px -8px rgba(255,43,214,.45);' +
    'font:16px/1.5 Inter,"Space Grotesk",system-ui,-apple-system,"Segoe UI",Arial,sans-serif;' +
    'display:flex;flex-wrap:wrap;align-items:center;gap:12px 20px}' +
    '#sf-consent *{box-sizing:border-box}' +
    '#sf-consent .sf-text{flex:1 1 380px;margin:0}' +
    '#sf-consent .sf-title{display:block;font-weight:700;color:#19F0FF;letter-spacing:.04em;margin-bottom:2px}' +
    '#sf-consent a{color:#19F0FF;text-underline-offset:3px}' +
    '#sf-consent .sf-actions{display:flex;flex-wrap:wrap;gap:10px;flex:0 0 auto}' +
    '#sf-consent button{min-height:44px;min-width:110px;padding:0 20px;border-radius:10px;cursor:pointer;' +
    'font-family:inherit;font-weight:700;font-size:16px;line-height:1;border:2px solid #C6FF3D;background:#C6FF3D;color:#0B0B1A}' +
    '#sf-consent button.sf-secondary{background:transparent;color:#F2F0FF;border-color:#B4B2D6}' +
    '#sf-consent button:hover{filter:brightness(1.1)}' +
    '#sf-consent button:focus-visible,#sf-consent a:focus-visible{outline:3px solid #19F0FF;outline-offset:3px}' +
    '@media (max-width:560px){#sf-consent .sf-actions{width:100%}#sf-consent button{flex:1 1 0}}';

  function injectStyle() {
    if (document.getElementById('sf-consent-style')) return;
    var s = document.createElement('style');
    s.id = 'sf-consent-style';
    s.textContent = CSS;
    document.head.appendChild(s);
  }

  function hideBanner() {
    if (hideTimer) { clearTimeout(hideTimer); hideTimer = null; }
    if (bannerEl && bannerEl.parentNode) { bannerEl.parentNode.removeChild(bannerEl); }
    bannerEl = null;
    document.body.style.paddingBottom = '';
  }

  function el(tag, attrs, text) {
    var n = document.createElement(tag);
    if (attrs) { Object.keys(attrs).forEach(function (k) { n.setAttribute(k, attrs[k]); }); }
    if (text) { n.textContent = text; }
    return n;
  }

  function saveChoice(value, mode) {
    write(CHOICE_KEY, { v: value, m: mode, t: Date.now() });
  }

  function accept() { saveChoice('granted', 'explicit'); hideBanner(); turnAnalyticsOn(); }
  function decline() { saveChoice('denied', 'explicit'); hideBanner(); turnAnalyticsOff(); }

  /* kind: 'optin' (Accept / Decline) or 'notice' (Got it / Decline) */
  function showBanner(kind) {
    if (!document.body) { document.addEventListener('DOMContentLoaded', function () { showBanner(kind); }); return; }
    hideBanner();
    injectStyle();
    var box = el('div', { id: 'sf-consent', role: 'region', 'aria-label': 'Cookie notice' });
    var text = el('p', { 'class': 'sf-text' });
    text.appendChild(el('span', { 'class': 'sf-title' }, kind === 'optin' ? 'Cookies' : 'Cookie notice'));
    text.appendChild(document.createTextNode(kind === 'optin'
      ? 'Can we use Google Analytics cookies for anonymous visit statistics? It stays off unless you accept. '
      : 'This site uses Google Analytics cookies for anonymous visit statistics. You can keep browsing as normal, or decline. '));
    var link = el('a', { href: POLICY_URL }, 'Privacy Policy');
    text.appendChild(link);
    text.appendChild(document.createTextNode('.'));
    var actions = el('div', { 'class': 'sf-actions' });
    var yes = el('button', { type: 'button' }, kind === 'optin' ? 'Accept' : 'Got it');
    var no = el('button', { type: 'button', 'class': 'sf-secondary' }, 'Decline');
    yes.addEventListener('click', accept);
    no.addEventListener('click', decline);
    actions.appendChild(yes);
    actions.appendChild(no);
    box.appendChild(text);
    box.appendChild(actions);
    document.body.appendChild(box);
    bannerEl = box;
    document.body.style.paddingBottom = box.offsetHeight + 'px';
    if (kind === 'notice') {
      // Shown once. Ignoring it keeps analytics on; it fades away on its own.
      saveChoice('granted', 'implied');
      hideTimer = setTimeout(hideBanner, NOTICE_AUTOHIDE_MS);
    }
  }

  /* ---------- start ---------- */
  function gpcOn() { return navigator.globalPrivacyControl === true; }

  function start() {
    var choice = read(CHOICE_KEY);
    var fresh = choice && ageMs(choice) < CHOICE_DAYS * 86400000;

    // An explicit choice is always honoured, with no lookup.
    if (fresh && choice.m === 'explicit') {
      if (choice.v === 'granted') { loadGTM(); } else { window['ga-disable-' + GA_ID] = true; }
      return;
    }

    lookupCountry().then(function (cc) {
      var strict = !cc || STRICT[cc] === true;
      if (strict) { showBanner('optin'); return; }            // opt-in regions and unknowns
      if (gpcOn()) { window['ga-disable-' + GA_ID] = true; return; }  // GPC = decline
      loadGTM();                                               // everywhere else: on by default
      if (!(fresh && choice.m === 'implied')) { showBanner('notice'); }
    });
  }

  document.addEventListener('click', function (e) {
    var t = e.target;
    while (t && t !== document) {
      if (t.hasAttribute && t.hasAttribute('data-sf-cookie-settings')) {
        e.preventDefault();
        showBanner('optin');
        return;
      }
      t = t.parentNode;
    }
  });

  start();
})();
