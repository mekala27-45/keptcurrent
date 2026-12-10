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
    h('div', { className: 'note', dangerouslySetInnerHTML: { __html: member.note } }),
    h('table', null, h('tbody', null, member.claims.map(function (c) { return h(ClaimRow, { key: c.claimRef, claim: c }); }))));
}

function nextLocation(search) {
  const params = new URLSearchParams(search);
  return params.get('next') || '/';
}

function requestToken() {
  return Math.random().toString(36).slice(2) + Math.random().toString(36).slice(2);
}

function withDefaults(settings) {
  return merge({ pageSize: 20, theme: 'light' }, settings);
}

module.exports = { MemberPage, ClaimRow, nextLocation, requestToken, withDefaults };
