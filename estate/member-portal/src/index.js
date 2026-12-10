const React = require('react');
const ReactDOM = require('react-dom');
const axios = require('axios');
const portal = require('./portal');

axios.get('/api/me', { headers: { 'X-Request-Token': portal.requestToken() } }).then(function (res) {
  ReactDOM.render(React.createElement(portal.MemberPage, { member: res.data }), document.getElementById('root'));
});
