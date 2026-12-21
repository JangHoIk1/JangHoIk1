(function () {
  'use strict';

  var appEl = document.getElementById('app');
  var footWeek = document.getElementById('foot-week');
  var state = { data: null, query: '', sort: 'split', brandQuery: '', currentDetailKey: null, watchQuery: '', watchlist: [] };
  var brandIndex = null;
  var DATA_URLS = ['data/latest.json', 'data/sample.json'];
  var SAMPLE_BRANDS = ['일본', '베트남', 'Stardew Valley', '서울아산병원', '숨고', 'ChatGPT', '다이렉트 결혼준비'];
  var WATCH_KEY = 'hanmoksori_watchlist_v1';

  function loadWatchlist() {
    try {
      var raw = JSON.parse(localStorage.getItem(WATCH_KEY) || '[]');
      return Array.isArray(raw) ? raw.filter(function (x) { return typeof x === 'string' && x; }) : [];
    } catch (e) { return []; }
  }

  function saveWatchlist() {
    try { localStorage.setItem(WATCH_KEY, JSON.stringify(state.watchlist || [])); } catch (e) { /* 저장소를 못 쓰면 이번 화면에서만 유지 */ }
  }

  function inWatchlist(name) { return (state.watchlist || []).indexOf(name) !== -1; }

  function addWatch(name) {
    if (!brandIndex || !brandIndex[name] || inWatchlist(name)) return false;
    state.watchlist.push(name);
    saveWatchlist();
    return true;
  }

  function removeWatch(name) {
    state.watchlist = (state.watchlist || []).filter(function (x) { return x !== name; });
    saveWatchlist();
  }

  var staticSnapshotEl = document.getElementById('static-snapshot');
  var staticSnapshotHTML = staticSnapshotEl ? staticSnapshotEl.outerHTML : '';
  var staticGenerated = staticSnapshotEl ? (staticSnapshotEl.getAttribute('data-generated') || '') : '';

  function esc(value) {
    return String(value == null ? '' : value)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  function fmtWeek(week) {
    if (!week) return '—';
    var m = /^(\d{4})-(\d{2})-(\d{2})/.exec(week);
    if (!m) return week;
    return m[1] + '년 ' + Number(m[2]) + '월 ' + Number(m[3]) + '일 주차';
  }

  function shortWeek(week) {
    var m = /^(\d{4})-(\d{2})-(\d{2})/.exec(week || '');
    if (!m) return week || '';
    return Number(m[2]) + '/' + Number(m[3]);
  }

  function deltaInfo(rank, prev) {
    if (prev === null || prev === undefined || prev === '') return { cls: 'new', text: 'NEW' };
    var d = Number(prev) - Number(rank);
    if (d > 0) return { cls: 'up', text: '▲' + d };
    if (d < 0) return { cls: 'down', text: '▼' + (-d) };
    return { cls: 'same', text: '–' };
  }

  function changeScore(cat) {
    var sum = 0;
    (cat.ranking || []).slice(0, 10).forEach(function (r) {
      if (r.previous_rank !== null && r.previous_rank !== undefined) {
        sum += Math.abs(Number(r.previous_rank) - Number(r.rank));
      }
    });
    return sum;
  }

  function searchWord(cat) {
    var parts = [cat.name, cat.key];
    (cat.ranking || []).slice(0, 5).forEach(function (r) { parts.push(r.name); });
    return parts.join(' ').toLowerCase();
  }

  function filteredCategories() {
    var q = state.query.trim().toLowerCase();
    var list = (state.data.categories || []).slice();
    if (q) {
      list = list.filter(function (c) { return searchWord(c).indexOf(q) !== -1; });
    }
    var sorters = {
      split: function (a, b) {
        return (b.agreement.distinct_tops - a.agreement.distinct_tops) ||
          (a.agreement.count - b.agreement.count) ||
          String(a.name).localeCompare(String(b.name), 'ko');
      },
      consensus: function (a, b) {
        return (b.agreement.count - a.agreement.count) ||
          (a.agreement.distinct_tops - b.agreement.distinct_tops) ||
          String(a.name).localeCompare(String(b.name), 'ko');
      },
      change: function (a, b) {
        return (changeScore(b) - changeScore(a)) || String(a.name).localeCompare(String(b.name), 'ko');
      }
    };
    list.sort(sorters[state.sort] || sorters.split);
    return list;
  }

  function agreementBadge(cat) {
    var a = cat.agreement || {};
    var count = Number(a.count || 0);
    var total = Number(a.total || 0);
    var cls = 'b-low';
    if (total > 0 && count === total) cls = 'b-6';
    else if (total > 0 && count >= total - 1) cls = 'b-5';
    else if (total > 0 && count >= Math.ceil(total * 0.66)) cls = 'b-4';
    var label = (total > 0 && count === total) ? '만장일치 ' + count + '/' + total : count + '/' + total + ' 동의';
    return '<span class="badge ' + cls + '">' + esc(label) + '</span>';
  }

  function cardHTML(cat) {
    var top = (cat.ranking || [])[0];
    var agree = (cat.agreement || {}).count || 0;
    var total = (cat.agreement || {}).total || 0;
    var dots = '';
    (cat.surfaces || []).forEach(function (s) {
      dots += '<span class="dot ' + (s.agrees ? 'on' : 'off') + '" title="' + esc((s.name || '') + ': ' + (s.top_name || '언급 없음')) + '"></span>';
    });
    var delta = top ? deltaInfo(top.rank, top.previous_rank) : null;
    return '' +
      '<button class="card" type="button" data-key="' + esc(cat.key) + '" aria-label="' + esc(cat.name) + ' 자세히 보기">' +
        '<div class="card-top"><span class="cat-name">' + esc(cat.name) + '</span>' + agreementBadge(cat) + '</div>' +
        '<div class="card-mid">' +
          (top ? '<span class="ranknum">1</span><span class="top-name">' + esc(top.name) + '</span><span class="delta ' + delta.cls + '">' + esc(delta.text) + '</span>' : '<span class="top-name">순위 없음</span>') +
        '</div>' +
        '<div class="dots" aria-label="AI ' + total + '곳 중 ' + agree + '곳이 같은 1위를 언급">' + dots + '</div>' +
        '<div class="card-sub">질문 ' + esc(cat.questions) + '개 · 브랜드 ' + esc(cat.brands) + '개 · 1위 ' + esc((cat.agreement || {}).distinct_tops || 0) + '곳에서 갈림</div>' +
      '</button>';
  }

  function listHTML() {
    var list = filteredCategories();
    if (!list.length) {
      return '<div class="empty">' +
        '<p><strong>‘' + esc(state.query.trim()) + '’</strong>와 맞는 카테고리가 없습니다.</p>' +
        '<p class="empty-hint">카테고리 이름이나 상위 5개 브랜드 이름으로 찾을 수 있습니다. (예: 여행, 병원, Stardew Valley)</p>' +
        '<button type="button" class="ghost-btn clear-search">검색어 지우기</button>' +
      '</div>';
    }
    return list.map(cardHTML).join('');
  }

  function topMovers(cats, n) {
    var movers = [];
    (cats || []).forEach(function (cat) {
      (cat.ranking || []).slice(0, 10).forEach(function (r) {
        if (r.previous_rank === null || r.previous_rank === undefined) return;
        var d = Number(r.previous_rank) - Number(r.rank);
        if (d !== 0) {
          movers.push({ catKey: cat.key, catName: cat.name, brand: r.name, rank: r.rank, prev: r.previous_rank, delta: d });
        }
      });
    });
    movers.sort(function (a, b) {
      return (Math.abs(b.delta) - Math.abs(a.delta)) || (b.delta - a.delta) || (a.rank - b.rank) ||
        String(a.catName).localeCompare(String(b.catName), 'ko');
    });
    return movers.slice(0, n);
  }

  function moversHTML(cats) {
    var list = topMovers(cats, 4);
    if (!list.length) return '';
    var prevWeek = (state.data.meta || {}).previous_week;
    var items = list.map(function (m) {
      var d = m.delta > 0 ? { cls: 'up', text: '▲' + m.delta } : { cls: 'down', text: '▼' + (-m.delta) };
      return '<a class="mover" href="#/c/' + encodeURIComponent(m.catKey) + '">' +
        '<span class="mover-cat">' + esc(m.catName) + '</span>' +
        '<span class="mover-brand">' + esc(m.brand) + '</span>' +
        '<span class="delta ' + d.cls + '">' + esc(d.text) + '</span>' +
        '<span class="mover-ranks">' + esc(m.prev) + '위 → ' + esc(m.rank) + '위</span>' +
      '</a>';
    }).join('');
    return '<section class="movers" aria-label="이번 주 순위 변동 하이라이트">' +
      '<div class="movers-head"><h3>이번 주 주목할 순위 변동</h3><span class="hint">상위 10위 안 · 지난주' + (prevWeek ? ' (' + esc(shortWeek(prevWeek)) + ' 주차)' : '') + ' 대비</span></div>' +
      '<div class="movers-list">' + items + '</div>' +
    '</section>';
  }

  function renderHome() {
    var cats = state.data.categories || [];
    var total = cats.length;
    var unanimous = cats.filter(function (c) {
      var a = c.agreement || {};
      return a.total > 0 && a.count === a.total;
    }).length;
    var split = total - unanimous;
    var meta = state.data.meta || {};
    var notice = meta.is_sample ? '<div class="notice">' + esc(meta.sample_notice || '예시 데이터입니다. 실제 측정값이 아닙니다.') + '</div>' : '';

    var html = '' +
      notice +
      '<section class="summary" aria-label="이번 주 요약">' +
        '<div class="stat"><b>' + total + '</b><span>조사한 카테고리</span></div>' +
        '<div class="stat"><b>' + unanimous + '</b><span>AI 6곳 만장일치</span></div>' +
        '<div class="stat warn"><b>' + split + '</b><span>AI마다 1위가 갈림</span></div>' +
      '</section>' +
      '<p class="intro">AI에게 맛집·선물·여행지를 물을 때, GPT-6 Luna에게 묻느냐 Claude Haiku 5.5나 네이버 AI에게 묻느냐에 따라 1위가 달라질 수 있습니다. 한목소리는 이번 주 측정에서 AI 6곳이 <strong>같은 1위</strong>를 꼽은 카테고리와 <strong>갈린</strong> 카테고리를 나눠 보여 드립니다.</p>' +
      moversHTML(cats) +
      '<div class="controls">' +
        '<div class="search"><input id="q" type="search" placeholder="카테고리나 브랜드로 찾기 (예: 식품, 여행, 반려동물)" aria-label="카테고리 검색" value="' + esc(state.query) + '"></div>' +
        '<div class="sort" role="group" aria-label="정렬">' +
          '<button type="button" data-sort="split" aria-pressed="' + (state.sort === 'split') + '">갈린 순</button>' +
          '<button type="button" data-sort="consensus" aria-pressed="' + (state.sort === 'consensus') + '">만장일치 순</button>' +
          '<button type="button" data-sort="change" aria-pressed="' + (state.sort === 'change') + '">순위 변동 큰 순</button>' +
        '</div>' +
        '<div class="actions">' +
          '<button type="button" id="csv-home" class="ghost-btn" title="현재 검색·정렬 결과를 CSV로 저장">CSV 내보내기</button>' +
          '<a class="ghost-btn" href="#/b">브랜드 역검색 →</a>' +
        '</div>' +
      '</div>' +
      '<div class="cards" id="cards">' + listHTML() + '</div>';
    appEl.innerHTML = html;
  }

  function renderList() {
    var el = document.getElementById('cards');
    if (el) el.innerHTML = listHTML();
  }

  function surfaceHTML(s) {
    var cls = s.agrees ? 'agree' : 'disagree';
    return '' +
      '<div class="surface ' + cls + '">' +
        '<div class="s-name">' + esc(s.name) + '</div>' +
        '<div class="s-top">' + esc(s.top_name || '언급 없음') + '</div>' +
        '<div class="s-m">' + (s.top_name ? '최근 4주 ' + esc(s.mentions) + '건 언급' + (s.agrees ? ' · 한목소리' : ' · 다른 선택') : '최근 4주 언급 없음') + '</div>' +
      '</div>';
  }

  function renderDetail(key) {
    var cats = state.data.categories || [];
    var cat = null;
    for (var i = 0; i < cats.length; i++) { if (cats[i].key === key) { cat = cats[i]; break; } }
    if (!cat) {
      state.currentDetailKey = null;
      appEl.innerHTML = '<div class="detail"><div class="detail-actions"><button class="back" type="button">← 목록으로</button></div><div class="empty"><p><strong>‘' + esc(key) + '’</strong> 카테고리는 이번 동기화에 들어 있지 않습니다.</p><p class="empty-hint">목록에서 다른 카테고리를 골라 주세요.</p></div></div>';
      return;
    }
    state.currentDetailKey = key;
    var a = cat.agreement || {};
    var count = Number(a.count || 0);
    var total = Number(a.total || 0);
    var consensus = a.consensus_name || ((cat.ranking || [])[0] || {}).name || '';
    var week = cat.week_start || (state.data.meta || {}).week_start;
    var verdictText;
    if (total > 0 && count === total) {
      verdictText = '<span class="big">' + total + '곳 모두 ' + esc(consensus) + '를 가장 많이 언급했습니다.</span>';
    } else if (total > 0) {
      verdictText = '<span class="big">' + total + '곳 중 ' + count + '곳</span>이 ' + esc(consensus) + '를 가장 많이 언급했습니다.<br>1위가 ' + esc(a.distinct_tops || 0) + '갈래로 갈렸습니다.';
    } else {
      verdictText = '표면별 언급 데이터가 아직 없습니다.';
    }

    var surfacesHtml = (cat.surfaces || []).map(surfaceHTML).join('');

    var rows = (cat.ranking || []).map(function (r) {
      var d = deltaInfo(r.rank, r.previous_rank);
      var score = (typeof r.score === 'number') ? r.score.toFixed(2) : esc(r.score);
      return '<tr' + (r.rank === 1 ? ' class="first"' : '') + '>' +
        '<td class="rank">' + esc(r.rank) + '</td>' +
        '<td class="brand"><a class="brand-link" href="#/b/' + encodeURIComponent(r.name) + '" title="‘' + esc(r.name) + '’ 브랜드 역검색으로 보기">' + esc(r.name) + '</a></td>' +
        '<td><span class="delta ' + d.cls + '">' + esc(d.text) + '</span></td>' +
        '<td class="num">' + score + '</td>' +
      '</tr>';
    }).join('');

    var hist = cat.history || {};
    var weeks = hist.weeks || [];
    var histHtml = '';
    if (weeks.length && (hist.series || []).length) {
      var head = weeks.map(function (w) { return '<th class="num">' + esc(shortWeek(w)) + '</th>'; }).join('');
      var hrows = (hist.series || []).map(function (s) {
        var cells = (s.ranks || []).map(function (rk) {
          return '<td class="wk' + (rk === 1 ? ' top' : '') + '">' + (rk == null ? '—' : esc(rk) + '위') + '</td>';
        }).join('');
        return '<tr><td class="brand">' + esc(s.name) + '</td>' + cells + '</tr>';
      }).join('');
      histHtml = '<div class="history-wrap"><table class="history"><thead><tr><th>최근 4주</th>' + head + '</tr></thead><tbody>' + hrows + '</tbody></table></div>';
    }

    var metaWin = (state.data.meta || {}).window || {};
    var winTxt = (metaWin.from_week && metaWin.to_week) ? ' (' + metaWin.from_week + '~' + metaWin.to_week + ')' : '';
    var genrankUrl = 'https://www.genrank.com/ko-kr/c/' + encodeURIComponent(cat.key);
    var html = '' +
      '<div class="detail">' +
        '<div class="detail-actions">' +
          '<button class="back" type="button">← 목록으로</button>' +
          '<button class="ghost-btn" type="button" data-csv-detail="' + esc(cat.key) + '" title="이 카테고리 상위 10위와 AI별 언급 수를 CSV로 저장">이 카테고리 CSV</button>' +
          '<a class="ghost-btn" href="#/b/' + encodeURIComponent(consensus) + '">‘' + esc(consensus) + '’ 브랜드 역검색 →</a>' +
        '</div>' +
        '<h2>' + esc(cat.name) + '</h2>' +
        '<p class="meta">질문 ' + esc(cat.questions) + '개 · 브랜드 ' + esc(cat.brands) + '개 · 측정 주 ' + esc(fmtWeek(week)) + ' · 출처: GenRank.com</p>' +
        '<section class="verdict' + (count === total ? '' : ' low') + '">' +
          '<div class="score">' + count + '/' + total + '</div>' +
          '<p>' + verdictText + '</p>' +
        '</section>' +
        '<section class="section">' +
          '<h3>AI 6곳이 가장 많이 언급한 브랜드</h3>' +
          '<p class="hint">최근 4주' + esc(winTxt) + ' 표면별 언급 수 기준입니다. GenRank.com 종합 순위(가중 합산)와는 다를 수 있습니다.</p>' +
          '<div class="surfaces">' + surfacesHtml + '</div>' +
        '</section>' +
        '<section class="section">' +
          '<h3>이번 주 GenRank 순위 (상위 10)</h3>' +
          '<p class="hint">GenRank.com 점수는 같은 카테고리·같은 주 안에서만 비교할 수 있습니다. 순위는 AI 추천 빈도이며 품질이나 판매 순위가 아닙니다. 브랜드 이름을 누르면 해당 브랜드의 AI별 순위를 볼 수 있습니다.</p>' +
          '<div class="table-wrap"><table><thead><tr><th>순위</th><th>브랜드</th><th>지난주 대비</th><th class="num">GenRank 점수</th></tr></thead><tbody>' + rows + '</tbody></table></div>' +
        '</section>' +
        (histHtml ? '<section class="section"><h3>최근 4주 1위 흐름</h3>' + histHtml + '</section>' : '') +
        '<p><a class="src-link" href="' + esc(genrankUrl) + '" target="_blank" rel="noopener">GenRank.com에서 ‘' + esc(cat.name) + '’ 전체 순위 보기 →</a></p>' +
      '</div>';
    appEl.innerHTML = html;
  }

  /* ---------- brand reverse lookup ---------- */

  function normText(s) {
    return String(s == null ? '' : s).toLowerCase().replace(/\s+/g, '');
  }

  function buildBrandIndex() {
    var map = {};
    (state.data.categories || []).forEach(function (cat) {
      var rows = (cat.matrix && cat.matrix.rows) || [];
      var mSurfaces = (cat.matrix && cat.matrix.surfaces) || [];
      var surfaces = cat.surfaces || [];
      var rowByName = {};
      rows.forEach(function (r) { rowByName[r.name] = r; });
      var ranksByName = {};
      rows.forEach(function (r) {
        var arr = [];
        for (var j = 0; j < mSurfaces.length; j++) {
          var m = Number((r.mentions || [])[j] || 0);
          var better = 0;
          rows.forEach(function (r2) {
            var m2 = Number((r2.mentions || [])[j] || 0);
            if (m2 > m) better += 1;
          });
          arr.push(m > 0 ? better + 1 : null);
        }
        ranksByName[r.name] = arr;
      });
      var consensus = (cat.agreement || {}).consensus_name || ((cat.ranking || [])[0] || {}).name || '';
      (cat.ranking || []).forEach(function (rk) {
        var row = rowByName[rk.name];
        if (!row) return;
        var ranks = ranksByName[rk.name] || [];
        var entry = map[rk.name] || (map[rk.name] = { name: rk.name, cats: [] });
        entry.cats.push({
          key: cat.key,
          name: cat.name,
          rank: rk.rank,
          previous_rank: rk.previous_rank,
          score: rk.score,
          agreement: cat.agreement || {},
          consensus: consensus,
          isConsensus: consensus === rk.name,
          ai: surfaces.map(function (s, j) {
            return {
              name: s.name,
              top_name: s.top_name,
              top_mentions: s.mentions,
              mentions: Number((row.mentions || [])[j] || 0),
              rank: ranks[j] || null,
              isTop: s.top_name === rk.name
            };
          })
        });
      });
    });
    return map;
  }

  function brandSearch(q) {
    var nq = normText(q);
    if (!nq || !brandIndex) return [];
    var out = [];
    Object.keys(brandIndex).forEach(function (k) {
      var b = brandIndex[k];
      if (normText(b.name).indexOf(nq) !== -1) out.push(b);
    });
    out.sort(function (a, b) {
      var an = normText(a.name), bn = normText(b.name);
      var ap = an.indexOf(nq) === 0 ? 0 : 1, bp = bn.indexOf(nq) === 0 ? 0 : 1;
      if (ap !== bp) return ap - bp;
      if (b.cats.length !== a.cats.length) return b.cats.length - a.cats.length;
      return String(a.name).localeCompare(String(b.name), 'ko');
    });
    return out;
  }

  function availableChips() {
    var chips = [];
    SAMPLE_BRANDS.forEach(function (name) { if (brandIndex && brandIndex[name]) chips.push(name); });
    return chips;
  }

  function chipsHTML() {
    var chips = availableChips();
    if (!chips.length) return '';
    var html = '<div class="chips"><span class="chips-label">이런 브랜드를 찾아보세요</span>';
    chips.forEach(function (name) {
      html += '<button type="button" class="brand-chip" data-brand="' + esc(name) + '">' + esc(name) + '</button>';
    });
    return html + '</div>';
  }

  function brandCatsHTML(b) {
    return b.cats.map(function (cat) {
      var d = deltaInfo(cat.rank, cat.previous_rank);
      var score = (typeof cat.score === 'number') ? cat.score.toFixed(2) : esc(cat.score);
      var topAis = cat.ai.filter(function (x) { return x.isTop; }).map(function (x) { return x.name; });
      var otherTops = [];
      cat.ai.forEach(function (x) {
        if (!x.isTop && x.top_name && otherTops.indexOf(x.top_name) === -1) otherTops.push(x.top_name);
      });
      var note;
      if (topAis.length === cat.ai.length) {
        note = 'AI ' + cat.ai.length + '곳 모두 이 브랜드를 가장 많이 언급했습니다.';
      } else if (topAis.length === 0) {
        note = 'AI ' + cat.ai.length + '곳 중 이 브랜드를 1위로 꼽은 곳은 없습니다. AI별 1위는 ' + otherTops.join('·') + '입니다.';
      } else {
        note = 'AI ' + cat.ai.length + '곳 중 ' + topAis.length + '곳(' + topAis.join(' · ') + ')이 이 브랜드를 가장 많이 언급했습니다.' +
          (otherTops.length ? ' 나머지 ' + (cat.ai.length - topAis.length) + '곳의 1위는 ' + otherTops.join('·') + '입니다.' : '');
      }
      var ag = cat.agreement || {};
      var badge;
      if (cat.isConsensus) {
        badge = agreementBadge({ agreement: cat.agreement });
      } else {
        var cls = (ag.count >= Math.ceil((ag.total || 6) * 0.66)) ? 'b-4' : 'b-low';
        badge = '<span class="badge ' + cls + '">공통 1위: ' + esc(cat.consensus) + ' (' + esc(ag.count) + '/' + esc(ag.total) + ')</span>';
      }
      var aiHtml = cat.ai.map(function (x) {
        var cls = x.isTop ? 'ai-cell on' : 'ai-cell';
        var rankTxt = x.rank ? x.rank + '위' : '—';
        var status = x.isTop ? '✓ 이 AI의 1위' : (x.top_name ? 'AI 1위: ' + x.top_name + (x.top_mentions != null ? ' (' + x.top_mentions + '건)' : '') : '언급 없음');
        return '<div class="' + cls + '">' +
          '<div class="ai-name">' + esc(x.name) + '</div>' +
          '<div class="ai-rank"><b>' + esc(rankTxt) + '</b> <span class="ai-ments">최근 4주 ' + esc(x.mentions) + '건 언급</span></div>' +
          '<div class="ai-status">' + esc(status) + '</div>' +
        '</div>';
      }).join('');
      return '<div class="bc">' +
        '<div class="bc-head">' +
          '<a class="bc-cat" href="#/c/' + encodeURIComponent(cat.key) + '">' + esc(cat.name) + ' →</a>' +
          '<span class="bc-rank">종합 <b>' + esc(cat.rank) + '위</b> <span class="delta ' + d.cls + '">' + esc(d.text) + '</span></span>' +
          '<span class="bc-score">GenRank 점수 ' + score + '</span>' +
          badge +
        '</div>' +
        '<p class="bc-note">' + esc(note) + '</p>' +
        '<div class="ai-grid">' + aiHtml + '</div>' +
      '</div>';
    }).join('');
  }

  function brandBlockHTML(b) {
    var aiTop = 0, aiTotal = 0;
    b.cats.forEach(function (cat) {
      aiTotal += cat.ai.length;
      cat.ai.forEach(function (x) { if (x.isTop) aiTop += 1; });
    });
    var summary = '카테고리 ' + b.cats.length + '곳 · AI 1위 ' + aiTop + '/' + aiTotal + '곳';
    var watching = inWatchlist(b.name);
    return '<section class="brand-block" data-brand-name="' + esc(b.name) + '">' +
      '<div class="brand-head"><h3>' + esc(b.name) + '</h3><span class="brand-sum">' + esc(summary) + '</span>' +
      '<button type="button" class="ghost-btn watch-toggle' + (watching ? ' on' : '') + '" data-brand="' + esc(b.name) + '">' + (watching ? '✓ 관심 브랜드' : '＋ 관심 브랜드') + '</button></div>' +
      brandCatsHTML(b) +
    '</section>';
  }

  function brandResultsHTML(q) {
    var trimmed = String(q || '').trim();
    if (!trimmed) {
      return '<div class="empty">' +
        '<p><strong>브랜드·장소 이름을 넣어 보세요.</strong></p>' +
        '<p class="empty-hint">이번 주 40개 카테고리 상위 10위 안에 든 ' + Object.keys(brandIndex || {}).length + '개 브랜드에서 찾습니다. 위의 예시 버튼을 눌러도 됩니다.</p>' +
      '</div>';
    }
    var matches = brandSearch(trimmed);
    if (!matches.length) {
      return '<div class="empty">' +
        '<p><strong>‘' + esc(trimmed) + '’</strong>와 맞는 브랜드가 없습니다.</p>' +
        '<p class="empty-hint">40개 카테고리 상위 10위 안의 브랜드만 찾을 수 있습니다. 다른 이름으로 찾아보세요.</p>' +
        '<button type="button" class="ghost-btn clear-brand">검색어 지우기</button>' +
      '</div>';
    }
    var head = '<p class="lookup-note">‘' + esc(trimmed) + '’ 검색 결과 ' + matches.length + '개 브랜드 · ‘몇 위’는 그 카테고리 상위 10개 브랜드 안에서 AI별 최근 4주 언급 수 순위입니다(공동 순위 포함).</p>';
    return head + matches.slice(0, 12).map(brandBlockHTML).join('');
  }

  function renderBrandLookup(q) {
    var query = (q == null) ? state.brandQuery : q;
    state.brandQuery = query;
    var html = '' +
      '<div class="lookup">' +
        '<h2>브랜드 역검색</h2>' +
        '<p class="intro">브랜드·장소 이름 하나로 40개 카테고리 상위 10위 안에서 <strong>어디에 등장하는지</strong>, <strong>AI 6곳이 각각 몇 위로 언급했는지</strong> 한눈에 확인하세요. 자사 브랜드 점검이나 AI 추천 편향 확인에 바로 쓸 수 있습니다.</p>' +
        '<div class="search lookup-search"><input id="bq" type="search" placeholder="브랜드·장소 이름 (예: 일본, Stardew Valley, 서울아산병원)" aria-label="브랜드 역검색" value="' + esc(query) + '"></div>' +
        chipsHTML() +
        '<p class="lookup-note">데이터: GenRank.com API v2 · 측정 주 ' + esc(fmtWeek((state.data.meta || {}).week_start)) + ' · 상위 10개 브랜드 기준 · 출처: GenRank.com</p>' +
        '<div id="brand-results">' + brandResultsHTML(query) + '</div>' +
      '</div>';
    appEl.innerHTML = html;
  }

  function renderBrandResults() {
    var el = document.getElementById('brand-results');
    if (el) el.innerHTML = brandResultsHTML(state.brandQuery);
  }

  /* ---------- watchlist (관심 브랜드 보드) ---------- */

  function watchSummarySentence(b) {
    var week = (state.data.meta || {}).week_start || '';
    return b.cats.map(function (cat) {
      var d = deltaInfo(cat.rank, cat.previous_rank);
      var deltaTxt = d.cls === 'new' ? '신규 진입' : (d.cls === 'up' ? '전주 대비 ' + d.text + ' 상승' : (d.cls === 'down' ? '전주 대비 ' + d.text + ' 하락' : '전주와 같은 순위'));
      var tops = cat.ai.filter(function (x) { return x.isTop; }).length;
      var ag = cat.agreement || {};
      var agreeTxt;
      if (tops === cat.ai.length) agreeTxt = 'AI ' + cat.ai.length + '곳 모두 1위로 언급';
      else if (cat.isConsensus) agreeTxt = 'AI ' + cat.ai.length + '곳 중 ' + tops + '곳이 1위로 언급(공통 1위 ' + cat.consensus + ')';
      else agreeTxt = 'AI 공통 1위는 ' + cat.consensus + '(' + ag.count + '/' + ag.total + '), 이 브랜드는 AI 1위 ' + tops + '/' + cat.ai.length + '곳';
      var score = (typeof cat.score === 'number') ? cat.score.toFixed(2) : cat.score;
      return '- ' + week + ' 주차 · ' + b.name + ': ' + cat.name + ' 종합 ' + cat.rank + '위 (GenRank ' + score + '점, ' + deltaTxt + '). ' + agreeTxt + '.';
    }).join('\n');
  }

  function watchBlockHTML(name) {
    var b = brandIndex[name];
    if (!b) {
      return '<section class="brand-block watch-block" data-brand-name="' + esc(name) + '">' +
        '<div class="brand-head"><h3>' + esc(name) + '</h3><span class="brand-sum">이번 주 40개 카테고리 상위 10위 안에 없습니다</span>' +
        '<button type="button" class="ghost-btn watch-remove" data-brand="' + esc(name) + '">삭제</button></div>' +
        '<p class="lookup-note">이번 주 동기화에서는 상위 10위 안에 들지 않았거나 이름이 바뀌었습니다.</p>' +
      '</section>';
    }
    var aiTop = 0, aiTotal = 0;
    b.cats.forEach(function (cat) { aiTotal += cat.ai.length; cat.ai.forEach(function (x) { if (x.isTop) aiTop += 1; }); });
    return '<section class="brand-block watch-block" data-brand-name="' + esc(b.name) + '">' +
      '<div class="brand-head"><h3>' + esc(b.name) + '</h3><span class="brand-sum">카테고리 ' + b.cats.length + '곳 · AI 1위 ' + aiTop + '/' + aiTotal + '곳</span>' +
      '<button type="button" class="ghost-btn watch-remove" data-brand="' + esc(b.name) + '">삭제</button></div>' +
      '<pre class="watch-summary">' + esc(watchSummarySentence(b)) + '</pre>' +
      brandCatsHTML(b) +
    '</section>';
  }

  function watchSearchHTML(q) {
    var trimmed = String(q || '').trim();
    if (!trimmed) return '';
    var matches = brandSearch(trimmed);
    if (!matches.length) {
      return '<div class="empty"><p><strong>‘' + esc(trimmed) + '’</strong>와 맞는 브랜드가 없습니다.</p><p class="empty-hint">40개 카테고리 상위 10위 안의 브랜드만 담을 수 있습니다.</p></div>';
    }
    var rows = matches.slice(0, 8).map(function (b) {
      var added = inWatchlist(b.name);
      var first = b.cats[0];
      return '<div class="watch-row"><span class="watch-row-name">' + esc(b.name) + '</span>' +
        '<span class="watch-row-meta">카테고리 ' + b.cats.length + '곳 · ' + esc(first.name) + ' ' + esc(first.rank) + '위</span>' +
        (added ? '<span class="badge b-6">담김</span>' : '<button type="button" class="ghost-btn watch-add" data-brand="' + esc(b.name) + '">＋ 담기</button>') +
      '</div>';
    }).join('');
    return '<div class="watch-results">' + rows + '</div>';
  }

  function watchListHTML(items) {
    if (!items.length) {
      return '<div class="empty"><p><strong>아직 담은 브랜드가 없습니다.</strong></p>' +
        '<p class="empty-hint">위 검색에서 ‘＋ 담기’를 누르거나 <a href="#/b">브랜드 역검색</a> 결과에서 ‘＋ 관심 브랜드’를 누르세요. 담은 목록은 이 브라우저(localStorage)에만 저장됩니다.</p></div>';
    }
    var week = (state.data.meta || {}).week_start || '';
    return '<div class="watch-actions">' +
        '<button type="button" class="ghost-btn watch-copy">요약 문장 전체 복사</button>' +
        '<button type="button" class="ghost-btn watch-csv">관심 브랜드 CSV</button>' +
        '<span class="watch-copy-status" role="status"></span>' +
        '<span class="watch-count">' + items.length + '개 브랜드 · 측정 주 ' + esc(week) + '</span>' +
      '</div>' +
      items.map(watchBlockHTML).join('');
  }

  function renderWatchlist() {
    var html = '' +
      '<div class="lookup watch">' +
        '<h2>관심 브랜드 보드</h2>' +
        '<p class="intro">자주 보는 브랜드·경쟁 브랜드를 담아 두면 <strong>이번 주 순위·전주 대비 변동·AI 6곳별 위치</strong>와 <strong>보고서에 바로 붙일 요약 문장</strong>을 한 화면에 모아 줍니다. 목록은 이 브라우저(localStorage)에만 저장되고 서버로 보내지 않습니다.</p>' +
        '<div class="search lookup-search"><input id="wq" type="search" placeholder="관심 브랜드로 담을 브랜드·장소 검색 (예: 일본, 서울아산병원)" aria-label="관심 브랜드 검색" value="' + esc(state.watchQuery) + '"></div>' +
        '<div id="watch-search">' + watchSearchHTML(state.watchQuery) + '</div>' +
        '<div id="watch-list">' + watchListHTML(state.watchlist || []) + '</div>' +
      '</div>';
    appEl.innerHTML = html;
  }

  function renderWatchSearch() {
    var el = document.getElementById('watch-search');
    if (el) el.innerHTML = watchSearchHTML(state.watchQuery);
  }

  function fallbackCopy(text) {
    try {
      var ta = document.createElement('textarea');
      ta.value = text;
      ta.style.position = 'fixed';
      ta.style.top = '-1000px';
      document.body.appendChild(ta);
      ta.select();
      var ok = document.execCommand('copy');
      document.body.removeChild(ta);
      return ok;
    } catch (e) { return false; }
  }

  function copyWatchSummary() {
    if (!state.data) return;
    var text = (state.watchlist || []).map(function (name) {
      var b = brandIndex[name];
      return b ? watchSummarySentence(b) : '- ' + name + ': 이번 주 상위 10위 안에 없습니다.';
    }).join('\n');
    var status = document.querySelector('.watch-copy-status');
    function done(ok) { if (status) status.textContent = ok ? '복사했습니다.' : '복사하지 못했습니다. 요약 문장을 직접 선택해 복사해 주세요.'; }
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(function () { done(true); }, function () { done(fallbackCopy(text)); });
      } else { done(fallbackCopy(text)); }
    } catch (e) { done(fallbackCopy(text)); }
  }

  function exportWatchCSV() {
    if (!state.data) return;
    var week = (state.data.meta || {}).week_start || '';
    var header = ['brand', 'category_key', 'category', 'week_start', 'genrank_rank', 'previous_rank', 'rank_change', 'genrank_score', 'consensus_brand', 'ai_agree_count', 'ai_total', 'distinct_tops', 'ai_1st_places', 'ai_tops'];
    var rows = [header];
    (state.watchlist || []).forEach(function (name) {
      var b = brandIndex[name];
      if (!b) { rows.push([name, '', '', week, '', '', '', '', '', '', '', '', '', '이번 주 상위 10위 안에 없음']); return; }
      b.cats.forEach(function (cat) {
        var ag = cat.agreement || {};
        var aiTopCount = cat.ai.filter(function (x) { return x.isTop; }).length;
        var aiTops = cat.ai.map(function (x) { return x.name + ':' + (x.rank ? x.rank + '위' : '-') + '(' + x.mentions + '건' + (x.isTop ? ',1위' : '') + ')'; }).join(' | ');
        rows.push([b.name, cat.key, cat.name, cat.week_start || week, cat.rank, (cat.previous_rank != null ? cat.previous_rank : ''), rankChangeText(cat.previous_rank, cat.rank), (typeof cat.score === 'number') ? cat.score.toFixed(4) : cat.score, cat.consensus, ag.count, ag.total, ag.distinct_tops, aiTopCount, aiTops]);
      });
    });
    downloadCSV('hanmoksori_watchlist_' + week + '.csv', rows);
  }

  /* ---------- CSV export ---------- */

  function csvCell(v) {
    var s = String(v == null ? '' : v);
    if (/[",\r\n]/.test(s)) return '"' + s.replace(/"/g, '""') + '"';
    return s;
  }

  function downloadCSV(filename, rows) {
    var text = rows.map(function (r) { return r.map(csvCell).join(','); }).join('\r\n');
    var blob = new Blob(['\ufeff' + text + '\r\n'], { type: 'text/csv;charset=utf-8' });
    var url = URL.createObjectURL(blob);
    var a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    setTimeout(function () {
      URL.revokeObjectURL(url);
      if (a.parentNode) a.parentNode.removeChild(a);
    }, 800);
  }

  function rankChangeText(prev, rank) {
    if (prev === null || prev === undefined) return 'NEW';
    var d = Number(prev) - Number(rank);
    return d === 0 ? '0' : (d > 0 ? '+' + d : String(d));
  }

  function exportHomeCSV() {
    if (!state.data) return;
    var list = filteredCategories();
    var week = (state.data.meta || {}).week_start || '';
    var header = ['category_key', 'category', 'week_start', 'questions', 'brands', 'ai_agree_count', 'ai_total', 'consensus_brand', 'distinct_tops', 'genrank_rank1', 'genrank_rank1_score', 'previous_rank', 'rank_change', 'ai_tops'];
    var rows = [header];
    list.forEach(function (cat) {
      var top = (cat.ranking || [])[0] || {};
      var a = cat.agreement || {};
      var aiTops = (cat.surfaces || []).map(function (s) {
        return (s.name || '') + ':' + (s.top_name || '') + '(' + (s.mentions != null ? s.mentions : '') + ')';
      }).join(' | ');
      rows.push([
        cat.key, cat.name, cat.week_start || week, cat.questions, cat.brands,
        a.count, a.total, a.consensus_name || top.name || '', a.distinct_tops,
        top.name || '', (typeof top.score === 'number') ? top.score.toFixed(4) : (top.score || ''),
        (top.previous_rank != null ? top.previous_rank : ''), rankChangeText(top.previous_rank, top.rank != null ? top.rank : 1), aiTops
      ]);
    });
    downloadCSV('hanmoksori_categories_' + week + '.csv', rows);
  }

  function exportDetailCSV(key) {
    if (!state.data) return;
    var cats = state.data.categories || [];
    var cat = null;
    for (var i = 0; i < cats.length; i++) { if (cats[i].key === key) { cat = cats[i]; break; } }
    if (!cat) return;
    var mSurfaces = (cat.matrix && cat.matrix.surfaces) || [];
    var mRows = (cat.matrix && cat.matrix.rows) || [];
    var rowByName = {};
    mRows.forEach(function (r) { rowByName[r.name] = r; });
    var header = ['rank', 'brand', 'genrank_score', 'previous_rank', 'rank_change'].concat(mSurfaces.map(function (s) { return (s.name || '') + '_mentions'; })).concat(['total_mentions_4w']);
    var rows = [header];
    (cat.ranking || []).forEach(function (r) {
      var mr = rowByName[r.name];
      var mentions = mr ? (mr.mentions || []) : [];
      rows.push([r.rank, r.name, (typeof r.score === 'number') ? r.score.toFixed(4) : r.score, (r.previous_rank != null ? r.previous_rank : ''), rankChangeText(r.previous_rank, r.rank)]
        .concat(mSurfaces.map(function (s, j) { return mentions[j] != null ? mentions[j] : ''; }))
        .concat([mr ? mr.total : '']));
    });
    var week = cat.week_start || (state.data.meta || {}).week_start || '';
    downloadCSV('hanmoksori_' + cat.key + '_' + week + '.csv', rows);
  }

  /* ---------- routing ---------- */

  function parseHash() {
    var h = location.hash || '#/';
    var m = /^#\/c\/(.+)$/.exec(h);
    if (m) {
      var key = m[1];
      try { key = decodeURIComponent(key); } catch (e) { /* keep raw */ }
      return { view: 'cat', key: key };
    }
    var b = /^#\/b(?:\/(.*))?$/.exec(h);
    if (b) {
      var q = '';
      if (b[1]) {
        try { q = decodeURIComponent(b[1]); } catch (e) { q = b[1]; }
      }
      return { view: 'brand', q: q };
    }
    if (/^#\/w\/?$/.test(h)) return { view: 'watch' };
    return { view: 'home' };
  }

  function updateNav(view) {
    var key = (view === 'brand' || view === 'watch') ? view : 'home';
    var links = document.querySelectorAll('[data-nav]');
    for (var i = 0; i < links.length; i++) {
      if (links[i].getAttribute('data-nav') === key) links[i].setAttribute('aria-current', 'page');
      else links[i].removeAttribute('aria-current');
    }
  }

  function render() {
    if (!state.data) return;
    var r = parseHash();
    updateNav(r.view);
    if (r.view === 'cat') renderDetail(r.key);
    else if (r.view === 'brand') renderBrandLookup(r.q);
    else if (r.view === 'watch') renderWatchlist();
    else renderHome();
    window.scrollTo(0, 0);
  }

  function loadData() {
    var i = 0;
    function attempt() {
      return fetch(DATA_URLS[i], { cache: 'no-store' }).then(function (res) {
        if (!res.ok) throw new Error('HTTP ' + res.status);
        return res.json();
      }).catch(function (err) {
        i += 1;
        if (i < DATA_URLS.length) return attempt();
        throw err;
      });
    }
    return attempt();
  }

  function init() {
    if (!staticSnapshotEl && !document.getElementById('static-snapshot')) {
      appEl.innerHTML = '<div id="loading" class="state">데이터를 불러오는 중…</div>';
    }
    var slowTimer = setTimeout(function () {
      if (state.data || document.getElementById('slow-note')) return;
      var note = document.createElement('p');
      note.id = 'slow-note';
      note.className = 'loading-note';
      note.setAttribute('role', 'status');
      note.textContent = '데이터를 새로 불러오는 중입니다. 응답이 느리면 잠시만 기다려 주세요. 아래는 마지막 동기화 스냅샷입니다.';
      appEl.insertBefore(note, appEl.firstChild);
    }, 3000);
    state.watchlist = loadWatchlist();
    loadData().then(function (data) {
      clearTimeout(slowTimer);
      state.data = data;
      brandIndex = buildBrandIndex();
      var meta = data.meta || {};
      if (footWeek) footWeek.textContent = meta.week_start ? fmtWeek(meta.week_start) : '—';
      render();
    }).catch(function () {
      clearTimeout(slowTimer);
      var slow = document.getElementById('slow-note');
      if (slow && slow.parentNode) slow.parentNode.removeChild(slow);
      var when = staticGenerated ? ' (' + staticGenerated + ' 기준)' : '';
      appEl.innerHTML = '<div class="state error-state" role="alert">데이터를 불러오지 못했습니다. 잠시 뒤 다시 시도해 주세요.<br>' +
        '아래 정적 스냅샷' + esc(when) + '은 화면에 내장된 마지막 동기화 값입니다.<br>' +
        '<button class="retry" type="button">다시 불러오기</button></div>' +
        (staticSnapshotHTML || '');
    });
  }

  appEl.addEventListener('click', function (e) {
    var t = e.target;
    var card = t.closest ? t.closest('.card') : null;
    if (card) {
      location.hash = '#/c/' + encodeURIComponent(card.getAttribute('data-key'));
      return;
    }
    var sortBtn = t.closest ? t.closest('.sort button') : null;
    if (sortBtn) {
      state.sort = sortBtn.getAttribute('data-sort');
      renderHome();
      return;
    }
    if (t.closest && t.closest('.back')) {
      location.hash = '#/';
      return;
    }
    if (t.closest && t.closest('.retry')) {
      init();
      return;
    }
    if (t.closest && t.closest('#csv-home')) {
      exportHomeCSV();
      return;
    }
    var csvDetail = t.closest ? t.closest('[data-csv-detail]') : null;
    if (csvDetail) {
      exportDetailCSV(csvDetail.getAttribute('data-csv-detail'));
      return;
    }
    if (t.closest && t.closest('.clear-search')) {
      state.query = '';
      var qEl = document.getElementById('q');
      if (qEl) { qEl.value = ''; qEl.focus(); }
      renderList();
      return;
    }
    if (t.closest && t.closest('.clear-brand')) {
      state.brandQuery = '';
      var bqEl = document.getElementById('bq');
      if (bqEl) { bqEl.value = ''; bqEl.focus(); }
      renderBrandResults();
      return;
    }
    var chip = t.closest ? t.closest('.brand-chip') : null;
    if (chip) {
      state.brandQuery = chip.getAttribute('data-brand') || '';
      var bq2 = document.getElementById('bq');
      if (bq2) bq2.value = state.brandQuery;
      renderBrandResults();
      return;
    }
    var watchToggle = t.closest ? t.closest('.watch-add, .watch-toggle') : null;
    if (watchToggle) {
      var wname = watchToggle.getAttribute('data-brand');
      if (inWatchlist(wname)) removeWatch(wname); else addWatch(wname);
      if (document.getElementById('brand-results')) renderBrandResults();
      else if (document.getElementById('watch-list')) renderWatchlist();
      return;
    }
    var watchRemove = t.closest ? t.closest('.watch-remove') : null;
    if (watchRemove) {
      removeWatch(watchRemove.getAttribute('data-brand'));
      renderWatchlist();
      return;
    }
    if (t.closest && t.closest('.watch-copy')) { copyWatchSummary(); return; }
    if (t.closest && t.closest('.watch-csv')) { exportWatchCSV(); return; }
  });

  appEl.addEventListener('input', function (e) {
    if (e.target && e.target.id === 'q') {
      state.query = e.target.value;
      renderList();
    } else if (e.target && e.target.id === 'bq') {
      state.brandQuery = e.target.value;
      renderBrandResults();
    } else if (e.target && e.target.id === 'wq') {
      state.watchQuery = e.target.value;
      renderWatchSearch();
    }
  });

  window.addEventListener('hashchange', render);

  // 테스트용(브라우저 동작에는 영향 없음)
  window.__hanmoksori = {
    state: state,
    renderHome: renderHome,
    renderDetail: renderDetail,
    renderList: renderList,
    renderBrandLookup: renderBrandLookup,
    filteredCategories: filteredCategories,
    deltaInfo: deltaInfo,
    brandSearch: brandSearch,
    topMovers: topMovers,
    exportHomeCSV: exportHomeCSV,
    exportDetailCSV: exportDetailCSV,
    renderWatchlist: renderWatchlist,
    watchSummarySentence: watchSummarySentence,
    exportWatchCSV: exportWatchCSV,
    addWatch: addWatch,
    removeWatch: removeWatch,
    getWatchlist: function () { return state.watchlist; },
    getBrandIndex: function () { return brandIndex; }
  };

  init();
})();
