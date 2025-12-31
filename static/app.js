// 蔬菜种植管理系统 - 核心JavaScript

// 全局配置
const CONFIG = {
    API_BASE_URL: '',
    DATE_FORMAT: 'YYYY-MM-DD',
    CURRENCY: '元',
    DEFAULT_PAGE_SIZE: 20
};

// 工具函数
const Utils = {
    // 格式化日期
    formatDate: function(date) {
        if (!date) return '';
        return new Date(date).toLocaleDateString('zh-CN');
    },
    
    // 格式化日期时间
    formatDateTime: function(date) {
        if (!date) return '';
        return new Date(date).toLocaleString('zh-CN');
    },
    
    // 格式化价格
    formatPrice: function(price) {
        if (price === null || price === undefined) return '';
        return `${parseFloat(price).toFixed(2)}${CONFIG.CURRENCY}`;
    },
    
    // 格式化数量
    formatQuantity: function(quantity, unit = '斤') {
        if (quantity === null || quantity === undefined) return '';
        return `${parseFloat(quantity).toFixed(2)}${unit}`;
    },
    
    // 验证必填字段
    validateRequired: function(data, fields) {
        const errors = [];
        fields.forEach(field => {
            if (!data[field] || data[field].toString().trim() === '') {
                errors.push(`${field}不能为空`);
            }
        });
        return errors;
    },
    
    // 生成唯一ID
    generateId: function() {
        return Date.now().toString(36) + Math.random().toString(36).substr(2);
    },
    
    // 防抖函数
    debounce: function(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    },
    
    // 节流函数
    throttle: function(func, limit) {
        let inThrottle;
        return function() {
            const args = arguments;
            const context = this;
            if (!inThrottle) {
                func.apply(context, args);
                inThrottle = true;
                setTimeout(() => inThrottle = false, limit);
            }
        };
    }
};

// API调用类
class ApiClient {
    constructor() {
        this.baseURL = CONFIG.API_BASE_URL;
    }
    
    // 通用GET请求
    async get(url, params = {}) {
        try {
            showLoading(true);
            const queryString = new URLSearchParams(params).toString();
            const fullUrl = queryString ? `${url}?${queryString}` : url;
            
            const response = await fetch(fullUrl);
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }
            
            const data = await response.json();
            return data;
        } catch (error) {
            console.error('GET请求失败:', error);
            throw error;
        } finally {
            showLoading(false);
        }
    }
    
    // 通用POST请求
    async post(url, data) {
        try {
            showLoading(true);
            const response = await fetch(url, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(data)
            });
            
            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.error || `HTTP ${response.status}`);
            }
            
            return await response.json();
        } catch (error) {
            console.error('POST请求失败:', error);
            throw error;
        } finally {
            showLoading(false);
        }
    }
    
    // 通用PUT请求
    async put(url, data) {
        try {
            showLoading(true);
            const response = await fetch(url, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(data)
            });
            
            // 先获取响应文本，避免重复读取流
            const responseText = await response.text();
            
            if (!response.ok) {
                let errorMessage = `HTTP ${response.status}`;
                
                // 检查是否为HTML错误页面（404, 500等）
                if (responseText.startsWith('<!DOCTYPE') || responseText.startsWith('<html')) {
                    if (response.status === 404) {
                        errorMessage = 'API端点不存在，请检查后端路由配置';
                    } else if (response.status === 500) {
                        errorMessage = '服务器内部错误，请检查后端代码';
                    } else {
                        errorMessage = `服务器返回错误 ${response.status}，请检查后端`;
                    }
                } else {
                    // 尝试解析为JSON
                    try {
                        const errorData = JSON.parse(responseText);
                        errorMessage = errorData.error || errorData.message || errorMessage;
                    } catch {
                        // 如果不是JSON，使用文本内容
                        if (responseText && responseText.trim()) {
                            errorMessage = responseText;
                        }
                    }
                }
                throw new Error(errorMessage);
            }
            
            // 成功时解析JSON响应
            return JSON.parse(responseText);
        } catch (error) {
            console.error('PUT请求失败:', error);
            throw error;
        } finally {
            showLoading(false);
        }
    }
    
    // 通用DELETE请求
    async delete(url) {
        try {
            showLoading(true);
            const response = await fetch(url, {
                method: 'DELETE'
            });
            
            // 先获取响应文本，避免重复读取流
            const responseText = await response.text();
            
            if (!response.ok) {
                let errorMessage = `HTTP ${response.status}`;
                
                // 检查是否为HTML错误页面（404, 500等）
                if (responseText.startsWith('<!DOCTYPE') || responseText.startsWith('<html')) {
                    if (response.status === 404) {
                        errorMessage = 'API端点不存在，请检查后端路由配置';
                    } else if (response.status === 500) {
                        errorMessage = '服务器内部错误，请检查后端代码';
                    } else {
                        errorMessage = `服务器返回错误 ${response.status}，请检查后端`;
                    }
                } else {
                    // 尝试解析为JSON
                    try {
                        const errorData = JSON.parse(responseText);
                        errorMessage = errorData.error || errorData.message || errorMessage;
                    } catch {
                        // 如果不是JSON，使用文本内容
                        if (responseText && responseText.trim()) {
                            errorMessage = responseText;
                        }
                    }
                }
                throw new Error(errorMessage);
            }
            
            // 成功时解析JSON响应
            return JSON.parse(responseText);
        } catch (error) {
            console.error('DELETE请求失败:', error);
            throw error;
        } finally {
            showLoading(false);
        }
    }
}

// 全局API客户端实例
const api = new ApiClient();

// UI组件类
class UI {
    // 显示弹框提示
    static showAlert(message, type = 'info', duration = 1000) {
        const modal = document.getElementById('modal');
        const modalTitle = document.getElementById('modalTitle');
        const modalBody = document.getElementById('modalBody');
        const modalFooter = document.getElementById('modalFooter');
        
        if (!modal || !modalTitle || !modalBody || !modalFooter) return;
        
        // 设置类型和标题
        const typeConfig = {
            'info': { title: '提示信息', class: 'text-primary', icon: 'bi-info-circle' },
            'success': { title: '操作成功', class: 'text-success', icon: 'bi-check-circle' },
            'warning': { title: '警告', class: 'text-warning', icon: 'bi-exclamation-triangle' },
            'danger': { title: '错误', class: 'text-danger', icon: 'bi-x-circle' }
        };
        
        const config = typeConfig[type] || typeConfig.info;
        
        modalTitle.innerHTML = `
            <i class="bi ${config.icon} ${config.class}"></i>
            <span class="ms-2">${config.title}</span>
        `;
        
        modalBody.innerHTML = `
            <div class="text-center py-3">
                <i class="bi ${config.icon} ${config.class}" style="font-size: 3rem;"></i>
                <p class="mt-3 mb-0 fs-5">${message}</p>
            </div>
        `;
        
        modalFooter.innerHTML = `
            <button type="button" class="btn btn-success" data-bs-dismiss="modal">确定</button>
        `;
        
        // 显示模态框
        const bsModal = new bootstrap.Modal(modal);
        bsModal.show();
        
        // 自动关闭
        if (duration > 0) {
            setTimeout(() => {
                bsModal.hide();
            }, duration);
        }
    }
    
    // 显示/隐藏加载指示器
    static showLoading(show) {
        const loading = document.getElementById('loadingSpinner');
        if (loading) {
            loading.style.display = show ? 'flex' : 'none';
        }
    }
    
    // 显示确认对话框
    static async showConfirm(message, title = '确认') {
        return new Promise((resolve) => {
            const modal = document.getElementById('modal');
            const modalTitle = document.getElementById('modalTitle');
            const modalBody = document.getElementById('modalBody');
            const modalFooter = document.getElementById('modalFooter');
            
            if (!modal || !modalTitle || !modalBody || !modalFooter) {
                resolve(window.confirm(message));
                return;
            }
            
            modalTitle.textContent = title;
            modalBody.innerHTML = `
                <div class="d-flex align-items-center">
                    <i class="bi bi-question-circle text-warning me-3" style="font-size: 2rem;"></i>
                    <p class="mb-0">${message}</p>
                </div>
            `;
            
            modalFooter.innerHTML = `
                <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">取消</button>
                <button type="button" class="btn btn-success" id="confirmBtn">确认</button>
            `;
            
            const confirmBtn = document.getElementById('confirmBtn');
            const bsModal = new bootstrap.Modal(modal);
            
            confirmBtn.onclick = () => {
                bsModal.hide();
                resolve(true);
            };
            
            modal.addEventListener('hidden.bs.modal', () => {
                resolve(false);
            }, { once: true });
            
            bsModal.show();
        });
    }
    
    // 创建表单模态框
    static showFormModal(title, fields, onSubmit) {
        const modal = document.getElementById('modal');
        const modalTitle = document.getElementById('modalTitle');
        const modalBody = document.getElementById('modalBody');
        const modalFooter = document.getElementById('modalFooter');
        
        if (!modal || !modalTitle || !modalBody || !modalFooter) return;
        
        modalTitle.textContent = title;
        
        const formHtml = `
            <form id="modalForm">
                ${fields.map(field => `
                    <div class="mb-3">
                        <label class="form-label">${field.label}${field.required ? ' *' : ''}</label>
                        ${field.type === 'select' ? `
                            <select class="form-control" name="${field.name}" ${field.required ? 'required' : ''}>
                                <option value="">请选择${field.label}</option>
                                ${field.options.map(option => `
                                    <option value="${option.value}" ${field.value === option.value ? 'selected' : ''}>${option.text}</option>
                                `).join('')}
                            </select>
                        ` : field.type === 'textarea' ? `
                            <textarea class="form-control" name="${field.name}" rows="3" ${field.required ? 'required' : ''}>${field.value || ''}</textarea>
                        ` : `
                            <input type="${field.type || 'text'}" class="form-control" name="${field.name}" 
                                   value="${field.value || ''}" ${field.required ? 'required' : ''}>
                        `}
                    </div>
                `).join('')}
            </form>
        `;
        
        modalBody.innerHTML = formHtml;
        modalFooter.innerHTML = `
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">取消</button>
            <button type="button" class="btn btn-success" id="submitBtn">提交</button>
        `;
        
        const submitBtn = document.getElementById('submitBtn');
        const bsModal = new bootstrap.Modal(modal);
        
        submitBtn.onclick = async () => {
            const form = document.getElementById('modalForm');
            const formData = new FormData(form);
            const data = {};
            
            fields.forEach(field => {
                data[field.name] = formData.get(field.name);
            });
            
            try {
                await onSubmit(data);
                bsModal.hide();
            } catch (error) {
                UI.showAlert(error.message, 'danger');
            }
        };
        
        bsModal.show();
    }
}

// 数据表格类
class DataTable {
    constructor(containerId, columns, options = {}) {
        this.container = document.getElementById(containerId);
        this.columns = columns;
        this.options = {
            pageSize: options.pageSize || CONFIG.DEFAULT_PAGE_SIZE,
            sortable: options.sortable !== false,
            searchable: options.searchable !== false,
            actions: options.actions || []
        };
        this.data = [];
        this.filteredData = [];
        this.currentPage = 1;
        this.sortColumn = null;
        this.sortDirection = 'asc';
        
        // 创建action映射表
        this.actionMap = {};
        if (this.options.actions) {
            this.options.actions.forEach(action => {
                if (action.handler && typeof action.handler === 'function') {
                    // 使用handler的函数名作为键
                    this.actionMap[action.handler.name] = action.handler;
                }
            });
        }
        
        this.init();
    }
    
    init() {
        this.render();
        this.bindEvents();
    }
    
    setData(data) {
        this.data = data;
        this.filteredData = [...data];
        this.currentPage = 1;
        this.render();
    }
    
    filter(searchTerm) {
        if (!searchTerm) {
            this.filteredData = [...this.data];
        } else {
            this.filteredData = this.data.filter(item => 
                this.columns.some(column => 
                    String(item[column.key]).toLowerCase().includes(searchTerm.toLowerCase())
                )
            );
        }
        this.currentPage = 1;
        this.render();
    }
    
    sort(columnKey) {
        if (this.sortColumn === columnKey) {
            this.sortDirection = this.sortDirection === 'asc' ? 'desc' : 'asc';
        } else {
            this.sortColumn = columnKey;
            this.sortDirection = 'asc';
        }
        
        this.filteredData.sort((a, b) => {
            const aVal = a[columnKey];
            const bVal = b[columnKey];
            
            if (aVal < bVal) return this.sortDirection === 'asc' ? -1 : 1;
            if (aVal > bVal) return this.sortDirection === 'asc' ? 1 : -1;
            return 0;
        });
        
        this.render();
    }
    
    render() {
        if (!this.container) return;
        
        const totalPages = Math.ceil(this.filteredData.length / this.options.pageSize);
        const startIndex = (this.currentPage - 1) * this.options.pageSize;
        const endIndex = Math.min(startIndex + this.options.pageSize, this.filteredData.length);
        const pageData = this.filteredData.slice(startIndex, endIndex);
        
        const tableHtml = `
            <div class="table-responsive">
                <table class="table table-hover">
                    <thead>
                        <tr>
                            ${this.columns.map(column => `
                                <th ${this.options.sortable ? `onclick="${this.container.id}.sort('${column.key}')" style="cursor: pointer;"` : ''}>
                                    ${column.title}
                                    ${this.options.sortable && this.sortColumn === column.key ? 
                                        `<i class="bi bi-chevron-${this.sortDirection === 'asc' ? 'up' : 'down'}"></i>` : ''}
                                </th>
                            `).join('')}
                            ${this.options.actions.length > 0 ? '<th>操作</th>' : ''}
                        </tr>
                    </thead>
                    <tbody>
                        ${pageData.length > 0 ? pageData.map(row => `
                            <tr>
                                ${this.columns.map(column => {
                                    let value = column.render ? column.render(row[column.key], row) : row[column.key];
                                    // 处理undefined、null、NaN或空字符串的情况
                                    if (value === undefined || value === null || value === 'null' || 
                                        (typeof value === 'string' && value.trim() === '') || 
                                        (typeof value === 'number' && isNaN(value))) {
                                        value = '-';
                                    }
                                    return `<td>${value}</td>`;
                                }).join('')}
                                ${this.options.actions.length > 0 ? `
                                    <td>
                                        ${this.options.actions.map((action, index) => `
                                            <button class="btn btn-sm btn-outline-${action.color || 'primary'} me-1 action-btn" 
                                                    onclick="${action.handler}(${JSON.stringify(row).replace(/"/g, '&quot;')})" 
                                                    data-index="${index}">
                                                <i class="bi bi-${action.icon}"></i> ${action.text}
                                            </button>
                                        `).join('')}
                                    </td>
                                ` : ''}
                            </tr>
                        `).join('') : `
                            <tr>
                                <td colspan="${this.columns.length + this.options.actions.length}" class="text-center text-muted py-4">
                                    暂无数据
                                </td>
                            </tr>
                        `}
                    </tbody>
                </table>
            </div>
            ${totalPages > 1 ? this.renderPagination(totalPages) : ''}
        `;
        
        this.container.innerHTML = tableHtml;
    }
    
    renderPagination(totalPages) {
        return `
            <nav>
                <ul class="pagination justify-content-center">
                    <li class="page-item ${this.currentPage === 1 ? 'disabled' : ''}">
                        <a class="page-link" href="#" onclick="${this.container.id}.goToPage(${this.currentPage - 1})">上一页</a>
                    </li>
                    ${Array.from({length: Math.min(5, totalPages)}, (_, i) => {
                        const page = i + 1;
                        return `<li class="page-item ${page === this.currentPage ? 'active' : ''}">
                            <a class="page-link" href="#" onclick="${this.container.id}.goToPage(${page})">${page}</a>
                        </li>`;
                    }).join('')}
                    <li class="page-item ${this.currentPage === totalPages ? 'disabled' : ''}">
                        <a class="page-link" href="#" onclick="${this.container.id}.goToPage(${this.currentPage + 1})">下一页</a>
                    </li>
                </ul>
            </nav>
        `;
    }
    
    goToPage(page) {
        if (page < 1 || page > Math.ceil(this.filteredData.length / this.options.pageSize)) return;
        this.currentPage = page;
        this.render();
    }
    
    bindEvents() {
        // 绑定到全局，以便HTML中的onclick可以访问
        window[this.container.id] = this;
    }
}

// 图表组件类
class ChartManager {
    constructor() {
        this.charts = new Map();
    }
    
    createLineChart(canvasId, data, options = {}) {
        const ctx = document.getElementById(canvasId);
        if (!ctx) return null;
        
        // 销毁已存在的图表
        if (this.charts.has(canvasId)) {
            this.charts.get(canvasId).destroy();
        }
        
        const chart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: data.labels,
                datasets: data.datasets || []
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    title: {
                        display: options.title ? true : false,
                        text: options.title
                    },
                    legend: {
                        display: options.legend !== false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: options.beginAtZero || false,
                        ticks: {
                            callback: function(value) {
                                return options.formatY ? options.formatY(value) : value;
                            }
                        }
                    }
                },
                ...options
            }
        });
        
        this.charts.set(canvasId, chart);
        return chart;
    }
    
    createBarChart(canvasId, data, options = {}) {
        const ctx = document.getElementById(canvasId);
        if (!ctx) return null;
        
        if (this.charts.has(canvasId)) {
            this.charts.get(canvasId).destroy();
        }
        
        const chart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: data.labels,
                datasets: data.datasets || []
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    title: {
                        display: options.title ? true : false,
                        text: options.title
                    },
                    legend: {
                        display: options.legend !== false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: options.beginAtZero || false,
                        ticks: {
                            callback: function(value) {
                                return options.formatY ? options.formatY(value) : value;
                            }
                        }
                    }
                },
                ...options
            }
        });
        
        this.charts.set(canvasId, chart);
        return chart;
    }
    
    createDoughnutChart(canvasId, data, options = {}) {
        const ctx = document.getElementById(canvasId);
        if (!ctx) return null;
        
        if (this.charts.has(canvasId)) {
            this.charts.get(canvasId).destroy();
        }
        
        const chart = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: data.labels,
                datasets: data.datasets || []
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    title: {
                        display: options.title ? true : false,
                        text: options.title
                    },
                    legend: {
                        display: options.legend !== false,
                        position: options.legendPosition || 'bottom'
                    }
                },
                cutout: options.cutout || '50%',
                ...options
            }
        });
        
        this.charts.set(canvasId, chart);
        return chart;
    }
    
    destroyChart(canvasId) {
        if (this.charts.has(canvasId)) {
            this.charts.get(canvasId).destroy();
            this.charts.delete(canvasId);
        }
    }
    
    destroyAllCharts() {
        this.charts.forEach(chart => chart.destroy());
        this.charts.clear();
    }
}

// 全局图表管理器实例
const chartManager = new ChartManager();

// 便捷函数别名
const showAlert = UI.showAlert;
const showLoading = UI.showLoading;
const showConfirm = UI.showConfirm;
const showFormModal = UI.showFormModal;

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', function() {
    // 初始化Bootstrap组件
    if (typeof bootstrap !== 'undefined') {
        // Bootstrap已加载
    }
    
    // 全局错误处理
    window.addEventListener('error', function(e) {
        console.error('全局错误:', e.error);
        showAlert('系统出现错误，请刷新页面重试', 'danger');
    });
    
    // 未处理的Promise拒绝
    window.addEventListener('unhandledrejection', function(e) {
        console.error('未处理的Promise拒绝:', e.reason);
        showAlert('操作失败，请重试', 'danger');
    });
});

// 导出模块
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        Utils,
        ApiClient,
        UI,
        DataTable,
        ChartManager,
        api
    };
}