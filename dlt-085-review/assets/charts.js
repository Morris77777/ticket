(function() {
  var style = getComputedStyle(document.documentElement);
  var accent = style.getPropertyValue('--accent').trim();
  var accent2 = style.getPropertyValue('--accent2').trim();
  var ink = style.getPropertyValue('--ink').trim();
  var muted = style.getPropertyValue('--muted').trim();
  var rule = style.getPropertyValue('--rule').trim();
  var bg2 = style.getPropertyValue('--bg2').trim();

  // --- Chart 1: 版本命中率对比 ---
  var chart1 = echarts.init(document.getElementById('chart-version-compare'), null, { renderer: 'svg' });
  chart1.setOption({
    animation: false,
    tooltip: { trigger: 'axis', appendToBody: true },
    legend: { data: ['Top15 ≥2中', 'Top15 ≥3中', 'Top15 ≥4中'], textStyle: { color: muted }, bottom: 0 },
    grid: { left: '8%', right: '5%', top: '8%', bottom: '18%' },
    xAxis: {
      type: 'category',
      data: ['v32基线', 'v35外卡替换', 'v36互卦保底'],
      axisLine: { lineStyle: { color: rule } },
      axisLabel: { color: ink, fontSize: 13 }
    },
    yAxis: {
      type: 'value',
      axisLabel: { color: muted, formatter: '{value}%' },
      splitLine: { lineStyle: { color: rule, opacity: 0.3 } }
    },
    series: [
      { name: 'Top15 ≥2中', type: 'bar', data: [75.8, 76.8, 75.8], itemStyle: { color: accent2 }, barWidth: '18%' },
      { name: 'Top15 ≥3中', type: 'bar', data: [42.4, 45.5, 46.5], itemStyle: { color: accent }, barWidth: '18%' },
      { name: 'Top15 ≥4中', type: 'bar', data: [13.1, 14.1, 15.2], itemStyle: { color: muted }, barWidth: '18%' }
    ]
  });
  window.addEventListener('resize', function() { chart1.resize(); });

  // --- Chart 2: 五注策略≥3中对比 ---
  var chart2 = echarts.init(document.getElementById('chart-five-strategy'), null, { renderer: 'svg' });
  chart2.setOption({
    animation: false,
    tooltip: { trigger: 'axis', appendToBody: true },
    legend: { data: ['贪心v33', '滑动窗口', '最大化聚集', '优化搜索'], textStyle: { color: muted }, bottom: 0 },
    grid: { left: '8%', right: '5%', top: '8%', bottom: '18%' },
    xAxis: {
      type: 'category',
      data: ['v32', 'v35', 'v36'],
      axisLine: { lineStyle: { color: rule } },
      axisLabel: { color: ink, fontSize: 13 }
    },
    yAxis: {
      type: 'value',
      axisLabel: { color: muted, formatter: '{value}%' },
      splitLine: { lineStyle: { color: rule, opacity: 0.3 } }
    },
    series: [
      { name: '贪心v33', type: 'bar', data: [6.1, 6.1, 7.1], itemStyle: { color: accent }, barWidth: '12%' },
      { name: '滑动窗口', type: 'bar', data: [10.1, 10.1, 10.1], itemStyle: { color: accent2 }, barWidth: '12%' },
      { name: '最大化聚集', type: 'bar', data: [6.1, 5.1, 7.1], itemStyle: { color: muted }, barWidth: '12%' },
      { name: '优化搜索', type: 'bar', data: [6.1, 5.1, 7.1], itemStyle: { color: accent + '99' }, barWidth: '12%' }
    ]
  });
  window.addEventListener('resize', function() { chart2.resize(); });

  // --- Chart 3: 训练窗口测试 ---
  var chart3 = echarts.init(document.getElementById('chart-window-test'), null, { renderer: 'svg' });
  chart3.setOption({
    animation: false,
    tooltip: { trigger: 'axis', appendToBody: true },
    grid: { left: '10%', right: '5%', top: '8%', bottom: '12%' },
    xAxis: {
      type: 'category',
      data: ['30期', '50期', '80期', '103期(全部)'],
      axisLine: { lineStyle: { color: rule } },
      axisLabel: { color: ink, fontSize: 13 }
    },
    yAxis: {
      type: 'value',
      min: 0,
      max: 5,
      axisLabel: { color: muted },
      splitLine: { lineStyle: { color: rule, opacity: 0.3 } }
    },
    series: [{
      type: 'bar',
      data: [1, 0, 2, 1],
      itemStyle: {
        color: function(params) {
          var colors = [muted, '#e74c3c', accent, muted];
          return colors[params.dataIndex];
        }
      },
      barWidth: '40%',
      label: { show: true, position: 'top', color: ink, fontSize: 16, fontWeight: 'bold',
        formatter: '{c}/5' }
    }]
  });
  window.addEventListener('resize', function() { chart3.resize(); });

  // --- Chart 4: 085期命中分布雷达 ---
  var chart4 = echarts.init(document.getElementById('chart-radar-085'), null, { renderer: 'svg' });
  chart4.setOption({
    animation: false,
    tooltip: { appendToBody: true },
    radar: {
      indicator: [
        { name: '号码3\n(火·互卦)', max: 5 },
        { name: '号码4\n(火·互卦)', max: 5 },
        { name: '号码14\n(火·互卦)', max: 5 },
        { name: '号码28\n(金·体卦)', max: 5 },
        { name: '号码31\n(木·用神)', max: 5 }
      ],
      axisName: { color: ink, fontSize: 11 },
      splitLine: { lineStyle: { color: rule, opacity: 0.3 } },
      splitArea: { areaStyle: { color: [bg2, 'transparent'] } },
      axisLine: { lineStyle: { color: rule } }
    },
    series: [{
      type: 'radar',
      data: [
        { value: [0, 1, 1, 1, 1], name: '原始(82期)', areaStyle: { color: accent + '33' }, lineStyle: { color: accent }, itemStyle: { color: accent } },
        { value: [0, 1, 0, 0, 0], name: 'v32重训(103期)', areaStyle: { color: '#e74c3c33' }, lineStyle: { color: '#e74c3c' }, itemStyle: { color: '#e74c3c' } },
        { value: [1, 1, 0, 0, 0], name: 'v35/v36', areaStyle: { color: accent2 + '33' }, lineStyle: { color: accent2 }, itemStyle: { color: accent2 } }
      ]
    }],
    legend: { data: ['原始(82期)', 'v32重训(103期)', 'v35/v36'], textStyle: { color: muted }, bottom: 0 }
  });
  window.addEventListener('resize', function() { chart4.resize(); });
})();
