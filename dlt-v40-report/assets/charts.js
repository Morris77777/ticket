// charts.js - v41大乐透玄学预测自测报告
(function() {
  var style = getComputedStyle(document.documentElement);
  var accent = style.getPropertyValue('--accent').trim();
  var accent2 = style.getPropertyValue('--accent2').trim();
  var ink = style.getPropertyValue('--ink').trim();
  var muted = style.getPropertyValue('--muted').trim();
  var rule = style.getPropertyValue('--rule').trim();
  var bg2 = style.getPropertyValue('--bg2').trim();

  var REPORT_DATA = window.__REPORT_DATA__ || null;

  if (!REPORT_DATA) {
    document.getElementById('loading').textContent = '数据加载失败: 内嵌数据不存在';
  } else {
    document.getElementById('loading').style.display = 'none';
    renderCharts();
    renderTable();
  }

  function renderCharts() {
    updateStats();
    renderStrategyChart();
    renderBackChart();
    renderTopDistChart();
    renderHitsLineChart();
  }

  function updateStats() {
    var s = REPORT_DATA.stats;
    var scatter = s['v41散射v2(Top25)'];
    document.getElementById('stat-n').textContent = REPORT_DATA.n;
    document.getElementById('stat-g3').textContent = scatter.g3;
    document.getElementById('stat-g2').textContent = scatter.g2;
    document.getElementById('stat-b2').textContent = REPORT_DATA.back.new.b2;
    // Top25≥3中
    var t25g3 = 0;
    REPORT_DATA.periods.forEach(function(p) {
      if (p.t25h >= 3) t25g3++;
    });
    var el25 = document.getElementById('stat-t25');
    if (el25) el25.textContent = t25g3;
    // 中奖注数
    var prizeCount = 0;
    REPORT_DATA.periods.forEach(function(p) {
      p.g.forEach(function(g) { if (g[4] !== '未中') prizeCount++; });
    });
    document.getElementById('stat-prizes').textContent = prizeCount;
  }

  // 策略对比柱状图
  function renderStrategyChart() {
    var el = document.getElementById('chart-strategy');
    if (!el) return;
    var chart = echarts.init(el, null, { renderer: 'svg' });
    var s = REPORT_DATA.stats;
    var names = ['v40重叠\n(Top20)', 'v41散射v2\n(Top25)', 'v41b贪心融合\n(Top25)'];
    var keys = ['v40重叠策略(Top20)', 'v41散射v2(Top25)', 'v41b贪心融合(Top25)'];
    chart.setOption({
      animation: false,
      tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' }, appendToBody: true },
      legend: { data: ['≥2中(%)', '≥3中(%)', '平均命中'], top: 5, textStyle: { color: muted } },
      grid: { left: 50, right: 50, bottom: 30, top: 50 },
      xAxis: { type: 'category', data: names, axisLabel: { color: ink, fontSize: 11 }, axisLine: { lineStyle: { color: rule } } },
      yAxis: [
        { type: 'value', name: '百分比(%)', axisLabel: { color: muted }, axisLine: { lineStyle: { color: rule } }, splitLine: { lineStyle: { color: rule, opacity: 0.3 } } },
        { type: 'value', name: '平均', axisLabel: { color: muted }, splitLine: { show: false } }
      ],
      series: [
        { name: '≥2中(%)', type: 'bar', data: [s[keys[0]].g2_pct, s[keys[1]].g2_pct, s[keys[2]].g2_pct], itemStyle: { color: accent }, barWidth: 30 },
        { name: '≥3中(%)', type: 'bar', data: [s[keys[0]].g3_pct, s[keys[1]].g3_pct, s[keys[2]].g3_pct], itemStyle: { color: accent2 }, barWidth: 30 },
        { name: '平均命中', type: 'line', yAxisIndex: 1, data: [s[keys[0]].avg, s[keys[1]].avg, s[keys[2]].avg], itemStyle: { color: '#f0a020' }, lineStyle: { width: 2 }, symbolSize: 8 }
      ]
    });
    window.addEventListener('resize', function() { chart.resize(); });
  }

  // 后区统计
  function renderBackChart() {
    var el = document.getElementById('chart-back');
    if (!el) return;
    var chart = echarts.init(el, null, { renderer: 'svg' });
    var b = REPORT_DATA.back;
    chart.setOption({
      animation: false,
      tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' }, appendToBody: true },
      grid: { left: 50, right: 30, bottom: 30, top: 50 },
      xAxis: { type: 'category', data: ['≥1中(%)', '≥2中(%)'], axisLabel: { color: ink, fontSize: 12 }, axisLine: { lineStyle: { color: rule } } },
      yAxis: { type: 'value', axisLabel: { color: muted }, splitLine: { lineStyle: { color: rule, opacity: 0.3 } } },
      series: [
        { name: 'v40多变pair', type: 'bar', data: [b.new.b1_pct, b.new.b2_pct], itemStyle: { color: accent }, barWidth: 50, label: { show: true, position: 'top', color: ink, fontSize: 11 } }
      ]
    });
    window.addEventListener('resize', function() { chart.resize(); });
  }

  // Top15/20/25分布
  function renderTopDistChart() {
    var el = document.getElementById('chart-topdist');
    if (!el) return;
    var chart = echarts.init(el, null, { renderer: 'svg' });
    var t = REPORT_DATA.top_dist;
    var cats = ['0个', '1个', '2个', '3个', '4个', '5个'];
    var t15 = [], t20 = [], t25 = [];
    for (var i = 0; i <= 5; i++) {
      t15.push((t.t15[i] || 0));
      t20.push((t.t20[i] || 0));
      t25.push((t.t25[i] || 0));
    }
    chart.setOption({
      animation: false,
      tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' }, appendToBody: true },
      legend: { data: ['Top15命中', 'Top20命中', 'Top25命中'], top: 5, textStyle: { color: muted } },
      grid: { left: 50, right: 30, bottom: 30, top: 50 },
      xAxis: { type: 'category', data: cats, axisLabel: { color: ink }, axisLine: { lineStyle: { color: rule } } },
      yAxis: { type: 'value', name: '期数', axisLabel: { color: muted }, splitLine: { lineStyle: { color: rule, opacity: 0.3 } } },
      series: [
        { name: 'Top15命中', type: 'bar', data: t15, itemStyle: { color: muted }, barWidth: 20 },
        { name: 'Top20命中', type: 'bar', data: t20, itemStyle: { color: accent2 }, barWidth: 20 },
        { name: 'Top25命中', type: 'bar', data: t25, itemStyle: { color: accent }, barWidth: 20 }
      ]
    });
    window.addEventListener('resize', function() { chart.resize(); });
  }

  // 每期最高命中折线图
  function renderHitsLineChart() {
    var el = document.getElementById('chart-hits-line');
    if (!el) return;
    var chart = echarts.init(el, null, { renderer: 'svg' });
    var periods = REPORT_DATA.periods;
    var xData = periods.map(function(p) { return p.p; });
    var v40Hits = periods.map(function(p) { return p.mc; });    // v40重叠
    var v41Hits = periods.map(function(p) { return p.maxh; });   // v41散射v2
    var t25h = periods.map(function(p) { return p.t25h; });      // Top25命中
    chart.setOption({
      animation: false,
      tooltip: { trigger: 'axis', appendToBody: true },
      legend: { data: ['Top25命中数', 'v40重叠', 'v41散射v2'], top: 5, textStyle: { color: muted, fontSize: 11 } },
      grid: { left: 40, right: 20, bottom: 60, top: 50 },
      xAxis: { type: 'category', data: xData, axisLabel: { color: muted, fontSize: 9, rotate: 45, interval: 9 }, axisLine: { lineStyle: { color: rule } } },
      yAxis: { type: 'value', min: 0, max: 5, axisLabel: { color: muted }, splitLine: { lineStyle: { color: rule, opacity: 0.3 } } },
      dataZoom: [{ type: 'inside', start: 0, end: 100 }, { type: 'slider', start: 0, end: 100, height: 15, bottom: 5 }],
      series: [
        { name: 'Top25命中数', type: 'line', data: t25h, itemStyle: { color: accent2 }, lineStyle: { width: 1, opacity: 0.5 }, symbolSize: 3 },
        { name: 'v40重叠', type: 'line', data: v40Hits, itemStyle: { color: muted }, lineStyle: { width: 1 }, symbolSize: 3 },
        { name: 'v41散射v2', type: 'line', data: v41Hits, itemStyle: { color: accent }, lineStyle: { width: 1.5 }, symbolSize: 4 }
      ]
    });
    window.addEventListener('resize', function() { chart.resize(); });
  }

  // 渲染期次表格
  function renderTable() {
    var container = document.getElementById('periods-table');
    if (!container) return;
    var periods = REPORT_DATA.periods;
    var html = '';
    var prizeColors = {
      '一等奖': '#ff0000', '二等奖': '#ff6600', '三等奖': '#ff9900',
      '四等奖': '#ffcc00', '五等奖': '#cccc00', '六等奖': '#99cc00',
      '七等奖': '#66cc00', '八等奖': '#33cc66', '九等奖': '#3399cc',
      '未中': 'transparent'
    };

    // 更新过滤器计数
    var allCount = periods.length;
    var g3Count = periods.filter(function(p) { return p.maxh >= 3; }).length;
    var g2Count = periods.filter(function(p) { return p.maxh >= 2; }).length;
    var g0Count = periods.filter(function(p) { return p.maxh < 2; }).length;
    var filterBtns = document.querySelectorAll('.filter-btn');
    if (filterBtns.length >= 4) {
      filterBtns[0].textContent = '全部 (' + allCount + ')';
      filterBtns[1].textContent = '≥3中 (' + g3Count + ')';
      filterBtns[2].textContent = '≥2中 (' + g2Count + ')';
      filterBtns[3].textContent = '<2中 (' + g0Count + ')';
    }

    periods.forEach(function(p) {
      var maxH = p.maxh;
      var rowClass = maxH >= 3 ? 'period-row hit3' : (maxH >= 2 ? 'period-row hit2' : 'period-row');
      html += '<div class="' + rowClass + '" data-period="' + p.p + '" data-maxh="' + maxH + '" data-rel="' + p.rel + '">';

      // 期次信息行
      html += '<div class="period-header">';
      html += '<span class="period-num">' + p.p + '</span>';
      html += '<span class="period-date">' + p.d + ' 周' + p.w + '</span>';
      html += '<span class="period-hex">' + p.hex + '</span>';
      html += '<span class="period-rel">' + p.rel + '</span>';
      html += '<span class="period-wx">体=' + p.ti + ' 用=' + p.yo + ' 变=' + p.bi + ' 互=' + p.hu + ' 动' + p.dy + '</span>';
      html += '<span class="period-t15">T15:' + p.t15h + ' T20:' + p.t20h + ' T25:' + p.t25h + '</span>';
      html += '<span class="period-maxh">最高' + maxH + '中</span>';
      html += '</div>';

      // 实际开奖
      html += '<div class="actual-row">';
      html += '<span class="label">开奖:</span>';
      html += '<span class="balls">';
      p.af.forEach(function(n) { html += '<span class="ball front-ball">' + n + '</span>'; });
      html += '<span class="ball-sep">+</span>';
      p.ab.forEach(function(n) { html += '<span class="ball back-ball">' + n + '</span>'; });
      html += '</span>';
      html += '</div>';

      // 五注
      html += '<div class="tickets">';
      p.g.forEach(function(g, idx) {
        var front = g[0], back = g[1], fh = g[2], bh = g[3], prize = g[4];
        var prizeColor = prizeColors[prize] || 'transparent';
        var ticketClass = fh >= 3 ? 'ticket hit3' : (fh >= 2 ? 'ticket hit2' : 'ticket');
        html += '<div class="' + ticketClass + '">';
        html += '<span class="ticket-num">第' + (idx+1) + '注</span>';
        html += '<span class="balls small">';
        var actualSet = {};
        p.af.forEach(function(n) { actualSet[n] = true; });
        front.forEach(function(n) {
          var cls = actualSet[n] ? 'ball front-ball hit' : 'ball front-ball';
          html += '<span class="' + cls + '">' + n + '</span>';
        });
        html += '<span class="ball-sep">+</span>';
        var backSet = {};
        p.ab.forEach(function(n) { backSet[n] = true; });
        back.forEach(function(n) {
          var cls = backSet[n] ? 'ball back-ball hit' : 'ball back-ball';
          html += '<span class="' + cls + '">' + n + '</span>';
        });
        html += '</span>';
        html += '<span class="ticket-hits">前' + fh + '后' + bh + '</span>';
        if (prize !== '未中') {
          html += '<span class="prize-badge" style="background:' + prizeColor + '">' + prize + '</span>';
        }
        html += '</div>';
      });
      html += '</div>';
      html += '</div>';
    });

    container.innerHTML = html;

    // 过滤功能
    var filterBtns2 = document.querySelectorAll('.filter-btn');
    filterBtns2.forEach(function(btn) {
      btn.addEventListener('click', function() {
        filterBtns2.forEach(function(b) { b.classList.remove('active'); });
        btn.classList.add('active');
        var filter = btn.dataset.filter;
        var rows = document.querySelectorAll('.period-row');
        rows.forEach(function(row) {
          var maxh = parseInt(row.dataset.maxh);
          if (filter === 'all') { row.style.display = ''; }
          else if (filter === '3') { row.style.display = maxh >= 3 ? '' : 'none'; }
          else if (filter === '2') { row.style.display = maxh >= 2 ? '' : 'none'; }
          else if (filter === '0') { row.style.display = maxh < 2 ? '' : 'none'; }
        });
      });
    });
  }
})();
