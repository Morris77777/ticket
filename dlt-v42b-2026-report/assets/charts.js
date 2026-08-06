// v69 2026年回测 — 图表 (3集中+2扩展+Top5超紧集中策略)
// 数据来源: var REPORT_DATA (assets/data.js)
// 5注策略: 太极超顶注 / 两仪共振注 / 三才共振注 / 四象广覆注 / 五行全域注
(function() {
  var style = getComputedStyle(document.documentElement);
  var accent = style.getPropertyValue('--accent').trim();
  var accent2 = style.getPropertyValue('--accent2').trim();
  var ink = style.getPropertyValue('--ink').trim();
  var muted = style.getPropertyValue('--muted').trim();
  var rule = style.getPropertyValue('--rule').trim();
  var bg2 = style.getPropertyValue('--bg2').trim();
  var green = style.getPropertyValue('--green').trim();
  var orange = style.getPropertyValue('--orange').trim();
  var purple = style.getPropertyValue('--purple').trim();
  var red = style.getPropertyValue('--red').trim();

  var data = REPORT_DATA;
  var s = data.summary;
  var details = data.details;

  // 5注名称
  var GROUP_NAMES = ['太极超顶注', '两仪共振注', '三才共振注', '四象广覆注', '五行全域注'];

  function safeNum(v, dflt) { return (typeof v === 'number' && !isNaN(v)) ? v : (dflt || 0); }

  // --- Chart 1: 前区覆盖率对比 ---
  var chart1 = echarts.init(document.getElementById('chart-front-coverage'), null, { renderer: 'svg' });
  chart1.setOption({
    animation: false,
    tooltip: { trigger: 'axis', appendToBody: true, axisPointer: { type: 'shadow' } },
    legend: { data: ['≥2中', '≥3中', '≥4中'], bottom: 0, textStyle: { color: muted } },
    grid: { left: '8%', right: '5%', top: '10%', bottom: '15%' },
    xAxis: {
      type: 'category', data: ['Top15', 'Top20', 'Top25'],
      axisLine: { lineStyle: { color: rule } },
      axisLabel: { color: ink, fontSize: 13, fontWeight: 600 }
    },
    yAxis: {
      type: 'value', max: 100, axisLine: { lineStyle: { color: rule } },
      axisLabel: { color: muted, formatter: '{value}%' },
      splitLine: { lineStyle: { color: rule, opacity: 0.3 } }
    },
    series: [
      { name: '≥2中', type: 'bar', data: [safeNum(s.top15_coverage.g2_pct), safeNum(s.top20_coverage.g2_pct), safeNum(s.top25_coverage.g2_pct)],
        itemStyle: { color: accent }, barWidth: '18%' },
      { name: '≥3中', type: 'bar', data: [0, safeNum(s.top20_coverage.g3_pct), safeNum(s.top25_coverage.g3_pct)],
        itemStyle: { color: accent2 }, barWidth: '18%' },
      { name: '≥4中', type: 'bar', data: [0, 0, safeNum(s.top25_coverage.g4_pct)],
        itemStyle: { color: muted }, barWidth: '18%' }
    ]
  });
  window.addEventListener('resize', function() { chart1.resize(); });

  // --- Chart 2: 后区Top8命中分布 ---
  var chart2 = echarts.init(document.getElementById('chart-back-zone'), null, { renderer: 'svg' });
  var b0 = safeNum(s.back_zone.b0);
  var b1 = safeNum(s.back_zone.b1) - safeNum(s.back_zone.b2);
  var b2 = safeNum(s.back_zone.b2);
  chart2.setOption({
    animation: false,
    tooltip: { trigger: 'item', appendToBody: true, formatter: '{b}: {c}期 ({d}%)' },
    legend: { bottom: 0, textStyle: { color: muted } },
    series: [{
      type: 'pie', radius: ['40%', '70%'], center: ['50%', '45%'],
      data: [
        { value: b0, name: '0中', itemStyle: { color: muted } },
        { value: b1, name: '1中', itemStyle: { color: accent2 } },
        { value: b2, name: '2中', itemStyle: { color: accent } }
      ],
      label: { color: ink, fontSize: 13, formatter: '{b}\n{c}期 ({d}%)' },
      labelLine: { lineStyle: { color: rule } }
    }]
  });
  window.addEventListener('resize', function() { chart2.resize(); });

  // --- Chart 3: 每期前区命中趋势 ---
  var periods = details.map(function(d) { return d.period; });
  var t15Hits = details.map(function(d) { return safeNum(d.top15_hits); });
  var t20Hits = details.map(function(d) { return safeNum(d.top20_hits); });
  var t25Hits = details.map(function(d) { return safeNum(d.top25_hits); });

  var chart3 = echarts.init(document.getElementById('chart-hits-trend'), null, { renderer: 'svg' });
  chart3.setOption({
    animation: false,
    tooltip: { trigger: 'axis', appendToBody: true },
    legend: { data: ['Top15命中', 'Top20命中', 'Top25命中'], bottom: 0, textStyle: { color: muted } },
    grid: { left: '8%', right: '3%', top: '8%', bottom: '15%' },
    xAxis: {
      type: 'category', data: periods, axisLine: { lineStyle: { color: rule } },
      axisLabel: { color: muted, fontSize: 9, rotate: 45, interval: 4 }
    },
    yAxis: {
      type: 'value', max: 5, axisLine: { lineStyle: { color: rule } },
      axisLabel: { color: muted },
      splitLine: { lineStyle: { color: rule, opacity: 0.3 } }
    },
    series: [
      { name: 'Top15命中', type: 'line', data: t15Hits, smooth: true, lineStyle: { color: accent, width: 1.5 },
        itemStyle: { color: accent }, symbolSize: 4 },
      { name: 'Top20命中', type: 'line', data: t20Hits, smooth: true, lineStyle: { color: accent2, width: 1.5 },
        itemStyle: { color: accent2 }, symbolSize: 4 },
      { name: 'Top25命中', type: 'line', data: t25Hits, smooth: true, lineStyle: { color: muted, width: 1.5 },
        itemStyle: { color: muted }, symbolSize: 4 }
    ]
  });
  window.addEventListener('resize', function() { chart3.resize(); });

  // --- Chart 4: 5注最佳前区命中分布 ---
  // 统计每期5注中最大前区命中数的分布
  var groupHits = details.map(function(d) {
    var maxH = 0;
    if (d.groups && d.groups.length) {
      d.groups.forEach(function(g) { if (safeNum(g.front_hits) > maxH) maxH = g.front_hits; });
    }
    return maxH;
  });
  var gDist = [0, 0, 0, 0, 0, 0];
  groupHits.forEach(function(h) { if (h >= 0 && h <= 5) gDist[h] = (gDist[h] || 0) + 1; });

  var chart4 = echarts.init(document.getElementById('chart-group-dist'), null, { renderer: 'svg' });
  chart4.setOption({
    animation: false,
    tooltip: { trigger: 'axis', appendToBody: true, axisPointer: { type: 'shadow' }, formatter: function(p) { return p[0].name + ': ' + p[0].value + '期'; } },
    grid: { left: '10%', right: '5%', top: '10%', bottom: '12%' },
    xAxis: {
      type: 'category', data: ['0中', '1中', '2中', '3中', '4中', '5中'],
      axisLine: { lineStyle: { color: rule } },
      axisLabel: { color: ink, fontSize: 13 }
    },
    yAxis: {
      type: 'value', axisLine: { lineStyle: { color: rule } },
      axisLabel: { color: muted },
      splitLine: { lineStyle: { color: rule, opacity: 0.3 } }
    },
    series: [{
      type: 'bar', data: gDist,
      itemStyle: {
        color: function(p) {
          var colors = [muted, muted, accent2, accent, green, accent];
          return colors[p.dataIndex] || accent;
        }
      },
      barWidth: '45%',
      label: { show: true, position: 'top', color: ink, fontSize: 12, formatter: '{c}期' }
    }]
  });
  window.addEventListener('resize', function() { chart4.resize(); });

  // --- Chart 5: 体用关系分布 ---
  var relCounts = {};
  details.forEach(function(d) {
    var r = d.relation || '未知';
    relCounts[r] = (relCounts[r] || 0) + 1;
  });
  var relData = Object.keys(relCounts).map(function(k) {
    return { value: relCounts[k], name: k };
  });

  var chart5 = echarts.init(document.getElementById('chart-relation'), null, { renderer: 'svg' });
  chart5.setOption({
    animation: false,
    tooltip: { trigger: 'item', appendToBody: true, formatter: '{b}: {c}期 ({d}%)' },
    legend: { bottom: 0, textStyle: { color: muted }, type: 'scroll' },
    series: [{
      type: 'pie', radius: ['35%', '65%'], center: ['50%', '42%'],
      data: relData,
      label: { color: ink, fontSize: 12, formatter: '{b}\n{c}期' },
      labelLine: { lineStyle: { color: rule } },
      itemStyle: {
        color: function(p) {
          var palette = [accent, accent2, muted, purple, green, orange, red];
          return palette[p.dataIndex % palette.length];
        }
      }
    }]
  });
  window.addEventListener('resize', function() { chart5.resize(); });

  // --- Chart 6: 后区Top8每期命中趋势 ---
  var backHits = details.map(function(d) { return safeNum(d.back_top6_hits); });
  var chart6 = echarts.init(document.getElementById('chart-back-trend'), null, { renderer: 'svg' });
  chart6.setOption({
    animation: false,
    tooltip: { trigger: 'axis', appendToBody: true },
    grid: { left: '8%', right: '3%', top: '8%', bottom: '15%' },
    xAxis: {
      type: 'category', data: periods, axisLine: { lineStyle: { color: rule } },
      axisLabel: { color: muted, fontSize: 9, rotate: 45, interval: 4 }
    },
    yAxis: {
      type: 'value', max: 2, axisLine: { lineStyle: { color: rule } },
      axisLabel: { color: muted },
      splitLine: { lineStyle: { color: rule, opacity: 0.3 } }
    },
    series: [{
      type: 'bar', data: backHits,
      itemStyle: {
        color: function(p) {
          if (p.value >= 2) return accent;
          if (p.value >= 1) return accent2;
          return muted;
        }
      },
      barWidth: '60%'
    }]
  });
  window.addEventListener('resize', function() { chart6.resize(); });

  // --- 渲染10期大奖追踪表 ---
  function renderBigPrizeTracking() {
    var tbody = document.getElementById('bigprize-tbody');
    if (!tbody) return;
    var track = data.summary ? data.summary.ten_period_stats : null;
    if (!track || !track.length) {
      track = data.big_prize_tracking;
    }
    if (!track || !track.length) {
      tbody.innerHTML = '<tr><td colspan="5" style="text-align:center;color:var(--muted);padding:24px;">暂无大奖追踪数据</td></tr>';
      return;
    }
    var html = '';
    track.forEach(function(t) {
      var bigCount = Array.isArray(t.big_prizes) ? t.big_prizes.length : safeNum(t.big_prizes);
      var hasBig = t.has_big_prize !== undefined ? t.has_big_prize : (bigCount > 0);
      var statusCls = hasBig ? 'bp-hit' : 'bp-miss';
      var statusText = hasBig ? ('覆盖 (' + bigCount + '注)') : '未覆盖';
      var maxLv = '无';
      if (Array.isArray(t.big_prizes) && t.big_prizes.length > 0) {
        var levels = ['一等','二等','三等','四等','五等','六等'];
        for (var i = 0; i < t.big_prizes.length; i++) {
          if (levels.indexOf(t.big_prizes[i].prize) >= 0) {
            if (maxLv === '无' || levels.indexOf(t.big_prizes[i].prize) < levels.indexOf(maxLv)) {
              maxLv = t.big_prizes[i].prize;
            }
          }
        }
      }
      html += '<tr>';
      html += '<td class="td-range">' + (t.range || '') + '</td>';
      html += '<td class="td-count">' + bigCount + '</td>';
      html += '<td class="td-maxlv">' + maxLv + '</td>';
      html += '<td class="td-small">' + safeNum(t.n_periods) + '</td>';
      html += '<td class="td-status ' + statusCls + '">' + statusText + '</td>';
      html += '</tr>';
    });
    tbody.innerHTML = html;
  }
  renderBigPrizeTracking();

  // --- 渲染详细表格 (5注) ---
  function renderTable() {
    var tbody = document.getElementById('detail-tbody');
    if (!tbody) return;
    var html = '';
    details.forEach(function(d) {
      var frontHitClass = safeNum(d.top25_hits) >= 4 ? 'hit-high' : (safeNum(d.top25_hits) >= 2 ? 'hit-mid' : 'hit-low');
      var backHitClass = safeNum(d.back_top6_hits) >= 2 ? 'hit-high' : (safeNum(d.back_top6_hits) >= 1 ? 'hit-mid' : 'hit-low');
      var hasPrize = false;
      if (d.groups && d.groups.length) {
        d.groups.forEach(function(g) {
          if (g.prize !== '未中' && g.prize !== '无' && g.prize) { hasPrize = true; }
        });
      }

      // 5注详情
      var groupsHtml = '';
      if (d.groups && d.groups.length) {
        d.groups.forEach(function(g, gi) {
          var gName = g.ticket_name || g.name || GROUP_NAMES[gi] || ('注' + (gi + 1));
          var cls = (g.prize && g.prize !== '未中' && g.prize !== '无') ? 'group-prize' : 'group-normal';
          groupsHtml += '<div class="' + cls + '">';
          groupsHtml += '<span class="g-tag">' + gName + '</span> ';
          groupsHtml += '<span class="g-front">' + g.front.join(' ') + '</span> ';
          groupsHtml += '<span class="g-sep">+</span> ';
          groupsHtml += '<span class="g-back">' + g.back.join(' ') + '</span> ';
          groupsHtml += '<span class="g-hit">前' + safeNum(g.front_hits) + '/后' + safeNum(g.back_hits) + '</span>';
          if (g.prize && g.prize !== '未中' && g.prize !== '无') {
            groupsHtml += '<span class="g-prize">' + g.prize + '</span>';
          }
          groupsHtml += '</div>';
        });
      }

      html += '<tr class="' + (hasPrize ? 'row-prize' : '') + '">';
      html += '<td class="td-period">' + d.period + '</td>';
      html += '<td class="td-date">' + d.date + '</td>';
      html += '<td class="td-weekday">' + d.weekday + '</td>';
      html += '<td class="td-gua"><span class="gua-name">' + d.hexagram + '</span><span class="gua-rel">' + d.relation + '</span></td>';
      html += '<td class="td-wx"><span class="wx-tag wx-' + d.ti_wx + '">' + d.ti_wx + '</span><span class="wx-arrow">→</span><span class="wx-tag wx-' + d.yong_wx + '">' + d.yong_wx + '</span></td>';
      html += '<td class="td-actual"><span class="ball-front">' + d.actual_front.join(' ') + '</span><span class="ball-sep">+</span><span class="ball-back">' + d.actual_back.join(' ') + '</span></td>';
      html += '<td class="td-top15">' + d.top15.join(', ') + '</td>';
      html += '<td class="td-hit ' + frontHitClass + '">' + safeNum(d.top15_hits) + '/' + safeNum(d.top20_hits) + '/' + safeNum(d.top25_hits) + '</td>';
      html += '<td class="td-back6">' + (d.back_top6 ? d.back_top6.join(',') : '') + '</td>';
      html += '<td class="td-backhit ' + backHitClass + '">' + safeNum(d.back_top6_hits) + '</td>';
      html += '<td class="td-groups">' + groupsHtml + '</td>';
      html += '</tr>';
    });
    tbody.innerHTML = html;
  }
  renderTable();
})();
