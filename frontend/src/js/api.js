/**
 * API客户端模块
 * 处理与后端API的所有通信
 */

class InventoryAPI {
    constructor() {
        this.baseURL = apiConfig.getAPIURL();
        this.timeout = 30000; // 30秒超时
    }

    /**
     * 通用HTTP请求方法
     */
    async request(url, options = {}) {
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), this.timeout);

        try {
            console.log('API请求:', url, options); // 调试日志

            const response = await fetch(url, {
                ...options,
                signal: controller.signal,
                headers: {
                    'Content-Type': 'application/json',
                    ...options.headers
                }
            });

            clearTimeout(timeoutId);
            console.log('API响应:', response.status, response.statusText); // 调试日志

            if (!response.ok) {
                const errorData = await response.json().catch(() => ({}));
                console.error('API错误:', errorData); // 调试日志
                throw new Error(errorData.message || `HTTP ${response.status} - ${response.statusText}`);
            }

            return await response.json();
        } catch (error) {
            clearTimeout(timeoutId);

            if (error.name === 'AbortError') {
                throw new Error('请求超时，请检查网络连接');
            }

            console.error('API请求失败:', error); // 调试日志
            throw error;
        }
    }

    /**
     * 健康检查
     */
    async healthCheck() {
        const healthURL = apiConfig.getHealthURL();
        console.log('🔍 开始健康检查，URL:', healthURL);
        try {
            const result = await this.request(healthURL);
            console.log('✅ 健康检查成功:', result);
            return result;
        } catch (error) {
            console.error('❌ 健康检查失败:', error);
            throw error;
        }
    }

    /**
     * 获取产品列表
     */
    async getProducts(params = {}) {
        const cleanParams = {};

        // 只添加有值的参数
        if (params.page) cleanParams.page = params.page;
        if (params.size) cleanParams.size = params.size;
        if (params.search && params.search.trim()) cleanParams.search = params.search.trim();
        if (params.category_id && params.category_id !== '' && params.category_id !== '0') cleanParams.category_id = params.category_id;
        if (params.supplier_id && params.supplier_id !== '' && params.supplier_id !== '0') cleanParams.supplier_id = params.supplier_id;
        if (params.stock_status && params.stock_status.trim()) cleanParams.stock_status = params.stock_status.trim();

        const queryString = new URLSearchParams(cleanParams).toString();

        return this.request(`${this.baseURL}/products/?${queryString}`);
    }

    /**
     * 获取产品详情
     */
    async getProduct(id) {
        return this.request(`${this.baseURL}/products/${id}`);
    }

    /**
     * 创建产品
     */
    async createProduct(productData) {
        return this.request(`${this.baseURL}/products/`, {
            method: 'POST',
            body: JSON.stringify(productData)
        });
    }

    /**
     * 更新产品
     */
    async updateProduct(id, productData) {
        return this.request(`${this.baseURL}/products/${id}`, {
            method: 'PUT',
            body: JSON.stringify(productData)
        });
    }

    /**
     * 删除产品
     */
    async deleteProduct(id) {
        return this.request(`${this.baseURL}/products/${id}`, {
            method: 'DELETE'
        });
    }

    /**
     * 搜索产品
     */
    async searchProducts(query, options = {}) {
        const params = new URLSearchParams({
            q: query,
            limit: options.limit || 50,
            ...options
        }).toString();

        return this.request(`${this.baseURL}/products/search/?${params}`);
    }

    /**
     * 获取分类列表
     */
    async getCategories() {
        return this.request(`${this.baseURL}/categories/`);
    }

    /**
     * 创建分类
     */
    async createCategory(categoryData) {
        return this.request(`${this.baseURL}/categories/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(categoryData)
        });
    }

    /**
     * 获取分类详情
     */
    async getCategory(categoryId) {
        return this.request(`${this.baseURL}/categories/${categoryId}`);
    }

    /**
     * 更新分类
     */
    async updateCategory(categoryId, categoryData) {
        return this.request(`${this.baseURL}/categories/${categoryId}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(categoryData)
        });
    }

    /**
     * 删除分类
     */
    async deleteCategory(categoryId) {
        return this.request(`${this.baseURL}/categories/${categoryId}`, {
            method: 'DELETE'
        });
    }

    /**
     * 获取供应商列表
     */
    async getSuppliers() {
        return this.request(`${this.baseURL}/suppliers/`);
    }

    /**
     * 创建供应商
     */
    async createSupplier(supplierData) {
        return this.request(`${this.baseURL}/suppliers/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(supplierData)
        });
    }

    /**
     * 获取供应商详情
     */
    async getSupplier(supplierId) {
        return this.request(`${this.baseURL}/suppliers/${supplierId}`);
    }

    /**
     * 更新供应商
     */
    async updateSupplier(supplierId, supplierData) {
        return this.request(`${this.baseURL}/suppliers/${supplierId}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(supplierData)
        });
    }

    /**
     * 删除供应商
     */
    async deleteSupplier(supplierId) {
        return this.request(`${this.baseURL}/suppliers/${supplierId}`, {
            method: 'DELETE'
        });
    }

    /**
     * 获取仪表盘统计数据
     */
    async getDashboardStats() {
        return this.request(`${this.baseURL}/dashboard/stats`);
    }
}

// 创建全局API实例
const api = new InventoryAPI();

// 导出API实例
if (typeof module !== 'undefined' && module.exports) {
    module.exports = api;
} else {
    window.api = api;
}