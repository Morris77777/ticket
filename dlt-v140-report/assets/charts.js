(function() {
  var style = getComputedStyle(document.documentElement);
  var accent = style.getPropertyValue('--accent').trim();
  var accent2 = style.getPropertyValue('--accent2').trim();
  var accent3 = '#2d6a4f';
  var gold = '#b8860b';
  var ink = style.getPropertyValue('--ink').trim();
  var muted = style.getPropertyValue('--muted').trim();
  var rule = style.getPropertyValue('--rule').trim();
  var bg2 = style.getPropertyValue('--bg2').trim();

  // --- Chart 1: 前区命中分布 ---
  (function() {
    var el = document.getElementById('chart-front-dist');
    if (!el) return;
    var chart = echarts.init(el, null, { renderer: 'svg' });
    chart.setOption({
      tooltip: { trigger: 'axis', appendToBody: true },
      animation: false,
      color: [accent, accent2, accent3, gold, muted],
      xAxis: {
        type: 'category',
        data: ['0命中', '1命中', '2命中', '3命中', '4+命中'],
        axisLabel: { color: ink },
        axisLine: { lineStyle: { color: rule } }
      },
      yAxis: {
        type: 'value',
        name: '注数',
        nameTextStyle: { color: muted },
        axisLabel: { color: muted },
        splitLine: { lineStyle: { color: rule, type: 'dashed' } }
      },
      series: [{
        type: 'bar',
        data: [
          { value: 383, itemStyle: { color: muted + '66' } },
          { value: 389, itemStyle: { color: accent2 } },
          { value: 111, itemStyle: { color: accent } },
          { value: 15, itemStyle: { color: accent3 } },
          { value: 2, itemStyle: { color: gold } }
        ],
        barWidth: '50%',
        label: {
          show: true,
          position: 'top',
          color: ink,
          formatter: function(p) { return p.value + '注'; }
        }
      }]
    });
    window.addEventListener('resize', function() { chart.resize(); });
  })();

  // --- Chart 2: 后区命中分布 ---
  (function() {
    var el = document.getElementById('chart-back-dist');
    if (!el) return;
    var chart = echarts.init(el, null, { renderer: 'svg' });
    chart.setOption({
      tooltip: { trigger: 'axis', appendToBody: true },
      animation: false,
      color: [accent, accent2, gold],
      xAxis: {
        type: 'category',
        data: ['0命中', '1命中', '2命中'],
        axisLabel: { color: ink },
        axisLine: { lineStyle: { color: rule } }
      },
      yAxis: {
        type: 'value',
        name: '注数',
        nameTextStyle: { color: muted },
        axisLabel: { color: muted },
        splitLine: { lineStyle: { color: rule, type: 'dashed' } }
      },
      series: [{
        type: 'bar',
        data: [
          { value: 592, itemStyle: { color: muted + '66' } },
          { value: 286, itemStyle: { color: accent2 } },
          { value: 22, itemStyle: { color: gold } }
        ],
        barWidth: '50%',
        label: {
          show: true,
          position: 'top',
          color: ink,
          formatter: function(p) { return p.value + '注'; }
        }
      }]
    });
    window.addEventListener('resize', function() { chart.resize(); });
  })();

  // --- Chart 3: 版本对比 ---
  (function() {
    var el = document.getElementById('chart-version-compare');
    if (!el) return;
    var chart = echarts.init(el, null, { renderer: 'svg' });
    chart.setOption({
      tooltip: { trigger: 'axis', appendToBody: true },
      legend: {
        data: ['前区3+', '前区4+', '后区2'],
        top: 0,
        textStyle: { color: ink }
      },
      animation: false,
      color: [accent, gold, accent3],
      grid: { top: 40, left: 50, right: 20, bottom: 50 },
      xAxis: {
        type: 'category',
        data: ['V133', 'V134', 'V135', 'V136', 'V137', 'V138', 'V139', 'V140'],
        axisLabel: { color: ink, rotate: 0 },
        axisLine: { lineStyle: { color: rule } }
      },
      yAxis: {
        type: 'value',
        name: '命中注数',
        nameTextStyle: { color: muted },
        axisLabel: { color: muted },
        splitLine: { lineStyle: { color: rule, type: 'dashed' } }
      },
      series: [
        {
          name: '前区3+',
          type: 'bar',
          data: [19, 12, 19, 19, 17, 19, 17, 17]
        },
        {
          name: '前区4+',
          type: 'bar',
          data: [1, 0, 1, 1, 1, 1, 2, 2]
        },
        {
          name: '后区2',
          type: 'bar',
          data: [20, 12, 20, 12, 18, 10, 5, 22]
        }
      ]
    });
    window.addEventListener('resize', function() { chart.resize(); });
  })();

  // --- Chart 4: 六亲分布 ---
  (function() {
    var el = document.getElementById('chart-liuqin');
    if (!el) return;
    var chart = echarts.init(el, null, { renderer: 'svg' });
    chart.setOption({
      tooltip: { trigger: 'axis', appendToBody: true },
      legend: {
        data: ['世爻', '应爻'],
        top: 0,
        textStyle: { color: ink }
      },
      animation: false,
      color: [accent, accent2],
      grid: { top: 40, left: 50, right: 20, bottom: 50 },
      xAxis: {
        type: 'category',
        data: ['兄弟', '父母', '子孙', '妻财', '官鬼'],
        axisLabel: { color: ink },
        axisLine: { lineStyle: { color: rule } }
      },
      yAxis: {
        type: 'value',
        name: '出现次数',
        nameTextStyle: { color: muted },
        axisLabel: { color: muted },
        splitLine: { lineStyle: { color: rule, type: 'dashed' } }
      },
      series: [
        {
          name: '世爻',
          type: 'bar',
          data: [120, 15, 20, 14, 11]
        },
        {
          name: '应爻',
          type: 'bar',
          data: [123, 15, 12, 18, 12]
        }
      ]
    });
    window.addEventListener('resize', function() { chart.resize(); });
  })();
})();