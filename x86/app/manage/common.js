/* 管理页共用小工具 */
(function (global) {
  var API = 'api/';

  var ICONS = {
    info: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/></svg>',
    warn: '<svg viewBox="0 0 24 24"><path d="M12 4l9 16H3z"/><path d="M12 10v4M12 17h.01"/></svg>',
    check: '<svg viewBox="0 0 24 24"><path d="M5 12l5 5L20 6"/></svg>',
    trash: '<svg viewBox="0 0 24 24"><path d="M4 7h16M9 7V5h6v2M6 7l1 13h10l1-13"/><path d="M10 11v6M14 11v6"/></svg>',
    import: '<svg viewBox="0 0 24 24"><path d="M12 3v12"/><path d="M8 11l4 4 4-4"/><path d="M4 17v3h16v-3"/></svg>',
    restore: '<svg viewBox="0 0 24 24"><path d="M4 12a8 8 0 1 0 2.3-5.6"/><path d="M4 5v6h6"/></svg>'
  };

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

  /* ---------------------------------------------------------- 站内弹窗 */
  function dialog(opt) {
    return new Promise(function (resolve) {
      var danger = opt.tone === 'danger';
      var mask = document.createElement('div');
      mask.className = 'modal-mask act';
      var box = document.createElement('div');
      box.className = 'modal dialog' + (danger ? ' is-danger' : '');
      box.setAttribute('role', 'dialog');
      box.setAttribute('aria-modal', 'true');

      if (opt.icon) {
        var ico = document.createElement('div');
        ico.className = 'modal-ico' + (danger ? ' danger' : '');
        ico.innerHTML = ICONS[opt.icon] || ICONS.info;
        box.appendChild(ico);
      }

      var title = document.createElement('div');
      title.className = 'modal-title';
      title.textContent = opt.title || '';
      box.appendChild(title);

      if (opt.text || opt.html) {
        var text = document.createElement('div');
        text.className = 'modal-text';
        if (opt.html) text.innerHTML = opt.html; else text.textContent = opt.text;
        box.appendChild(text);
      }

      var picked = null;
      if (opt.options && opt.options.length) {
        var list = document.createElement('div');
        list.className = 'modal-list';
        opt.options.forEach(function (o, i) {
          var row = document.createElement('button');
          row.type = 'button';
          row.className = 'modal-opt' + (i === 0 ? ' act' : '');
          var main = document.createElement('span');
          main.className = 'opt-main';
          main.textContent = o.label;
          row.appendChild(main);
          if (o.sub) {
            var sub = document.createElement('span');
            sub.className = 'opt-sub';
            sub.textContent = o.sub;
            row.appendChild(sub);
          }
          row.onclick = function () {
            Array.prototype.forEach.call(list.children, function (x) { x.classList.remove('act'); });
            row.classList.add('act');
            picked = o.value;
          };
          if (i === 0) picked = o.value;
          list.appendChild(row);
        });
        box.appendChild(list);
      }

      var acts = document.createElement('div');
      acts.className = 'modal-actions';
      var cancel = null;
      if (opt.cancelText !== null) {
        cancel = document.createElement('button');
        cancel.type = 'button';
        cancel.textContent = opt.cancelText || '取消';
        cancel.onclick = function () { done(opt.options ? null : false); };
        acts.appendChild(cancel);
      }
      var ok = document.createElement('button');
      ok.type = 'button';
      ok.className = danger ? 'primary danger' : 'primary';
      ok.textContent = opt.okText || '确定';
      ok.onclick = function () { done(opt.options ? picked : true); };
      acts.appendChild(ok);
      box.appendChild(acts);

      mask.appendChild(box);
      document.body.appendChild(mask);
      setTimeout(function () { ok.focus(); }, 30);

      function onKey(e) {
        if (e.key === 'Escape') { e.preventDefault(); done(opt.options ? null : false); }
        else if (e.key === 'Enter' && document.activeElement !== cancel) { e.preventDefault(); ok.click(); }
      }
      document.addEventListener('keydown', onKey);

      mask.addEventListener('mousedown', function (e) {
        if (e.target === mask) done(opt.options ? null : false);
      });

      var closed = false;
      function done(value) {
        if (closed) return;
        closed = true;
        document.removeEventListener('keydown', onKey);
        mask.classList.remove('act');
        setTimeout(function () {
          if (mask.parentNode) mask.parentNode.removeChild(mask);
        }, 180);
        resolve(value);
      }
    });
  }

  function confirm(opt) {
    return dialog(opt);
  }

  function alert(opt) {
    opt = opt || {};
    return dialog(Object.assign({ cancelText: null, okText: '知道了' }, opt)).then(function () {});
  }

  function choose(opt) {
    return dialog(Object.assign({ icon: 'restore' }, opt));
  }

  global.SB = {
    $: $, api: api, msg: msg, fmtUptime: fmtUptime, setDot: setDot,
    confirm: confirm, alert: alert, choose: choose
  };
})(window);
