/**
 * タイマーボタンのイベントハンドラ
 */
document.addEventListener('DOMContentLoaded', function() {
  console.log('Timer buttons script loaded');
  
  const timerForms = document.querySelectorAll('form');
  timerForms.forEach(function(form) {
    console.log('Form found:', form.action);
    
    const buttons = form.querySelectorAll('button');
    buttons.forEach(function(button) {
      console.log('Button found in form:', button.textContent.trim(), 'in form:', form.action);
      
      if (button.textContent.includes('停止')) {
        console.log('Stop button found in form:', form.action);
        button.addEventListener('click', function(e) {
          console.log('Stop button clicked');
        });
      }
      
      if (button.textContent.includes('開始')) {
        console.log('Start button found in form:', form.action);
        button.addEventListener('click', function(e) {
          console.log('Start button clicked');
        });
      }
    });
  });
  
  document.querySelectorAll('.btn-warning').forEach(function(button) {
    if (button.textContent.includes('停止')) {
      console.log('Stop button found (direct):', button);
    }
  });
  
  document.querySelectorAll('.btn-success').forEach(function(button) {
    if (button.textContent.includes('開始')) {
      console.log('Start button found (direct):', button);
    }
  });
});
