/**
 * API配置模块
 * 自动检测运行环境并配置API地址
 */

// API配置类
class APIConfig {
    constructor() {
        this.baseURL = this.detectAPIBaseURL();
        this.timeout = 30000; // 30秒超时
    }

    detectAPIBaseURL() {
        const hostname = window.location.hostname;
        const port = window.location.port;

        // 检测运行环境
        const isDevelopment = hostname === 'localhost' || hostname === '127.0.0.1';
        const isDocker = (port === '3001' && hostname === '0.0.0.0') ||  // Docker前端端口
                         (hostname === '0.0.0.0' && port === '3000');  // Docker环境检测更严格

        let baseURL;

        if (isDevelopment) {
            // 本地开发环境
            baseURL = 'http://localhost:8000/api/v1';
        } else if (isDocker) {
            // Docker容器环境 - 只有在真正Docker环境下才使用8001端口
            baseURL = `http://${hostname}:8001/api/v1`;
        } else {
            // 外部访问或生产环境 - 使用相同的hostname，后端端口8000
            baseURL = `http://${hostname}:8000/api/v1`;
        }

        // 调试日志
        console.log('API配置检测:', {
            hostname,
            port,
            isDevelopment,
            isDocker,
            baseURL,
            userAgent: navigator.userAgent,
            location: window.location.href
        });

        return baseURL;
    }

    getAPIURL() {
        return this.baseURL;
    }

    getHealthURL() {
        return this.baseURL.replace('/api/v1', '/health');
    }

    // 获取环境信息
    getEnvironment() {
        const isDevelopment = window.location.hostname === 'localhost' ||
                             window.location.hostname === '127.0.0.1';

        if (isDevelopment) {
            return 'development';
        } else {
            return 'production';
        }
    }
}

// 创建全局API配置实例
const apiConfig = new APIConfig();

// 导出配置
if (typeof module !== 'undefined' && module.exports) {
    module.exports = apiConfig;
} else {
    window.apiConfig = apiConfig;
}