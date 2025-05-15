/**
 * タイマーボタンのイベントハンドラ
 */
document.addEventListener('DOMContentLoaded', function() {
  const startButtons = document.querySelectorAll('.btn-success');
  startButtons.forEach(function(button) {
    if (button.textContent.includes('開始')) {
      button.addEventListener('click', function(e) {
        e.preventDefault();
        console.log('Start button clicked');
        this.closest('form').submit();
      });
    }
  });
  
  const stopButtons = document.querySelectorAll('.btn-warning');
  stopButtons.forEach(function(button) {
    if (button.textContent.includes('停止')) {
      button.addEventListener('click', function(e) {
        e.preventDefault();
        console.log('Stop button clicked');
        this.closest('form').submit();
      });
    }
  });
});
