/**
 * 初心者向けユーザーフレンドリー機能
 *
 * 分かりやすく、実用的な機能を提供する軽量JavaScript
 */

class UserFriendlyFeatures {
    constructor() {
        this.initializeFeatures();
    }

    initializeFeatures() {
        // DOM読み込み完了後に実行
        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', () => {
                this.setupFeatures();
            });
        } else {
            this.setupFeatures();
        }
    }

    setupFeatures() {
        this.setupFormHelpers();
        this.setupAutoSave();
        this.setupConfirmDialogs();
        this.setupTooltips();
        this.setupCharacterCounters();
        this.setupFormValidation();
    }

    // フォームヘルパー機能
    setupFormHelpers() {
        // 必須フィールドに印を付ける
        const requiredFields = document.querySelectorAll('input[required], textarea[required], select[required]');
        requiredFields.forEach(field => {
            const label = document.querySelector(`label[for="${field.id}"]`);
            if (label && !label.querySelector('.required-mark')) {
                const mark = document.createElement('span');
                mark.className = 'required-mark text-danger';
                mark.textContent = ' *';
                mark.title = '必須項目です';
                label.appendChild(mark);
            }
        });

        // パスワード表示/非表示ボタン
        this.setupPasswordToggle();
    }

    setupPasswordToggle() {
        const passwordFields = document.querySelectorAll('input[type="password"]');
        passwordFields.forEach(field => {
            const wrapper = document.createElement('div');
            wrapper.className = 'input-group';

            field.parentNode.insertBefore(wrapper, field);
            wrapper.appendChild(field);

            const button = document.createElement('button');
            button.className = 'btn btn-outline-secondary';
            button.type = 'button';
            button.innerHTML = '<i class="fas fa-eye"></i>';
            button.title = 'パスワードを表示/非表示';

            const buttonWrapper = document.createElement('div');
            buttonWrapper.className = 'input-group-append';
            buttonWrapper.appendChild(button);
            wrapper.appendChild(buttonWrapper);

            button.addEventListener('click', () => {
                if (field.type === 'password') {
                    field.type = 'text';
                    button.innerHTML = '<i class="fas fa-eye-slash"></i>';
                } else {
                    field.type = 'password';
                    button.innerHTML = '<i class="fas fa-eye"></i>';
                }
            });
        });
    }

    // シンプルな自動保存機能
    setupAutoSave() {
        const forms = document.querySelectorAll('form[data-autosave]');
        forms.forEach(form => {
            const formId = form.getAttribute('data-autosave');

            // 既存の下書きを確認
            const savedData = localStorage.getItem(`draft_${formId}`);
            if (savedData) {
                this.showDraftNotification(form, savedData);
            }

            // 自動保存の設定
            let saveTimer;
            const inputs = form.querySelectorAll('input, textarea, select');

            inputs.forEach(input => {
                input.addEventListener('input', () => {
                    clearTimeout(saveTimer);
                    saveTimer = setTimeout(() => {
                        this.saveDraft(form, formId);
                    }, 2000); // 2秒後に保存
                });
            });
        });
    }

    saveDraft(form, formId) {
        const formData = new FormData(form);
        const data = {};

        for (let [key, value] of formData.entries()) {
            if (key !== 'csrf_token' && value.trim() !== '') {
                data[key] = value;
            }
        }

        if (Object.keys(data).length > 0) {
            localStorage.setItem(`draft_${formId}`, JSON.stringify({
                data: data,
                timestamp: new Date().toISOString()
            }));

            this.showSaveMessage('下書きを保存しました');
        }
    }

    showDraftNotification(form, savedData) {
        try {
            const draft = JSON.parse(savedData);
            const lastSaved = new Date(draft.timestamp);
            const now = new Date();
            const diffMinutes = Math.floor((now - lastSaved) / (1000 * 60));

            const message = `${diffMinutes}分前の下書きがあります。復元しますか？`;

            if (confirm(message)) {
                this.loadDraft(form, draft.data);
                this.showSaveMessage('下書きを復元しました');
            }
        } catch (e) {
            console.error('Draft loading error:', e);
        }
    }

    loadDraft(form, data) {
        Object.keys(data).forEach(key => {
            const field = form.querySelector(`[name="${key}"]`);
            if (field) {
                field.value = data[key];
            }
        });
    }

    showSaveMessage(message) {
        // 既存のメッセージを削除
        const existing = document.querySelector('.save-message');
        if (existing) {
            existing.remove();
        }

        const messageDiv = document.createElement('div');
        messageDiv.className = 'save-message alert alert-info position-fixed';
        messageDiv.style.cssText = 'top: 20px; right: 20px; z-index: 1050; opacity: 0.9;';
        messageDiv.textContent = message;

        document.body.appendChild(messageDiv);

        setTimeout(() => {
            messageDiv.remove();
        }, 3000);
    }

    // 確認ダイアログ
    setupConfirmDialogs() {
        const deleteButtons = document.querySelectorAll('[data-confirm]');
        deleteButtons.forEach(button => {
            button.addEventListener('click', (e) => {
                const message = button.getAttribute('data-confirm') ||
                    '本当に削除しますか？この操作は取り消せません。';

                if (!confirm(message)) {
                    e.preventDefault();
                    return false;
                }
            });
        });
    }

    // ツールチップ
    setupTooltips() {
        const tooltipElements = document.querySelectorAll('[data-tooltip]');
        tooltipElements.forEach(element => {
            element.title = element.getAttribute('data-tooltip');

            // シンプルなツールチップ表示
            element.addEventListener('mouseenter', (e) => {
                this.showTooltip(e.target);
            });

            element.addEventListener('mouseleave', (e) => {
                this.hideTooltip();
            });
        });
    }

    showTooltip(element) {
        const tooltip = document.createElement('div');
        tooltip.className = 'simple-tooltip';
        tooltip.style.cssText = `
            position: absolute;
            background: #333;
            color: white;
            padding: 5px 10px;
            border-radius: 4px;
            font-size: 12px;
            z-index: 1000;
            pointer-events: none;
        `;
        tooltip.textContent = element.title;

        document.body.appendChild(tooltip);

        // 位置調整
        const rect = element.getBoundingClientRect();
        tooltip.style.left = rect.left + 'px';
        tooltip.style.top = (rect.bottom + 5) + 'px';

        this.currentTooltip = tooltip;
    }

    hideTooltip() {
        if (this.currentTooltip) {
            this.currentTooltip.remove();
            this.currentTooltip = null;
        }
    }

    // 文字数カウンター
    setupCharacterCounters() {
        const textareas = document.querySelectorAll('textarea[maxlength]');
        textareas.forEach(textarea => {
            const maxLength = parseInt(textarea.getAttribute('maxlength'));

            const counter = document.createElement('div');
            counter.className = 'character-counter text-muted small';
            counter.style.textAlign = 'right';

            textarea.parentNode.appendChild(counter);

            const updateCounter = () => {
                const currentLength = textarea.value.length;
                counter.textContent = `${currentLength}/${maxLength}`;

                if (currentLength > maxLength * 0.9) {
                    counter.className = 'character-counter text-warning small';
                } else {
                    counter.className = 'character-counter text-muted small';
                }
            };

            textarea.addEventListener('input', updateCounter);
            updateCounter(); // 初期表示
        });
    }

    // シンプルなフォームバリデーション
    setupFormValidation() {
        const forms = document.querySelectorAll('form');
        forms.forEach(form => {
            form.addEventListener('submit', (e) => {
                if (!this.validateForm(form)) {
                    e.preventDefault();
                    return false;
                }
            });

            // リアルタイムバリデーション
            const inputs = form.querySelectorAll('input, textarea, select');
            inputs.forEach(input => {
                input.addEventListener('blur', () => {
                    this.validateField(input);
                });

                input.addEventListener('input', () => {
                    this.clearFieldError(input);
                });
            });
        });
    }

    validateForm(form) {
        let isValid = true;
        const inputs = form.querySelectorAll('input[required], textarea[required], select[required]');

        inputs.forEach(input => {
            if (!this.validateField(input)) {
                isValid = false;
            }
        });

        if (!isValid) {
            const firstError = form.querySelector('.is-invalid');
            if (firstError) {
                firstError.focus();
                firstError.scrollIntoView({ behavior: 'smooth', block: 'center' });
            }
        }

        return isValid;
    }

    validateField(field) {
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
            errorMessage = '正しいメールアドレスを入力してください';
        }

        // パスワードチェック
        if (field.type === 'password' && value && value.length < 6) {
            isValid = false;
            errorMessage = 'パスワードは6文字以上で入力してください';
        }

        this.setFieldValidation(field, isValid, errorMessage);
        return isValid;
    }

    setFieldValidation(field, isValid, errorMessage) {
        // 既存のエラーメッセージを削除
        this.clearFieldError(field);

        if (!isValid) {
            field.classList.add('is-invalid');

            const feedback = document.createElement('div');
            feedback.className = 'invalid-feedback';
            feedback.textContent = errorMessage;

            field.parentNode.appendChild(feedback);
        } else {
            field.classList.remove('is-invalid');
            field.classList.add('is-valid');
        }
    }

    clearFieldError(field) {
        field.classList.remove('is-invalid', 'is-valid');
        const feedback = field.parentNode.querySelector('.invalid-feedback');
        if (feedback) {
            feedback.remove();
        }
    }

    isValidEmail(email) {
        const pattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return pattern.test(email);
    }

    // ユーティリティ関数
    clearDraft(formId) {
        localStorage.removeItem(`draft_${formId}`);
        this.showSaveMessage('下書きを削除しました');
    }

    // フォーカス管理
    setupFocusManagement() {
        // Escキーでフォーカスを外す
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') {
                document.activeElement.blur();
            }
        });
    }
}

// DOM読み込み完了後に機能を初期化
document.addEventListener('DOMContentLoaded', () => {
    new UserFriendlyFeatures();
});

// 古いブラウザ対応のポリフィル
if (!Element.prototype.closest) {
    Element.prototype.closest = function(s) {
        var el = this;
        do {
            if (el.matches(s)) return el;
            el = el.parentElement || el.parentNode;
        } while (el !== null && el.nodeType === 1);
        return null;
    };
}
