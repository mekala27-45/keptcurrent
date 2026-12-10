const test = require('node:test');
const assert = require('node:assert');
const React = require('react');
const { renderToStaticMarkup } = require('react-dom/server');
const portal = require('../src/portal');

const member = { name: 'Pat Example', note: 'Prefers mail', claims: [{ claimRef: 'CLM-AAAA000001', status: 'PAID', amount: '10.00' }] };

test('member page shows the name and each claim', () => {
  const html = renderToStaticMarkup(React.createElement(portal.MemberPage, { member }));
  assert.match(html, /Pat Example/);
  assert.match(html, /CLM-AAAA000001/);
});

test('next location keeps a relative page', () => {
  assert.strictEqual(portal.nextLocation('?next=/claims'), '/claims');
  assert.strictEqual(portal.nextLocation(''), '/');
});

test('request tokens differ', () => {
  assert.notStrictEqual(portal.requestToken(), portal.requestToken());
});

test('settings take defaults', () => {
  assert.deepStrictEqual(portal.withDefaults({ theme: 'dark' }), { pageSize: 20, theme: 'dark' });
});
