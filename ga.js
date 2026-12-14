// Mesure d'audience Google Analytics (propriété « baiddd8 », séparée du CV), chargée seulement après accord.
// Un seul fichier pour tout baiddd8.github.io : le choix est gardé pour tout le site (et /tipar, /creux…).
(function () {
  var ID = 'G-6B35FJ4385';
  var KEY = 'baiddd8-analytics';
  function get() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function set(v) { try { localStorage.setItem(KEY, v); } catch (e) {} }
  function load() {
    if (window.__gaLoaded) return; window.__gaLoaded = true;
    var s = document.createElement('script'); s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + ID;
    document.head.appendChild(s);
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { dataLayer.push(arguments); };
    gtag('js', new Date());
    gtag('config', ID, { anonymize_ip: true });
  }
  function banner() {
    var b = document.createElement('div');
    b.setAttribute('role', 'dialog'); b.setAttribute('aria-label', "Mesure d'audience");
    b.style.cssText = 'position:fixed;left:12px;right:12px;bottom:calc(12px + env(safe-area-inset-bottom,0px));z-index:9999;max-width:520px;margin:0 auto;'
      + 'background:#1f1419;color:#fff;border-radius:14px;padding:14px 16px;font:14px/1.45 system-ui,sans-serif;box-shadow:0 10px 30px rgba(0,0,0,.25);'
      + 'display:flex;flex-wrap:wrap;gap:10px;align-items:center';
    var t = document.createElement('span'); t.style.cssText = 'flex:1 1 100%';
    t.textContent = "J'aimerais savoir combien de personnes visitent ce site (Google Analytics, sans publicité). D'accord\u00a0?";
    function btn(label, primary, v) {
      var x = document.createElement('button'); x.type = 'button'; x.textContent = label;
      x.style.cssText = 'font:600 14px system-ui,sans-serif;border-radius:10px;padding:9px 14px;cursor:pointer;min-height:40px;'
        + (primary ? 'background:#fff;color:#1f1419;border:0' : 'background:transparent;color:#fff;border:1px solid rgba(255,255,255,.4)');
      x.onclick = function () { set(v); b.remove(); if (v === 'yes') load(); };
      return x;
    }
    var row = document.createElement('div'); row.style.cssText = 'display:flex;gap:8px;margin-left:auto';
    row.append(btn('Refuser', false, 'no'), btn('Accepter', true, 'yes'));
    b.append(t, row);
    document.body.appendChild(b);
  }
  var c = get();
  if (c === 'yes') load();
  else if (c !== 'no') {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', banner); else banner();
  }
  // Pour changer d'avis : un lien avec onclick="baiddd8Analytics()" rouvre le choix.
  window.baiddd8Analytics = function () { try { localStorage.removeItem(KEY); } catch (e) {} banner(); };
})();
