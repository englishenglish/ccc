var myChart1 = echarts.init(document.getElementById('chart1'));
var myChart2 = echarts.init(document.getElementById('chart2'));
var myChart3 = echarts.init(document.getElementById('chart3'));
var option1 = {
    title: {
        text: '待入职人数'
    },
    xAxis: {
      type: 'category',
      data: ['2024-01', '2024-02', '2024-03', '2024-04', '2024-05', '2024-06', '2024-07'] // 假设这是一年的前7个月
    },
    yAxis: {
      type: 'value'
    },
    series: [
      {
        data: [150, 230, 224, 218, 135, 147, 260], // 确保这里的数据点数与xAxis的data点数一致
        type: 'line'
      }
    ]
  };
  var option2 = {
    title: {
        text: '离职人数'
    },
    xAxis: {
      type: 'category',
      data: ['2024-01', '2024-02', '2024-03', '2024-04', '2024-05', '2024-06', '2024-07'] // 假设这是一年的前7个月
    },
    yAxis: {
      type: 'value'
    },
    series: [
      {
        data: [150, 230, 224, 218, 135, 147, 260], // 确保这里的数据点数与xAxis的data点数一致
        type: 'line'
      }
    ]
  };
  var option3 = {
    title: {
        text: '在职人数'
    },
    xAxis: {
      type: 'category',
      data: ['2024-01', '2024-02', '2024-03', '2024-04', '2024-05', '2024-06', '2024-07'] // 假设这是一年的前7个月
    },
    yAxis: {
      type: 'value'
    },
    series: [
      {
        data: [150, 230, 224, 218, 135, 147, 260], // 确保这里的数据点数与xAxis的data点数一致
        type: 'line'
      }
    ]
  };
    // 必须设置，否则不显示图像。使用刚指定的配置项和数据显示图表
    myChart1.setOption(option1);
    myChart2.setOption(option2);
    myChart3.setOption(option3);