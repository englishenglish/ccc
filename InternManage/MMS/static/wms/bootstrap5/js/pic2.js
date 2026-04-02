var myChart1= echarts.init(document.getElementById('chart1'));
var myChart2= echarts.init(document.getElementById('chart2'));
var myChart3= echarts.init(document.getElementById('chart3'));
var myChart4= echarts.init(document.getElementById('chart4'));
var option1 = {
    title: {
        text: '语种类'
    },
    xAxis: {
      type: 'value',
    },
    yAxis: {
      type: 'category',
      data: ['日语资源制作', '韩语资源制作']
    },
    series: [
      {
        barWidth: '60%',
        data: [150, 230], // 确保这里的数据点数与xAxis的data点数一致
        type: 'bar'
      }
    ]
  };
  var option2 = {
    title: {
        text: '计算机类'
    },
    xAxis: {
      type: 'value',
    },
    yAxis: {
      type: 'category',
      data: ['数据分析', '数据处理', '数据分析', '数据处理', '数据分析', '数据处理']
    },
    series: [
      {
        barWidth: '60%',
        data: [150, 230, 224, 218, 135,266], // 确保这里的数据点数与xAxis的data点数一致
        type: 'bar'
      }
    ]
  };
  var option3 = {
    title: {
        text: '计算机类'
    },
    xAxis: {
      type: 'value',
    },
    yAxis: {
      type: 'category',
      data: ['数据分析', '数据处理', '数据分析', '数据处理', '数据分析', '数据处理']
    },
    series: [
      {
        barWidth: '60%',
        data: [150, 230, 224, 218, 135,266], // 确保这里的数据点数与xAxis的data点数一致
        type: 'bar'
      }
    ]
  };
  var option4 = {
    title: {
      text: '语种类'
  },
  xAxis: {
    type: 'value',
  },
  yAxis: {
    type: 'category',
    data: ['日语资源制作', '韩语资源制作']
  },
  series: [
    {
      barWidth: '60%',
      data: [150, 230], // 确保这里的数据点数与xAxis的data点数一致
      type: 'bar'
    }
  ]
  };

    // 必须设置，否则不显示图像。使用刚指定的配置项和数据显示图表
    myChart1.setOption(option1);
    myChart2.setOption(option2);
    myChart3.setOption(option3);
    myChart4.setOption(option4);

