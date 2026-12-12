// Member portal views and helpers, written without JSX so they run under node --test.
const React = require('react');
const merge = require('lodash/merge');

const h = React.createElement;

function ClaimRow(props) {
  const c = props.claim;
  return h('tr', null, h('td', null, c.claimRef), h('td', null, c.status), h('td', null, c.amount));
}

function MemberPage(props) {
  const member = props.member;
  return h('main', null,
    h('h1', null, 'Claims for ', member.name),
    // MP-01: the note is a child, so React shows it as text instead of reading it as markup.
    h('div', { className: 'note' }, member.note),
    h('table', null, h('tbody', null, member.claims.map(function (c) { return h(ClaimRow, { key: c.claimRef, claim: c }); }))));
}

function nextLocation(search) {
  // MP-02: only a path inside the portal. A full address, or one that starts with // or /\,
  // would send the member to another site after sign in.
  const next = new URLSearchParams(search).get('next') || '/';
  if (!next.startsWith('/') || next.startsWith('//') || next.startsWith('/\\')) {
    return '/';
  }
  return next;
}

function requestToken() {
  // MP-03: sixteen bytes from the platform's secure random source, which a page cannot predict.
  const bytes = new Uint8Array(16);
  globalThis.crypto.getRandomValues(bytes);
  return Array.from(bytes, function (b) { return b.toString(16).padStart(2, '0'); }).join('');
}

function withDefaults(settings) {
  return merge({ pageSize: 20, theme: 'light' }, settings);
}

module.exports = { MemberPage, ClaimRow, nextLocation, requestToken, withDefaults };
