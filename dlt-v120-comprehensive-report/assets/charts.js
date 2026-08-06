(function() {
  var style = getComputedStyle(document.documentElement);
  var accent = style.getPropertyValue('--accent').trim();
  var accent2 = style.getPropertyValue('--accent2').trim();
  var ink = style.getPropertyValue('--ink').trim();
  var muted = style.getPropertyValue('--muted').trim();
  var rule = style.getPropertyValue('--rule').trim();
  var bg2 = style.getPropertyValue('--bg2').trim();
  var bg = style.getPropertyValue('--bg').trim();

  var palette = [accent, accent2, '#e74c3c', '#f39c12', '#2ecc71', '#9b59b6', '#1abc9c', '#e67e22', '#3498db'];

  // --- Chart 1: 版本对比 (前区命中/期) ---
  var ch1 = echarts.init(document.getElementById('chart-version-compare'), null, {renderer:'svg'});
  var vc = REPORT_DATA.version_compare;
  ch1.setOption({
    tooltip: {trigger:'axis', appendToBody:true},
    legend: {data:['前区命中/期','后区命中/期','中奖率%'], textStyle:{color:muted,fontSize:11}},
    grid:{left:50,right:20,bottom:40,top:50},
    xAxis:{type:'category',data:vc.map(function(d){return d.name.toUpperCase()}),axisLabel:{rotate:45,fontSize:10,color:muted},axisLine:{lineStyle:{color:rule}}},
    yAxis:[
      {type:'value',name:'命中数',nameTextStyle:{color:muted,fontSize:11},axisLabel:{color:muted},splitLine:{lineStyle:{color:rule}}},
      {type:'value',name:'中奖率%',nameTextStyle:{color:muted,fontSize:11},axisLabel:{color:muted},splitLine:{show:false}}
    ],
    series:[
      {name:'前区命中/期',type:'bar',data:vc.map(function(d){return d.avg_front}),itemStyle:{color:accent}},
      {name:'后区命中/期',type:'bar',data:vc.map(function(d){return d.avg_back}),itemStyle:{color:accent2}},
      {name:'中奖率%',type:'line',yAxisIndex:1,data:vc.map(function(d){return d.prize_rate}),itemStyle:{color:'#e74c3c'},lineStyle:{width:2},symbol:'circle',symbolSize:6}
    ],
    animation:false
  });
  window.addEventListener('resize',function(){ch1.resize();});

  // --- Chart 2: V119 前区命中分布 ---
  var ch2 = echarts.init(document.getElementById('chart-front-dist'), null, {renderer:'svg'});
  var fhd = REPORT_DATA.version_compare.find(function(d){return d.name==='v119'}).front_hit_dist;
  ch2.setOption({
    tooltip:{trigger:'axis',appendToBody:true,formatter:function(p){return p[0].name+': '+p[0].value+'注 ('+(p[0].value/425*100).toFixed(1)+'%)'}},
    grid:{left:50,right:20,bottom:30,top:10},
    xAxis:{type:'category',data:Object.keys(fhd),axisLabel:{color:muted},axisLine:{lineStyle:{color:rule}}},
    yAxis:{type:'value',axisLabel:{color:muted},splitLine:{lineStyle:{color:rule}}},
    series:[{
      type:'bar',data:Object.values(fhd),
      itemStyle:{color:function(p){return p.dataIndex>=3?accent:accent2}},
      label:{show:true,position:'top',color:muted,fontSize:11}
    }],
    animation:false
  });
  window.addEventListener('resize',function(){ch2.resize();});

  // --- Chart 3: V119 后区命中分布 ---
  var ch3 = echarts.init(document.getElementById('chart-back-dist'), null, {renderer:'svg'});
  var bhd = REPORT_DATA.version_compare.find(function(d){return d.name==='v119'}).back_hit_dist;
  ch3.setOption({
    tooltip:{trigger:'axis',appendToBody:true,formatter:function(p){return p[0].name+': '+p[0].value+'注 ('+(p[0].value/425*100).toFixed(1)+'%)'}},
    grid:{left:50,right:20,bottom:30,top:10},
    xAxis:{type:'category',data:Object.keys(bhd),axisLabel:{color:muted},axisLine:{lineStyle:{color:rule}}},
    yAxis:{type:'value',axisLabel:{color:muted},splitLine:{lineStyle:{color:rule}}},
    series:[{
      type:'bar',data:Object.values(bhd),
      itemStyle:{color:function(p){return p.dataIndex>=2?accent:accent2}},
      label:{show:true,position:'top',color:muted,fontSize:11}
    }],
    animation:false
  });
  window.addEventListener('resize',function(){ch3.resize();});

  // --- Chart 4: V119 奖项分布 ---
  var ch4 = echarts.init(document.getElementById('chart-prize-dist'), null, {renderer:'svg'});
  var pd = REPORT_DATA.version_compare.find(function(d){return d.name==='v119'}).prize_counts;
  var prizeNames = {6:'六等奖',8:'八等奖',9:'九等奖'};
  var prizeData = Object.keys(pd).map(function(k){return {name:prizeNames[k]||k+'等奖',value:pd[k]}});
  ch4.setOption({
    tooltip:{trigger:'item',appendToBody:true,formatter:function(p){return p.name+': '+p.value+'期 ('+(p.value/85*100).toFixed(1)+'%)'}},
    series:[{
      type:'pie',radius:['30%','60%'],
      data:prizeData,
      label:{color:ink,fontSize:12},
      itemStyle:{borderColor:bg,borderWidth:2},
      color:[accent,accent2,'#e74c3c']
    }],
    animation:false
  });
  window.addEventListener('resize',function(){ch4.resize();});

  // --- Chart 5: V119 每期命中趋势 ---
  var ch5 = echarts.init(document.getElementById('chart-period-trend'), null, {renderer:'svg'});
  var periods = REPORT_DATA.detailed_periods;
  ch5.setOption({
    tooltip:{trigger:'axis',appendToBody:true},
    legend:{data:['前区命中','后区命中','总命中','中奖注数'],textStyle:{color:muted,fontSize:11}},
    grid:{left:50,right:20,bottom:50,top:50},
    xAxis:{type:'category',data:periods.map(function(d){return d.period.substr(3)}),axisLabel:{rotate:45,fontSize:9,color:muted},axisLine:{lineStyle:{color:rule}}},
    yAxis:{type:'value',axisLabel:{color:muted},splitLine:{lineStyle:{color:rule}}},
    dataZoom:[{type:'slider',start:0,end:100,bottom:0,height:20,borderColor:rule,textStyle:{color:muted}}],
    series:[
      {name:'前区命中',type:'line',data:periods.map(function(d){return d.front_hits}),itemStyle:{color:accent},lineStyle:{width:1},symbol:'circle',symbolSize:3},
      {name:'后区命中',type:'line',data:periods.map(function(d){return d.back_hits}),itemStyle:{color:accent2},lineStyle:{width:1},symbol:'circle',symbolSize:3},
      {name:'总命中',type:'line',data:periods.map(function(d){return d.total_hits}),itemStyle:{color:'#e74c3c'},lineStyle:{width:1.5},symbol:'circle',symbolSize:3},
      {name:'中奖注数',type:'bar',data:periods.map(function(d){return d.prize_tickets}),itemStyle:{color:'rgba(46,204,113,0.4)'},barWidth:4}
    ],
    animation:false
  });
  window.addEventListener('resize',function(){ch5.resize();});

  // --- Chart 6: 各版本前区3+注数对比 ---
  var ch6 = echarts.init(document.getElementById('chart-front3plus'), null, {renderer:'svg'});
  ch6.setOption({
    tooltip:{trigger:'axis',appendToBody:true},
    grid:{left:50,right:20,bottom:50,top:10},
    xAxis:{type:'category',data:vc.map(function(d){return d.name.toUpperCase()}),axisLabel:{rotate:45,fontSize:10,color:muted},axisLine:{lineStyle:{color:rule}}},
    yAxis:{type:'value',axisLabel:{color:muted},splitLine:{lineStyle:{color:rule}}},
    series:[{
      type:'bar',data:vc.map(function(d){return d.front3plus}),
      itemStyle:{color:function(p){return p.value>=10?accent:accent2}},
      label:{show:true,position:'top',color:muted,fontSize:10}
    }],
    animation:false
  });
  window.addEventListener('resize',function(){ch6.resize();});

  // --- Chart 7: 各版本后区2注数对比 ---
  var ch7 = echarts.init(document.getElementById('chart-back2'), null, {renderer:'svg'});
  ch7.setOption({
    tooltip:{trigger:'axis',appendToBody:true},
    grid:{left:50,right:20,bottom:50,top:10},
    xAxis:{type:'category',data:vc.map(function(d){return d.name.toUpperCase()}),axisLabel:{rotate:45,fontSize:10,color:muted},axisLine:{lineStyle:{color:rule}}},
    yAxis:{type:'value',axisLabel:{color:muted},splitLine:{lineStyle:{color:rule}}},
    series:[{
      type:'bar',data:vc.map(function(d){return d.back2}),
      itemStyle:{color:function(p){return p.value>=60?accent:accent2}},
      label:{show:true,position:'top',color:muted,fontSize:10}
    }],
    animation:false
  });
  window.addEventListener('resize',function(){ch7.resize();});

  // --- Chart 8: 信号评分分布 ---
  var ch8 = echarts.init(document.getElementById('chart-score-dist'), null, {renderer:'svg'});
  var allScores = [];
  periods.forEach(function(p){
    p.tickets.forEach(function(t){
      if(t.signal_score) allScores.push(t.signal_score);
    });
  });
  var scoreBins = {};
  allScores.forEach(function(s){
    var bin = Math.floor(s*100)/100;
    if(!scoreBins[bin]) scoreBins[bin]=0;
    scoreBins[bin]++;
  });
  var sortedBins = Object.keys(scoreBins).sort(function(a,b){return parseFloat(a)-parseFloat(b);});
  ch8.setOption({
    tooltip:{trigger:'axis',appendToBody:true},
    grid:{left:50,right:20,bottom:30,top:10},
    xAxis:{type:'category',data:sortedBins,axisLabel:{rotate:45,fontSize:9,color:muted},axisLine:{lineStyle:{color:rule}}},
    yAxis:{type:'value',axisLabel:{color:muted},splitLine:{lineStyle:{color:rule}}},
    series:[{
      type:'bar',data:sortedBins.map(function(b){return scoreBins[b]}),
      itemStyle:{color:accent2},
      label:{show:false}
    }],
    animation:false
  });
  window.addEventListener('resize',function(){ch8.resize();});

  // --- Chart 9: 六等奖分布 ---
  var ch9 = echarts.init(document.getElementById('chart-six-prize'), null, {renderer:'svg'});
  var sixData = REPORT_DATA.six_prize_details;
  var sixByVersion = {};
  sixData.forEach(function(d){
    if(!sixByVersion[d.version]) sixByVersion[d.version]=0;
    sixByVersion[d.version]++;
  });
  var sixVersions = Object.keys(sixByVersion).sort();
  ch9.setOption({
    tooltip:{trigger:'axis',appendToBody:true},
    grid:{left:50,right:20,bottom:50,top:10},
    xAxis:{type:'category',data:sixVersions.map(function(v){return v.toUpperCase()}),axisLabel:{rotate:45,fontSize:10,color:muted},axisLine:{lineStyle:{color:rule}}},
    yAxis:{type:'value',axisLabel:{color:muted},splitLine:{lineStyle:{color:rule}}},
    series:[{
      type:'bar',data:sixVersions.map(function(v){return sixByVersion[v]}),
      itemStyle:{color:accent},
      label:{show:true,position:'top',color:muted,fontSize:10}
    }],
    animation:false
  });
  window.addEventListener('resize',function(){ch9.resize();});
})();