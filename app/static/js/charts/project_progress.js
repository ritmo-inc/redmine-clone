/**
 * project_progress.js - プロジェクト進捗のグラフ表示
 * 
 * このスクリプトはプロジェクト進捗の視覚化を担当します。
 * - プロジェクト進捗状況を円グラフで表示
 * - タスク完了率をプログレスバーで表示
 * - データはAjaxで取得し、Chart.jsを使用して描画
 */

let projectStatusChart = null;
let projectProgressChart = null;

/**
 * プロジェクトのステータス分布データを取得する
 * @param {string} projectId - プロジェクトID
 * @param {function} callback - データ取得後のコールバック関数
 */
function fetchProjectStatusData(projectId, callback) {
  fetch(`/api/project/${projectId}/status-distribution`)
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
      console.error('Error fetching project status data:', error);
      callback(error, null);
    });
}

/**
 * プロジェクトの進捗データを取得する
 * @param {string} projectId - プロジェクトID
 * @param {function} callback - データ取得後のコールバック関数
 */
function fetchProjectProgressData(projectId, callback) {
  fetch(`/api/project/${projectId}/progress`)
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
      console.error('Error fetching project progress data:', error);
      callback(error, null);
    });
}

/**
 * プロジェクトのステータス分布を円グラフで描画する
 * @param {string} canvasId - グラフを描画するcanvas要素のID
 * @param {Object} data - 描画するデータ
 */
function renderProjectStatusChart(canvasId, data) {
  const canvas = document.getElementById(canvasId);
  if (!canvas) return;

  const ctx = canvas.getContext('2d');
  
  if (projectStatusChart) {
    projectStatusChart.destroy();
  }

  const backgroundColors = [
    'rgba(54, 162, 235, 0.5)', // 未着手
    'rgba(255, 206, 86, 0.5)', // 進行中
    'rgba(75, 192, 192, 0.5)'  // 完了
  ];

  const borderColors = [
    'rgba(54, 162, 235, 1)',
    'rgba(255, 206, 86, 1)',
    'rgba(75, 192, 192, 1)'
  ];

  projectStatusChart = new Chart(ctx, {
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
          text: 'タスクステータス分布',
          font: {
            size: 16
          }
        },
        tooltip: {
          callbacks: {
            label: function(context) {
              const label = context.label || '';
              const value = context.raw;
              const total = context.dataset.data.reduce((acc, val) => acc + val, 0);
              const percentage = Math.round((value / total) * 100);
              return `${label}: ${value}件 (${percentage}%)`;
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
 * プロジェクトの進捗状況を水平バーチャートで描画する
 * @param {string} canvasId - グラフを描画するcanvas要素のID
 * @param {Object} data - 描画するデータ
 */
function renderProjectProgressChart(canvasId, data) {
  const canvas = document.getElementById(canvasId);
  if (!canvas) return;

  const ctx = canvas.getContext('2d');
  
  if (projectProgressChart) {
    projectProgressChart.destroy();
  }

  projectProgressChart = new Chart(ctx, {
    type: 'bar',
    data: {
      labels: data.labels,
      datasets: [{
        label: '進捗率 (%)',
        data: data.values,
        backgroundColor: data.values.map(value => {
          if (value < 30) return 'rgba(255, 99, 132, 0.5)';
          if (value < 70) return 'rgba(255, 206, 86, 0.5)';
          return 'rgba(75, 192, 192, 0.5)';
        }),
        borderColor: data.values.map(value => {
          if (value < 30) return 'rgba(255, 99, 132, 1)';
          if (value < 70) return 'rgba(255, 206, 86, 1)';
          return 'rgba(75, 192, 192, 1)';
        }),
        borderWidth: 1
      }]
    },
    options: {
      indexAxis: 'y',
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        x: {
          beginAtZero: true,
          max: 100,
          title: {
            display: true,
            text: '進捗率 (%)'
          }
        }
      },
      plugins: {
        title: {
          display: true,
          text: 'プロジェクト進捗状況',
          font: {
            size: 16
          }
        },
        tooltip: {
          callbacks: {
            label: function(context) {
              return `進捗率: ${context.raw}%`;
            }
          }
        }
      }
    }
  });
}

/**
 * プログレスバーを更新する
 * @param {string} elementId - プログレスバー要素のID
 * @param {number} percentage - 進捗率（0-100）
 */
function updateProgressBar(elementId, percentage) {
  const progressBar = document.getElementById(elementId);
  if (!progressBar) return;
  
  progressBar.style.width = `${percentage}%`;
  progressBar.setAttribute('aria-valuenow', percentage);
  
  if (percentage < 30) {
    progressBar.classList.remove('bg-warning', 'bg-success');
    progressBar.classList.add('bg-danger');
  } else if (percentage < 70) {
    progressBar.classList.remove('bg-danger', 'bg-success');
    progressBar.classList.add('bg-warning');
  } else {
    progressBar.classList.remove('bg-danger', 'bg-warning');
    progressBar.classList.add('bg-success');
  }
  
  progressBar.textContent = `${percentage}%`;
}

/**
 * ページ読み込み時の初期化処理
 */
document.addEventListener('DOMContentLoaded', function() {
  const projectStatusCanvas = document.getElementById('projectStatusChart');
  if (projectStatusCanvas) {
    const projectId = projectStatusCanvas.dataset.projectId;
    
    fetchProjectStatusData(projectId, (error, data) => {
      if (error) {
        console.error('Error:', error);
        return;
      }
      renderProjectStatusChart('projectStatusChart', data);
    });
  }
  
  const projectProgressCanvas = document.getElementById('projectProgressChart');
  if (projectProgressCanvas) {
    const projectId = projectProgressCanvas.dataset.projectId;
    
    fetchProjectProgressData(projectId, (error, data) => {
      if (error) {
        console.error('Error:', error);
        return;
      }
      renderProjectProgressChart('projectProgressChart', data);
    });
  }
  
  const taskProgressBars = document.querySelectorAll('[id^="taskProgress-"]');
  taskProgressBars.forEach(progressBar => {
    const percentage = progressBar.dataset.progress;
    if (percentage) {
      updateProgressBar(progressBar.id, parseInt(percentage, 10));
    }
  });
});
