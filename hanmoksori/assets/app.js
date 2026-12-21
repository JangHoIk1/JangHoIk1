(function () {
  'use strict';

  var appEl = document.getElementById('app');
  var footWeek = document.getElementById('foot-week');
  var state = { data: null, query: '', sort: 'split' };
  var DATA_URLS = ['data/latest.json', 'data/sample.json'];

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

  function badgeFor(cat) {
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
        '<div class="card-top"><span class="cat-name">' + esc(cat.name) + '</span>' + badgeFor(cat) + '</div>' +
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
      return '<div class="empty">검색어와 맞는 카테고리가 없습니다. 다른 단어로 찾아보세요.</div>';
    }
    return list.map(cardHTML).join('');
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
      '<p class="intro">AI에게 맛집·선물·여행지를 물을 때, ChatGPT에게 묻느냐 Claude에게 묻느냐에 따라 1위가 달라질 수 있습니다. 한목소리는 이번 주 측정에서 AI 6곳이 <strong>같은 1위</strong>를 꼽은 카테고리와 <strong>갈린</strong> 카테고리를 나눠 보여 드립니다.</p>' +
      '<div class="controls">' +
        '<div class="search"><input id="q" type="search" placeholder="카테고리나 브랜드로 찾기 (예: 식품, 여행, 반려동물)" aria-label="카테고리 검색" value="' + esc(state.query) + '"></div>' +
        '<div class="sort" role="group" aria-label="정렬">' +
          '<button type="button" data-sort="split" aria-pressed="' + (state.sort === 'split') + '">갈린 순</button>' +
          '<button type="button" data-sort="consensus" aria-pressed="' + (state.sort === 'consensus') + '">만장일치 순</button>' +
          '<button type="button" data-sort="change" aria-pressed="' + (state.sort === 'change') + '">순위 변동 큰 순</button>' +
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
        '<div class="s-m">' + (s.top_name ? '이번 달 ' + esc(s.mentions) + '건 언급' + (s.agrees ? ' · 한목소리' : ' · 다른 선택') : '이번 달 언급 없음') + '</div>' +
      '</div>';
  }

  function renderDetail(key) {
    var cats = state.data.categories || [];
    var cat = null;
    for (var i = 0; i < cats.length; i++) { if (cats[i].key === key) { cat = cats[i]; break; } }
    if (!cat) {
      appEl.innerHTML = '<div class="detail"><button class="back" type="button">← 목록으로</button><p class="state">이 카테고리는 이번 동기화에 들어 있지 않습니다. 목록에서 다른 카테고리를 골라 주세요.</p></div>';
      return;
    }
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
        '<td class="brand">' + esc(r.name) + '</td>' +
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

    var genrankUrl = 'https://www.genrank.com/ko-kr/c/' + encodeURIComponent(cat.key);
    var html = '' +
      '<div class="detail">' +
        '<button class="back" type="button">← 목록으로</button>' +
        '<h2>' + esc(cat.name) + '</h2>' +
        '<p class="meta">질문 ' + esc(cat.questions) + '개 · 브랜드 ' + esc(cat.brands) + '개 · 측정 주 ' + esc(fmtWeek(week)) + ' · 출처: GenRank.com</p>' +
        '<section class="verdict' + (count === total ? '' : ' low') + '">' +
          '<div class="score">' + count + '/' + total + '</div>' +
          '<p>' + verdictText + '</p>' +
        '</section>' +
        '<section class="section">' +
          '<h3>AI 6곳이 가장 많이 언급한 브랜드</h3>' +
          '<p class="hint">표면별 최근 4주 언급 수 기준입니다. GenRank.com 종합 순위(가중 합산)와는 다를 수 있습니다.</p>' +
          '<div class="surfaces">' + surfacesHtml + '</div>' +
        '</section>' +
        '<section class="section">' +
          '<h3>이번 주 GenRank 순위 (상위 10)</h3>' +
          '<p class="hint">GenRank.com 점수는 같은 카테고리·같은 주 안에서만 비교할 수 있습니다. 순위는 AI 추천 빈도이며 품질이나 판매 순위가 아닙니다.</p>' +
          '<div class="table-wrap"><table><thead><tr><th>순위</th><th>브랜드</th><th>지난주 대비</th><th class="num">GenRank 점수</th></tr></thead><tbody>' + rows + '</tbody></table></div>' +
        '</section>' +
        (histHtml ? '<section class="section"><h3>최근 4주 1위 흐름</h3>' + histHtml + '</section>' : '') +
        '<p><a class="src-link" href="' + esc(genrankUrl) + '" target="_blank" rel="noopener">GenRank.com에서 ‘' + esc(cat.name) + '’ 전체 순위 보기 →</a></p>' +
      '</div>';
    appEl.innerHTML = html;
  }

  function parseHash() {
    var h = location.hash || '#/';
    var m = /^#\/c\/(.+)$/.exec(h);
    if (m) {
      var key = '';
      try { key = decodeURIComponent(m[1]); } catch (e) { key = m[1]; }
      return { view: 'cat', key: key };
    }
    return { view: 'home' };
  }

  function render() {
    if (!state.data) return;
    var r = parseHash();
    if (r.view === 'cat') renderDetail(r.key);
    else renderHome();
    window.scrollTo(0, 0);
  }

  function init() {
    appEl.innerHTML = '<div id="loading" class="state">데이터를 불러오는 중…</div>';
    loadData().then(function (data) {
      state.data = data;
      var meta = data.meta || {};
      if (footWeek) footWeek.textContent = meta.week_start ? fmtWeek(meta.week_start) : '—';
      render();
    }).catch(function () {
      appEl.innerHTML = '<div class="state">데이터를 불러오지 못했습니다. 잠시 뒤 다시 시도해 주세요.<br><button class="retry" type="button">다시 불러오기</button></div>';
    });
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

  appEl.addEventListener('click', function (e) {
    var card = e.target.closest ? e.target.closest('.card') : null;
    if (card) {
      location.hash = '#/c/' + encodeURIComponent(card.getAttribute('data-key'));
      return;
    }
    var sortBtn = e.target.closest ? e.target.closest('.sort button') : null;
    if (sortBtn) {
      state.sort = sortBtn.getAttribute('data-sort');
      renderHome();
      return;
    }
    if (e.target.closest && e.target.closest('.back')) {
      location.hash = '#/';
      return;
    }
    if (e.target.closest && e.target.closest('.retry')) {
      init();
      return;
    }
  });

  appEl.addEventListener('input', function (e) {
    if (e.target && e.target.id === 'q') {
      state.query = e.target.value;
      renderList();
    }
  });

  window.addEventListener('hashchange', render);

  // 테스트용(브라우저 동작에는 영향 없음)
  window.__hanmoksori = {
    state: state,
    renderHome: renderHome,
    renderDetail: renderDetail,
    renderList: renderList,
    filteredCategories: filteredCategories,
    deltaInfo: deltaInfo
  };

  init();
})();
