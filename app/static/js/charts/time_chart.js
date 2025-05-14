/**
 * time_chart.js - 作業時間のグラフ表示
 * 
 * このスクリプトは作業時間の視覚化を担当します。
 * - 日別/週別/月別の作業時間を棒グラフで表示
 * - データはAjaxで取得し、Chart.jsを使用して描画
 */

let timeBarChart = null;
let timeDistributionChart = null;

/**
 * 日別/週別/月別の作業時間データを取得する
 * @param {string} projectId - プロジェクトID（省略可）
 * @param {string} userId - ユーザーID（省略可）
 * @param {string} period - 期間（'daily', 'weekly', 'monthly'のいずれか）
 * @param {function} callback - データ取得後のコールバック関数
 */
function fetchTimeData(projectId, userId, period, callback) {
  let params = new URLSearchParams();
  if (projectId) params.append('project_id', projectId);
  if (userId) params.append('user_id', userId);
  params.append('period', period || 'daily');

  fetch(`/api/time-logs?${params.toString()}`)
    .then(response => {
      if (!response.ok) {
        throw new Error('データの取得に失敗しました');
      }
      return response.json();
    })
    .then(data => {
      callback(null, data);
    })
    .catch(error => {
      console.error('Error fetching time data:', error);
      callback(error, null);
    });
}

/**
 * 作業時間の棒グラフを描画する
 * @param {string} canvasId - グラフを描画するcanvas要素のID
 * @param {Object} data - 描画するデータ
 * @param {string} period - 期間（'daily', 'weekly', 'monthly'のいずれか）
 */
function renderTimeBarChart(canvasId, data, period) {
  const canvas = document.getElementById(canvasId);
  if (!canvas) return;

  const ctx = canvas.getContext('2d');
  
  if (timeBarChart) {
    timeBarChart.destroy();
  }

  let labelFormat;
  switch (period) {
    case 'weekly':
      labelFormat = 'YYYY年第ww週';
      break;
    case 'monthly':
      labelFormat = 'YYYY年MM月';
      break;
    case 'daily':
    default:
      labelFormat = 'MM/DD';
      break;
  }

  timeBarChart = new Chart(ctx, {
    type: 'bar',
    data: {
      labels: data.labels,
      datasets: [{
        label: '作業時間（時間）',
        data: data.values,
        backgroundColor: 'rgba(54, 162, 235, 0.5)',
        borderColor: 'rgba(54, 162, 235, 1)',
        borderWidth: 1
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        y: {
          beginAtZero: true,
          title: {
            display: true,
            text: '時間'
          }
        },
        x: {
          title: {
            display: true,
            text: period === 'daily' ? '日付' : (period === 'weekly' ? '週' : '月')
          }
        }
      },
      plugins: {
        title: {
          display: true,
          text: period === 'daily' ? '日別作業時間' : (period === 'weekly' ? '週別作業時間' : '月別作業時間'),
          font: {
            size: 16
          }
        },
        tooltip: {
          callbacks: {
            label: function(context) {
              return `${context.dataset.label}: ${context.raw.toFixed(2)}時間`;
            }
          }
        }
      }
    }
  });
}

/**
 * プロジェクト別の作業時間分布を円グラフで描画する
 * @param {string} canvasId - グラフを描画するcanvas要素のID
 * @param {Object} data - 描画するデータ
 */
function renderTimeDistributionChart(canvasId, data) {
  const canvas = document.getElementById(canvasId);
  if (!canvas) return;

  const ctx = canvas.getContext('2d');
  
  if (timeDistributionChart) {
    timeDistributionChart.destroy();
  }

  const backgroundColors = [
    'rgba(54, 162, 235, 0.5)',
    'rgba(255, 99, 132, 0.5)',
    'rgba(255, 206, 86, 0.5)',
    'rgba(75, 192, 192, 0.5)',
    'rgba(153, 102, 255, 0.5)',
    'rgba(255, 159, 64, 0.5)',
    'rgba(199, 199, 199, 0.5)'
  ];

  const borderColors = [
    'rgba(54, 162, 235, 1)',
    'rgba(255, 99, 132, 1)',
    'rgba(255, 206, 86, 1)',
    'rgba(75, 192, 192, 1)',
    'rgba(153, 102, 255, 1)',
    'rgba(255, 159, 64, 1)',
    'rgba(199, 199, 199, 1)'
  ];

  timeDistributionChart = new Chart(ctx, {
    type: 'pie',
    data: {
      labels: data.labels,
      datasets: [{
        data: data.values,
        backgroundColor: backgroundColors.slice(0, data.labels.length),
        borderColor: borderColors.slice(0, data.labels.length),
        borderWidth: 1
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        title: {
          display: true,
          text: 'プロジェクト別作業時間分布',
          font: {
            size: 16
          }
        },
        tooltip: {
          callbacks: {
            label: function(context) {
              const label = context.label || '';
              const value = context.raw.toFixed(2);
              const total = context.dataset.data.reduce((acc, val) => acc + val, 0);
              const percentage = ((context.raw / total) * 100).toFixed(1);
              return `${label}: ${value}時間 (${percentage}%)`;
            }
          }
        },
        legend: {
          position: 'right'
        }
      }
    }
  });
}

/**
 * 期間選択が変更されたときの処理
 * @param {string} period - 選択された期間
 * @param {string} projectId - プロジェクトID（省略可）
 * @param {string} userId - ユーザーID（省略可）
 */
function handlePeriodChange(period, projectId, userId) {
  fetchTimeData(projectId, userId, period, (error, data) => {
    if (error) {
      console.error('Error:', error);
      return;
    }
    renderTimeBarChart('timeBarChart', data, period);
  });
}

/**
 * ページ読み込み時の初期化処理
 */
document.addEventListener('DOMContentLoaded', function() {
  const periodSelector = document.getElementById('periodSelector');
  if (periodSelector) {
    const projectId = periodSelector.dataset.projectId;
    const userId = periodSelector.dataset.userId;
    
    fetchTimeData(projectId, userId, 'daily', (error, data) => {
      if (error) {
        console.error('Error:', error);
        return;
      }
      renderTimeBarChart('timeBarChart', data, 'daily');
    });
    
    periodSelector.addEventListener('change', function() {
      handlePeriodChange(this.value, projectId, userId);
    });
  }
  
  const distributionChart = document.getElementById('timeDistributionChart');
  if (distributionChart) {
    const userId = distributionChart.dataset.userId;
    
    fetch(`/api/user/${userId}/time-distribution`)
      .then(response => {
        if (!response.ok) {
          throw new Error('データの取得に失敗しました');
        }
        return response.json();
      })
      .then(data => {
        renderTimeDistributionChart('timeDistributionChart', data);
      })
      .catch(error => {
        console.error('Error fetching distribution data:', error);
      });
  }
});
