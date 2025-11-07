/**
 * 主应用程序JavaScript
 * 处理页面交互和业务逻辑
 */

// 应用状态管理
const AppState = {
    currentPage: 'dashboard',
    products: [],
    categories: [],
    suppliers: [],
    pagination: {
        page: 1,
        size: 20,
        total: 0,
        pages: 0
    },
    filters: {
        search: '',
        category: '',
        stockStatus: ''
    }
};

// DOM元素引用
const Elements = {
    // 页面容器
    pages: {
        dashboard: document.getElementById('dashboard-page'),
        products: document.getElementById('products-page'),
        categories: document.getElementById('categories-page'),
        suppliers: document.getElementById('suppliers-page')
    },

    // 导航链接
    navLinks: document.querySelectorAll('.nav-link'),

    // 产品管理
    productsTableBody: document.getElementById('products-tbody'),
    searchInput: document.getElementById('search-input'),
    categoryFilter: document.getElementById('category-filter'),
    stockFilter: document.getElementById('stock-filter'),
    addProductBtn: document.getElementById('add-product-btn'),

    // 仪表盘
    totalProducts: document.getElementById('total-products'),
    totalValue: document.getElementById('total-value'),
    lowStock: document.getElementById('low-stock'),
    outOfStock: document.getElementById('out-of-stock'),

    // 模态框
    modalOverlay: document.getElementById('modal-overlay'),
    modalTitle: document.getElementById('modal-title'),
    modalBody: document.getElementById('modal-body'),
    modalClose: document.getElementById('modal-close'),

    // 分类管理
    addCategoryBtn: document.getElementById('add-category-btn'),
    categoriesList: document.getElementById('categories-list'),

    // 供应商管理
    addSupplierBtn: document.getElementById('add-supplier-btn'),
    suppliersList: document.getElementById('suppliers-list'),

    // 分页
    pagination: document.getElementById('pagination')
};

/**
 * 初始化应用
 */
async function initApp() {
    console.log('🚀 正在初始化库存管理系统...');

    try {
        // 检查API连接
        await api.healthCheck();
        console.log('✅ API连接正常');

        // 设置事件监听器
        setupEventListeners();

        // 加载初始数据
        await loadInitialData();

        // 显示默认页面
        showPage('dashboard');

        console.log('✅ 应用初始化完成');

    } catch (error) {
        console.error('❌ 应用初始化失败:', error);
        showError('应用初始化失败: ' + error.message);
    }
}

/**
 * 设置事件监听器
 */
function setupEventListeners() {
    // 导航点击事件
    Elements.navLinks.forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const page = link.getAttribute('href').substring(1);
            showPage(page);
        });
    });

    // 添加产品按钮
    Elements.addProductBtn?.addEventListener('click', () => {
        showProductModal();
    });

    // 添加分类按钮
    Elements.addCategoryBtn?.addEventListener('click', () => {
        showCategoryModal();
    });

    // 添加供应商按钮
    Elements.addSupplierBtn?.addEventListener('click', () => {
        showSupplierModal();
    });

    // 搜索输入
    Elements.searchInput?.addEventListener('input', debounce(async (e) => {
        AppState.filters.search = e.target.value;
        AppState.pagination.page = 1;
        await loadProducts();
    }, 500));

    // 筛选器变化
    Elements.categoryFilter?.addEventListener('change', async (e) => {
        AppState.filters.category = e.target.value;
        AppState.pagination.page = 1;
        await loadProducts();
    });

    Elements.stockFilter?.addEventListener('change', async (e) => {
        AppState.filters.stockStatus = e.target.value;
        AppState.pagination.page = 1;
        await loadProducts();
    });

    // 模态框关闭
    Elements.modalClose?.addEventListener('click', hideModal);
    Elements.modalOverlay?.addEventListener('click', (e) => {
        if (e.target === Elements.modalOverlay) {
            hideModal();
        }
    });

    // ESC键关闭模态框
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && !Elements.modalOverlay.classList.contains('hidden')) {
            hideModal();
        }
    });
}

/**
 * 加载初始数据
 */
async function loadInitialData() {
    try {
        // 并行加载数据
        const [categoriesData, suppliersData, dashboardData] = await Promise.all([
            api.getCategories(),
            api.getSuppliers(),
            api.getDashboardStats()
        ]);

        AppState.categories = categoriesData;
        AppState.suppliers = suppliersData;

        // 更新仪表盘
        updateDashboard(dashboardData);

        // 填充分类筛选器
        populateCategoryFilter();

        // 加载产品列表
        await loadProducts();

    } catch (error) {
        console.error('加载初始数据失败:', error);
        // 显示模拟数据作为后备
        loadMockData();
    }
}

/**
 * 加载产品列表
 */
async function loadProducts() {
    try {
        showLoading('products-tbody');

        const params = {
            page: AppState.pagination.page,
            size: AppState.pagination.size,
            search: AppState.filters.search,
            category_id: AppState.filters.category,
            stock_status: AppState.filters.stockStatus
        };

        const data = await api.getProducts(params);

        AppState.products = data.items;
        AppState.pagination = {
            page: data.page,
            size: data.size,
            total: data.total,
            pages: data.pages
        };

        renderProducts();
        renderPagination();

    } catch (error) {
        console.error('加载产品列表失败:', error);
        showError('加载产品列表失败: ' + error.message);
        loadMockProducts();
    }
}

/**
 * 渲染产品列表
 */
function renderProducts() {
    const tbody = Elements.productsTableBody;

    if (AppState.products.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="8" class="loading">
                    暂无产品数据${AppState.filters.search ? ' (或搜索无结果)' : ''}
                </td>
            </tr>
        `;
        return;
    }

    tbody.innerHTML = AppState.products.map(product => `
        <tr>
            <td>${escapeHtml(product.product_code)}</td>
            <td>${escapeHtml(product.name)}</td>
            <td>${escapeHtml(product.category?.name || '-')}</td>
            <td>${product.current_stock}</td>
            <td>
                <span class="stock-status ${product.stock_status}">
                    ${getStockStatusText(product.stock_status)}
                </span>
            </td>
            <td>¥${product.purchase_price.toFixed(2)}</td>
            <td>¥${product.suggested_retail_price.toFixed(2)}</td>
            <td>
                <div class="action-buttons">
                    <button class="btn btn-sm btn-secondary" onclick="editProduct(${product.id})">编辑</button>
                    <button class="btn btn-sm btn-danger" onclick="deleteProduct(${product.id})">删除</button>
                </div>
            </td>
        </tr>
    `).join('');
}

/**
 * 更新仪表盘
 */
function updateDashboard(data) {
    Elements.totalProducts.textContent = data.total_products || 0;
    Elements.totalValue.textContent = `¥${(data.total_inventory_value || 0).toFixed(2)}`;
    Elements.lowStock.textContent = data.low_stock_count || 0;
    Elements.outOfStock.textContent = data.out_of_stock_count || 0;
}

/**
 * 填充分类筛选器
 */
function populateCategoryFilter() {
    const select = Elements.categoryFilter;
    const currentValue = select.value;

    select.innerHTML = '<option value="">所有分类</option>' +
        AppState.categories.map(cat =>
            `<option value="${cat.id}">${escapeHtml(cat.name)}</option>`
        ).join('');

    select.value = currentValue;
}

/**
 * 显示页面
 */
function showPage(pageName) {
    // 隐藏所有页面
    Object.values(Elements.pages).forEach(page => {
        page.classList.remove('active');
    });

    // 显示目标页面
    if (Elements.pages[pageName]) {
        Elements.pages[pageName].classList.add('active');
    }

    // 更新导航状态
    Elements.navLinks.forEach(link => {
        link.classList.remove('active');
        if (link.getAttribute('href') === `#${pageName}`) {
            link.classList.add('active');
        }
    });

    AppState.currentPage = pageName;

    // 页面特定的加载逻辑
    if (pageName === 'dashboard') {
        loadDashboardData();
    } else if (pageName === 'products') {
        loadProducts();
    } else if (pageName === 'categories') {
        loadCategories();
    } else if (pageName === 'suppliers') {
        loadSuppliers();
    }
}

/**
 * 显示产品模态框
 */
async function showProductModal(product = null) {
    Elements.modalTitle.textContent = product ? '编辑产品' : '添加产品';

    // 如果是编辑模式，先获取最新的产品数据
    if (product) {
        try {
            product = await api.getProduct(product.id);
        } catch (error) {
            console.error('获取产品详情失败:', error);
            showError('获取产品详情失败: ' + error.message);
            return;
        }
    }

    Elements.modalBody.innerHTML = `
        <form id="product-form" data-product-id="${product?.id || ''}">
            <div class="form-group">
                <label class="form-label" for="product-code">产品编号 *</label>
                <input type="text" id="product-code" class="form-input"
                       value="${product?.product_code || ''}" required>
            </div>

            <div class="form-group">
                <label class="form-label" for="product-name">产品名称 *</label>
                <input type="text" id="product-name" class="form-input"
                       value="${product?.name || ''}" required>
            </div>

            <div class="form-group">
                <label class="form-label" for="product-description">产品描述</label>
                <textarea id="product-description" class="form-input" rows="3">${product?.description || ''}</textarea>
            </div>

            <div class="form-group">
                <label class="form-label" for="product-category">分类</label>
                <select id="product-category" class="form-input">
                    <option value="">选择分类</option>
                    ${AppState.categories.map(cat =>
                        `<option value="${cat.id}" ${product?.category_id === cat.id ? 'selected' : ''}>
                            ${escapeHtml(cat.name)}
                        </option>`
                    ).join('')}
                </select>
            </div>

            <div class="form-group">
                <label class="form-label" for="product-supplier">供应商</label>
                <select id="product-supplier" class="form-input">
                    <option value="">选择供应商</option>
                    ${AppState.suppliers.map(sup =>
                        `<option value="${sup.id}" ${product?.supplier_id === sup.id ? 'selected' : ''}>
                            ${escapeHtml(sup.name)}
                        </option>`
                    ).join('')}
                </select>
            </div>

            <div class="form-group">
                <label class="form-label" for="purchase-price">进货价 *</label>
                <input type="number" id="purchase-price" class="form-input"
                       value="${product?.purchase_price || ''}" step="0.01" min="0" required>
            </div>

            <div class="form-group">
                <label class="form-label" for="retail-price">建议售价 *</label>
                <input type="number" id="suggested-retail-price" class="form-input"
                       value="${product?.suggested_retail_price || ''}" step="0.01" min="0" required>
            </div>

            <div class="form-group">
                <label class="form-label" for="current-stock">当前库存 *</label>
                <input type="number" id="current-stock" class="form-input"
                       value="${product?.current_stock || 0}" min="0" required>
            </div>

            <div class="form-group">
                <label class="form-label" for="minimum-stock">最低库存</label>
                <input type="number" id="minimum-stock" class="form-input"
                       value="${product?.minimum_stock || 10}" min="0">
            </div>

            <div class="form-group">
                <label class="form-label" for="location">存储位置</label>
                <input type="text" id="location" class="form-input"
                       value="${product?.location || ''}">
            </div>

            <div class="form-group">
                <label class="form-label" for="notes">备注</label>
                <textarea id="notes" class="form-input" rows="2">${product?.notes || ''}</textarea>
            </div>

            <div class="form-actions">
                <button type="button" class="btn btn-secondary" onclick="hideModal()">取消</button>
                <button type="submit" class="btn btn-primary">${product ? '更新' : '保存'}</button>
            </div>
        </form>
    `;

    Elements.modalOverlay.classList.remove('hidden');

    // 绑定表单提交事件
    document.getElementById('product-form').addEventListener('submit', handleProductSubmit);
}

/**
 * 处理产品表单提交
 */
async function handleProductSubmit(e) {
    e.preventDefault();

    const formData = {
        product_code: document.getElementById('product-code').value,
        name: document.getElementById('product-name').value,
        description: document.getElementById('product-description').value,
        category_id: document.getElementById('product-category').value ? parseInt(document.getElementById('product-category').value) : null,
        supplier_id: document.getElementById('product-supplier').value ? parseInt(document.getElementById('product-supplier').value) : null,
        purchase_price: parseFloat(document.getElementById('purchase-price').value),
        suggested_retail_price: parseFloat(document.getElementById('suggested-retail-price').value),
        current_stock: parseInt(document.getElementById('current-stock').value),
        minimum_stock: parseInt(document.getElementById('minimum-stock').value),
        location: document.getElementById('location').value,
        notes: document.getElementById('notes').value
    };

    // 验证必填字段
    if (!formData.product_code || !formData.name || !formData.purchase_price || !formData.suggested_retail_price) {
        showError('请填写所有必填字段（产品编号、名称、进货价、建议售价）');
        return;
    }

    // 检查是否是编辑模式
    const formTitle = document.getElementById('modal-title').textContent;
    const isEdit = formTitle.includes('编辑');

    try {
        if (isEdit) {
            // 更新产品
            const productId = document.getElementById('product-form').dataset.productId;
            await api.updateProduct(productId, formData);
            showSuccess('产品更新成功！');
        } else {
            // 创建新产品
            await api.createProduct(formData);
            showSuccess('产品创建成功！');
        }

        hideModal();
        // 刷新产品列表
        await loadProducts();

        // 如果是仪表盘页面，也刷新仪表盘数据
        if (AppState.currentPage === 'dashboard') {
            await loadDashboardData();
        }

    } catch (error) {
        console.error('保存产品失败:', error);
        showError('保存产品失败: ' + error.message);
    }
}

/**
 * 隐藏模态框
 */
function hideModal() {
    Elements.modalOverlay.classList.add('hidden');
}

/**
 * 渲染分页控件
 */
function renderPagination() {
    const { page, pages } = AppState.pagination;

    if (pages <= 1) {
        Elements.pagination.innerHTML = '';
        return;
    }

    let paginationHTML = '';

    // 上一页按钮
    paginationHTML += `
        <button ${page <= 1 ? 'disabled' : ''} onclick="goToPage(${page - 1})">上一页</button>
    `;

    // 页码按钮
    for (let i = 1; i <= pages; i++) {
        if (i === 1 || i === pages || (i >= page - 1 && i <= page + 1)) {
            paginationHTML += `
                <button class="${i === page ? 'active' : ''}" onclick="goToPage(${i})">${i}</button>
            `;
        } else if (i === page - 2 || i === page + 2) {
            paginationHTML += '<span>...</span>';
        }
    }

    // 下一页按钮
    paginationHTML += `
        <button ${page >= pages ? 'disabled' : ''} onclick="goToPage(${page + 1})">下一页</button>
    `;

    Elements.pagination.innerHTML = paginationHTML;
}

/**
 * 跳转到指定页
 */
function goToPage(page) {
    AppState.pagination.page = page;
    loadProducts();
}

/**
 * 编辑产品
 */
function editProduct(id) {
    const product = AppState.products.find(p => p.id === id);
    if (product) {
        showProductModal(product);
    }
}

/**
 * 删除产品
 */
async function deleteProduct(id) {
    const product = AppState.products.find(p => p.id === id);
    if (!product) return;

    if (confirm(`确定要删除产品"${product.name}"吗？\n\n此操作不可撤销！`)) {
        try {
            await api.deleteProduct(id);
            showSuccess(`产品 "${product.name}" 已成功删除`);

            // 从本地状态中移除
            AppState.products = AppState.products.filter(p => p.id !== id);

            // 重新渲染产品列表
            renderProducts();

            // 如果是仪表盘页面，也刷新仪表盘数据
            if (AppState.currentPage === 'dashboard') {
                await loadDashboardData();
            }

        } catch (error) {
            console.error('删除产品失败:', error);
            showError('删除产品失败: ' + error.message);
        }
    }
}

/**
 * 加载仪表盘数据
 */
async function loadDashboardData() {
    try {
        const data = await api.getDashboardStats();
        updateDashboard(data);
    } catch (error) {
        console.error('加载仪表盘数据失败:', error);
    }
}

/**
 * 显示加载状态
 */
function showLoading(elementId) {
    const element = document.getElementById(elementId);
    if (element) {
        element.innerHTML = '<tr><td colspan="8" class="loading">加载中...</td></tr>';
    }
}

/**
 * 显示成功消息
 */
function showSuccess(message) {
    // 简单的成功消息显示
    alert(message);
}

/**
 * 显示错误消息
 */
function showError(message) {
    // 简单的错误消息显示
    alert('错误: ' + message);
}

/**
 * 工具函数：HTML转义
 */
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

/**
 * 工具函数：防抖
 */
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

/**
 * 工具函数：获取库存状态文本
 */
function getStockStatusText(status) {
    const statusMap = {
        'in_stock': '有库存',
        'low_stock': '库存不足',
        'out_of_stock': '缺货'
    };
    return statusMap[status] || status;
}

/**
 * 加载模拟数据（后备方案）
 */
function loadMockData() {
    AppState.categories = [
        { id: 1, name: '电子产品', description: '电子设备和配件' },
        { id: 2, name: '办公用品', description: '办公所需用品' }
    ];

    AppState.suppliers = [
        { id: 1, name: '默认供应商', contact_person: '采购部', phone: '400-000-0000' }
    ];

    const mockDashboardData = {
        total_products: 0,
        total_inventory_value: 0,
        low_stock_count: 0,
        out_of_stock_count: 0
    };

    updateDashboard(mockDashboardData);
    populateCategoryFilter();
    loadMockProducts();
}

/**
 * 加载模拟产品数据
 */
function loadMockProducts() {
    AppState.products = [];
    AppState.pagination = { page: 1, size: 20, total: 0, pages: 0 };
    renderProducts();
    renderPagination();
}

/**
 * 加载分类列表
 */
async function loadCategories() {
    try {
        const data = await api.getCategories();
        AppState.categories = data;
        renderCategories();
    } catch (error) {
        console.error('加载分类列表失败:', error);
        showError('加载分类列表失败: ' + error.message);
        loadMockCategories();
    }
}

/**
 * 渲染分类列表
 */
function renderCategories() {
    const container = Elements.categoriesList;

    if (AppState.categories.length === 0) {
        container.innerHTML = '<div class="loading">暂无分类数据</div>';
        return;
    }

    container.innerHTML = `
        <div class="table-container">
            <table class="categories-table">
                <thead>
                    <tr>
                        <th>分类名称</th>
                        <th>描述</th>
                        <th>产品数量</th>
                        <th>创建时间</th>
                        <th>操作</th>
                    </tr>
                </thead>
                <tbody>
                    ${AppState.categories.map(category => `
                        <tr>
                            <td>${escapeHtml(category.name)}</td>
                            <td>${escapeHtml(category.description || '-')}</td>
                            <td>${category.product_count || 0}</td>
                            <td>${formatDate(category.created_at)}</td>
                            <td>
                                <div class="action-buttons">
                                    <button class="btn btn-sm btn-secondary" onclick="editCategory(${category.id})">编辑</button>
                                    <button class="btn btn-sm btn-danger" onclick="deleteCategory(${category.id})">删除</button>
                                </div>
                            </td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        </div>
    `;
}

/**
 * 显示分类模态框
 */
function showCategoryModal(category = null) {
    Elements.modalTitle.textContent = category ? '编辑分类' : '添加分类';

    Elements.modalBody.innerHTML = `
        <form id="category-form">
            <div class="form-group">
                <label class="form-label" for="category-name">分类名称 *</label>
                <input type="text" id="category-name" class="form-input"
                       value="${category?.name || ''}" required>
            </div>

            <div class="form-group">
                <label class="form-label" for="category-description">描述</label>
                <textarea id="category-description" class="form-input" rows="3">${category?.description || ''}</textarea>
            </div>

            <div class="form-actions">
                <button type="button" class="btn btn-secondary" onclick="hideModal()">取消</button>
                <button type="submit" class="btn btn-primary">${category ? '更新' : '保存'}</button>
            </div>
        </form>
    `;

    Elements.modalOverlay.classList.remove('hidden');

    // 绑定表单提交事件
    document.getElementById('category-form').addEventListener('submit', handleCategorySubmit);
}

/**
 * 处理分类表单提交
 */
async function handleCategorySubmit(e) {
    e.preventDefault();

    const formData = {
        name: document.getElementById('category-name').value,
        description: document.getElementById('category-description').value || null
    };

    try {
        await api.createCategory(formData);
        showSuccess('分类保存成功！');
        hideModal();
        await loadCategories();
    } catch (error) {
        console.error('保存分类失败:', error);
        showError('保存分类失败: ' + error.message);
    }
}

/**
 * 编辑分类
 */
function editCategory(id) {
    const category = AppState.categories.find(c => c.id === id);
    if (category) {
        showCategoryModal(category);
    }
}

/**
 * 删除分类
 */
function deleteCategory(id) {
    const category = AppState.categories.find(c => c.id === id);
    if (!category) return;

    if (confirm(`确定要删除分类"${category.name}"吗？`)) {
        // TODO: 实现实际的删除逻辑
        console.log('删除分类:', id);
        showSuccess('分类删除成功！（功能待实现）');
        loadCategories();
    }
}

/**
 * 加载供应商列表
 */
async function loadSuppliers() {
    try {
        const data = await api.getSuppliers();
        AppState.suppliers = data;
        renderSuppliers();
    } catch (error) {
        console.error('加载供应商列表失败:', error);
        showError('加载供应商列表失败: ' + error.message);
        loadMockSuppliers();
    }
}

/**
 * 渲染供应商列表
 */
function renderSuppliers() {
    const container = Elements.suppliersList;

    if (AppState.suppliers.length === 0) {
        container.innerHTML = '<div class="loading">暂无供应商数据</div>';
        return;
    }

    container.innerHTML = `
        <div class="table-container">
            <table class="suppliers-table">
                <thead>
                    <tr>
                        <th>供应商名称</th>
                        <th>联系人</th>
                        <th>电话</th>
                        <th>邮箱</th>
                        <th>产品数量</th>
                        <th>创建时间</th>
                        <th>操作</th>
                    </tr>
                </thead>
                <tbody>
                    ${AppState.suppliers.map(supplier => `
                        <tr>
                            <td>${escapeHtml(supplier.name)}</td>
                            <td>${escapeHtml(supplier.contact_person || '-')}</td>
                            <td>${escapeHtml(supplier.phone || '-')}</td>
                            <td>${escapeHtml(supplier.email || '-')}</td>
                            <td>${supplier.product_count || 0}</td>
                            <td>${formatDate(supplier.created_at)}</td>
                            <td>
                                <div class="action-buttons">
                                    <button class="btn btn-sm btn-secondary" onclick="editSupplier(${supplier.id})">编辑</button>
                                    <button class="btn btn-sm btn-danger" onclick="deleteSupplier(${supplier.id})">删除</button>
                                </div>
                            </td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        </div>
    `;
}

/**
 * 显示供应商模态框
 */
function showSupplierModal(supplier = null) {
    Elements.modalTitle.textContent = supplier ? '编辑供应商' : '添加供应商';

    Elements.modalBody.innerHTML = `
        <form id="supplier-form">
            <div class="form-group">
                <label class="form-label" for="supplier-name">供应商名称 *</label>
                <input type="text" id="supplier-name" class="form-input"
                       value="${supplier?.name || ''}" required>
            </div>

            <div class="form-group">
                <label class="form-label" for="contact-person">联系人</label>
                <input type="text" id="contact-person" class="form-input"
                       value="${supplier?.contact_person || ''}">
            </div>

            <div class="form-group">
                <label class="form-label" for="phone">电话</label>
                <input type="tel" id="phone" class="form-input"
                       value="${supplier?.phone || ''}">
            </div>

            <div class="form-group">
                <label class="form-label" for="email">邮箱</label>
                <input type="email" id="email" class="form-input"
                       value="${supplier?.email || ''}">
            </div>

            <div class="form-group">
                <label class="form-label" for="address">地址</label>
                <input type="text" id="address" class="form-input"
                       value="${supplier?.address || ''}">
            </div>

            <div class="form-group">
                <label class="form-label" for="lead-time">交货期（天）</label>
                <input type="number" id="lead-time" class="form-input"
                       value="${supplier?.lead_time || 7}" min="1">
            </div>

            <div class="form-group">
                <label class="form-label" for="supplier-notes">备注</label>
                <textarea id="supplier-notes" class="form-input" rows="3">${supplier?.notes || ''}</textarea>
            </div>

            <div class="form-actions">
                <button type="button" class="btn btn-secondary" onclick="hideModal()">取消</button>
                <button type="submit" class="btn btn-primary">${supplier ? '更新' : '保存'}</button>
            </div>
        </form>
    `;

    Elements.modalOverlay.classList.remove('hidden');

    // 绑定表单提交事件
    document.getElementById('supplier-form').addEventListener('submit', handleSupplierSubmit);
}

/**
 * 处理供应商表单提交
 */
async function handleSupplierSubmit(e) {
    e.preventDefault();

    const formData = {
        name: document.getElementById('supplier-name').value,
        contact_person: document.getElementById('contact-person').value || null,
        phone: document.getElementById('phone').value || null,
        email: document.getElementById('email').value || null,
        address: document.getElementById('address').value || null,
        lead_time: parseInt(document.getElementById('lead-time').value) || 7,
        notes: document.getElementById('supplier-notes').value || null
    };

    try {
        await api.createSupplier(formData);
        showSuccess('供应商保存成功！');
        hideModal();
        await loadSuppliers();
    } catch (error) {
        console.error('保存供应商失败:', error);
        showError('保存供应商失败: ' + error.message);
    }
}

/**
 * 编辑供应商
 */
function editSupplier(id) {
    const supplier = AppState.suppliers.find(s => s.id === id);
    if (supplier) {
        showSupplierModal(supplier);
    }
}

/**
 * 删除供应商
 */
function deleteSupplier(id) {
    const supplier = AppState.suppliers.find(s => s.id === id);
    if (!supplier) return;

    if (confirm(`确定要删除供应商"${supplier.name}"吗？`)) {
        // TODO: 实现实际的删除逻辑
        console.log('删除供应商:', id);
        showSuccess('供应商删除成功！（功能待实现）');
        loadSuppliers();
    }
}

/**
 * 加载模拟分类数据（后备方案）
 */
function loadMockCategories() {
    AppState.categories = [
        { id: 1, name: '电子产品', description: '电子设备和配件', product_count: 0, created_at: new Date().toISOString() },
        { id: 2, name: '办公用品', description: '办公所需用品', product_count: 0, created_at: new Date().toISOString() }
    ];
    renderCategories();
}

/**
 * 加载模拟供应商数据（后备方案）
 */
function loadMockSuppliers() {
    AppState.suppliers = [
        {
            id: 1,
            name: '默认供应商',
            contact_person: '采购部',
            phone: '400-000-0000',
            email: 'purchase@example.com',
            product_count: 0,
            created_at: new Date().toISOString()
        }
    ];
    renderSuppliers();
}

/**
 * 工具函数：格式化日期
 */
function formatDate(dateString) {
    if (!dateString) return '-';
    const date = new Date(dateString);
    return date.toLocaleDateString('zh-CN') + ' ' + date.toLocaleTimeString('zh-CN', {
        hour: '2-digit',
        minute: '2-digit'
    });
}

// 启动应用
document.addEventListener('DOMContentLoaded', initApp);