/**
 * タイマーボタンのイベントハンドラ
 * 
 * 直接リンクを使用する単純なアプローチ
 */
document.addEventListener('DOMContentLoaded', function() {
  console.log('Timer buttons script loaded (simplified version)');
  
  
  document.addEventListener('click', function(e) {
    if (e.target.closest('.btn-success') && e.target.closest('.btn-success').textContent.includes('開始')) {
      console.log('Start button clicked via event delegation');
    }
    
    if (e.target.closest('.btn-warning') && e.target.closest('.btn-warning').textContent.includes('停止')) {
      console.log('Stop button clicked via event delegation');
    }
  });
});
