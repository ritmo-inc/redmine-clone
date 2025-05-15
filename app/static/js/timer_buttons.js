/**
 * タイマーボタンのイベントハンドラ
 */
document.addEventListener('DOMContentLoaded', function() {
  console.log('Timer buttons script loaded');
  
  document.querySelectorAll('.btn-warning').forEach(function(button) {
    if (button.textContent.includes('停止')) {
      console.log('Stop button found:', button.href);
      button.addEventListener('click', function(e) {
        console.log('Stop button clicked, navigating to:', this.href);
      });
    }
  });
  
  document.querySelectorAll('.btn-success').forEach(function(button) {
    if (button.textContent.includes('開始')) {
      console.log('Start button found:', button.href);
      button.addEventListener('click', function(e) {
        console.log('Start button clicked, navigating to:', this.href);
      });
    }
  });
});
