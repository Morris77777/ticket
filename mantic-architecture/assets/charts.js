/* ============================================================
   玄学预测引擎架构说明 - ECharts 图表
   ============================================================ */
(function () {
  var style = getComputedStyle(document.documentElement);
  var accent = style.getPropertyValue('--accent').trim() || '#c9a96e';
  var accent2 = style.getPropertyValue('--accent2').trim() || '#6db4a8';
  var accent3 = style.getPropertyValue('--accent3').trim() || '#b85c5c';
  var accent4 = style.getPropertyValue('--accent4').trim() || '#7a9ecb';
  var ink = style.getPropertyValue('--ink').trim() || '#e8e6e3';
  var muted = style.getPropertyValue('--muted').trim() || '#8a8a8a';
  var bg2 = style.getPropertyValue('--bg2').trim() || '#181b24';
  var rule = style.getPropertyValue('--rule').trim() || '#2a2e38';

  var COMMON_TEXT = {
    color: ink,
    fontFamily: "'IBMPlexSerif', Georgia, serif"
  };

  var AXIS_STYLE = {
    axisLine: { lineStyle: { color: rule } },
    axisLabel: { color: muted, fontSize: 11 },
    axisTick: { show: false },
    splitLine: { lineStyle: { color: rule, type: 'dashed', opacity: 0.5 } }
  };

  // ---- Chart 1: 各模型版本命中率对比 ----
  var chartAccuracy = echarts.init(document.getElementById('chart-accuracy'));
  chartAccuracy.setOption({
    backgroundColor: 'transparent',
    title: {
      text: '各模型版本 ≥2 命中率',
      left: 'center',
      textStyle: { color: ink, fontSize: 14, fontFamily: "'IBMPlexSerif', Georgia, serif" }
    },
    tooltip: {
      trigger: 'axis',
      backgroundColor: bg2,
      borderColor: rule,
      textStyle: { color: ink },
      formatter: function (params) {
        var p = params[0];
        return p.name + '<br/>≥2命中率: <strong style="color:' + accent + '">' + p.value + '%</strong><br/>失败期数: ' + p.data.fails;
      }
    },
    grid: { left: '8%', right: '8%', bottom: '15%', top: '18%' },
    xAxis: {
      type: 'category',
      data: ['v19', 'v30i', '交集+填充', '按关系+Top20', 'FINAL v32d'],
      axisLabel: { color: muted, fontSize: 11, rotate: 15 },
      axisLine: { lineStyle: { color: rule } },
      axisTick: { show: false }
    },
    yAxis: {
      type: 'value',
      min: 85,
      max: 100,
      axisLabel: { color: muted, fontSize: 11, formatter: '{value}%' },
      axisLine: { lineStyle: { color: rule } },
      axisTick: { show: false },
      splitLine: { lineStyle: { color: rule, type: 'dashed', opacity: 0.5 } }
    },
    series: [{
      type: 'bar',
      data: [
        { value: 90.4, fails: 8,  itemStyle: { color: accent4 } },
        { value: 94.0, fails: 5,  itemStyle: { color: accent4 } },
        { value: 95.2, fails: 4,  itemStyle: { color: accent2 } },
        { value: 97.6, fails: 2,  itemStyle: { color: accent2 } },
        { value: 98.8, fails: 1,  itemStyle: { color: accent, shadowBlur: 12, shadowColor: accent } }
      ],
      barWidth: '45%',
      label: {
        show: true,
        position: 'top',
        color: ink,
        fontFamily: "'IBMPlexMono', monospace",
        fontSize: 12,
        fontWeight: 700,
        formatter: '{c}%'
      }
    }],
    animationDuration: 1200,
    animationEasing: 'cubicOut'
  });

  // ---- Chart 2: 命中数分布 ----
  var chartDist = echarts.init(document.getElementById('chart-distribution'));
  chartDist.setOption({
    backgroundColor: 'transparent',
    title: {
      text: '83期回测命中数分布',
      left: 'center',
      textStyle: { color: ink, fontSize: 14, fontFamily: "'IBMPlexSerif', Georgia, serif" }
    },
    tooltip: {
      trigger: 'item',
      backgroundColor: bg2,
      borderColor: rule,
      textStyle: { color: ink },
      formatter: function (params) {
        return params.name + '球<br/>期数: <strong style="color:' + accent + '">' + params.value + '</strong> 期<br/>占比: ' + params.percent + '%';
      }
    },
    legend: {
      orient: 'horizontal',
      bottom: 5,
      textStyle: { color: muted, fontSize: 11 },
      itemWidth: 12,
      itemHeight: 12
    },
    series: [{
      type: 'pie',
      radius: ['38%', '65%'],
      center: ['50%', '48%'],
      avoidLabelOverlap: true,
      itemStyle: {
        borderColor: bg2,
        borderWidth: 2
      },
      label: {
        show: true,
        color: ink,
        fontFamily: "'IBMPlexMono', monospace",
        fontSize: 12,
        formatter: '{b}\n{c}期 ({d}%)'
      },
      labelLine: {
        lineStyle: { color: muted }
      },
      data: [
        { value: 1,  name: '5(全中)', itemStyle: { color: accent } },
        { value: 5,  name: '4球',    itemStyle: { color: accent2 } },
        { value: 27, name: '3球',    itemStyle: { color: accent4 } },
        { value: 49, name: '2球',    itemStyle: { color: '#5a8a7e' } },
        { value: 1,  name: '1球',    itemStyle: { color: accent3 } }
      ]
    }],
    animationDuration: 1500,
    animationEasing: 'cubicOut'
  });

  // ---- 响应式 ----
  window.addEventListener('resize', function () {
    chartAccuracy.resize();
    chartDist.resize();
  });
})();
