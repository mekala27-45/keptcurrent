// Practice checks. Each fails on main until its finding is fixed. Run: npm run test:practice
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const React = require('react');
const { renderToStaticMarkup } = require('react-dom/server');
const portal = require('../../src/portal');

test('MP-01 the member note is shown as text', () => {
  const member = { name: 'A', note: '<b>Ann</b>', claims: [] };
  const html = renderToStaticMarkup(React.createElement(portal.MemberPage, { member }));
  assert.ok(!html.includes('<b>Ann</b>'));
  assert.ok(html.includes('&lt;b&gt;Ann&lt;/b&gt;'));
});

test('MP-02 next location never leaves the portal', () => {
  for (const next of ['https://elsewhere.example/x', '//elsewhere.example/x']) {
    const loc = portal.nextLocation('?next=' + encodeURIComponent(next));
    assert.ok(loc.startsWith('/') && !loc.startsWith('//'), loc);
  }
});

test('MP-03 request tokens do not come from Math.random', () => {
  const source = fs.readFileSync(path.join(__dirname, '..', '..', 'src', 'portal.js'), 'utf8');
  assert.ok(!source.includes('Math.random'));
  assert.ok(portal.requestToken().length >= 16);
});
