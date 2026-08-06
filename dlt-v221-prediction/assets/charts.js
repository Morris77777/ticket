// assets/charts.js - V221预测报告图表
(function() {
  var style = getComputedStyle(document.documentElement);
  var accent = style.getPropertyValue('--accent').trim();
  var accent2 = style.getPropertyValue('--accent2').trim();
  var ink = style.getPropertyValue('--ink').trim();
  var muted = style.getPropertyValue('--muted').trim();
  var rule = style.getPropertyValue('--rule').trim();
  var bg2 = style.getPropertyValue('--bg2').trim();

  // --- Chart: 各版本回测对比 ---
  var chart1 = echarts.init(document.getElementById('chart-compare'), null, { renderer: 'svg' });
  chart1.setOption({
    tooltip: { trigger: 'axis', appendToBody: true },
    animation: false,
    legend: { data: ['前区3+', '前区4+', '后区2', '前区3+后区2'], textStyle: { color: muted } },
    grid: { left: 60, right: 20, top: 60, bottom: 40 },
    xAxis: { type: 'category', data: ['V219\n100注', 'V220\n200注', 'V221\n400注'], axisLabel: { color: muted }, axisLine: { lineStyle: { color: rule } } },
    yAxis: { type: 'value', axisLabel: { color: muted }, splitLine: { lineStyle: { color: rule } } },
    series: [
      { name: '前区3+', type: 'bar', data: [45, 77, 112], itemStyle: { color: accent } },
      { name: '前区4+', type: 'bar', data: [2, 6, 12], itemStyle: { color: accent2 } },
      { name: '后区2', type: 'bar', data: [29, 31, 43], itemStyle: { color: '#8884d8' } },
      { name: '前区3+后区2', type: 'bar', data: [4, 15, 17], itemStyle: { color: '#82ca9d' } }
    ]
  });
  window.addEventListener('resize', function() { chart1.resize(); });

  // --- Chart: 奖项分布 ---
  var chart2 = echarts.init(document.getElementById('chart-prizes'), null, { renderer: 'svg' });
  chart2.setOption({
    tooltip: { trigger: 'item', appendToBody: true, formatter: '{b}: {c}次 ({d}%)' },
    animation: false,
    legend: { orient: 'vertical', left: 'left', textStyle: { color: muted } },
    series: [{
      type: 'pie', radius: ['40%', '70%'], center: ['55%', '50%'],
      label: { color: muted, formatter: '{b}: {c}' },
      data: [
        { value: 1, name: '三等奖', itemStyle: { color: '#ff6b6b' } },
        { value: 2, name: '四等奖', itemStyle: { color: '#feca57' } },
        { value: 57, name: '五等奖', itemStyle: { color: '#48dbfb' } },
        { value: 24, name: '六等奖', itemStyle: { color: '#ff9ff3' } },
        { value: 1581, name: '七等奖', itemStyle: { color: '#54a0ff' } },
        { value: 244, name: '八等奖', itemStyle: { color: '#5f27cd' } },
        { value: 7459, name: '九等奖', itemStyle: { color: '#01a3a4' } }
      ]
    }]
  });
  window.addEventListener('resize', function() { chart2.resize(); });

  // --- Chart: 前区命中分布 ---
  var chart3 = echarts.init(document.getElementById('chart-front-dist'), null, { renderer: 'svg' });
  chart3.setOption({
    tooltip: { trigger: 'axis', appendToBody: true },
    animation: false,
    grid: { left: 50, right: 20, top: 30, bottom: 40 },
    xAxis: { type: 'category', data: ['0个', '1个', '2个', '3个', '4个', '5个'], axisLabel: { color: muted }, axisLine: { lineStyle: { color: rule } } },
    yAxis: { type: 'value', axisLabel: { color: muted }, splitLine: { lineStyle: { color: rule } } },
    series: [{
      type: 'line', data: [6, 59, 155, 100, 11, 1],
      smooth: true, areaStyle: { color: accent + '33' },
      lineStyle: { color: accent, width: 3 },
      itemStyle: { color: accent },
      symbol: 'circle', symbolSize: 8
    }]
  });
  window.addEventListener('resize', function() { chart3.resize(); });
})();