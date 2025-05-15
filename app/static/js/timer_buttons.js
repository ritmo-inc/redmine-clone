/**
 * タイマーボタンのイベントハンドラ
 */
document.addEventListener('DOMContentLoaded', function() {
  const startButton = document.querySelector('button[devinid="start_timer"]');
  if (startButton) {
    console.log('Start button found');
    startButton.addEventListener('click', function(e) {
      e.preventDefault();
      console.log('Start button clicked');
      this.closest('form').submit();
    });
  } else {
    console.log('Start button not found');
  }
  
  const stopButton = document.querySelector('button[devinid="stop_timer"]');
  if (stopButton) {
    console.log('Stop button found');
    stopButton.addEventListener('click', function(e) {
      e.preventDefault();
      console.log('Stop button clicked');
      this.closest('form').submit();
    });
  } else {
    console.log('Stop button not found');
  }
  
  const timerForms = document.querySelectorAll('form[action*="timer"]');
  timerForms.forEach(function(form) {
    console.log('Timer form found:', form.action);
    form.addEventListener('submit', function(e) {
      console.log('Form submitted:', this.action);
    });
  });
});
