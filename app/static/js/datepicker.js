/**
 * 日付入力フィールドの初期化
 */
document.addEventListener('DOMContentLoaded', function() {
  const dateInputs = document.querySelectorAll('.datepicker');
  
  dateInputs.forEach(function(input) {
    input.setAttribute('type', 'text');
    
    input.setAttribute('placeholder', 'YYYY-MM-DD');
    
    if (input.value && input.value.includes('50601')) {
      input.value = '';
    }
    
    input.addEventListener('input', function(e) {
      let value = e.target.value;
      
      value = value.replace(/[^\d-]/g, '');
      
      if (value.length === 4 && !value.includes('-')) {
        value += '-';
      }
      
      if (value.length === 7 && value.indexOf('-') === 4 && value.lastIndexOf('-') === 4) {
        value += '-';
      }
      
      e.target.value = value;
    });
    
    input.addEventListener('blur', function(e) {
      const value = e.target.value;
      
      if (!value) {
        input.setCustomValidity('');
        return;
      }
      
      const datePattern = /^\d{4}-\d{2}-\d{2}$/;
      if (!datePattern.test(value)) {
        input.setCustomValidity('日付の形式が正しくありません。YYYY-MM-DD形式で入力してください。');
        return;
      }
      
      const date = new Date(value);
      if (isNaN(date.getTime())) {
        input.setCustomValidity('無効な日付です。');
        return;
      }
      
      const year = parseInt(value.split('-')[0]);
      if (year < 2000 || year > 2100) {
        input.setCustomValidity('年は2000年から2100年の間で入力してください。');
        return;
      }
      
      input.setCustomValidity('');
    });
  });
});
