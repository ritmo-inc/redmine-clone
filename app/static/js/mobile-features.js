/**
 * モバイル対応機能
 * スワイプジェスチャー、プルリフレッシュ、タッチ操作の最適化
 */

class MobileFeatures {
    constructor() {
        this.isTouch = 'ontouchstart' in window;
        this.startY = 0;
        this.startX = 0;
        this.pullThreshold = 80;
        this.swipeThreshold = 50;
        this.isRefreshing = false;
        
        this.init();
    }

    init() {
        if (!this.isTouch) return;
        
        this.setupPullToRefresh();
        this.setupSwipeGestures();
        this.setupMobileOptimizations();
        this.createPullRefreshIndicator();
    }

    /**
     * プルリフレッシュ機能のセットアップ
     */
    setupPullToRefresh() {
        let startY = 0;
        let currentY = 0;
        let isPulling = false;
        
        document.addEventListener('touchstart', (e) => {
            if (window.scrollY === 0) {
                startY = e.touches[0].clientY;
                isPulling = true;
            }
        }, { passive: true });

        document.addEventListener('touchmove', (e) => {
            if (!isPulling) return;
            
            currentY = e.touches[0].clientY;
            const pullDistance = currentY - startY;
            
            if (pullDistance > 0 && pullDistance < this.pullThreshold * 2) {
                const indicator = document.getElementById('pullRefreshIndicator');
                if (indicator) {
                    indicator.style.transform = `translateY(${Math.min(pullDistance, this.pullThreshold)}px)`;
                    indicator.style.opacity = Math.min(pullDistance / this.pullThreshold, 1);
                    
                    if (pullDistance > this.pullThreshold) {
                        indicator.classList.add('ready');
                    } else {
                        indicator.classList.remove('ready');
                    }
                }
            }
        }, { passive: true });

        document.addEventListener('touchend', (e) => {
            if (!isPulling) return;
            
            const pullDistance = currentY - startY;
            const indicator = document.getElementById('pullRefreshIndicator');
            
            if (pullDistance > this.pullThreshold) {
                this.performRefresh();
            } else if (indicator) {
                indicator.style.transform = 'translateY(-100%)';
                indicator.style.opacity = '0';
                indicator.classList.remove('ready');
            }
            
            isPulling = false;
        }, { passive: true });
    }

    /**
     * スワイプジェスチャーのセットアップ
     */
    setupSwipeGestures() {
        document.addEventListener('touchstart', (e) => {
            this.startX = e.touches[0].clientX;
            this.startY = e.touches[0].clientY;
        }, { passive: true });

        document.addEventListener('touchend', (e) => {
            if (!this.startX || !this.startY) return;

            const endX = e.changedTouches[0].clientX;
            const endY = e.changedTouches[0].clientY;
            
            const deltaX = endX - this.startX;
            const deltaY = endY - this.startY;
            
            // 縦方向のスワイプが大きい場合は横スワイプを無効化
            if (Math.abs(deltaY) > Math.abs(deltaX)) return;
            
            // タスクアイテムのスワイプ処理
            const taskItem = e.target.closest('.task-item');
            if (taskItem && Math.abs(deltaX) > this.swipeThreshold) {
                this.handleTaskSwipe(taskItem, deltaX);
            }

            this.startX = 0;
            this.startY = 0;
        }, { passive: true });
    }

    /**
     * タスクアイテムのスワイプ処理
     */
    handleTaskSwipe(taskItem, deltaX) {
        const taskId = taskItem.dataset.taskId;
        if (!taskId) return;

        // 右スワイプ：完了切り替え
        if (deltaX > 0) {
            this.toggleTaskComplete(taskId, taskItem);
        }
        // 左スワイプ：クイックアクションメニュー表示
        else {
            this.showQuickActions(taskItem);
        }
    }

    /**
     * タスクの完了状態切り替え
     */
    async toggleTaskComplete(taskId, taskItem) {
        try {
            const response = await fetch(`/task/${taskId}/toggle-complete`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': document.querySelector('meta[name="csrf-token"]').content
                }
            });

            if (response.ok) {
                const result = await response.json();
                this.showNotification('タスクを更新しました', 'success');
                
                // UIの更新
                const statusBadge = taskItem.querySelector('.task-status');
                if (statusBadge) {
                    statusBadge.textContent = result.status;
                    statusBadge.className = `badge task-status ${result.status === '完了' ? 'bg-success' : 'bg-warning'}`;
                }
                
                // スワイプアニメーション
                taskItem.style.transform = 'translateX(100px)';
                setTimeout(() => {
                    taskItem.style.transform = '';
                }, 300);
            }
        } catch (error) {
            console.error('タスク更新エラー:', error);
            this.showNotification('更新に失敗しました', 'error');
        }
    }

    /**
     * クイックアクションメニューの表示
     */
    showQuickActions(taskItem) {
        // 既存のクイックアクションを削除
        const existingActions = document.querySelector('.quick-actions');
        if (existingActions) {
            existingActions.remove();
        }

        const quickActions = document.createElement('div');
        quickActions.className = 'quick-actions';
        quickActions.innerHTML = `
            <button class="btn btn-sm btn-primary" onclick="location.href='/task/${taskItem.dataset.taskId}'">
                <i class="fas fa-edit"></i> 編集
            </button>
            <button class="btn btn-sm btn-danger" onclick="deleteTask(${taskItem.dataset.taskId})">
                <i class="fas fa-trash"></i> 削除
            </button>
        `;

        taskItem.appendChild(quickActions);

        // アニメーション
        setTimeout(() => {
            quickActions.classList.add('show');
        }, 10);

        // 3秒後に自動で消去
        setTimeout(() => {
            if (quickActions.parentNode) {
                quickActions.classList.remove('show');
                setTimeout(() => {
                    if (quickActions.parentNode) {
                        quickActions.remove();
                    }
                }, 300);
            }
        }, 3000);
    }

    /**
     * モバイル最適化の設定
     */
    setupMobileOptimizations() {
        // タッチによるホバー効果の調整
        document.addEventListener('touchstart', (e) => {
            const target = e.target.closest('.btn, .card, .list-group-item');
            if (target) {
                target.classList.add('touch-active');
            }
        });

        document.addEventListener('touchend', (e) => {
            setTimeout(() => {
                document.querySelectorAll('.touch-active').forEach(el => {
                    el.classList.remove('touch-active');
                });
            }, 150);
        });

        // フォーム要素のズーム無効化
        const inputs = document.querySelectorAll('input, select, textarea');
        inputs.forEach(input => {
            input.addEventListener('focus', () => {
                const viewport = document.querySelector('meta[name="viewport"]');
                if (viewport) {
                    viewport.content = 'width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no';
                }
            });

            input.addEventListener('blur', () => {
                const viewport = document.querySelector('meta[name="viewport"]');
                if (viewport) {
                    viewport.content = 'width=device-width, initial-scale=1.0, user-scalable=yes';
                }
            });
        });
    }

    /**
     * プルリフレッシュインジケーターの作成
     */
    createPullRefreshIndicator() {
        const indicator = document.createElement('div');
        indicator.id = 'pullRefreshIndicator';
        indicator.className = 'pull-refresh-indicator';
        indicator.innerHTML = `
            <div class="spinner">
                <i class="fas fa-sync-alt"></i>
            </div>
            <span class="text">下に引いて更新</span>
        `;
        document.body.insertBefore(indicator, document.body.firstChild);
    }

    /**
     * リフレッシュの実行
     */
    async performRefresh() {
        if (this.isRefreshing) return;
        
        this.isRefreshing = true;
        const indicator = document.getElementById('pullRefreshIndicator');
        
        if (indicator) {
            indicator.classList.add('refreshing');
            indicator.querySelector('.text').textContent = '更新中...';
        }

        try {
            // 現在のページをリロード
            await new Promise(resolve => setTimeout(resolve, 1000)); // 視覚的な効果のため
            window.location.reload();
        } catch (error) {
            console.error('リフレッシュエラー:', error);
        } finally {
            this.isRefreshing = false;
            if (indicator) {
                indicator.classList.remove('refreshing', 'ready');
                indicator.style.transform = 'translateY(-100%)';
                indicator.style.opacity = '0';
            }
        }
    }

    /**
     * 通知表示
     */
    showNotification(message, type = 'info') {
        // 既存の通知システムを使用
        if (typeof showNotification === 'function') {
            showNotification('モバイル操作', message, type);
        } else {
            // フォールバック
            const toast = document.createElement('div');
            toast.className = `alert alert-${type === 'error' ? 'danger' : type} mobile-toast`;
            toast.textContent = message;
            document.body.appendChild(toast);
            
            setTimeout(() => {
                toast.classList.add('show');
            }, 100);
            
            setTimeout(() => {
                toast.remove();
            }, 3000);
        }
    }
}

// デバイス検出とモバイル機能の初期化
document.addEventListener('DOMContentLoaded', () => {
    // モバイルデバイスの場合のみ初期化
    const userAgent = navigator.userAgent || navigator.vendor || window.opera;
    const isMobile = /android|iphone|ipad|ipod|blackberry|iemobile|opera mini/i.test(userAgent);
    
    if (isMobile || window.innerWidth <= 768) {
        new MobileFeatures();
        document.body.classList.add('mobile-device');
    }
});

// グローバル関数として公開
window.deleteTask = function(taskId) {
    if (confirm('本当にこのタスクを削除しますか？')) {
        fetch(`/task/${taskId}/delete`, {
            method: 'POST',
            headers: {
                'X-CSRFToken': document.querySelector('meta[name="csrf-token"]').content
            }
        }).then(response => {
            if (response.ok) {
                location.reload();
            }
        });
    }
};
