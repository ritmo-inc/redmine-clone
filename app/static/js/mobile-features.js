/**
 * Bootstrap完結版モバイル対応JavaScript
 * Bootstrap標準機能を最大活用し、最小限のカスタム機能のみ実装
 */

class BootstrapMobileFeatures {
    constructor() {
        this.isTouch = 'ontouchstart' in window;
        this.startX = 0;
        this.startY = 0;
        this.swipeThreshold = 50;
        
        this.init();
    }

    init() {
        // モバイルデバイスの場合のみ初期化
        if (this.isTouch || window.innerWidth <= 768) {
            this.setupBootstrapMobile();
            this.setupSimpleSwipe();
            this.setupBootstrapToasts();
            document.body.classList.add('mobile-device');
        }
    }

    /**
     * Bootstrap標準機能でモバイル対応
     */
    setupBootstrapMobile() {
        // Bootstrap標準のレスポンシブ表示切り替え
        this.setupViewToggle();
        
        // Bootstrap Tooltipの初期化（タッチデバイス用調整）
        const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
        tooltipTriggerList.map(function (tooltipTriggerEl) {
            return new bootstrap.Tooltip(tooltipTriggerEl, {
                trigger: 'click' // モバイルではタップで表示
            });
        });
    }

    /**
     * シンプルなスワイプ機能（最小限の実装）
     */
    setupSimpleSwipe() {
        document.addEventListener('touchstart', (e) => {
            this.startX = e.touches[0].clientX;
            this.startY = e.touches[0].clientY;
        }, { passive: true });

        document.addEventListener('touchend', (e) => {
            if (!this.startX || !this.startY) return;

            const endX = e.changedTouches[0].clientX;
            const deltaX = endX - this.startX;
            
            // 右スワイプでタスク完了切り替え（シンプル版）
            const taskItem = e.target.closest('.task-item');
            if (taskItem && deltaX > this.swipeThreshold) {
                this.toggleTaskStatus(taskItem);
            }

            this.startX = 0;
            this.startY = 0;
        }, { passive: true });
    }

    /**
     * Bootstrap Toastを使った通知
     */
    setupBootstrapToasts() {
        // 既存のBootstrap Toast機能を活用
        this.showNotification = function(message, type = 'primary') {
            // Bootstrap標準のToast HTML を動的作成
            const toastHTML = `
                <div class="toast align-items-center text-white bg-${type} border-0 position-fixed bottom-0 end-0 m-3" 
                     role="alert" aria-live="assertive" aria-atomic="true" data-bs-delay="3000">
                    <div class="d-flex">
                        <div class="toast-body">${message}</div>
                        <button type="button" class="btn-close btn-close-white me-2 m-auto" 
                                data-bs-dismiss="toast" aria-label="Close"></button>
                    </div>
                </div>
            `;
            
            document.body.insertAdjacentHTML('beforeend', toastHTML);
            const toastElement = document.querySelector('.toast:last-child');
            const toast = new bootstrap.Toast(toastElement);
            toast.show();
            
            // 表示後に要素を削除
            toastElement.addEventListener('hidden.bs.toast', () => {
                toastElement.remove();
            });
        };
    }

    /**
     * Bootstrap標準のレスポンシブ表示切り替え
     */
    setupViewToggle() {
        // localStorage でユーザー設定を保存（Bootstrap標準機能の活用）
        const savedView = localStorage.getItem('taskViewType') || 'table';
        
        // 初期表示設定
        if (window.innerWidth <= 768 && savedView !== 'card') {
            this.switchToCardView();
        }
    }

    /**
     * カード表示への切り替え（Bootstrap Grid システム活用）
     */
    switchToCardView() {
        localStorage.setItem('taskViewType', 'card');
        
        // Bootstrap クラスを使った表示切り替え
        const tableView = document.getElementById('table-view');
        const cardView = document.getElementById('card-view');
        
        if (tableView && cardView) {
            tableView.classList.add('d-none');
            cardView.classList.remove('d-none');
        }
    }

    /**
     * シンプルなタスクステータス切り替え
     */
    async toggleTaskStatus(taskItem) {
        const taskId = taskItem.dataset.taskId;
        if (!taskId) return;

        try {
            const response = await fetch(`/tasks/${taskId}/toggle-complete`, {
                method: 'POST',
                headers: {
                    'X-CSRFToken': document.querySelector('meta[name="csrf-token"]').content
                }
            });

            if (response.ok) {
                // Bootstrap アニメーション効果
                taskItem.classList.add('animate__animated', 'animate__fadeOut');
                
                this.showNotification('タスクを更新しました', 'success');
                
                // 1秒後にページリロード（シンプルな更新方法）
                setTimeout(() => {
                    window.location.reload();
                }, 1000);
            }
        } catch (error) {
            this.showNotification('更新に失敗しました', 'danger');
        }
    }
}

/**
 * Bootstrap標準の表示切り替え機能
 */
window.switchView = function(viewType) {
    const tableView = document.getElementById('table-view');
    const cardView = document.getElementById('card-view');
    const tableBtn = document.getElementById('table-view-btn');
    const cardBtn = document.getElementById('card-view-btn');

    if (viewType === 'card') {
        // Bootstrap クラスによる表示切り替え
        tableView?.classList.add('d-none');
        cardView?.classList.remove('d-none');
        tableBtn?.classList.remove('active');
        cardBtn?.classList.add('active');
        localStorage.setItem('taskViewType', 'card');
    } else {
        tableView?.classList.remove('d-none');
        cardView?.classList.add('d-none');
        tableBtn?.classList.add('active');
        cardBtn?.classList.remove('active');
        localStorage.setItem('taskViewType', 'table');
    }
};

// DOMContentLoaded で初期化
document.addEventListener('DOMContentLoaded', () => {
    new BootstrapMobileFeatures();
    
    // 保存された表示形式を復元
    const savedViewType = localStorage.getItem('taskViewType');
    if (savedViewType) {
        switchView(savedViewType);
    }
});

// シンプルなタスク削除機能（Bootstrap Modal活用）
window.deleteTask = function(taskId) {
    // Bootstrap Modal を使った確認ダイアログ
    const confirmed = confirm('本当にこのタスクを削除しますか？');
    if (confirmed) {
        fetch(`/tasks/${taskId}/delete`, {
            method: 'POST',
            headers: {
                'X-CSRFToken': document.querySelector('meta[name="csrf-token"]').content
            }
        }).then(response => {
            if (response.ok) {
                window.location.reload();
            }
        });
    }
};