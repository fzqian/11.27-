
/* 卡内「要点版 / 完整版」：完整版左右两栏并排、各自滚动。
   数据在 #xfData，切到完整版才渲染（全站两千多条，不能进首屏 DOM）。
   由 注入对照块.py 生成，改配置重跑即可，别手改这一段。 */
(function () {
  var el = document.getElementById('xfData');
  if (!el) return;
  var D;
  try { D = JSON.parse(el.textContent); } catch (e) { return; }
  var MEDIA = { '图片': 1, '表情': 1, '文件': 1, '链接': 1, '语音': 1, '视频': 1, '聊天记录': 1, '14': 1, '28': 1 };

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
    });
  }

  /* marks: [[句子下标, 1=卡里用到 / 2=卡里标红绿的那句], ...]
     同一段会话被多组引用，标记按组传进来 —— 切 01 只标 01 用到的句子。
     tags: {句子下标: ["1","4"]} —— 这句在完成哪一项（①自我介绍 ②称呼客户 ③说明来意 ④客户回应）。
     一套口径来自《接通建联》页，颜色不另起一套。 */
  var TG = { '1': ['#2563EB', '①', '#E8EFFF'], '2': ['#0E9F6E', '②', '#E6F9F1'] };
  /* 句子上方那个小标签要写全：光一个 ④ 看到中间就忘了是啥意思。
     要点条（xf-band）里只留圈号，不重复名称。 */
  var TN = { '1': '4 问', '2': '动机与顾虑' };

  function render(t, marks, tags, notes) {
    if (!t || !t.m || !t.m.length) return '<div class="xf-empty">这段记录没有取到原文</div>';
    var M = {}, k;
    for (k = 0; k < (marks || []).length; k++) M[marks[k][0]] = marks[k][1];
    /* notes: [{i:完整版下标, k:'1', t:'一句要点'}] —— 在这条消息前插一条要点说明，
       和要点版里那条一模一样，切过去位置也对得上 */
    var NB = {};
    for (k = 0; k < (notes || []).length; k++) NB[notes[k].i] = notes[k];
    var out = [], lastDay = '';
    for (var i = 0; i < t.m.length; i++) {
      var m = t.m[i];
      if (NB[i]) {
        var NC = TG[NB[i].k] || ['#8A8A8A', '', '#F2F2F2'];
        out.push('<div class="xf-band xf-note" style="color:' + NC[0] + ';background:' + (NC[2] || '#F2F2F2')
          + ';border-left-color:' + NC[0] + '"><b>' + NC[1] + '</b> ' + esc(NB[i].t) + '</div>');
      }
      /* band 伪消息：[band, '', 文本, 字色, 底色]。定级核对那两条要按四问的
         红／绿分色，老数据没有 3、4 位，走默认样式，行为不变。 */
      if (m[0] === 'band') {
        var bc = m[3] || '', bb = m[4] || '';
        out.push('<div class="xf-band"' + (bc ? ' style="color:' + esc(bc)
          + ';border-left-color:' + esc(bc) + ';background:' + esc(bb || 'rgba(255,255,255,.72)') + '"' : '')
          + '>' + esc(m[2]) + '</div>');
        continue;
      }
      var day = String(m[1] || '').slice(0, 5);
      if (day && day !== lastDay) {
        /* t.lab 可选：按天给「10 月 7 日 周三 · 建联 → 讲证书」这种带标题的日头。
           不给就还是默认的小日期条，老页面行为不变。 */
        var L = (t.lab || {})[day];
        if (L) {
          out.push('<div class="xf-dayhd"><b>' + esc(L[0]) + '</b>'
            + (L[1] ? '<span>' + esc(L[1]) + '</span>' : '') + '</div>');
        } else {
          out.push('<div class="xf-day"><span>' + esc(day) + '</span></div>');
        }
        lastDay = day;
      }
      var who = m[0] === 'c' ? 'c' : 's';
      var f = M[i] || 0;
      var media = !!MEDIA[m[3]];
      var tg = (tags || {})[i] || [];
      var cls = 'xf-r ' + who + (media ? ' m' : '') + (tg.length ? ' tg' : '')
        + (f === 2 ? ' hit2' : (f === 1 ? ' hit1' : ''));
      var bcls = 'xf-bub' + (media ? ' media' : '');
      var tm = m[1] ? ' title="' + esc(m[1]) + '"' : '';
      var chips = '', bar = '';
      if (tg.length) {
        chips = '<div class="xf-chips">';
        for (var q = 0; q < tg.length; q++) {
          var C = TG[tg[q]] || ['#8A8A8A', ''];
          chips += '<span class="xf-chip" style="background:' + C[0] + '">' + C[1]
            + (TN[tg[q]] ? ' ' + TN[tg[q]] : '') + '</span>';
        }
        chips += '</div>';
        /* 一句同属两项时色条画双色（接通页的做法）——硬分段，不用渐变过渡 */
        var stops = [];
        for (var r = 0; r < tg.length; r++) {
          var c2 = (TG[tg[r]] || ['#8A8A8A'])[0];
          stops.push(c2 + ' ' + (100 * r / tg.length) + '%');
          stops.push(c2 + ' ' + (100 * (r + 1) / tg.length) + '%');
        }
        bar = '<i class="xf-tgbar" style="background:' +
          (tg.length > 1 ? 'linear-gradient(' + stops.join(',') + ')' : stops[0].split(' ')[0]) + '"></i>';
      }
      out.push('<div class="' + cls + '">' + chips
        + '<div class="xf-nm">' + (who === 'c' ? '客户' : '老师') + '</div>'
        + '<div class="' + bcls + '"' + tm + '>' + bar + esc(m[2]) + '</div></div>');
    }
    return out.join('');
  }

  /* 自己算位移，比 scrollIntoView 稳（嵌套滚动容器里 smooth 经常不动） */
  function center(chat, hit, smooth) {
    if (!hit) return false;
    var cr = chat.getBoundingClientRect(), hr = hit.getBoundingClientRect();
    var top = Math.max(0, chat.scrollTop + (hr.top - cr.top) - chat.clientHeight / 2 + hr.height / 2);
    if (smooth && chat.scrollTo) chat.scrollTo({ top: top, behavior: 'smooth' });
    else chat.scrollTop = top;
    return true;
  }

  function load(card, no) {
    var g = D.groups[no];
    if (!g) return;
    var chats = card.querySelectorAll('.xfchat');
    for (var i = 0; i < chats.length; i++) {
      if (chats[i].getAttribute('data-done')) continue;
      var side = chats[i].getAttribute('data-xside'), t, mk, tg = {}, nt = [];
      if (side === 'bad') { t = D.bad[g.bad] || {}; mk = t.marks || []; }
      else {
        t = D.good[g.good] || {};
        mk = (t.marks || {})[no];
        tg = (t.tags || {})[no] || {};
        nt = (t.notes || {})[no] || [];
      }
      chats[i].innerHTML = render(t, mk, tg, nt);
      chats[i].setAttribute('data-done', '1');
    }
  }

  function setMode(card, m) {
    var btns = card.querySelectorAll('.xrmode');
    for (var i = 0; i < btns.length; i++) {
      btns[i].classList.toggle('on', btns[i].getAttribute('data-xmode') === m);
    }
    var panes = card.querySelectorAll('[data-xmode-pane]');
    for (var j = 0; j < panes.length; j++) {
      panes[j].hidden = panes[j].getAttribute('data-xmode-pane') !== m;
    }
    if (m !== 'full') return;
    var no = card.getAttribute('data-xno');
    load(card, no);
    // 短记录：两侧各自停在对照处，一左一右同一屏看「同一处怎么答」。
    // 长记录（整条线索，如接通页 242 条）：回到开头 —— 硬居中会把日头和第一天开头挤出去，
    // 读者反而不知道从哪看起；要对齐到某一句用栏里的「跳到对照处」。
    var chats = card.querySelectorAll('.xfchat');
    /* 定级核对那两条是单栏、跨好几天 —— 居中到某一句会把开头和日头挤出去，
       这里一律从头读；要对齐到四问落点用栏里的「跳到四问落点」。 */
    var gz = card.closest('#gradezone');
    for (var k = 0; k < chats.length; k++) {
      var ch = chats[k];
      if (gz || ch.querySelectorAll('.xf-r').length > 60) { ch.scrollTop = 0; continue; }
      center(ch, ch.querySelector('.hit2') || ch.querySelector('.hit1'), false);
    }
    // 切完把「切换条 + 两栏」框进一屏：以切换条为锚，不用再上下找
    var wrap = card.querySelector('.xfwrap'), bar = card.querySelector('.xrmodes');
    if (!wrap || !bar) return;
    var rb = bar.getBoundingClientRect(), rw = wrap.getBoundingClientRect();
    if (rb.top < 66 || rw.bottom > window.innerHeight - 6) {
      var cur = window.pageYOffset || document.documentElement.scrollTop;
      var y = Math.max(0, cur + rb.top - 68);
      // 远距离用平滑滚动会拖两秒（主页面 html 还设了 scroll-behavior:smooth），
      // 这里临时关掉它直接跳；只在近处才滑一下
      if (Math.abs(y - cur) > window.innerHeight * 1.2) {
        var root = document.documentElement, old = root.style.scrollBehavior;
        root.style.scrollBehavior = 'auto';
        window.scrollTo(0, y);
        root.style.scrollBehavior = old;
      } else {
        window.scrollTo({ top: y, behavior: 'smooth' });
      }
    }
  }

  document.addEventListener('click', function (e) {
    var t = e.target;
    if (!t.closest) return;
    var b = t.closest('.xrmode');
    if (b) {
      var card = b.closest('article');
      if (card) setMode(card, b.getAttribute('data-xmode'));
      return;
    }
    var j = t.closest('.xfjump');
    if (j) {
      var col = j.closest('.xfcol');
      var chat = col && col.querySelector('.xfchat');
      if (!chat) return;
      if (!center(chat, chat.querySelector('.hit2') || chat.querySelector('.hit1'), true)) {
        var old = j.textContent;
        j.textContent = '这组没有标出的句子';
        setTimeout(function () { j.textContent = old; }, 1400);
      }
    }
  });
})();
