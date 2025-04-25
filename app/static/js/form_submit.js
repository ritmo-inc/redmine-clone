document.addEventListener('DOMContentLoaded', function() {
  console.log('Form submission handler loaded');
  
  const forms = document.querySelectorAll('form:not([data-no-auto-submit]):not(#login-form)');
  console.log('Found forms (excluding login form):', forms.length);
  
  const isLoginPage = window.location.pathname.includes('/login');
  console.log('Is login page:', isLoginPage);
  
  forms.forEach((form, index) => {
    if (form.id === 'login-form' || (isLoginPage && form.querySelector('input[name="password"]'))) {
      console.log('Skipping login form:', form.id);
      return;
    }
    
    console.log(`Form ${index} method before:`, form.getAttribute('method'));
    
    form.setAttribute('method', 'POST');
    
    if (!form.getAttribute('action')) {
      form.setAttribute('action', window.location.href);
    }
    
    console.log(`Form ${index} method after:`, form.getAttribute('method'));
    
    const inputs = form.querySelectorAll('input');
    inputs.forEach(input => {
      if (input.type === 'password' && !input.getAttribute('autocomplete')) {
        if (input.name === 'password_confirm') {
          input.setAttribute('autocomplete', 'new-password');
        } else {
          input.setAttribute('autocomplete', input.name === 'password' ? 'new-password' : 'current-password');
        }
      } else if (input.type === 'email' && !input.getAttribute('autocomplete')) {
        input.setAttribute('autocomplete', 'email');
      } else if (input.type === 'text' && input.name === 'name' && !input.getAttribute('autocomplete')) {
        input.setAttribute('autocomplete', 'username');
      }
    });
    
    form.addEventListener('submit', function(event) {
      console.log('Form submit event triggered for:', form.id);
      event.preventDefault();
      
      const formData = new FormData(form);
      console.log('Submitting form to:', form.getAttribute('action'));
      
      fetch(form.getAttribute('action') || window.location.href, {
        method: 'POST',
        body: formData,
        headers: {
          'X-Requested-With': 'XMLHttpRequest'
        }
      }).then(response => {
        console.log('Response received:', response.status, response.redirected ? 'redirected' : 'not redirected');
        if (response.redirected) {
          window.location = response.url;
        } else {
          return response.text().then(html => {
            document.open();
            document.write(html);
            document.close();
          });
        }
      }).catch(error => {
        console.error('Error:', error);
      });
    });
  });
});
