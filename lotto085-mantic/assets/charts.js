(function() {
  var style = getComputedStyle(document.documentElement);
  var accent = '#d4a84b';
  var accent2 = '#c0392b';
  var gold = '#f0c75e';
  var jade = '#5cb85c';
  var ink = '#e8e6e0';
  var muted = '#8892a6';
  var bg2 = '#121829';
  var bg3 = '#1a2138';
  var rule = '#2a3450';

  // Five element colors
  var WX_COLORS = {
    '金': '#d4a84b',
    '木': '#5cb85c',
    '水': '#4a8db5',
    '火': '#c0392b',
    '土': '#957550'
  };

  // ============================================================
  // Chart 1: 35号码BMA得分
  // ============================================================
  var scoreData = [
    {num:1,score:-2.096,wx:'木'},{num:2,score:-10.166,wx:'木'},
    {num:3,score:-7.757,wx:'火'},{num:4,score:-10.890,wx:'火'},
    {num:5,score:-0.296,wx:'土'},{num:6,score:0.001,wx:'土'},
    {num:7,score:0.091,wx:'金'},{num:8,score:-4.427,wx:'金'},
    {num:9,score:-7.518,wx:'水'},{num:10,score:-0.137,wx:'水'},
    {num:11,score:-9.528,wx:'木'},{num:12,score:-2.888,wx:'木'},
    {num:13,score:0.228,wx:'火'},{num:14,score:5.395,wx:'火'},
    {num:15,score:1.612,wx:'土'},{num:16,score:-3.938,wx:'土'},
    {num:17,score:6.679,wx:'金'},{num:18,score:-5.442,wx:'金'},
    {num:19,score:-1.514,wx:'水'},{num:20,score:-6.883,wx:'水'},
    {num:21,score:-10.961,wx:'木'},{num:22,score:-3.179,wx:'木'},
    {num:23,score:-0.784,wx:'火'},{num:24,score:-1.445,wx:'火'},
    {num:25,score:-3.902,wx:'土'},{num:26,score:-1.053,wx:'土'},
    {num:27,score:-5.541,wx:'金'},{num:28,score:6.308,wx:'金'},
    {num:29,score:-5.530,wx:'水'},{num:30,score:-0.581,wx:'水'},
    {num:31,score:6.861,wx:'木'},{num:32,score:-3.927,wx:'木'},
    {num:33,score:5.966,wx:'火'},{num:34,score:-2.217,wx:'火'},
    {num:35,score:6.761,wx:'土'}
  ];

  var top12 = [31,35,17,28,33,14,15,13,7,6,10,5];

  var chart1 = echarts.init(document.getElementById('chart-scores'));
  chart1.setOption({
    backgroundColor: 'transparent',
    grid: { left: 50, right: 30, top: 60, bottom: 30 },
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      backgroundColor: bg3,
      borderColor: accent,
      textStyle: { color: ink, fontSize: 12 },
      formatter: function(params) {
        var d = scoreData[params[0].dataIndex];
        var inTop = top12.indexOf(d.num) >= 0;
        return '<b style="color:' + gold + '">' + d.num + '号</b><br/>得分: ' + d.score.toFixed(4) + '<br/>五行: <span style="color:' + WX_COLORS[d.wx] + '">' + d.wx + '</span>' + (inTop ? '<br/><span style="color:' + jade + '">★ Top12</span>' : '');
      }
    },
    xAxis: {
      type: 'category',
      data: scoreData.map(function(d) { return d.num + ''; }),
      axisLabel: { color: muted, fontSize: 11 },
      axisLine: { lineStyle: { color: rule } }
    },
    yAxis: {
      type: 'value',
      name: 'BMA得分',
      nameTextStyle: { color: muted, fontSize: 11 },
      axisLabel: { color: muted, fontSize: 11 },
      splitLine: { lineStyle: { color: rule, type: 'dashed' } },
      axisLine: { lineStyle: { color: rule } }
    },
    series: [{
      type: 'bar',
      data: scoreData.map(function(d) {
        var inTop = top12.indexOf(d.num) >= 0;
        return {
          value: d.score,
          itemStyle: {
            color: inTop ? WX_COLORS[d.wx] : 'rgba(136,146,166,0.3)',
            borderRadius: [3, 3, 0, 0],
            borderColor: inTop ? WX_COLORS[d.wx] : 'transparent',
            borderWidth: inTop ? 1 : 0
          }
        };
      }),
      barWidth: '60%',
      markLine: {
        silent: true,
        data: [{ yAxis: 0 }],
        lineStyle: { color: accent, type: 'solid', width: 1 },
        label: { show: false }
      }
    }],
    legend: {
      data: ['Top12', '其他'],
      textStyle: { color: muted, fontSize: 11 },
      top: 10,
      right: 20
    },
    graphic: [
      { type: 'text', left: 20, top: 15, style: { text: '■ Top12推荐', fill: jade, fontSize: 11 } },
      { type: 'text', left: 130, top: 15, style: { text: '■ 其他号码', fill: 'rgba(136,146,166,0.5)', fontSize: 11 } }
    ]
  });

  // ============================================================
  // Chart 2: 同卦象高频号码
  // ============================================================
  var hexHistory = [
    {front:[4,9,24,28,29]},{front:[13,14,15,28,31]},
    {front:[3,5,7,9,18]},{front:[6,12,13,21,34]},
    {front:[1,15,21,26,33]},{front:[2,3,20,28,33]},
    {front:[2,6,14,22,24]},{front:[10,12,26,31,35]},
    {front:[10,13,19,21,30]},{front:[4,10,22,23,33]}
  ];

  var freqMap = {};
  for (var i = 0; i < hexHistory.length; i++) {
    var f = hexHistory[i].front;
    for (var j = 0; j < f.length; j++) {
      freqMap[f[j]] = (freqMap[f[j]] || 0) + 1;
    }
  }

  var freqData = [];
  for (var n = 1; n <= 35; n++) {
    if (freqMap[n]) {
      var wx = '';
      if ([7,8,17,18,27,28].indexOf(n)>=0) wx='金';
      else if ([1,2,11,12,21,22,31,32].indexOf(n)>=0) wx='木';
      else if ([9,10,19,20,29,30].indexOf(n)>=0) wx='水';
      else if ([3,4,13,14,23,24,33,34].indexOf(n)>=0) wx='火';
      else wx='土';
      freqData.push({ num: n, freq: freqMap[n], wx: wx });
    }
  }
  freqData.sort(function(a,b) { return b.freq - a.freq; });

  var chart2 = echarts.init(document.getElementById('chart-hexfreq'));
  chart2.setOption({
    backgroundColor: 'transparent',
    grid: { left: 60, right: 30, top: 40, bottom: 40 },
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      backgroundColor: bg3,
      borderColor: accent,
      textStyle: { color: ink, fontSize: 12 },
      formatter: function(params) {
        var d = freqData[params[0].dataIndex];
        return '<b style="color:' + gold + '">' + d.num + '号</b><br/>出现: ' + d.freq + '次/' + hexHistory.length + '期<br/>五行: <span style="color:' + WX_COLORS[d.wx] + '">' + d.wx + '</span>';
      }
    },
    xAxis: {
      type: 'category',
      data: freqData.map(function(d) { return d.num + ''; }),
      axisLabel: { color: muted, fontSize: 11, rotate: 45 },
      axisLine: { lineStyle: { color: rule } }
    },
    yAxis: {
      type: 'value',
      name: '出现次数',
      nameTextStyle: { color: muted, fontSize: 11 },
      axisLabel: { color: muted, fontSize: 11 },
      splitLine: { lineStyle: { color: rule, type: 'dashed' } },
      axisLine: { lineStyle: { color: rule } }
    },
    series: [{
      type: 'bar',
      data: freqData.map(function(d) {
        return {
          value: d.freq,
          itemStyle: { color: WX_COLORS[d.wx], borderRadius: [3,3,0,0] }
        };
      }),
      barWidth: '50%',
      label: {
        show: true,
        position: 'top',
        color: gold,
        fontSize: 11,
        fontWeight: 'bold'
      }
    }]
  });

  // ============================================================
  // Chart 3: 逐期命中分布
  // ============================================================
  var validationData = [
    {idx:15,hit:2},{idx:16,hit:2},{idx:17,hit:2},{idx:18,hit:2},{idx:19,hit:1},
    {idx:20,hit:4},{idx:21,hit:3},{idx:22,hit:3},{idx:23,hit:1},{idx:24,hit:0},
    {idx:25,hit:1},{idx:26,hit:1},{idx:27,hit:2},{idx:28,hit:2},{idx:29,hit:2},
    {idx:30,hit:1},{idx:31,hit:2},{idx:32,hit:3},{idx:33,hit:3},{idx:34,hit:2},
    {idx:35,hit:2},{idx:36,hit:2},{idx:37,hit:2},{idx:38,hit:1},{idx:39,hit:1},
    {idx:40,hit:1},{idx:41,hit:3},{idx:42,hit:1},{idx:43,hit:1},{idx:44,hit:2},
    {idx:45,hit:3},{idx:46,hit:1},{idx:47,hit:2},{idx:48,hit:2},{idx:49,hit:2},
    {idx:50,hit:1},{idx:51,hit:3},{idx:52,hit:3},{idx:53,hit:2},{idx:54,hit:1},
    {idx:55,hit:3},{idx:56,hit:3},{idx:57,hit:1},{idx:58,hit:3},{idx:59,hit:2},
    {idx:60,hit:3},{idx:61,hit:3},{idx:62,hit:3},{idx:63,hit:2},{idx:64,hit:0},
    {idx:65,hit:1},{idx:66,hit:2},{idx:67,hit:3},{idx:68,hit:3},{idx:69,hit:2},
    {idx:70,hit:1},{idx:71,hit:0},{idx:72,hit:3},{idx:73,hit:2},{idx:74,hit:2},
    {idx:75,hit:3},{idx:76,hit:2},{idx:77,hit:2},{idx:78,hit:2},{idx:79,hit:0},
    {idx:80,hit:1},{idx:81,hit:3},{idx:82,hit:2},{idx:83,hit:2},{idx:84,hit:1},
    {idx:85,hit:1},{idx:86,hit:2},{idx:87,hit:2},{idx:88,hit:0},{idx:89,hit:3},
    {idx:90,hit:2},{idx:91,hit:2},{idx:92,hit:2},{idx:93,hit:2},{idx:94,hit:2},
    {idx:95,hit:2},{idx:96,hit:3},{idx:97,hit:3}
  ];

  var hitColors = ['#c0392b', '#957550', '#d4a84b', '#5cb85c', '#f0c75e'];

  var chart3 = echarts.init(document.getElementById('chart-hits'));
  chart3.setOption({
    backgroundColor: 'transparent',
    grid: { left: 50, right: 30, top: 50, bottom: 40 },
    tooltip: {
      trigger: 'axis',
      backgroundColor: bg3,
      borderColor: accent,
      textStyle: { color: ink, fontSize: 12 },
      formatter: function(params) {
        var d = validationData[params[0].dataIndex];
        return '第' + d.idx + '期<br/>命中: <b style="color:' + hitColors[d.hit] + '">' + d.hit + '/5</b>';
      }
    },
    xAxis: {
      type: 'category',
      data: validationData.map(function(d) { return d.idx + ''; }),
      axisLabel: { color: muted, fontSize: 10, interval: 4 },
      axisLine: { lineStyle: { color: rule } },
      name: '期号索引',
      nameTextStyle: { color: muted, fontSize: 10 }
    },
    yAxis: {
      type: 'value',
      name: '命中数',
      min: 0,
      max: 5,
      nameTextStyle: { color: muted, fontSize: 11 },
      axisLabel: { color: muted, fontSize: 11 },
      splitLine: { lineStyle: { color: rule, type: 'dashed' } },
      axisLine: { lineStyle: { color: rule } }
    },
    series: [{
      type: 'bar',
      data: validationData.map(function(d) {
        return {
          value: d.hit,
          itemStyle: { color: hitColors[d.hit], borderRadius: [2,2,0,0] }
        };
      }),
      barWidth: '70%',
      markLine: {
        silent: true,
        data: [{ yAxis: 2, name: '≥2命中线' }],
        lineStyle: { color: jade, type: 'dashed', width: 2 },
        label: { formatter: '≥2命中线', color: jade, fontSize: 10, position: 'insideEndTop' }
      }
    }],
    visualMap: {
      show: false,
      min: 0,
      max: 5,
      type: 'piecewise',
      pieces: [
        { value: 0, color: '#c0392b' },
        { value: 1, color: '#957550' },
        { value: 2, color: '#d4a84b' },
        { value: 3, color: '#5cb85c' },
        { value: 4, color: '#f0c75e' }
      ]
    },
    graphic: [
      { type: 'text', left: 20, top: 15, style: { text: '■ 0命中  ■ 1命中  ■ 2命中  ■ 3命中  ■ 4命中', fill: muted, fontSize: 10 } }
    ]
  });

  // ============================================================
  // Chart 4: 分段命中率对比
  // ============================================================
  var segments = ['前段(16-35)', '中段(36-55)', '后段(56-75)', '最近(76-98)'];
  var segModel = [38.0, 39.0, 38.0, 39.5]; // coverage
  var segRandom = [34.0, 34.0, 34.0, 34.0];
  var segGe2Model = [70.0, 75.0, 65.0, 74.0];
  var segGe2Random = [56.0, 56.0, 56.0, 56.0];

  var chart4 = echarts.init(document.getElementById('chart-segments'));
  chart4.setOption({
    backgroundColor: 'transparent',
    grid: { left: 60, right: 30, top: 60, bottom: 40 },
    tooltip: {
      trigger: 'axis',
      backgroundColor: bg3,
      borderColor: accent,
      textStyle: { color: ink, fontSize: 12 },
      axisPointer: { type: 'shadow' }
    },
    legend: {
      data: ['模型覆盖率', '随机覆盖率', '模型≥2命中', '随机≥2命中'],
      textStyle: { color: muted, fontSize: 11 },
      top: 15,
      itemWidth: 12,
      itemHeight: 8
    },
    xAxis: {
      type: 'category',
      data: segments,
      axisLabel: { color: muted, fontSize: 11 },
      axisLine: { lineStyle: { color: rule } }
    },
    yAxis: {
      type: 'value',
      name: '百分比(%)',
      nameTextStyle: { color: muted, fontSize: 11 },
      axisLabel: { color: muted, fontSize: 11, formatter: '{value}%' },
      splitLine: { lineStyle: { color: rule, type: 'dashed' } },
      axisLine: { lineStyle: { color: rule } }
    },
    series: [
      {
        name: '模型覆盖率',
        type: 'bar',
        data: segModel,
        itemStyle: { color: accent, borderRadius: [3,3,0,0] },
        barGap: '10%',
        barWidth: '15%'
      },
      {
        name: '随机覆盖率',
        type: 'bar',
        data: segRandom,
        itemStyle: { color: 'rgba(136,146,166,0.4)', borderRadius: [3,3,0,0] },
        barWidth: '15%'
      },
      {
        name: '模型≥2命中',
        type: 'bar',
        data: segGe2Model,
        itemStyle: { color: jade, borderRadius: [3,3,0,0] },
        barWidth: '15%'
      },
      {
        name: '随机≥2命中',
        type: 'bar',
        data: segGe2Random,
        itemStyle: { color: 'rgba(192,57,43,0.4)', borderRadius: [3,3,0,0] },
        barWidth: '15%'
      }
    ]
  });

  // Responsive
  window.addEventListener('resize', function() {
    chart1.resize();
    chart2.resize();
    chart3.resize();
    chart4.resize();
  });

})();
