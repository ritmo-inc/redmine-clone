// モバイル対応JavaScript

class MobileEnhancements {
    constructor() {
        this.init();
    }

    init() {
        this.setupTouchEnhancements();
        this.setupSwipeGestures();
        this.setupResponsiveTable();
        this.setupMobileNavigation();
        this.setupFormValidation();
    }

    // タッチエンハンスメント
    setupTouchEnhancements() {
        if (!this.isMobile()) return;

        // タッチフィードバックの追加
        document.addEventListener('touchstart', this.addTouchFeedback.bind(this));
        document.addEventListener('touchend', this.removeTouchFeedback.bind(this));
        
        // ダブルタップズーム防止（必要な場合のみ）
        let lastTouchEnd = 0;
        document.addEventListener('touchend', function(event) {
            const now = (new Date()).getTime();
            if (now - lastTouchEnd <= 300) {
                event.preventDefault();
            }
            lastTouchEnd = now;
        }, false);
    }

    addTouchFeedback(event) {
        const element = event.target.closest('.btn, .list-group-item, .card');
        if (element) {
            element.style.backgroundColor = '#e9ecef';
            element.style.transform = 'scale(0.98)';
        }
    }

    removeTouchFeedback(event) {
        const element = event.target.closest('.btn, .list-group-item, .card');
        if (element) {
            setTimeout(() => {
                element.style.backgroundColor = '';
                element.style.transform = '';
            }, 150);
        }
    }

    // スワイプジェスチャー
    setupSwipeGestures() {
        if (!this.isMobile()) return;

        let startX, startY, distX, distY;
        const threshold = 100; // スワイプの最小距離

        document.addEventListener('touchstart', (e) => {
            const touch = e.touches[0];
            startX = touch.clientX;
            startY = touch.clientY;
        });

        document.addEventListener('touchmove', (e) => {
            if (!startX || !startY) return;

            const touch = e.touches[0];
            distX = touch.clientX - startX;
            distY = touch.clientY - startY;
        });

        document.addEventListener('touchend', (e) => {
            if (!startX || !startY) return;

            if (Math.abs(distX) > Math.abs(distY) && Math.abs(distX) > threshold) {
                if (distX > 0) {
                    this.handleSwipeRight();
                } else {
                    this.handleSwipeLeft();
                }
            }

            startX = startY = distX = distY = 0;
        });
    }

    handleSwipeRight() {
        // 右スワイプ: 戻る操作など
        const backButton = document.querySelector('.btn-back');
        if (backButton) {
            backButton.click();
        }
    }

    handleSwipeLeft() {
        // 左スワイプ: 次へ操作など
        const nextButton = document.querySelector('.btn-next');
        if (nextButton) {
            nextButton.click();
        }
    }

    // レスポンシブテーブル
    setupResponsiveTable() {
        const tables = document.querySelectorAll('.table');
        tables.forEach(table => {
            if (this.isMobile()) {
                this.makeTableResponsive(table);
            }
        });
    }

    makeTableResponsive(table) {
        const headers = Array.from(table.querySelectorAll('th'));
        const rows = Array.from(table.querySelectorAll('tbody tr'));

        rows.forEach(row => {
            const cells = Array.from(row.querySelectorAll('td'));
            cells.forEach((cell, index) => {
                if (headers[index]) {
                    const headerText = headers[index].textContent.trim();
                    cell.setAttribute('data-label', headerText);
                }
            });
        });

        table.classList.add('table-mobile');
    }

    // モバイルナビゲーション
    setupMobileNavigation() {
        const navbarToggler = document.querySelector('.navbar-toggler');
        const navbarCollapse = document.querySelector('.navbar-collapse');

        if (navbarToggler && navbarCollapse) {
            // ナビゲーション外をタップした時に閉じる
            document.addEventListener('click', (e) => {
                if (!navbarCollapse.contains(e.target) && 
                    !navbarToggler.contains(e.target) &&
                    navbarCollapse.classList.contains('show')) {
                    navbarToggler.click();
                }
            });
        }
    }

    // フォームバリデーション強化
    setupFormValidation() {
        const forms = document.querySelectorAll('form');
        forms.forEach(form => {
            form.addEventListener('submit', this.validateForm.bind(this));
            
            // リアルタイムバリデーション
            const inputs = form.querySelectorAll('input, textarea, select');
            inputs.forEach(input => {
                input.addEventListener('blur', this.validateField.bind(this));
                input.addEventListener('input', this.clearFieldError.bind(this));
            });
        });
    }

    validateForm(event) {
        const form = event.target;
        let hasErrors = false;

        const inputs = form.querySelectorAll('input[required], textarea[required], select[required]');
        inputs.forEach(input => {
            if (!this.validateField({ target: input })) {
                hasErrors = true;
            }
        });

        if (hasErrors) {
            event.preventDefault();
            this.showFormErrors(form);
        }
    }

    validateField(event) {
        const field = event.target;
        const value = field.value.trim();
        let isValid = true;
        let errorMessage = '';

        // 必須チェック
        if (field.hasAttribute('required') && !value) {
            isValid = false;
            errorMessage = 'この項目は必須です';
        }

        // メールチェック
        if (field.type === 'email' && value && !this.isValidEmail(value)) {
            isValid = false;
            errorMessage = '有効なメールアドレスを入力してください';
        }

        // パスワードチェック
        if (field.type === 'password' && value && value.length < 6) {
            isValid = false;
            errorMessage = 'パスワードは6文字以上で入力してください';
        }

        this.setFieldValidation(field, isValid, errorMessage);
        return isValid;
    }

    clearFieldError(event) {
        const field = event.target;
        field.classList.remove('is-invalid');
        const feedback = field.parentNode.querySelector('.invalid-feedback');
        if (feedback) {
            feedback.remove();
        }
    }

    setFieldValidation(field, isValid, errorMessage) {
        // 既存のエラーメッセージを削除
        this.clearFieldError({ target: field });

        if (!isValid) {
            field.classList.add('is-invalid');
            
            const feedback = document.createElement('div');
            feedback.className = 'invalid-feedback';
            feedback.textContent = errorMessage;
            
            field.parentNode.appendChild(feedback);
        } else {
            field.classList.add('is-valid');
        }
    }

    showFormErrors(form) {
        const firstError = form.querySelector('.is-invalid');
        if (firstError) {
            firstError.focus();
            firstError.scrollIntoView({ behavior: 'smooth', block: 'center' });
        }
    }

    // ヘルパーメソッド
    isMobile() {
        return window.innerWidth <= 768;
    }

    isValidEmail(email) {
        return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
    }
}

// ページ読み込み完了後に初期化
document.addEventListener('DOMContentLoaded', () => {
    new MobileEnhancements();
});

// リサイズ対応
window.addEventListener('resize', () => {
    // リサイズ後の処理があれば追加
});
