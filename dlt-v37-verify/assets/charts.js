(function() {
  var style = getComputedStyle(document.documentElement);
  var accent = style.getPropertyValue('--accent').trim();
  var accent2 = style.getPropertyValue('--accent2').trim();
  var ink = style.getPropertyValue('--ink').trim();
  var muted = style.getPropertyValue('--muted').trim();
  var rule = style.getPropertyValue('--rule').trim();
  var bg2 = style.getPropertyValue('--bg2').trim();
  var green = style.getPropertyValue('--green').trim();
  var red = style.getPropertyValue('--red').trim();

  // --- Chart 1: Variants Comparison ---
  var chart1 = echarts.init(document.getElementById('chart-variants'), null, { renderer: 'svg' });
  chart1.setOption({
    animation: false,
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' }, appendToBody: true },
    legend: { data: ['≥2命中率', '≥3命中率', '≥4命中率', '=5命中率'], top: 0, textStyle: { color: muted, fontSize: 11 } },
    grid: { left: '8%', right: '5%', bottom: '18%', top: '15%' },
    xAxis: {
      type: 'category',
      data: ['随机基准', 'v32\n(无外卡)', 'v37\n(原始)', 'v38b\n体克用+保护', 'v38b\n全关系+保护', 'v38b\n体克用用生体\n+保护(最优)'],
      axisLabel: { color: muted, fontSize: 10, interval: 0, lineHeight: 14 },
      axisLine: { lineStyle: { color: rule } }
    },
    yAxis: {
      type: 'value',
      name: '命中率(%)',
      nameTextStyle: { color: muted, fontSize: 11 },
      axisLabel: { color: muted, fontSize: 11 },
      splitLine: { lineStyle: { color: rule } },
      axisLine: { lineStyle: { color: rule } }
    },
    series: [
      { name: '≥2命中率', type: 'bar', data: [72.8, 71.4, 71.4, 72.1, 72.9, 72.9], itemStyle: { color: accent }, barGap: 0, barCategoryGap: '30%' },
      { name: '≥3命中率', type: 'bar', data: [36.0, 31.4, 30.0, 31.4, 30.0, 30.7], itemStyle: { color: accent2 } },
      { name: '≥4命中率', type: 'bar', data: [9.3, 10.7, 9.3, 10.7, 10.7, 10.7], itemStyle: { color: green } },
      { name: '=5命中率', type: 'bar', data: [0.9, 1.4, 1.4, 1.4, 1.4, 2.1], itemStyle: { color: muted } }
    ]
  });
  window.addEventListener('resize', function() { chart1.resize(); });

  // --- Chart 2: Wildcard Replacement Comparison ---
  var chart2 = echarts.init(document.getElementById('chart-wildcard'), null, { renderer: 'svg' });
  chart2.setOption({
    animation: false,
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' }, appendToBody: true },
    legend: { data: ['帮助', '损害', '中性'], top: 0, textStyle: { color: muted, fontSize: 11 } },
    grid: { left: '10%', right: '5%', bottom: '15%', top: '15%' },
    xAxis: {
      type: 'category',
      data: ['v37(原始)', 'v38b-体克用+保护', 'v38b-全关系+保护', 'v38b-体克用用生体+保护'],
      axisLabel: { color: muted, fontSize: 10, interval: 0, rotate: 15 },
      axisLine: { lineStyle: { color: rule } }
    },
    yAxis: {
      type: 'value',
      name: '次数',
      nameTextStyle: { color: muted, fontSize: 11 },
      axisLabel: { color: muted, fontSize: 11 },
      splitLine: { lineStyle: { color: rule } },
      axisLine: { lineStyle: { color: rule } }
    },
    series: [
      { name: '帮助', type: 'bar', stack: 'total', data: [6, 4, 6, 6], itemStyle: { color: green }, label: { show: true, position: 'inside', color: '#fff', fontSize: 11 } },
      { name: '损害', type: 'bar', stack: 'total', data: [10, 3, 6, 4], itemStyle: { color: red }, label: { show: true, position: 'inside', color: '#fff', fontSize: 11 } },
      { name: '中性', type: 'bar', stack: 'total', data: [25, 3, 29, 16], itemStyle: { color: muted, opacity: 0.4 }, label: { show: true, position: 'inside', color: '#fff', fontSize: 11 } }
    ]
  });
  window.addEventListener('resize', function() { chart2.resize(); });

  // --- Chart 3: Relation Radar ---
  var chart3 = echarts.init(document.getElementById('chart-relation'), null, { renderer: 'svg' });
  chart3.setOption({
    animation: false,
    tooltip: { appendToBody: true },
    legend: { data: ['v32 ≥2(%)', 'v37 ≥2(%)', 'v32 ≥3(%)', 'v37 ≥3(%)'], top: 0, textStyle: { color: muted, fontSize: 11 } },
    radar: {
      indicator: [
        { name: '用生体(40期)', max: 100 },
        { name: '用克体(38期)', max: 100 },
        { name: '体生用(31期)', max: 100 },
        { name: '体克用(31期)', max: 100 }
      ],
      axisName: { color: ink, fontSize: 11 },
      splitLine: { lineStyle: { color: rule } },
      splitArea: { areaStyle: { color: [bg2, 'transparent'] } },
      axisLine: { lineStyle: { color: rule } }
    },
    series: [{
      type: 'radar',
      data: [
        { value: [80.0, 68.4, 71.0, 64.5], name: 'v32 ≥2(%)', itemStyle: { color: accent }, areaStyle: { opacity: 0.1 } },
        { value: [77.5, 68.4, 71.0, 67.7], name: 'v37 ≥2(%)', itemStyle: { color: accent2 }, areaStyle: { opacity: 0.1 } },
        { value: [32.5, 31.6, 25.8, 35.5], name: 'v32 ≥3(%)', itemStyle: { color: green }, areaStyle: { opacity: 0.05 } },
        { value: [30.0, 31.6, 22.6, 35.5], name: 'v37 ≥3(%)', itemStyle: { color: muted }, areaStyle: { opacity: 0.05 } }
      ]
    }]
  });
  window.addEventListener('resize', function() { chart3.resize(); });

  // --- Chart 4: Monthly Trends ---
  var chart4 = echarts.init(document.getElementById('chart-monthly'), null, { renderer: 'svg' });
  chart4.setOption({
    animation: false,
    tooltip: { trigger: 'axis', appendToBody: true },
    legend: { data: ['v32平均命中', 'v37平均命中', 'v32 ≥3(%)', 'v37 ≥3(%)'], top: 0, textStyle: { color: muted, fontSize: 11 } },
    grid: { left: '8%', right: '8%', bottom: '12%', top: '15%' },
    xAxis: {
      type: 'category',
      data: ['1月','2月','3月','4月','5月','6月','7月','8月','9月','10月','11月','12月'],
      axisLabel: { color: muted, fontSize: 11 },
      axisLine: { lineStyle: { color: rule } }
    },
    yAxis: [
      { type: 'value', name: '平均命中', nameTextStyle: { color: muted, fontSize: 11 }, axisLabel: { color: muted, fontSize: 11 }, splitLine: { lineStyle: { color: rule } }, axisLine: { lineStyle: { color: rule } }, min: 1, max: 3 },
      { type: 'value', name: '≥3命中率(%)', nameTextStyle: { color: muted, fontSize: 11 }, axisLabel: { color: muted, fontSize: 11 }, splitLine: { show: false }, axisLine: { lineStyle: { color: rule } }, min: 0, max: 60 }
    ],
    series: [
      { name: 'v32平均命中', type: 'line', data: [2.00,1.89,2.00,2.54,1.85,2.15,2.08,1.69,2.38,2.64,2.23,1.64], itemStyle: { color: accent }, lineStyle: { width: 2 }, symbolSize: 6 },
      { name: 'v37平均命中', type: 'line', data: [2.00,2.22,2.00,2.38,1.85,2.15,2.08,1.77,2.23,2.45,2.23,1.50], itemStyle: { color: accent2 }, lineStyle: { width: 2 }, symbolSize: 6 },
      { name: 'v32 ≥3(%)', type: 'line', yAxisIndex: 1, data: [0.0,22.2,35.7,46.2,30.8,38.5,15.4,23.1,38.5,45.5,30.8,21.4], itemStyle: { color: green }, lineStyle: { width: 1.5, type: 'dashed' }, symbolSize: 5 },
      { name: 'v37 ≥3(%)', type: 'line', yAxisIndex: 1, data: [0.0,33.3,35.7,38.5,30.8,38.5,15.4,23.1,30.8,36.4,30.8,21.4], itemStyle: { color: muted }, lineStyle: { width: 1.5, type: 'dashed' }, symbolSize: 5 }
    ]
  });
  window.addEventListener('resize', function() { chart4.resize(); });

  // --- Chart 5: v38b vs v32 Diff ---
  var chart5 = echarts.init(document.getElementById('chart-diff'), null, { renderer: 'svg' });
  var diffPeriods = ['25013','25015','25019','25032','25042','25043','25097','25111'];
  var diffValues = [1, 1, 1, 1, -1, -1, 1, -1];
  var diffColors = diffValues.map(function(v) { return v > 0 ? green : red; });
  chart5.setOption({
    animation: false,
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      appendToBody: true,
      formatter: function(params) {
        var p = params[0];
        var val = p.value;
        var tag = val > 0 ? '改善 (+1命中)' : '退化 (-1命中)';
        return p.name + '<br/>' + tag;
      }
    },
    grid: { left: '10%', right: '8%', bottom: '12%', top: '10%' },
    xAxis: {
      type: 'category',
      data: diffPeriods,
      name: '期号',
      nameTextStyle: { color: muted, fontSize: 11 },
      axisLabel: { color: muted, fontSize: 11, rotate: 30 },
      axisLine: { lineStyle: { color: rule } }
    },
    yAxis: {
      type: 'value',
      name: '命中差异',
      nameTextStyle: { color: muted, fontSize: 11 },
      axisLabel: { color: muted, fontSize: 11 },
      splitLine: { lineStyle: { color: rule } },
      axisLine: { lineStyle: { color: rule } },
      min: -2, max: 2,
      interval: 1
    },
    series: [{
      type: 'bar',
      data: diffValues.map(function(v, i) {
        return { value: v, itemStyle: { color: diffColors[i] } };
      }),
      label: {
        show: true,
        position: 'top',
        formatter: function(p) { return p.value > 0 ? '+' + p.value : p.value; },
        color: ink,
        fontSize: 12,
        fontWeight: 700
      },
      markLine: {
        data: [{ yAxis: 0 }],
        lineStyle: { color: rule, type: 'solid' },
        silent: true
      }
    }]
  });
  window.addEventListener('resize', function() { chart5.resize(); });

})();
