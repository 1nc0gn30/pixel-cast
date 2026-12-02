/**
 * PixelCast mirror-preset share links (pure, no DOM).
 *
 * Encodes the Stream Configuration prefs + target device into a shareable
 * query string (?res=&br=&fps=&audio=&screenoff=&record=&device=) and parses
 * it back with strict allowlists. Prefill only — never launches a stream.
 *
 * UMD: works as window.PresetShare in the browser and as a CommonJS module
 * under node for unit tests.
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) {
    module.exports = factory();
  } else {
    root.PresetShare = factory();
  }
}(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  var RESOLS = ['720', '1080', '1440'];
  var BITRATES = ['2M', '4M', '8M', '16M'];
  var FPSS = ['30', '60'];
  var BOOLS = ['audio', 'screenoff', 'record'];

  function isIPv4(s) {
    if (typeof s !== 'string') return false;
    var parts = s.trim().split('.');
    if (parts.length !== 4) return false;
    for (var i = 0; i < 4; i++) {
      if (!/^\d{1,3}$/.test(parts[i])) return false;
      var n = parseInt(parts[i], 10);
      if (n < 0 || n > 255) return false;
    }
    return true;
  }

  function parsePreset(search) {
    var p;
    try {
      p = new URLSearchParams(search || '');
    } catch (e) {
      return null;
    }
    var out = {};
    if (p.has('res')) {
      var r = p.get('res');
      if (RESOLS.indexOf(r) >= 0) out.res = r;
    }
    if (p.has('br')) {
      var b = p.get('br');
      if (BITRATES.indexOf(b) >= 0) out.br = b;
    }
    if (p.has('fps')) {
      var f = p.get('fps');
      if (FPSS.indexOf(f) >= 0) out.fps = f;
    }
    BOOLS.forEach(function (k) {
      if (p.has(k)) {
        var v = p.get(k);
        if (v === '1') out[k] = true;
        else if (v === '0') out[k] = false;
      }
    });
    if (p.has('device')) {
      var d = p.get('device');
      if (isIPv4(d)) out.device = d.trim();
    }
    return Object.keys(out).length ? out : null;
  }

  function buildPresetQuery(o) {
    var p = new URLSearchParams();
    o = o || {};
    if (RESOLS.indexOf(o.res) >= 0) p.set('res', o.res);
    if (BITRATES.indexOf(o.br) >= 0) p.set('br', o.br);
    if (FPSS.indexOf(o.fps) >= 0) p.set('fps', o.fps);
    BOOLS.forEach(function (k) {
      if (o[k] === true) p.set(k, '1');
      else if (o[k] === false) p.set(k, '0');
    });
    if (isIPv4(o.device)) p.set('device', o.device.trim());
    return p.toString();
  }

  return {
    RESOLS: RESOLS,
    BITRATES: BITRATES,
    FPSS: FPSS,
    isIPv4: isIPv4,
    parsePreset: parsePreset,
    buildPresetQuery: buildPresetQuery
  };
}));
