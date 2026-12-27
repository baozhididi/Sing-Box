/* 管理页共用小工具 */
(function (global) {
  var API = 'api/';

  function $(id) { return document.getElementById(id); }

  function api(path, opt) {
    opt = opt || {};
    return fetch(API + path, {
      method: opt.method || 'GET',
      headers: { 'Content-Type': 'application/json' },
      body: opt.body ? JSON.stringify(opt.body) : undefined,
      cache: 'no-store'
    }).then(function (r) {
      return r.json().catch(function () { return { ok: false, error: 'HTTP ' + r.status }; })
        .then(function (j) { j.__status = r.status; return j; });
    });
  }

  function msg(el, text, ok) {
    el.className = 'msg ' + (text ? (ok ? 'ok' : 'err') : '');
    el.textContent = text || '';
  }

  function fmtUptime(sec) {
    sec = sec || 0;
    if (sec < 60) return sec + ' 秒';
    var d = Math.floor(sec / 86400), h = Math.floor(sec % 86400 / 3600), m = Math.floor(sec % 3600 / 60);
    return (d ? d + ' 天 ' : '') + (h ? h + ' 小时 ' : '') + m + ' 分钟';
  }

  function setDot(el, running) {
    if (!el) return;
    el.className = 'dot ' + (running ? 'on' : 'off');
    el.title = running ? '运行中' : '未运行';
  }

  global.SB = { $: $, api: api, msg: msg, fmtUptime: fmtUptime, setDot: setDot };
})(window);
