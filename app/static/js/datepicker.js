/**
 * 日付入力フィールドの初期化
 */
document.addEventListener('DOMContentLoaded', function() {
  const dateInputs = document.querySelectorAll('.datepicker');
  
  dateInputs.forEach(function(input) {
    input.setAttribute('placeholder', 'YYYY-MM-DD');
    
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
      
      if (!value) return;
      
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
      
      input.setCustomValidity('');
    });
  });
});
