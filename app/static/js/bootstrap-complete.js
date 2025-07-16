/**
 * Bootstrap完結版JavaScript
 * 初心者向けに最小限の機能のみ実装
 * すべてBootstrapの標準機能で完結
 */

// DOM読み込み完了後に初期化
document.addEventListener('DOMContentLoaded', function() {

    // 1. 基本的なフォームバリデーション（Bootstrap標準）
    setupBootstrapValidation();

    // 2. 確認ダイアログ
    setupConfirmDialogs();

    // 3. 自動非表示アラート
    setupAutoHideAlerts();

    // 4. 基本的なツールチップ（Bootstrap標準）
    setupBootstrapTooltips();

    // 5. 必須フィールドマーク
    setupRequiredFields();
});

/**
 * Bootstrap標準のフォームバリデーション
 */
function setupBootstrapValidation() {
    const forms = document.querySelectorAll('.needs-validation');

    forms.forEach(function(form) {
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        });
    });
}

/**
 * 確認ダイアログ（シンプルなconfirm）
 */
function setupConfirmDialogs() {
    const deleteButtons = document.querySelectorAll('[data-confirm]');

    deleteButtons.forEach(function(button) {
        button.addEventListener('click', function(e) {
            const message = button.getAttribute('data-confirm') ||
                          '本当に削除しますか？この操作は取り消せません。';

            if (!confirm(message)) {
                e.preventDefault();
                return false;
            }
        });
    });
}

/**
 * アラートの自動非表示
 */
function setupAutoHideAlerts() {
    const alerts = document.querySelectorAll('.alert:not(.alert-permanent)');

    alerts.forEach(function(alert) {
        setTimeout(function() {
            if (alert && alert.parentNode) {
                const bsAlert = new bootstrap.Alert(alert);
                bsAlert.close();
            }
        }, 5000); // 5秒後に自動非表示
    });
}

/**
 * Bootstrap標準ツールチップ
 */
function setupBootstrapTooltips() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    const tooltipList = tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

/**
 * 必須フィールドに*マークを追加
 */
function setupRequiredFields() {
    const requiredFields = document.querySelectorAll('input[required], textarea[required], select[required]');

    requiredFields.forEach(function(field) {
        const label = document.querySelector('label[for="' + field.id + '"]');

        if (label && !label.querySelector('.text-danger')) {
            const mark = document.createElement('span');
            mark.className = 'text-danger';
            mark.textContent = ' *';
            mark.title = '必須項目です';
            label.appendChild(mark);
        }
    });
}

/**
 * パスワード表示/非表示トグル（Bootstrap標準）
 */
function addPasswordToggle(passwordFieldId) {
    const passwordField = document.getElementById(passwordFieldId);
    const toggleButton = document.querySelector('[data-password-toggle="' + passwordFieldId + '"]');

    if (passwordField && toggleButton) {
        toggleButton.addEventListener('click', function() {
            if (passwordField.type === 'password') {
                passwordField.type = 'text';
                toggleButton.innerHTML = '<i class="fas fa-eye-slash"></i>';
            } else {
                passwordField.type = 'password';
                toggleButton.innerHTML = '<i class="fas fa-eye"></i>';
            }
        });
    }
}
