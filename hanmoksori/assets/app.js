/* AI 라디오 (v5) — 정적 리포트를 점진적으로 강화하는 바닐라 JS.
   - 홈: 40개 카테고리 표 검색·정렬, CSV 내보내기, 마크다운 리포트 복사, 오래된 데이터 안내
   - 카테고리 리포트: 카테고리 CSV·마크다운 복사 (페이지에 내장된 JSON 사용)
   - 브랜드 페이지: 관심 브랜드 담기(localStorage)·요약 문장 복사
   - 브랜드 역검색(b/): 387개 브랜드 표 검색
   - 관심 브랜드 보드(w/): data/brands.json 로드(3초 느린 응답 안내·실패 시 오류 배너+다시 불러오기),
     관심 브랜드 주간 요약·마크다운·CSV 내보내기
*/
(function () {
  'use strict';

  var page = (document.body && document.body.getAttribute('data-page')) || 'home';
  var WATCH_KEY = 'hanmoksori_watchlist_v1';
  var state = { brands: null, watch: [], query: '', diag: null, diagReport: '' };

  function esc(value) {
    return String(value == null ? '' : value)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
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

  function deltaMark(rank, prev) {
    var d = deltaInfo(rank, prev);
    return '<span class="delta ' + d.cls + '">' + esc(d.text) + '</span>';
  }

  function readJsonScript(id) {
    var el = document.getElementById(id);
    if (!el) return null;
    try { return JSON.parse(el.textContent); } catch (e) { return null; }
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

  function copyText(text, done) {
    function finish(ok) { if (done) done(ok); }
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(function () { finish(true); }, function () { finish(fallbackCopy(text)); });
      } else {
        finish(fallbackCopy(text));
      }
    } catch (e) { finish(fallbackCopy(text)); }
  }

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

  function setStatus(el, msg) {
    if (el) el.textContent = msg || '';
  }

  /* ---------------- watchlist (localStorage) ---------------- */

  function loadWatch() {
    try {
      var raw = JSON.parse(localStorage.getItem(WATCH_KEY) || '[]');
      return Array.isArray(raw) ? raw.filter(function (x) { return typeof x === 'string' && x; }) : [];
    } catch (e) { return []; }
  }

  function saveWatch(arr) {
    state.watch = arr || [];
    try { localStorage.setItem(WATCH_KEY, JSON.stringify(state.watch)); } catch (e) { /* 저장소를 못 쓰면 이번 화면에서만 유지 */ }
  }

  function watchKeyFor(value) {
    if (!state.brands || !state.brands.brands) return value;
    if (state.brands.brands[value]) return value;
    // 이전 버전은 브랜드 이름을 저장했다: 이름으로 slug 찾기
    var keys = Object.keys(state.brands.brands);
    for (var i = 0; i < keys.length; i++) {
      if (state.brands.brands[keys[i]].name === value) return keys[i];
    }
    return value;
  }

  function uniq(arr) {
    var seen = {}, out = [];
    arr.forEach(function (x) { if (!seen[x]) { seen[x] = true; out.push(x); } });
    return out;
  }

  function inWatch(key) { return (state.watch || []).indexOf(key) !== -1; }

  function addWatch(key) { if (!inWatch(key)) saveWatch(uniq(state.watch.concat([key]))); }
  function removeWatch(key) { saveWatch((state.watch || []).filter(function (x) { return x !== key; })); }

  /* ---------------- staleness check (새 주 측정 자동 갱신 안내) ---------------- */

  function checkStale(nowMs) {
    var el = document.getElementById('stale-note');
    if (!el) return false;
    var iso = document.body.getAttribute('data-generated-iso');
    if (!iso) return false;
    var t = Date.parse(iso);
    if (isNaN(t)) return false;
    var days = ((nowMs || Date.now()) - t) / 86400000;
    if (days > 10) {
      el.hidden = false;
      el.textContent = '이 리포트는 ' + Math.floor(days) + '일 전(' + (document.body.getAttribute('data-generated') || iso) + ')에 동기화되었습니다. 새 측정 주 데이터로 다시 빌드해야 할 수 있습니다. 주간 자동 갱신 워크플로우(.github/workflows/hanmoksori-weekly-sync.yml)가 매주 월요일 새 주 데이터를 동기화합니다.';
      return true;
    }
    el.hidden = true;
    return false;
  }

  /* ---------------- home: 40개 카테고리 공통 1위·갈림 표 ---------------- */

  function rowData(tr) {
    function g(n) { return tr.getAttribute(n) || ''; }
    return {
      key: g('data-key'), name: g('data-name'), week: g('data-week'),
      questions: g('data-questions'), brands: g('data-brands'),
      agree: g('data-agree'), total: g('data-total'), distinct: g('data-distinct'),
      cons: g('data-cons'), dev: g('data-dev'),
      top: g('data-top'), topSlug: g('data-top-slug'), topScore: g('data-top-score'),
      topPrev: g('data-top-prev'), change: g('data-change'), gap: g('data-gap'),
      genrankUrl: g('data-genrank-url'), pageUrl: g('data-url')
    };
  }

  function homeCsv(rows) {
    var header = ['category_key', 'category', 'week_start', 'questions', 'brands', 'ai_agree_count', 'ai_total',
      'consensus_index', 'deviation_index', 'distinct_tops', 'consensus_brand', 'genrank_rank1',
      'genrank_rank1_score', 'rank1_previous_rank', 'rank1_change', 'top2_gap_pct', 'category_page', 'genrank_category_url'];
    var out = [header];
    rows.forEach(function (d) {
      var change = (d.topPrev === '' ? 'NEW' : String(Number(d.topPrev) - 1));
      out.push([d.key, d.name, d.week, d.questions, d.brands, d.agree, d.total, d.cons, d.dev, d.distinct,
        d.top, 1, d.topScore, d.topPrev, change, d.gap, d.pageUrl, d.genrankUrl]);
    });
    return out;
  }

  function homeMarkdown(rows) {
    var week = document.body.getAttribute('data-week') || '';
    var briefEl = document.getElementById('briefing-text');
    var brief = briefEl ? briefEl.textContent.replace(/\s+/g, ' ').trim() : '';
    var lines = [];
    lines.push('# AI 라디오 주간 리포트 — ' + fmtWeek(week) + ' (' + week + ')');
    lines.push('');
    lines.push('데이터 출처: GenRank.com API v2 (한국어 인덱스) · 측정 주 ' + week + ' · 동기화 ' + (document.body.getAttribute('data-generated') || ''));
    lines.push('');
    lines.push('> **한 줄 브리핑** ' + brief);
    lines.push('');
    lines.push('공통 1위 비율 = 공통 1위를 꼽은 AI 수 ÷ 6 × 100 · 갈림 정도 = 100 − 공통 1위 비율 · 1위 분산 = AI 6곳이 꼽은 서로 다른 1위 브랜드 수 · 1·2위 격차 = (1위 점수 − 2위 점수) ÷ 1위 점수 × 100.');
    lines.push('');
    lines.push('| 카테고리 | 공통 1위 | 공통 1위 비율 | 갈림 | 1위 분산 | 공통 1위 | 1·2위 격차 | 질문/브랜드 | GenRank.com |');
    lines.push('|---|---:|---:|---:|---:|---|---:|---|---|');
    rows.forEach(function (d) {
      var delta = d.topPrev === '' ? 'NEW' : (Number(d.topPrev) - 1 === 0 ? '–' : (Number(d.topPrev) - 1 > 0 ? '▲' + (Number(d.topPrev) - 1) : '▼' + (1 - Number(d.topPrev))));
      lines.push('| [' + d.name + '](' + d.pageUrl + ') | ' + d.agree + '/' + d.total + ' | ' + d.cons + ' | ' + d.dev + ' | ' + d.distinct + '갈래 | ' + d.top + ' ' + delta + ' | ' + d.gap + '% | ' + d.questions + ' / ' + Number(d.brands).toLocaleString('ko-KR') + ' | [GenRank.com](' + d.genrankUrl + ') |');
    });
    lines.push('');
    lines.push('출처: GenRank.com · 측정 주 ' + week + ' · ' + (document.body.getAttribute('data-page-url') || ''));
    return lines.join('\n');
  }

  function initHome() {
    var tbody = document.querySelector('#cat-table tbody');
    if (!tbody) return;
    var idxDetails = document.getElementById('idx-details');
    if (idxDetails && window.matchMedia && window.matchMedia('(max-width: 900px)').matches) idxDetails.open = false;
    var emptyRow = document.getElementById('empty-row');
    var qEl = document.getElementById('q');
    var countEl = document.getElementById('row-count');
    var statusEl = document.getElementById('copy-status');
    var sortButtons = Array.prototype.slice.call(document.querySelectorAll('.sort button[data-sort]'));
    var stateKey = 'deviation';

    function rows() { return Array.prototype.slice.call(tbody.querySelectorAll('tr.cat-row')); }

    function applyFilter() {
      var q = (state.query || '').trim().toLowerCase();
      var n = 0;
      rows().forEach(function (tr) {
        var hay = (tr.getAttribute('data-search') || '').toLowerCase();
        var show = !q || hay.indexOf(q) !== -1;
        if (show) tr.removeAttribute('hidden'); else tr.setAttribute('hidden', '');
        if (show) n++;
      });
      if (emptyRow) {
        var s = emptyRow.querySelector('strong');
        if (s) s.textContent = '‘' + (state.query || '').trim() + '’';
        if (n === 0) emptyRow.removeAttribute('hidden'); else emptyRow.setAttribute('hidden', '');
      }
      if (countEl) countEl.textContent = n + ' / ' + rows().length + '개 카테고리';
    }

    function applySort(key) {
      stateKey = key;
      var arr = rows();
      function num(tr, a) { return Number(tr.getAttribute(a) || 0); }
      function nm(tr) { return tr.getAttribute('data-name') || ''; }
      arr.sort(function (a, b) {
        if (key === 'consensus') return (num(b, 'data-agree') - num(a, 'data-agree')) || (num(a, 'data-distinct') - num(b, 'data-distinct')) || nm(a).localeCompare(nm(b), 'ko');
        if (key === 'change') return (num(b, 'data-change') - num(a, 'data-change')) || (num(b, 'data-dev') - num(a, 'data-dev')) || nm(a).localeCompare(nm(b), 'ko');
        if (key === 'name') return nm(a).localeCompare(nm(b), 'ko');
        return (num(b, 'data-dev') - num(a, 'data-dev')) || (num(b, 'data-distinct') - num(a, 'data-distinct')) || (num(a, 'data-agree') - num(b, 'data-agree')) || nm(a).localeCompare(nm(b), 'ko');
      });
      arr.forEach(function (tr) { tbody.appendChild(tr); });
      if (emptyRow) tbody.appendChild(emptyRow);
      sortButtons.forEach(function (b) {
        if (b.getAttribute('data-sort') === key) b.setAttribute('aria-pressed', 'true'); else b.setAttribute('aria-pressed', 'false');
      });
    }

    function visibleRows() {
      return rows().filter(function (tr) { return !tr.hasAttribute('hidden'); }).map(rowData);
    }

    sortButtons.forEach(function (b) {
      b.addEventListener('click', function () { applySort(b.getAttribute('data-sort')); });
    });
    if (qEl) {
      qEl.addEventListener('input', function () { state.query = qEl.value; applyFilter(); });
    }
    document.addEventListener('click', function (e) {
      var t = e.target;
      if (t && t.closest && t.closest('.clear-search')) {
        state.query = '';
        if (qEl) { qEl.value = ''; qEl.focus(); }
        applyFilter();
      }
      if (t && t.closest && t.closest('#csv-home, .js-csv-home')) {
        var week = document.body.getAttribute('data-week') || '';
        downloadCSV('hanmoksori_categories_' + week + '.csv', homeCsv(visibleRows()));
        setStatus(statusEl, 'CSV를 내려받았습니다.');
      }
      if (t && t.closest && t.closest('#md-home, .js-md-home')) {
        copyText(homeMarkdown(visibleRows()), function (ok) {
          setStatus(statusEl, ok ? '마크다운 리포트를 복사했습니다.' : '복사하지 못했습니다. 직접 선택해 복사해 주세요.');
        });
      }
    });
    applySort('deviation');
    applyFilter();
  }

  /* ---------------- category page: CSV / markdown export ---------------- */

  function initCategory() {
    var data = readJsonScript('page-data');
    if (!data || !data.category) return;
    var cat = data.category;
    var meta = data.meta || {};
    var statusEl = document.getElementById('copy-status');
    var surfaces = (cat.matrix && cat.matrix.surfaces) || [];
    var mRows = (cat.matrix && cat.matrix.rows) || [];
    var byName = {};
    mRows.forEach(function (r) { byName[r.name] = r; });

    function csvRows() {
      var header = ['category_key', 'category', 'week_start', 'consensus_index', 'deviation_index', 'rank', 'brand', 'genrank_score', 'previous_rank', 'rank_change']
        .concat(surfaces.map(function (s) { return (s.name || '') + '_mentions'; }))
        .concat(['total_mentions_4w']);
      var out = [header];
      (cat.ranking || []).forEach(function (r) {
        var mr = byName[r.name];
        var mentions = mr ? (mr.mentions || []) : [];
        var change = (r.previous_rank === null || r.previous_rank === undefined || r.previous_rank === '') ? 'NEW' : String(Number(r.previous_rank) - Number(r.rank));
        out.push([cat.key, cat.name, cat.week_start || meta.week_start, data.derived.consensus_index, data.derived.deviation_index,
          r.rank, r.name, (typeof r.score === 'number') ? r.score.toFixed(4) : r.score,
          (r.previous_rank != null ? r.previous_rank : ''), change]
          .concat(surfaces.map(function (s, j) { return mentions[j] != null ? mentions[j] : ''; }))
          .concat([mr ? mr.total : '']));
      });
      return out;
    }

    function mdText() {
      var week = cat.week_start || meta.week_start || '';
      var a = cat.agreement || {};
      var lines = [];
      lines.push('# ' + cat.name + ' — AI 6곳 공통 1위·갈림 리포트 (' + fmtWeek(week) + ')');
      lines.push('');
      lines.push('데이터 출처: GenRank.com API v2 · 측정 주 ' + week + ' · 질문 ' + cat.questions + '개 · 브랜드 ' + Number(cat.brands || 0).toLocaleString('ko-KR') + '개');
      lines.push('');
      lines.push('- AI 6곳 공통 1위: **' + a.count + '/' + a.total + '** (공통 1위 ' + (a.consensus_name || '') + ', 1위 ' + a.distinct_tops + '갈래)');
      lines.push('- 공통 1위 비율 ' + data.derived.consensus_index + ' · 갈림 정도 ' + data.derived.deviation_index + (data.derived.gap_pct != null ? ' · 1·2위 격차 ' + data.derived.gap_pct + '%' : ''));
      lines.push('');
      lines.push('## AI 6곳이 가장 많이 언급한 브랜드');
      lines.push('');
      lines.push('| AI 서비스 | 1위 브랜드 | 최근 4주 언급 수 | 공통 1위와 같은가 |');
      lines.push('|---|---|---:|---|');
      (cat.surfaces || []).forEach(function (s) {
        lines.push('| ' + s.name + ' | ' + (s.top_name || '언급 없음') + ' | ' + (s.mentions != null ? s.mentions : '') + ' | ' + (s.agrees ? '예' : '아니오') + ' |');
      });
      lines.push('');
      lines.push('## GenRank.com 이번 주 순위 (상위 10)');
      lines.push('');
      lines.push('| 순위 | 브랜드 | 지난주 대비 | GenRank 점수 |');
      lines.push('|---:|---|---:|---:|');
      (cat.ranking || []).forEach(function (r) {
        var d = deltaInfo(r.rank, r.previous_rank);
        lines.push('| ' + r.rank + ' | ' + r.name + ' | ' + d.text + ' | ' + (typeof r.score === 'number' ? r.score.toFixed(2) : r.score) + ' |');
      });
      lines.push('');
      lines.push('GenRank.com 카테고리: ' + (data.links && data.links.genrank_category || '') + ' · 측정 주 ' + week + ' · 출처: GenRank.com');
      return lines.join('\n');
    }

    document.addEventListener('click', function (e) {
      var t = e.target;
      if (t && t.closest && t.closest('#csv-cat')) {
        var week = cat.week_start || meta.week_start || '';
        downloadCSV('hanmoksori_' + cat.key + '_' + week + '.csv', csvRows());
        setStatus(statusEl, 'CSV를 내려받았습니다.');
      }
      if (t && t.closest && t.closest('#md-cat')) {
        copyText(mdText(), function (ok) {
          setStatus(statusEl, ok ? '카테고리 리포트 마크다운을 복사했습니다.' : '복사하지 못했습니다.');
        });
      }
    });
  }

  /* ---------------- brand page: watchlist toggle + copy summary ---------------- */

  function updateWatchButtons(slug) {
    var on = inWatch(slug);
    var buttons = document.querySelectorAll('.watch-toggle');
    for (var i = 0; i < buttons.length; i++) {
      var b = buttons[i];
      if (b.getAttribute('data-slug') !== slug) continue;
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
      b.textContent = on ? '✓ 관심 브랜드에 담김' : '＋ 관심 브랜드에 담기';
    }
  }

  function initBrand() {
    state.watch = loadWatch();
    var statusEl = document.getElementById('watch-status');
    var buttons = document.querySelectorAll('.watch-toggle');
    for (var i = 0; i < buttons.length; i++) {
      (function (b) {
        var slug = b.getAttribute('data-slug');
        updateWatchButtons(slug);
        b.addEventListener('click', function () {
          if (inWatch(slug)) { removeWatch(slug); setStatus(statusEl, '관심 브랜드에서 뺐습니다.'); }
          else { addWatch(slug); setStatus(statusEl, '관심 브랜드 보드에 담았습니다. (이 브라우저에만 저장)'); }
          updateWatchButtons(slug);
        });
      })(buttons[i]);
    }
    document.addEventListener('click', function (e) {
      var t = e.target;
      if (t && t.closest && t.closest('.copy-brand-md')) {
        var md = document.getElementById('brand-md');
        var copyEl = document.getElementById('copy-status');
        copyText(md ? md.textContent : '', function (ok) {
          setStatus(copyEl, ok ? '요약 문장 마크다운을 복사했습니다.' : '복사하지 못했습니다.');
        });
      }
    });
  }

  /* ---------------- brands directory: search ---------------- */

  function initBrands() {
    var tbody = document.getElementById('brand-table-body');
    if (!tbody) return;
    var qEl = document.getElementById('bq');
    var emptyRow = document.getElementById('brand-empty');
    var countEl = document.getElementById('brand-count');
    function apply() {
      var q = (state.query || '').trim().toLowerCase();
      var all = Array.prototype.slice.call(tbody.querySelectorAll('tr.brand-row'));
      var n = 0;
      all.forEach(function (tr) {
        var hay = (tr.getAttribute('data-search') || '').toLowerCase();
        var show = !q || hay.indexOf(q) !== -1;
        if (show) tr.removeAttribute('hidden'); else tr.setAttribute('hidden', '');
        if (show) n++;
      });
      if (emptyRow) {
        var s = emptyRow.querySelector('strong');
        if (s) s.textContent = '‘' + (state.query || '').trim() + '’';
        if (n === 0) emptyRow.removeAttribute('hidden'); else emptyRow.setAttribute('hidden', '');
      }
      if (countEl) countEl.textContent = n + ' / ' + all.length + '개 브랜드';
    }
    if (qEl) qEl.addEventListener('input', function () { state.query = qEl.value; apply(); });
    document.addEventListener('click', function (e) {
      var t = e.target;
      if (t && t.closest && t.closest('.clear-brand')) {
        state.query = '';
        if (qEl) { qEl.value = ''; qEl.focus(); }
        apply();
      }
    });
    apply();
  }

  /* ---------------- watchlist board (w/) ---------------- */

  function brandSummarySentence(b) {
    var week = (state.brands && state.brands.meta && state.brands.meta.week_start) || '';
    return (b.cats || []).map(function (cat) {
      var d = deltaInfo(cat.rank, cat.previous_rank);
      var deltaTxt = d.cls === 'new' ? '신규 진입' : (d.cls === 'up' ? '전주 대비 ' + d.text + ' 상승' : (d.cls === 'down' ? '전주 대비 ' + d.text + ' 하락' : '전주와 같은 순위'));
      var tops = 0;
      (cat.ai || []).forEach(function (x) { if (x.isTop) tops += 1; });
      var total = (cat.ai || []).length;
      var agreeTxt;
      if (total && tops === total) agreeTxt = 'AI ' + total + '곳 모두 1위로 언급';
      else if (cat.isConsensus) agreeTxt = 'AI ' + total + '곳 중 ' + tops + '곳이 1위로 언급(공통 1위 ' + cat.consensus + ')';
      else agreeTxt = 'AI 공통 1위는 ' + cat.consensus + '(' + cat.agreement.count + '/' + cat.agreement.total + '), 이 브랜드는 AI 1위 ' + tops + '/' + total + '곳';
      var score = (typeof cat.score === 'number') ? cat.score.toFixed(2) : cat.score;
      return '- ' + week + ' 주차 · ' + b.name + ': ' + cat.name + ' 종합 ' + cat.rank + '위 (GenRank ' + score + '점, ' + deltaTxt + '). ' + agreeTxt + '.';
    }).join('\n');
  }

  function watchCategoryHtml(cat) {
    var d = deltaInfo(cat.rank, cat.previous_rank);
    var aiRows = (cat.ai || []).map(function (x) {
      var rankTxt = x.rank ? x.rank + '위' : '—';
      return '<tr>' +
        '<td>' + esc(x.name) + '</td>' +
        '<td class="num"><b>' + esc(rankTxt) + '</b> <span class="hint">(' + esc(x.mentions) + '건 언급)</span></td>' +
        '<td>' + (x.isTop ? '<b style="color:var(--green)">✓ 이 AI의 1위</b>' : (x.top_name ? 'AI 1위: ' + esc(x.top_name) + (x.top_mentions != null ? ' (' + esc(x.top_mentions) + '건)' : '') : '언급 없음')) + '</td>' +
      '</tr>';
    }).join('');
    var tops = 0; (cat.ai || []).forEach(function (x) { if (x.isTop) tops++; });
    var total = (cat.ai || []).length;
    var note;
    if (total && tops === total) note = 'AI ' + total + '곳 모두 이 브랜드를 가장 많이 언급했습니다.';
    else if (tops === 0) note = 'AI ' + total + '곳 중 이 브랜드를 1위로 꼽은 곳은 없습니다. AI 공통 1위는 ' + cat.consensus + '입니다.';
    else note = 'AI ' + total + '곳 중 ' + tops + '곳이 이 브랜드를 1위로 꼽았습니다. AI 공통 1위는 ' + cat.consensus + ' (' + cat.agreement.count + '/' + cat.agreement.total + ')입니다.';
    var score = (typeof cat.score === 'number') ? cat.score.toFixed(2) : cat.score;
    return '<div class="watch-cat">' +
      '<div class="wc-head"><span class="wc-name"><a href="../c/' + encodeURIComponent(cat.key) + '/">' + esc(cat.name) + ' →</a></span>' +
      '<span class="mono">종합 <b>' + esc(cat.rank) + '위</b> ' + deltaMark(cat.rank, cat.previous_rank) + ' · GenRank ' + esc(score) + '점</span></div>' +
      '<p class="bc-note">' + esc(note) + '</p>' +
      '<div class="table-scroll"><table class="data min-w"><thead><tr><th>AI 서비스</th><th class="num">이 카테고리에서 순위</th><th>판정</th></tr></thead><tbody>' + aiRows + '</tbody></table></div>' +
    '</div>';
  }

  function watchBrandBlock(b, key) {
    var aiTop = 0, aiTotal = 0;
    (b.cats || []).forEach(function (c) { aiTotal += (c.ai || []).length; (c.ai || []).forEach(function (x) { if (x.isTop) aiTop++; }); });
    return '<section class="watch-block" data-brand-slug="' + esc(key) + '">' +
      '<div class="watch-top"><h3><a href="../b/' + encodeURIComponent(key) + '/">' + esc(b.name) + '</a></h3>' +
      '<span class="watch-sum">카테고리 ' + (b.cats || []).length + '곳 · AI 1위 ' + aiTop + '/' + aiTotal + '곳</span>' +
      '<button type="button" class="btn watch-remove" data-slug="' + esc(key) + '">빼기</button></div>' +
      '<pre class="md-block watch-summary">' + esc(brandSummarySentence(b)) + '</pre>' +
      (b.cats || []).map(watchCategoryHtml).join('') +
    '</section>';
  }

  function watchCsv() {
    var week = (state.brands.meta && state.brands.meta.week_start) || '';
    var header = ['brand', 'brand_slug', 'category_key', 'category', 'week_start', 'genrank_rank', 'previous_rank', 'rank_change', 'genrank_score', 'consensus_brand', 'ai_agree_count', 'ai_total', 'distinct_tops', 'ai_1st_places', 'ai_tops'];
    var rows = [header];
    state.watch.forEach(function (key) {
      var b = state.brands.brands[key];
      if (!b) { rows.push([key, key, '', '', week, '', '', '', '', '', '', '', '', '', '이번 주 상위 10위 안에 없음']); return; }
      b.cats.forEach(function (cat) {
        var aiTopCount = 0; (cat.ai || []).forEach(function (x) { if (x.isTop) aiTopCount++; });
        var aiTops = (cat.ai || []).map(function (x) { return x.name + ':' + (x.rank ? x.rank + '위' : '-') + '(' + x.mentions + '건' + (x.isTop ? ',1위' : '') + ')'; }).join(' | ');
        var change = (cat.previous_rank === null || cat.previous_rank === undefined) ? 'NEW' : String(Number(cat.previous_rank) - Number(cat.rank));
        rows.push([b.name, key, cat.key, cat.name, cat.week_start || week, cat.rank, (cat.previous_rank != null ? cat.previous_rank : ''), change,
          (typeof cat.score === 'number') ? cat.score.toFixed(4) : cat.score, cat.consensus, cat.agreement.count, cat.agreement.total, cat.agreement.distinct_tops, aiTopCount, aiTops]);
      });
    });
    return rows;
  }

  function watchMarkdown() {
    var week = (state.brands.meta && state.brands.meta.week_start) || '';
    var lines = ['# 관심 브랜드 주간 리포트 — ' + fmtWeek(week) + ' (' + week + ')', '', '데이터 출처: GenRank.com API v2 · 측정 주 ' + week + ' · 관심 브랜드 ' + state.watch.length + '개', ''];
    state.watch.forEach(function (key) {
      var b = state.brands.brands[key];
      if (!b) { lines.push('- ' + key + ': 이번 주 40개 카테고리 상위 10위 안에 없습니다.'); lines.push(''); return; }
      lines.push('## ' + b.name + ' — https://janghoik1.github.io/JangHoIk1/hanmoksori/b/' + encodeURIComponent(key) + '/');
      lines.push('');
      lines.push(brandSummarySentence(b));
      lines.push('');
    });
    lines.push('출처: GenRank.com');
    return lines.join('\n');
  }

  function renderWatchBoard() {
    var app = document.getElementById('watch-app');
    if (!app) return;
    var brands = state.brands.brands || {};
    var keys = state.watch.filter(function (k) { return true; });
    if (!keys.length) {
      app.innerHTML = '<div class="state"><p><strong>아직 담은 브랜드가 없습니다.</strong></p>' +
        '<p class="hint">브랜드 역검색에서 브랜드를 찾아 ‘＋ 관심 브랜드에 담기’를 누르거나, 아래 버튼으로 브랜드 역검색을 열어 보세요. 담은 목록은 이 브라우저(localStorage)에만 저장됩니다.</p>' +
        '<a class="btn" href="../b/">브랜드 역검색으로 가기 →</a></div>';
      return;
    }
    var blocks = keys.map(function (k) {
      if (brands[k]) return watchBrandBlock(brands[k], k);
      return '<section class="watch-block" data-brand-slug="' + esc(k) + '"><div class="watch-top"><h3>' + esc(k) + '</h3>' +
        '<span class="watch-sum">이번 주 40개 카테고리 상위 10위 안에 없습니다</span>' +
        '<button type="button" class="btn watch-remove" data-slug="' + esc(k) + '">빼기</button></div>' +
        '<p class="note">이번 주 동기화에서는 상위 10위 안에 들지 않았거나 이름이 바뀌었습니다.</p></section>';
    }).join('');
    app.innerHTML = '<div class="watch-actions">' +
      '<button type="button" class="btn solid watch-copy">요약 문장 전체 복사</button>' +
      '<button type="button" class="btn watch-md">마크다운 리포트 복사</button>' +
      '<button type="button" class="btn watch-csv">관심 브랜드 CSV</button>' +
      '<span class="copy-status" id="copy-status" role="status"></span>' +
      '<span class="hint">' + keys.length + '개 브랜드 · 측정 주 ' + esc((state.brands.meta || {}).week_start || '') + '</span>' +
      '</div>' + blocks;
  }

  function initWatch() {
    var app = document.getElementById('watch-app');
    if (!app) return;
    var slow = document.getElementById('slow-note');
    var slowTimer = null;
    state.watch = loadWatch();

    function load() {
      if (slow) slow.hidden = true;
      if (slowTimer) clearTimeout(slowTimer);
      slowTimer = setTimeout(function () {
        if (!state.brands && slow) slow.hidden = false;
      }, 3000);
      fetch('../data/brands.json', { cache: 'no-store' }).then(function (res) {
        if (!res.ok) throw new Error('HTTP ' + res.status);
        return res.json();
      }).then(function (json) {
        clearTimeout(slowTimer);
        if (slow) slow.hidden = true;
        state.brands = json;
        state.watch = uniq(state.watch.map(watchKeyFor));
        saveWatch(state.watch);
        var stale = document.getElementById('stale-note');
        if (stale && json.meta && json.meta.generated_at) {
          var days = (Date.now() - Date.parse(json.meta.generated_at)) / 86400000;
          if (days > 10) { stale.hidden = false; stale.textContent = '관심 브랜드 데이터가 ' + Math.floor(days) + '일 전에 동기화되었습니다. 주간 자동 갱신 워크플로우가 매주 월요일 새 데이터로 바꿉니다.'; }
        }
        renderWatchBoard();
      }).catch(function (err) {
        clearTimeout(slowTimer);
        if (slow) slow.hidden = true;
        app.innerHTML = '<div class="error-state" role="alert">관심 브랜드 데이터를 불러오지 못했습니다. (' + esc(err && err.message ? err.message : 'network error') + ')<br>잠시 뒤 다시 시도해 주세요.<button type="button" class="btn retry">다시 불러오기</button></div>' +
          '<div class="state"><p><strong>관심 브랜드 보드는 브랜드 데이터를 불러와야 목록을 그립니다.</strong></p>' +
          '<p class="hint">브랜드 역검색에서 브랜드를 찾아 담은 뒤 이 페이지를 다시 열어 주세요.</p>' +
          '<a class="btn" href="../b/">브랜드 역검색으로 가기 →</a></div>';
      });
    }

    document.addEventListener('click', function (e) {
      var t = e.target;
      if (!t || !t.closest) return;
      if (t.closest('.retry')) { state.brands = null; load(); return; }
      var rm = t.closest('.watch-remove');
      if (rm) {
        removeWatch(rm.getAttribute('data-slug'));
        renderWatchBoard();
        return;
      }
      if (t.closest('.watch-copy')) {
        var text = state.watch.map(function (k) {
          var b = state.brands.brands[k];
          return b ? brandSummarySentence(b) : '- ' + k + ': 이번 주 상위 10위 안에 없습니다.';
        }).join('\n');
        copyText(text, function (ok) { setStatus(document.getElementById('copy-status'), ok ? '요약 문장을 복사했습니다.' : '복사하지 못했습니다.'); });
        return;
      }
      if (t.closest('.watch-md')) {
        copyText(watchMarkdown(), function (ok) { setStatus(document.getElementById('copy-status'), ok ? '마크다운 리포트를 복사했습니다.' : '복사하지 못했습니다.'); });
        return;
      }
      if (t.closest('.watch-csv')) {
        var week = (state.brands.meta && state.brands.meta.week_start) || '';
        downloadCSV('hanmoksori_watchlist_' + week + '.csv', watchCsv());
        setStatus(document.getElementById('copy-status'), '관심 브랜드 CSV를 내려받았습니다.');
      }
    });

    load();
  }

  /* ---------------- home: 10초 진단 ---------------- */

  function diagNorm(s) {
    return String(s == null ? '' : s).toLowerCase().replace(/[\s\u00b7\u30fb\-_'"()\[\]{}.,/]/g, '');
  }

  function diagNum(v, digits) {
    if (typeof v !== 'number' || isNaN(v)) return '';
    return v.toLocaleString('ko-KR', { minimumFractionDigits: digits, maximumFractionDigits: digits });
  }

  function diagDelta(rank, prev) {
    if (prev === null || prev === undefined || prev === '') return 'NEW';
    if (Number(prev) === Number(rank)) return '–';
    if (Number(prev) > Number(rank)) return '▲' + (Number(prev) - Number(rank));
    return '▼' + (Number(rank) - Number(prev));
  }

  function diagCounts(tops) {
    var m = {}, order = [];
    (tops || []).forEach(function (t) {
      if (!t) return;
      if (!m[t]) { m[t] = 0; order.push(t); }
      m[t] += 1;
    });
    order.sort(function (a, b) { return (m[b] - m[a]) || a.localeCompare(b, 'ko'); });
    return { map: m, list: order };
  }

  function diagPlain(html) {
    var d = document.createElement('div');
    d.innerHTML = html;
    return d.textContent || '';
  }

  function initDiagnose() {
    var form = document.getElementById('diag-form');
    var input = document.getElementById('diag-input');
    var result = document.getElementById('diag-result');
    var dataEl = document.getElementById('diag-data');
    if (!form || !input || !result || !dataEl) return;
    var D;
    try { D = JSON.parse(dataEl.textContent); } catch (e) { return; }
    if (!D || !D.cats || !D.brands) return;
    state.diag = D;
    var surfaces = D.surfaces || [];
    var brandSlugByNorm = {}, catKeyByNorm = {};

    Object.keys(D.brands).forEach(function (slug) {
      var n = diagNorm(D.brands[slug].n);
      if (!brandSlugByNorm[n]) brandSlugByNorm[n] = slug;
      var sn = diagNorm(slug);
      if (!brandSlugByNorm[sn]) brandSlugByNorm[sn] = slug;
    });
    Object.keys(D.cats).forEach(function (key) {
      catKeyByNorm[diagNorm(D.cats[key].n)] = key;
      catKeyByNorm[diagNorm(key)] = key;
    });

    function brandSlugForName(name) {
      return brandSlugByNorm[diagNorm(name)] || null;
    }

    function aiListHtml(c, brandName) {
      var tops = c.tp || [];
      var items = tops.map(function (top, i) {
        var ok = brandName != null ? (top === brandName) : (top === c.cn && (c.a || 0) > 0);
        var mark = brandName != null ? (ok ? '1위' : '밀림') : (ok ? '공통 1위' : '다른 선택');
        return '<li class="' + (ok ? 'on' : 'off') + '"><span class="ai-n">' + esc(surfaces[i] || ('AI ' + (i + 1))) +
          '</span><span class="ai-pick">→ ' + esc(top || '언급 없음') + '</span><span class="ai-mark">' + mark + '</span></li>';
      }).join('');
      return '<ul class="diag-ai-list" aria-label="AI 6곳별 1위">' + items + '</ul>';
    }

    function diagLinksHtml(c, slug) {
      var out = '<a href="' + c.u + '">‘' + esc(c.n) + '’ 카테고리 리포트 →</a>';
      if (slug) out += ' · <a href="b/' + encodeURIComponent(slug) + '/">‘' + esc(D.brands[slug].n) + '’ 브랜드 리포트 →</a>';
      if (slug) out += ' · <a class="ext" href="' + D.genrank + '/ko-kr/e/' + encodeURIComponent(slug) + '" target="_blank" rel="noopener">GenRank.com 브랜드 프로필 ↗</a>';
      out += ' · <a class="ext" href="' + c.g + '" target="_blank" rel="noopener">GenRank.com 카테고리 ↗</a>';
      return '<p class="diag-links">' + out + '</p>';
    }

    function diagFootHtml() {
      return '<div class="diag-foot"><button type="button" class="btn" id="diag-copy">보고서 복사</button>' +
        '<span id="diag-status" class="copy-status" role="status"></span></div>';
    }

    function buildBrand(slug) {
      var b = D.brands[slug];
      if (!b) return null;
      var blocks = [], reports = [], catKeys = [];
      (b.c || []).forEach(function (entry) {
        var key = entry[0], rank = entry[1], prev = entry[2], score = entry[3];
        var c = D.cats[key];
        if (!c) return;
        catKeys.push(c.n);
        var tops = c.tp || [];
        var agree = 0, dis = [];
        tops.forEach(function (t, i) {
          if (t === b.n) agree += 1;
          else dis.push({ ai: surfaces[i] || ('AI ' + (i + 1)), top: t || '언급 없음' });
        });
        var dissentN = 6 - agree;
        var isCons = (b.n === c.cn);
        var counts = diagCounts(tops);
        var other = counts.list.filter(function (t) { return t !== b.n; });
        var otherTxt = other.map(function (t) { return '‘' + t + '’ ' + counts.map[t] + '곳'; }).join(', ');
        var disDetail = dis.map(function (x) { return x.ai + ' → ' + x.top; }).join(', ');
        var top1 = (c.r || [])[0] || [];
        var verdict;
        if (agree >= 6) {
          verdict = '<strong>AI 6곳 중 0곳에서 밀리는 중</strong> — AI 6곳 모두 1위로 꼽은 브랜드는 ‘' + esc(b.n) + '’입니다. 공통 1위 ‘' + esc(c.cn) + '’(공통 1위 ' + c.a + '/' + c.t + ').';
        } else if (agree === 0) {
          verdict = '<strong>AI 6곳 중 6곳에서 밀리는 중</strong> — AI 6곳 가운데 이 브랜드를 1위로 꼽은 곳이 없습니다. 공통 1위는 ‘' + esc(c.cn) + '’(공통 1위 ' + c.a + '/' + c.t + '·' + c.d + '갈래)입니다.';
        } else {
          verdict = '<strong>AI 6곳 중 ' + dissentN + '곳에서 밀리는 중</strong> — ' + agree + '곳이 1위로 꼽았고, ' +
            dissentN + '곳은 다른 브랜드를 꼽았습니다 (' + esc(disDetail) + '). 공통 1위 ‘' + esc(c.cn) + '’(공통 1위 ' + c.a + '/' + c.t + '·' + c.d + '갈래).';
        }
        var action;
        if (agree >= 6) {
          action = '6곳 모두 1위 — 지금은 방어할 차례입니다. ‘' + c.n + '’ 최근 4주 흐름과 AI별 언급 수를 확인하고, 다음 주에 1곳이라도 다른 브랜드를 꼽으면 이 진단을 다시 돌려 보세요.';
        } else if (isCons && dissentN === 1) {
          action = '공통 1위이지만 1곳이 다른 답을 꼽았습니다. 그 1곳의 선택은 ‘' + dis[0].top + '’(' + dis[0].ai + ') — ‘' + c.n + '’ 질문 ' + c.q + '개에서 두 브랜드가 함께 언급된 질문을 비교하세요.';
        } else if (isCons) {
          action = '공통 1위이지만 ' + dissentN + '곳이 다른 답을 꼽았습니다 (' + disDetail + '). ‘' + c.n + '’ 질문 ' + c.q + '개에서 이탈한 AI의 1위 브랜드와 겹치는 질문을 먼저 확인하세요.';
        } else if (agree >= 1) {
          var gapTxt = (c.gp2 != null && c.gp2 < 1) ? c.gp2 + '%' : (c.gp != null ? c.gp + '%' : '—');
          action = 'AI ' + agree + '곳에서는 1위, ' + dissentN + '곳에서는 밀리는 중입니다. 공통 1위 ‘' + c.cn + '’(공통 1위 ' + c.a + '/' + c.t + '), 1·2위 격차 ' +
            gapTxt + ' — 카테고리 리포트에서 1위 ‘' + (top1[1] || '') + '’의 최근 4주 흐름을 확인하고, 내 브랜드가 1위인 ' + agree + '곳이 꼽은 질문을 늘리세요.';
        } else if (c.gp2 != null && c.gp2 < 1 && Number(rank) === 2) {
          action = '1위와 점수 격차 ' + c.gp2 + '% — 다음 주에 순위가 뒤집힐 수 있습니다. 1위 ‘' + (top1[1] || '') + '’, ‘' + b.n + '’의 최근 4주 흐름을 카테고리 리포트에서 비교하고, AI 한 곳을 먼저 설득할 질문을 고르세요.';
        } else {
          action = '6곳 모두에서 밀리는 중 — 공통 1위 ‘' + c.cn + '’(' + c.a + '/' + c.t + '). ‘' + c.n + '’ 질문 ' + c.q + '개 가운데 이 브랜드가 언급된 질문을 찾고, 1위와 겹치지 않는 질문 1개에서 언급을 늘리는 것이 가장 빠릅니다.';
        }
        var catLine = '<p class="diag-cat-line"><a href="' + c.u + '">' + esc(c.n) + '</a> · GenRank 종합 ' + esc(rank) + '위 · ' + diagNum(score, 2) + '점 · 지난주 대비 ' + diagDelta(rank, prev) + '</p>';
        blocks.push('<div class="diag-cat-block">' + catLine +
          '<p class="diag-verdict">' + verdict + '</p>' +
          aiListHtml(c, b.n) +
          '<p class="diag-action"><span class="diag-action-label">바로 할 일</span> ' + esc(action).replace(/&#39;/g, '‘').replace(/&#39;/g, '’') + '</p>' +
          diagLinksHtml(c, slug) + '</div>');
        reports.push([
          '[AI 라디오 10초 진단] ' + b.n + ' — ' + c.n,
          '· 측정 주: ' + D.week + ' · 데이터 출처: GenRank.com API v2',
          '· 결과: ' + diagPlain(verdict),
          '· 바로 할 일: ' + action,
          '· 카테고리 리포트: ' + D.pageUrl + c.u,
          '· 브랜드 리포트: ' + D.pageUrl + 'b/' + encodeURIComponent(slug) + '/',
          '· GenRank.com 프로필: ' + D.genrank + '/ko-kr/e/' + encodeURIComponent(slug),
          '· GenRank.com 카테고리: ' + c.g
        ].join('\n'));
      });
      var tag = '진단 결과 · 브랜드' + (catKeys.length > 1 ? ' · 카테고리 ' + catKeys.length + '곳' : '');
      var html = '<div class="diag-card">' +
        '<p class="diag-tag">' + tag + '</p>' +
        '<h3 class="diag-name">' + esc(b.n) + '</h3>' +
        blocks.join('') + diagFootHtml() + '</div>';
      return { html: html, report: reports.join('\n\n') };
    }

    function buildCategory(key) {
      var c = D.cats[key];
      if (!c) return null;
      var tops = c.tp || [];
      var counts = diagCounts(tops);
      var other = counts.list.filter(function (t) { return t !== c.cn; });
      var otherTxt = other.map(function (t) { return '‘' + t + '’ ' + counts.map[t] + '곳'; }).join(', ');
      var top1 = (c.r || [])[0] || [];
      var top2 = (c.r || [])[1] || [];
      var verdict, action;
      if (c.a >= 6) {
        verdict = '<strong>AI 6곳 모두 ' + esc(c.cn) + '를 1위로 꼽았습니다</strong> (6곳 모두 같은 1위 6/6).';
        action = '6곳 모두 같은 1위 — 지금은 안정 구간입니다. AI별 언급 격차와 2위 ‘' + (top2[1] || '—') + '’와의 ' + (c.gp != null ? c.gp + '%' : '—') + ' 차이를 확인해 다음 주에도 유지되는지 다시 진단하세요.';
      } else if (c.a === 0) {
        verdict = '<strong>공통 1위가 없습니다 (0/6)</strong> — AI 6곳이 ' + c.d + '갈래로 갈렸습니다. GenRank 종합 1위(‘' + esc(top1[1] || '') + '’, ' + diagNum(top1[2], 2) + '점)조차 어느 AI도 1위로 꼽지 않았습니다.';
        action = '공통 1위가 없습니다 — AI별 1위가 ' + c.d + '갈래(' + otherTxt + '). 이 카테고리 브랜드라면 어느 AI에서 내가 1위인지 먼저 확인하고, 그 AI가 1위로 꼽은 브랜드의 질문을 카테고리 리포트에서 파고드세요.';
      } else if (c.gp2 != null && c.gp2 < 1) {
        verdict = '<strong>AI 6곳 중 ' + (6 - c.a) + '곳이 다른 1위를 꼽았습니다</strong> — ' + c.a + '곳은 공통 1위 ‘' + esc(c.cn) + '’, 나머지는 ' + esc(otherTxt || '다른 브랜드') + '입니다. 1위 ' + c.d + '갈래.';
        action = '1·2위 격차가 ' + c.gp2 + '% — 다음 주에 1위가 바뀔 수 있습니다. ‘' + (top1[1] || '') + '’ vs ‘' + (top2[1] || '') + '’의 최근 4주 흐름을 카테고리 리포트에서 비교하세요.';
      } else {
        verdict = '<strong>AI 6곳 중 ' + (6 - c.a) + '곳이 다른 1위를 꼽았습니다</strong> — ' + c.a + '곳은 공통 1위 ‘' + esc(c.cn) + '’, 나머지는 ' + esc(otherTxt || '다른 브랜드') + '입니다. 1위 ' + c.d + '갈래.';
        action = '공통 1위 ‘' + c.cn + '’(' + c.a + '/6) · 1위 ' + c.d + '갈래. 이탈한 ' + (6 - c.a) + '곳이 꼽은 ' + otherTxt + '를 확인하고, 내 브랜드가 그 목록에 있는지 브랜드명으로 다시 진단해 보세요.';
      }
      var topSlug = brandSlugForName(top1[1] || '');
      var html = '<div class="diag-card">' +
        '<p class="diag-tag">진단 결과 · 카테고리</p>' +
        '<h3 class="diag-name">' + esc(c.n) + '</h3>' +
        '<p class="diag-cat-line">질문 ' + esc(c.q) + '개 · GenRank 종합 1위 ' + esc(top1[1] || '—') + ' ' + diagNum(top1[2], 2) + '점 · 공통 1위 ' + c.a + '/' + c.t + ' · 1위 ' + c.d + '갈래 · 갈림 ' + (c.dev != null ? c.dev : 100 - Math.round(c.a * 100 / (c.t || 6))) + '</p>' +
        '<p class="diag-verdict">' + verdict + '</p>' +
        aiListHtml(c, null) +
        '<p class="diag-action"><span class="diag-action-label">바로 할 일</span> ' + esc(action).replace(/&#39;/g, '‘').replace(/&#39;/g, '’') + '</p>' +
        diagLinksHtml(c, topSlug) + diagFootHtml() + '</div>';
      var report = [
        '[AI 라디오 10초 진단] ' + c.n + ' (카테고리)',
        '· 측정 주: ' + D.week + ' · 데이터 출처: GenRank.com API v2',
        '· 결과: ' + diagPlain(verdict),
        '· 바로 할 일: ' + action,
        '· 카테고리 리포트: ' + D.pageUrl + c.u,
        '· GenRank.com 카테고리: ' + c.g
      ].join('\n');
      return { html: html, report: report };
    }

    function render(out) {
      result.innerHTML = out.html;
      state.diagReport = out.report || '';
      var st = document.getElementById('diag-status');
      if (st) st.textContent = '';
    }

    function renderMulti(items, q) {
      var btns = items.map(function (it) {
        return '<button type="button" class="chip diag-pick" data-kind="' + it.kind + '" data-id="' + esc(it.id) + '">' + esc(it.label) + '</button>';
      }).join(' ');
      result.innerHTML = '<div class="diag-card diag-multi"><p class="diag-tag">여러 개가 맞았습니다</p>' +
        '<p class="diag-verdict">‘' + esc(q) + '’에 맞는 항목이 ' + items.length + '개입니다. 하나를 고르세요.</p>' +
        '<div class="diag-choices">' + btns + '</div></div>';
      state.diagReport = '';
    }

    function renderEmpty(q) {
      result.innerHTML = '<div class="diag-card diag-empty"><p class="diag-tag">찾지 못했습니다</p>' +
        '<p class="diag-verdict">‘' + esc(q) + '’ — 일치하는 브랜드·카테고리가 없습니다.</p>' +
        '<p class="hint">이 진단은 이번 주 40개 카테고리 상위 10위 안의 ' + Object.keys(D.brands).length + '개 브랜드와 40개 카테고리 이름으로 찾습니다. ' +
        '브랜드 이름을 조금 짧게(예: ‘서울아산’, ‘결혼준비’) 넣거나 <a href="b/">브랜드 역검색</a>에서 전체 목록을 확인해 보세요.</p></div>';
      state.diagReport = '';
    }

    function run(q) {
      var raw = String(q == null ? '' : q).trim();
      var nq = diagNorm(raw);
      if (!nq) { renderEmpty('(빈 검색어)'); return; }
      if (brandSlugByNorm[nq]) { var bo = buildBrand(brandSlugByNorm[nq]); if (bo) { render(bo); return; } }
      if (catKeyByNorm[nq]) { var co = buildCategory(catKeyByNorm[nq]); if (co) { render(co); return; } }
      var bMatches = [], cMatches = [];
      Object.keys(D.brands).forEach(function (slug) {
        if (diagNorm(D.brands[slug].n).indexOf(nq) !== -1) bMatches.push({ kind: 'brand', id: slug, label: '브랜드 · ' + D.brands[slug].n });
      });
      Object.keys(D.cats).forEach(function (key) {
        if (diagNorm(D.cats[key].n).indexOf(nq) !== -1) cMatches.push({ kind: 'category', id: key, label: '카테고리 · ' + D.cats[key].n });
      });
      var all = cMatches.concat(bMatches);
      if (all.length === 1) {
        if (all[0].kind === 'brand') render(buildBrand(all[0].id));
        else render(buildCategory(all[0].id));
        return;
      }
      if (all.length > 1) { renderMulti(all.slice(0, 12), raw); return; }
      renderEmpty(raw);
    }

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      run(input.value);
    });
    document.addEventListener('click', function (e) {
      var t = e.target;
      if (!t || !t.closest) return;
      var ex = t.closest('.diag-ex');
      if (ex) { input.value = ex.getAttribute('data-q') || ''; run(input.value); return; }
      var pk = t.closest('.diag-pick');
      if (pk) {
        var out = pk.getAttribute('data-kind') === 'brand' ? buildBrand(pk.getAttribute('data-id')) : buildCategory(pk.getAttribute('data-id'));
        if (out) render(out);
        return;
      }
      if (t.closest('#diag-copy')) {
        var statusEl = document.getElementById('diag-status');
        if (!state.diagReport) { setStatus(statusEl, '먼저 진단을 실행해 주세요.'); return; }
        copyText(state.diagReport, function (ok) {
          setStatus(statusEl, ok ? '진단 보고서를 복사했습니다.' : '복사하지 못했습니다. 직접 선택해 복사해 주세요.');
        });
      }
    });

    // 정적 예시(서울아산병원)의 보고서 복사도 바로 동작하도록 보고서 문장을 채워 둔다.
    if (brandSlugByNorm[diagNorm('서울아산병원')]) {
      var seed = buildBrand(brandSlugByNorm[diagNorm('서울아산병원')]);
      if (seed) state.diagReport = seed.report;
    }
  }

  /* ---------------- init ---------------- */

  checkStale();
  if (page === 'home') initHome();
  else if (page === 'category') initCategory();
  else if (page === 'brand') initBrand();
  else if (page === 'brands') initBrands();
  else if (page === 'watch') initWatch();
  if (page === 'home') initDiagnose();

  // 점검·테스트용 (화면 동작에는 영향 없음)
  window.__hanmoksori = {
    page: page,
    state: state,
    fmtWeek: fmtWeek,
    deltaInfo: deltaInfo,
    checkStale: checkStale,
    loadWatch: loadWatch,
    saveWatch: saveWatch,
    addWatch: addWatch,
    removeWatch: removeWatch,
    brandSummarySentence: brandSummarySentence,
    watchMarkdown: watchMarkdown,
    watchCsv: watchCsv
  };
  window.__hanmoksori.diagRun = function (q) {
    var i = document.getElementById('diag-input');
    var f = document.getElementById('diag-form');
    if (i && f) { i.value = q; if (typeof f.requestSubmit === 'function') f.requestSubmit(); else f.dispatchEvent(new Event('submit', { cancelable: true })); }
  };
})();
