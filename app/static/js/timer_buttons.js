/**
 * タイマーボタンのイベントハンドラ
 */
document.addEventListener('DOMContentLoaded', function() {
  console.log('Timer buttons script loaded');
  
  document.querySelectorAll('.btn-warning').forEach(function(button) {
    if (button.textContent.includes('停止')) {
      console.log('Stop button found:', button.href);
      button.addEventListener('click', function(e) {
        e.preventDefault(); // デフォルトのリンク動作を防止
        console.log('Stop button clicked, navigating to:', this.href);
        window.location.href = this.href; // 直接URLに移動
      });
    }
  });
  
  document.querySelectorAll('.btn-success').forEach(function(button) {
    if (button.textContent.includes('開始')) {
      console.log('Start button found:', button.href);
      button.addEventListener('click', function(e) {
        e.preventDefault(); // デフォルトのリンク動作を防止
        console.log('Start button clicked, navigating to:', this.href);
        window.location.href = this.href; // 直接URLに移動
      });
    }
  });
});
