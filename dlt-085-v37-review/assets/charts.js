(function() {
  var style = getComputedStyle(document.documentElement);
  var accent = style.getPropertyValue('--accent').trim();
  var accent2 = style.getPropertyValue('--accent2').trim();
  var ink = style.getPropertyValue('--ink').trim();
  var muted = style.getPropertyValue('--muted').trim();
  var rule = style.getPropertyValue('--rule').trim();
  var bg2 = style.getPropertyValue('--bg2').trim();
  var green = style.getPropertyValue('--green').trim();

  // --- Chart 1: 各版本Top15命中率对比 ---
  var chart1 = echarts.init(document.getElementById('chart-top15'), null, { renderer: 'svg' });
  chart1.setOption({
    animation: false,
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' }, appendToBody: true,
      backgroundColor: bg2, borderColor: rule, textStyle: { color: ink }
    },
    legend: { data: ['≥2中', '≥3中', '≥4中', '全中(≥5)'], textStyle: { color: muted }, top: 0 },
    grid: { left: '8%', right: '5%', bottom: '10%', top: '15%' },
    xAxis: {
      type: 'category', data: ['v32', 'v35', 'v36', 'v37'],
      axisLabel: { color: muted, fontSize: 13 },
      axisLine: { lineStyle: { color: rule } }
    },
    yAxis: {
      type: 'value', max: 100, axisLabel: { color: muted, formatter: '{value}%' },
      axisLine: { lineStyle: { color: rule } }, splitLine: { lineStyle: { color: rule } }
    },
    series: [
      { name: '≥2中', type: 'bar', data: [75.8, 76.8, 75.8, 76.8], itemStyle: { color: accent + '60' }, barGap: '10%' },
      { name: '≥3中', type: 'bar', data: [42.4, 45.5, 46.5, 48.5], itemStyle: { color: accent } },
      { name: '≥4中', type: 'bar', data: [13.1, 14.1, 15.2, 16.2], itemStyle: { color: accent2 } },
      { name: '全中(≥5)', type: 'bar', data: [1.0, 1.0, 0.0, 1.0], itemStyle: { color: green } }
    ]
  });
  window.addEventListener('resize', function() { chart1.resize(); });

  // --- Chart 2: v37各五注策略对比 ---
  var chart2 = echarts.init(document.getElementById('chart-five'), null, { renderer: 'svg' });
  chart2.setOption({
    animation: false,
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' }, appendToBody: true,
      backgroundColor: bg2, borderColor: rule, textStyle: { color: ink }
    },
    legend: { data: ['≥2中', '≥3中', '≥4中'], textStyle: { color: muted }, top: 0 },
    grid: { left: '8%', right: '5%', bottom: '10%', top: '15%' },
    xAxis: {
      type: 'category', data: ['贪心v33', '滑动窗口', '最大化聚集', '优化搜索', '蒙特卡洛'],
      axisLabel: { color: muted, fontSize: 12 },
      axisLine: { lineStyle: { color: rule } }
    },
    yAxis: {
      type: 'value', max: 60, axisLabel: { color: muted, formatter: '{value}%' },
      axisLine: { lineStyle: { color: rule } }, splitLine: { lineStyle: { color: rule } }
    },
    series: [
      { name: '≥2中', type: 'bar', data: [53.5, 44.4, 48.5, 48.5, 45.5], itemStyle: { color: accent + '60' }, barGap: '10%' },
      { name: '≥3中', type: 'bar', data: [7.1, 11.1, 11.1, 11.1, 8.1], itemStyle: { color: accent } },
      { name: '≥4中', type: 'bar', data: [0, 1.0, 0, 0, 1.0], itemStyle: { color: accent2 } }
    ]
  });
  window.addEventListener('resize', function() { chart2.resize(); });
})();
