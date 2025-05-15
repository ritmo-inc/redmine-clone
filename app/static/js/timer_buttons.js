/**
 * タイマーボタンのイベントハンドラ
 */
document.addEventListener('DOMContentLoaded', function() {
  const startButtons = document.querySelectorAll('.btn-success');
  startButtons.forEach(function(button) {
    if (button.textContent.includes('開始')) {
      console.log('Start button found:', button);
      button.addEventListener('click', function(e) {
        e.preventDefault();
        console.log('Start button clicked');
        const form = this.closest('form');
        console.log('Form to submit:', form.action);
        form.submit();
      });
    }
  });
  
  const stopButtons = document.querySelectorAll('.btn-warning');
  stopButtons.forEach(function(button) {
    if (button.textContent.includes('停止')) {
      console.log('Stop button found:', button);
      button.addEventListener('click', function(e) {
        e.preventDefault();
        console.log('Stop button clicked');
        const form = this.closest('form');
        console.log('Form to submit:', form.action);
        
        const xhr = new XMLHttpRequest();
        xhr.open('POST', form.action, true);
        xhr.setRequestHeader('Content-Type', 'application/x-www-form-urlencoded');
        xhr.onload = function() {
          console.log('Form submitted via XHR, status:', xhr.status);
          if (xhr.status === 200) {
            window.location.reload();
          } else {
            console.error('Form submission failed');
          }
        };
        
        const csrfToken = form.querySelector('input[name="csrf_token"]').value;
        xhr.send('csrf_token=' + encodeURIComponent(csrfToken));
      });
    }
  });
  
  const timerForms = document.querySelectorAll('form[action*="timer"]');
  timerForms.forEach(function(form) {
    console.log('Timer form found:', form.action);
  });
});
