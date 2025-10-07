/**
 * 汎用テーブルフィルター機能
 * 各ページで再利用可能な絞り込み機能を提供
 */

class TableFilter {
    constructor(tableId, options = {}) {
        this.tableId = tableId;
        this.table = document.getElementById(tableId);
        this.options = {
            storageKey: options.storageKey || `tableFilter_${tableId}`,
            enableSearch: options.enableSearch !== false,
            enableCounters: options.enableCounters !== false,
            enableHeaderFilters: options.enableHeaderFilters !== false,
            filters: options.filters || {},
            ...options
        };

        this.currentFilters = {};
        this.columnData = {};
        this.activeDropdowns = [];
        this.sortState = { column: null, direction: 'asc' };
        this.init();
    }

    init() {
        if (!this.table) {
            console.warn(`Table with ID "${this.tableId}" not found`);
            return;
        }

        this.setupFilters();
        if (this.options.enableHeaderFilters) {
            this.setupHeaderFilters();
        }
        this.setupSorting();
        this.loadFilterState();
        this.bindEvents();
        this.applyFilters();
    }

    setupFilters() {
        // 検索フィールドの設定
        if (this.options.enableSearch) {
            this.searchInput = document.querySelector(`[data-table-search="${this.tableId}"]`);
            if (this.searchInput) {
                this.currentFilters.search = '';
            }
        }

        // 各フィルターの初期化
        Object.keys(this.options.filters).forEach(filterKey => {
            const filterConfig = this.options.filters[filterKey];
            const filterElement = document.querySelector(`[data-table-filter="${filterKey}"]`);

            if (filterElement) {
                this.currentFilters[filterKey] = filterConfig.default || '';
            }
        });
    }

    bindEvents() {
        // 検索フィールドのイベント
        if (this.searchInput) {
            this.searchInput.addEventListener('input', (e) => {
                this.currentFilters.search = e.target.value.toLowerCase();
                this.applyFilters();
            });
        }

        // フィルターボタンのイベント
        document.addEventListener('click', (e) => {
            if (e.target.matches(`[data-filter-table="${this.tableId}"]`)) {
                e.preventDefault();
                const filterType = e.target.getAttribute('data-filter-type');
                const filterValue = e.target.getAttribute('data-filter-value');

                if (filterType && filterValue !== null) {
                    this.setFilter(filterType, filterValue);
                }
            }
        });

        // セレクトボックスのイベント
        Object.keys(this.options.filters).forEach(filterKey => {
            const filterElement = document.querySelector(`[data-table-filter="${filterKey}"]`);
            if (filterElement && filterElement.tagName === 'SELECT') {
                filterElement.addEventListener('change', (e) => {
                    this.currentFilters[filterKey] = e.target.value;
                    this.applyFilters();
                });
            }
        });
    }

    setFilter(filterType, filterValue) {
        // トグル機能：同じフィルターを再度クリックした場合はクリア
        if (this.currentFilters[filterType] === filterValue) {
            this.currentFilters[filterType] = '';
        } else {
            this.currentFilters[filterType] = filterValue;
        }

        this.applyFilters();
        this.updateFilterButtons();
    }

    applyFilters() {
        const rows = this.table.querySelectorAll('tbody tr');
        let visibleCount = 0;
        const counters = {};

        rows.forEach(row => {
            let isVisible = true;

            // 各フィルターをチェック
            Object.keys(this.currentFilters).forEach(filterKey => {
                const filterValue = this.currentFilters[filterKey];
                if (!filterValue) return;

                if (filterKey === 'search') {
                    // 検索フィルター
                    const searchText = row.textContent.toLowerCase();
                    if (!searchText.includes(filterValue)) {
                        isVisible = false;
                    }
                } else {
                    // データ属性フィルターまたはヘッダーフィルター
                    const rowValue = row.getAttribute(`data-${filterKey}`);

                    if (rowValue !== null) {
                        // data属性が存在する場合
                        if (Array.isArray(filterValue)) {
                            // 複数選択フィルター
                            if (!filterValue.includes(rowValue)) {
                                isVisible = false;
                            }
                        } else {
                            // 単一選択フィルター
                            if (rowValue !== filterValue) {
                                isVisible = false;
                            }
                        }
                    } else {
                        // data属性がない場合、セルの内容で比較（ヘッダーフィルター用）
                        const headerRow = this.table.querySelector('thead tr');
                        if (headerRow) {
                            const headers = Array.from(headerRow.querySelectorAll('th'));
                            const columnIndex = headers.findIndex(header => {
                                const columnName = this.getColumnName(header);
                                return columnName && columnName.toLowerCase() === filterKey;
                            });

                            if (columnIndex !== -1) {
                                const cells = row.querySelectorAll('td');
                                if (cells[columnIndex]) {
                                    const cellText = cells[columnIndex].textContent.trim();
                                    if (Array.isArray(filterValue)) {
                                        // 複数選択フィルター
                                        if (!filterValue.includes(cellText)) {
                                            isVisible = false;
                                        }
                                    } else {
                                        // 単一選択フィルター
                                        if (cellText !== filterValue) {
                                            isVisible = false;
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            });

            // 行の表示/非表示を設定
            row.style.display = isVisible ? '' : 'none';

            if (isVisible) {
                visibleCount++;
            }

            // カウンター用データ収集
            if (this.options.enableCounters) {
                Object.keys(this.options.filters).forEach(filterKey => {
                    const filterConfig = this.options.filters[filterKey];
                    if (filterConfig.countable) {
                        const value = row.getAttribute(`data-${filterKey}`) || 'unknown';
                        counters[filterKey] = counters[filterKey] || {};
                        counters[filterKey][value] = (counters[filterKey][value] || 0) + (isVisible ? 1 : 0);
                    }
                });
            }
        });

        // カウンター更新
        this.updateCounters(counters);

        // 結果数の表示更新
        this.updateResultCount(visibleCount, rows.length);

        // ヘッダーフィルターアイコン更新
        if (this.options.enableHeaderFilters) {
            this.updateHeaderFilterIcons();
        }

        // フィルター状態を保存
        this.saveFilterState();
    }

    updateFilterButtons() {
        Object.keys(this.currentFilters).forEach(filterType => {
            const activeValue = this.currentFilters[filterType];
            const buttons = document.querySelectorAll(`[data-filter-table="${this.tableId}"][data-filter-type="${filterType}"]`);

            buttons.forEach(button => {
                const buttonValue = button.getAttribute('data-filter-value');
                if (buttonValue === activeValue && activeValue !== '') {
                    button.classList.add('active', 'btn-primary');
                    button.classList.remove('btn-outline-primary');
                } else {
                    button.classList.remove('active', 'btn-primary');
                    button.classList.add('btn-outline-primary');
                }
            });
        });
    }

    updateCounters(counters) {
        if (!this.options.enableCounters) return;

        Object.keys(counters).forEach(filterKey => {
            Object.keys(counters[filterKey]).forEach(value => {
                const countElement = document.querySelector(`[data-count="${filterKey}-${value}"]`);
                if (countElement) {
                    countElement.textContent = counters[filterKey][value];
                }
            });
        });
    }

    updateResultCount(visible, total) {
        const resultElement = document.querySelector(`[data-result-count="${this.tableId}"]`);
        if (resultElement) {
            resultElement.textContent = `${visible}件 / ${total}件`;
        }
    }

    clearAllFilters() {
        Object.keys(this.currentFilters).forEach(key => {
            this.currentFilters[key] = '';
        });

        // UIをリセット
        if (this.searchInput) {
            this.searchInput.value = '';
        }

        document.querySelectorAll(`[data-table-filter]`).forEach(element => {
            if (element.tagName === 'SELECT') {
                element.value = '';
            }
        });

        this.applyFilters();
        this.updateFilterButtons();
    }

    saveFilterState() {
        if (this.options.storageKey) {
            localStorage.setItem(this.options.storageKey, JSON.stringify(this.currentFilters));
        }
    }

    loadFilterState() {
        if (!this.options.storageKey) return;

        try {
            const saved = localStorage.getItem(this.options.storageKey);
            if (saved) {
                const savedFilters = JSON.parse(saved);

                // UIを復元
                Object.keys(savedFilters).forEach(key => {
                    const value = savedFilters[key];
                    this.currentFilters[key] = value;

                    if (key === 'search' && this.searchInput) {
                        this.searchInput.value = value;
                    } else {
                        const filterElement = document.querySelector(`[data-table-filter="${key}"]`);
                        if (filterElement && filterElement.tagName === 'SELECT') {
                            filterElement.value = value;
                        }
                    }
                });

                this.updateFilterButtons();
            }
        } catch (e) {
            console.warn('Failed to load filter state:', e);
        }
    }

    setupHeaderFilters() {
        const headerRow = this.table.querySelector('thead tr');
        if (!headerRow) return;

        const headers = headerRow.querySelectorAll('th');
        headers.forEach((header, index) => {
            const columnName = this.getColumnName(header, index);
            if (columnName && this.shouldAddFilter(columnName)) {
                this.addHeaderFilter(header, columnName, index);
                this.collectColumnData(columnName, index);
            }
        });
    }

    getColumnName(header, index) {
        // data-filter-column属性があればそれを使用、なければテキストから推測
        const dataColumn = header.getAttribute('data-filter-column');
        if (dataColumn) return dataColumn;

        const headerText = header.textContent.trim();
        // 操作列やアクション列は除外
        const skipColumns = ['操作', 'アクション', 'Action', 'Actions'];
        if (skipColumns.includes(headerText)) return null;

        return headerText;
    }

    shouldAddFilter(columnName) {
        // フィルターを追加しない列を指定
        const noFilterColumns = ['操作', 'アクション', 'Action', 'Actions'];
        return !noFilterColumns.includes(columnName);
    }

    addHeaderFilter(header, columnName, columnIndex) {
        // 既存のフィルターアイコンがあるかチェック
        if (header.querySelector('.filter-icon')) return;

        // ヘッダーコンテナを作成
        const headerContainer = document.createElement('div');
        headerContainer.className = 'd-flex align-items-center justify-content-between w-100';
        headerContainer.style.cursor = 'pointer';

        // 元のテキストを移動
        const originalText = header.innerHTML;
        header.innerHTML = '';

        const textSpan = document.createElement('span');
        textSpan.innerHTML = originalText;
        headerContainer.appendChild(textSpan);

        // アイコンコンテナ
        const iconsContainer = document.createElement('span');
        iconsContainer.className = 'd-flex align-items-center ms-2';

        // ソートインジケーター
        const sortIcon = document.createElement('span');
        sortIcon.className = 'sort-icon';
        sortIcon.innerHTML = '<i class="bi bi-arrow-down-up" style="font-size: 12px; color: #6c757d;"></i>';
        sortIcon.setAttribute('data-column', columnName);
        sortIcon.setAttribute('data-column-index', columnIndex);
        iconsContainer.appendChild(sortIcon);

        // フィルターアイコンを作成
        const filterIcon = document.createElement('span');
        filterIcon.className = 'filter-icon ms-1';
        filterIcon.innerHTML = '<i class="bi bi-funnel" style="font-size: 12px; cursor: pointer; color: #6c757d;"></i>';
        filterIcon.setAttribute('data-column', columnName);
        filterIcon.setAttribute('data-column-index', columnIndex);
        iconsContainer.appendChild(filterIcon);

        headerContainer.appendChild(iconsContainer);
        header.appendChild(headerContainer);

        // ヘッダー全体にソートのクリックイベントを追加
        header.addEventListener('click', (e) => {
            if (!e.target.closest('.filter-icon')) {
                this.sortTable(columnName, columnIndex);
            }
        });

        // フィルターアイコンのクリックイベント
        filterIcon.addEventListener('click', (e) => {
            e.stopPropagation();
            this.toggleFilterDropdown(filterIcon, columnName, columnIndex);
        });
    }

    collectColumnData(columnName, columnIndex) {
        const rows = this.table.querySelectorAll('tbody tr');
        const uniqueValues = new Set();

        rows.forEach(row => {
            const cells = row.querySelectorAll('td');
            if (cells[columnIndex]) {
                const cellText = cells[columnIndex].textContent.trim();
                const dataValue = row.getAttribute(`data-${columnName.toLowerCase()}`);

                // data属性がある場合はそれを使用、なければセルのテキストを使用
                if (dataValue) {
                    uniqueValues.add(dataValue);
                } else if (cellText) {
                    uniqueValues.add(cellText);
                }
            }
        });

        this.columnData[columnName] = Array.from(uniqueValues).sort();
    }

    toggleFilterDropdown(filterIcon, columnName, columnIndex) {
        // 他のドロップダウンを閉じる
        this.closeAllDropdowns();

        // ドロップダウンを作成
        const dropdown = this.createFilterDropdown(columnName, columnIndex);
        document.body.appendChild(dropdown);

        // 位置を設定
        const iconRect = filterIcon.getBoundingClientRect();
        dropdown.style.position = 'absolute';
        dropdown.style.left = iconRect.left + 'px';
        dropdown.style.top = (iconRect.bottom + 5) + 'px';
        dropdown.style.zIndex = '1000';

        // アクティブドロップダウンに追加
        this.activeDropdowns.push(dropdown);

        // 外側クリックで閉じる
        setTimeout(() => {
            document.addEventListener('click', (e) => {
                if (!dropdown.contains(e.target)) {
                    this.closeAllDropdowns();
                }
            }, { once: true });
        }, 100);
    }

    createFilterDropdown(columnName, columnIndex) {
        const dropdown = document.createElement('div');
        dropdown.className = 'filter-dropdown card shadow';
        dropdown.style.minWidth = '200px';
        dropdown.style.maxHeight = '300px';
        dropdown.style.overflowY = 'auto';

        const values = this.columnData[columnName] || [];
        const currentFilter = this.currentFilters[columnName.toLowerCase()] || '';
        const isAllSelected = !currentFilter || (Array.isArray(currentFilter) && currentFilter.length === values.length);

        let content = `
            <div class="card-header py-2">
                <strong>${columnName}</strong>
                <button type="button" class="btn btn-sm btn-outline-secondary float-end" onclick="this.closest('.filter-dropdown').remove()">
                    <i class="bi bi-x"></i>
                </button>
            </div>
            <div class="card-body p-2">
                <div class="mb-2">
                    <input type="text" class="form-control form-control-sm filter-search" placeholder="検索...">
                </div>
                <div class="form-check mb-2">
                    <input class="form-check-input" type="checkbox" id="selectAll_${columnName}" ${isAllSelected ? 'checked' : ''}>
                    <label class="form-check-label" for="selectAll_${columnName}">
                        すべて選択
                    </label>
                </div>
                <hr class="my-2">
        `;

        values.forEach((value, index) => {
            const isChecked = !currentFilter || (Array.isArray(currentFilter) ? currentFilter.includes(value) : currentFilter === value);
            content += `
                <div class="form-check filter-option">
                    <input class="form-check-input" type="checkbox" name="filter_${columnName}" id="filter_${columnName}_${index}" value="${value}" ${isChecked ? 'checked' : ''}>
                    <label class="form-check-label" for="filter_${columnName}_${index}">
                        ${value}
                    </label>
                </div>
            `;
        });

        content += `
                <hr class="my-2">
                <div class="d-flex gap-2">
                    <button type="button" class="btn btn-sm btn-primary apply-filter">適用</button>
                    <button type="button" class="btn btn-sm btn-outline-secondary clear-filter">クリア</button>
                </div>
            </div>
        `;

        dropdown.innerHTML = content;

        // イベントリスナーを追加
        this.bindDropdownEvents(dropdown, columnName);

        return dropdown;
    }

    bindDropdownEvents(dropdown, columnName) {
        // 検索機能
        const searchInput = dropdown.querySelector('.filter-search');
        searchInput.addEventListener('input', (e) => {
            const searchTerm = e.target.value.toLowerCase();
            const options = dropdown.querySelectorAll('.filter-option');
            options.forEach(option => {
                const text = option.textContent.toLowerCase();
                option.style.display = text.includes(searchTerm) ? 'block' : 'none';
            });
        });

        // すべて選択
        const selectAll = dropdown.querySelector(`#selectAll_${columnName}`);
        selectAll.addEventListener('change', (e) => {
            const checkboxes = dropdown.querySelectorAll(`input[name="filter_${columnName}"]`);
            checkboxes.forEach(checkbox => checkbox.checked = e.target.checked);

            // すべて選択された場合は自動的にフィルターを適用してアイコンをリセット
            if (e.target.checked) {
                this.currentFilters[columnName.toLowerCase()] = '';
                this.applyFilters();
                this.updateHeaderFilterIcons();
            }
        });

        // 個別選択
        const checkboxes = dropdown.querySelectorAll(`input[name="filter_${columnName}"]`);
        checkboxes.forEach(checkbox => {
            checkbox.addEventListener('change', () => {
                // すべて選択状態を更新
                const allChecked = Array.from(checkboxes).every(cb => cb.checked);
                const noneChecked = Array.from(checkboxes).every(cb => !cb.checked);

                if (allChecked) {
                    selectAll.checked = true;
                } else if (noneChecked) {
                    selectAll.checked = false;
                } else {
                    selectAll.indeterminate = true;
                }
            });
        });

        // 適用ボタン
        const applyBtn = dropdown.querySelector('.apply-filter');
        applyBtn.addEventListener('click', () => {
            const selectedCheckboxes = dropdown.querySelectorAll(`input[name="filter_${columnName}"]:checked`);
            const filterValues = Array.from(selectedCheckboxes).map(cb => cb.value);
            const allValues = this.columnData[columnName] || [];

            // すべての値が選択されている場合はフィルターなしとして扱う
            if (filterValues.length === 0 || filterValues.length === allValues.length) {
                this.currentFilters[columnName.toLowerCase()] = '';
            } else {
                this.currentFilters[columnName.toLowerCase()] = filterValues;
            }

            this.applyFilters();
            this.updateHeaderFilterIcons();
            this.closeAllDropdowns();
        });

        // クリアボタン
        const clearBtn = dropdown.querySelector('.clear-filter');
        clearBtn.addEventListener('click', () => {
            this.currentFilters[columnName.toLowerCase()] = '';
            this.applyFilters();
            this.updateHeaderFilterIcons();
            this.closeAllDropdowns();
        });
    }

    closeAllDropdowns() {
        this.activeDropdowns.forEach(dropdown => {
            if (dropdown.parentNode) {
                dropdown.parentNode.removeChild(dropdown);
            }
        });
        this.activeDropdowns = [];
    }

    updateHeaderFilterIcons() {
        const filterIcons = this.table.querySelectorAll('.filter-icon');
        filterIcons.forEach(icon => {
            const columnName = icon.getAttribute('data-column');
            const filterValue = this.currentFilters[columnName.toLowerCase()];
            const iconElement = icon.querySelector('i');

            // フィルターが設定されているかチェック（空の配列や空文字列は「フィルターなし」として扱う）
            const hasActiveFilter = filterValue &&
                ((Array.isArray(filterValue) && filterValue.length > 0 && filterValue.length < (this.columnData[columnName] || []).length) ||
                 (!Array.isArray(filterValue) && filterValue !== ''));

            if (hasActiveFilter) {
                iconElement.style.color = '#0d6efd';
                iconElement.className = 'bi bi-funnel-fill';
            } else {
                iconElement.style.color = '#6c757d';
                iconElement.className = 'bi bi-funnel';
            }
        });
    }

    setupSorting() {
        // ソート機能は addHeaderFilter で個別に設定される
    }

    sortTable(columnName, columnIndex) {
        // ソート方向を更新
        if (this.sortState.column === columnName) {
            this.sortState.direction = this.sortState.direction === 'asc' ? 'desc' : 'asc';
        } else {
            this.sortState.column = columnName;
            this.sortState.direction = 'asc';
        }

        // テーブルの行を取得
        const tbody = this.table.querySelector('tbody');
        const rows = Array.from(tbody.querySelectorAll('tr'));

        // ソートを実行
        rows.sort((a, b) => {
            const aCell = a.querySelectorAll('td')[columnIndex];
            const bCell = b.querySelectorAll('td')[columnIndex];

            if (!aCell || !bCell) return 0;

            const aValue = this.getSortValue(aCell, columnName);
            const bValue = this.getSortValue(bCell, columnName);

            let comparison = 0;

            // データ型に応じたソート処理
            if (this.isNumeric(aValue) && this.isNumeric(bValue)) {
                comparison = parseFloat(aValue) - parseFloat(bValue);
            } else if (this.isDate(aValue) && this.isDate(bValue)) {
                comparison = new Date(aValue) - new Date(bValue);
            } else {
                // 文字列として比較
                comparison = aValue.toString().localeCompare(bValue.toString(), 'ja');
            }

            return this.sortState.direction === 'asc' ? comparison : -comparison;
        });

        // ソート結果をテーブルに適用
        rows.forEach(row => tbody.appendChild(row));

        // ソートインジケーターを更新
        this.updateSortIndicators();
    }

    getSortValue(cell, columnName) {
        // data属性がある場合はそれを使用
        const row = cell.closest('tr');
        const dataValue = row.getAttribute(`data-${columnName.toLowerCase()}`);
        if (dataValue) return dataValue;

        // セルのテキスト内容を使用
        let value = cell.textContent.trim();

        // 特定のパターンを処理
        // 日付パターン (YYYY-MM-DD, MM-DD, YYYY年MM月DD日など)
        const datePattern = /(\d{4}-\d{2}-\d{2}|\d{2}-\d{2}|\d{4}年\d{1,2}月\d{1,2}日)/;
        const dateMatch = value.match(datePattern);
        if (dateMatch) return dateMatch[0];

        // 数値パターン (3件、#0001など)
        const numberPattern = /(\d+)/;
        const numberMatch = value.match(numberPattern);
        if (numberMatch && value.includes('件')) {
            return numberMatch[0];
        }

        // タスクIDパターン (#0001)
        if (value.startsWith('#')) {
            const idMatch = value.match(/#(\d+)/);
            if (idMatch) return idMatch[1].padStart(10, '0');
        }

        return value;
    }

    isNumeric(value) {
        return !isNaN(parseFloat(value)) && isFinite(value);
    }

    isDate(value) {
        // 日付パターンをチェック
        const datePatterns = [
            /^\d{4}-\d{2}-\d{2}$/,
            /^\d{2}-\d{2}$/,
            /^\d{4}年\d{1,2}月\d{1,2}日$/
        ];

        return datePatterns.some(pattern => pattern.test(value)) && !isNaN(Date.parse(value));
    }

    updateSortIndicators() {
        // 全てのソートアイコンをリセット
        const sortIcons = this.table.querySelectorAll('.sort-icon i');
        sortIcons.forEach(icon => {
            icon.className = 'bi bi-arrow-down-up';
            icon.style.color = '#6c757d';
        });

        // アクティブなソートアイコンを更新
        if (this.sortState.column) {
            const activeSortIcon = this.table.querySelector(`.sort-icon[data-column="${this.sortState.column}"] i`);
            if (activeSortIcon) {
                activeSortIcon.style.color = '#0d6efd';
                if (this.sortState.direction === 'asc') {
                    activeSortIcon.className = 'bi bi-arrow-up';
                } else {
                    activeSortIcon.className = 'bi bi-arrow-down';
                }
            }
        }
    }
}

// グローバルに利用可能にする
window.TableFilter = TableFilter;