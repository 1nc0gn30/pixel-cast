import assert from 'node:assert/strict';
import test from 'node:test';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const PresetShare = require('../public/preset_share.js');

test('isIPv4 accepts dotted quads, rejects junk', () => {
  assert.equal(PresetShare.isIPv4('100.64.0.10'), true);
  assert.equal(PresetShare.isIPv4('192.168.1.1'), true);
  assert.equal(PresetShare.isIPv4('999.1.1.1'), false);
  assert.equal(PresetShare.isIPv4('100.64.0'), false);
  assert.equal(PresetShare.isIPv4('evil.example'), false);
  assert.equal(PresetShare.isIPv4('100.64.0.10; rm -rf'), false);
  assert.equal(PresetShare.isIPv4(''), false);
  assert.equal(PresetShare.isIPv4(null), false);
});

test('parsePreset reads allowlisted prefs + device, drops hostile values', () => {
  const p = PresetShare.parsePreset('?res=1440&br=16M&fps=30&audio=0&screenoff=1&record=1&device=100.64.0.10');
  assert.deepEqual(p, { res: '1440', br: '16M', fps: '30', audio: false, screenoff: true, record: true, device: '100.64.0.10' });
  const bad = PresetShare.parsePreset('?res=9999&br=1G&fps=120&audio=yes&device=evil.example');
  assert.equal(bad, null);
  assert.equal(PresetShare.parsePreset(''), null);
  assert.equal(PresetShare.parsePreset('?foo=bar'), null);
});

test('parsePreset accepts partial params', () => {
  assert.deepEqual(PresetShare.parsePreset('?fps=30'), { fps: '30' });
  assert.deepEqual(PresetShare.parsePreset('?device=100.64.0.11'), { device: '100.64.0.11' });
});

test('buildPresetQuery round-trips through parsePreset', () => {
  const prefs = { res: '720', br: '4M', fps: '60', audio: true, screenoff: false, record: true, device: '100.64.0.12' };
  const q = PresetShare.buildPresetQuery(prefs);
  assert.deepEqual(PresetShare.parsePreset('?' + q), prefs);
});

test('buildPresetQuery drops invalid values silently', () => {
  const q = PresetShare.buildPresetQuery({ res: '9999', br: '8M', audio: 'yes', device: 'nope' });
  assert.ok(q.includes('br=8M'));
  assert.ok(!q.includes('res='));
  assert.ok(!q.includes('audio='));
  assert.ok(!q.includes('device='));
});
