#!/usr/bin/env python3
"""
库存管理系统一键启动脚本

自动启动前端和后端服务，支持依赖检查、自动安装和浏览器打开
"""

import os
import sys
import subprocess
import time
import webbrowser
import threading
import signal
from pathlib import Path

# ANSI颜色代码
class Colors:
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    PURPLE = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    BOLD = '\033[1m'
    END = '\033[0m'

class InventoryManager:
    def __init__(self):
        self.backend_process = None
        self.frontend_process = None
        self.running = True

    def print_header(self):
        """打印启动头部信息"""
        print(f"\n{Colors.BOLD}{Colors.CYAN}{'='*60}")
        print(f"📦  库存管理系统 - 一键启动脚本")
        print(f"{'='*60}{Colors.END}")
        print(f"{Colors.GREEN}✨ 正在启动库存管理系统...{Colors.END}")
        print(f"{Colors.CYAN}📝 日志图标说明: 📡API请求 ℹ️INFO ⚠️警告 🔥错误 🌐前端{Colors.END}\n")

    def print_status(self, message, color=Colors.WHITE):
        """打印状态信息"""
        print(f"{color}🔄 {message}{Colors.END}")

    def print_success(self, message):
        """打印成功信息"""
        print(f"{Colors.GREEN}✅ {message}{Colors.END}")

    def print_error(self, message):
        """打印错误信息"""
        print(f"{Colors.RED}❌ {message}{Colors.END}")

    def print_warning(self, message):
        """打印警告信息"""
        print(f"{Colors.YELLOW}⚠️  {message}{Colors.END}")

    def check_python_version(self):
        """检查Python版本"""
        version = sys.version_info
        if version.major < 3 or (version.major == 3 and version.minor < 11):
            self.print_error(f"需要Python 3.11+，当前版本: {version.major}.{version.minor}.{version.micro}")
            return False
        self.print_success(f"Python版本: {version.major}.{version.minor}.{version.micro}")
        return True

    def check_dependencies(self):
        """检查系统依赖"""
        self.print_status("检查系统依赖...", Colors.BLUE)

        # 检查必要的目录
        if not Path("backend").exists():
            self.print_error("后端目录不存在")
            return False

        if not Path("frontend/src").exists():
            self.print_error("前端目录不存在")
            return False

        # 检查后端依赖文件
        requirements_file = Path("backend/requirements.txt")
        if requirements_file.exists():
            self.print_status("检查后端依赖...", Colors.BLUE)
            try:
                # 检查是否有uvicorn
                result = subprocess.run([sys.executable, "-c", "import uvicorn"],
                             check=True, capture_output=True, cwd="backend")
                self.print_success("后端依赖检查通过")
            except subprocess.CalledProcessError:
                self.print_warning("建议安装后端依赖:")
                print(f"   cd backend")
                print(f"   pip install -r requirements.txt")
                print()

        return True

    def start_backend(self):
        """启动后端服务"""
        self.print_status("启动后端服务...", Colors.BLUE)

        try:
            # 切换到后端目录并启动uvicorn
            self.backend_process = subprocess.Popen(
                [sys.executable, "-m", "uvicorn", "src.main:app",
                 "--reload", "--host", "0.0.0.0", "--port", "8000"],
                cwd="backend",
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True,
                bufsize=1
            )

            # 启动线程监控后端输出
            threading.Thread(target=self.monitor_backend, daemon=True).start()

            # 等待后端启动
            time.sleep(3)

            if self.backend_process.poll() is None:
                self.print_success("后端服务启动成功")
                print(f"   📍 API地址: {Colors.CYAN}http://localhost:8000{Colors.END}")
                print(f"   📚 API文档: {Colors.CYAN}http://localhost:8000/docs{Colors.END}")
                return True
            else:
                self.print_error("后端服务启动失败")
                return False

        except Exception as e:
            self.print_error(f"启动后端服务失败: {e}")
            return False

    def start_frontend(self):
        """启动前端服务"""
        self.print_status("启动前端服务...", Colors.BLUE)

        try:
            # 切换到前端目录并启动HTTP服务器
            self.frontend_process = subprocess.Popen(
                [sys.executable, "-m", "http.server", "3000"],
                cwd="frontend/src",
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True,
                bufsize=1
            )

            # 启动线程监控前端输出
            threading.Thread(target=self.monitor_frontend, daemon=True).start()

            # 等待前端启动
            time.sleep(2)

            if self.frontend_process.poll() is None:
                self.print_success("前端服务启动成功")
                print(f"   🌐 前端地址: {Colors.CYAN}http://localhost:3000{Colors.END}")
                return True
            else:
                self.print_error("前端服务启动失败")
                return False

        except Exception as e:
            self.print_error(f"启动前端服务失败: {e}")
            return False

    def monitor_backend(self):
        """监控后端服务输出"""
        if self.backend_process:
            for line in iter(self.backend_process.stdout.readline, ''):
                if not self.running:
                    break
                line = line.strip()

                # 根据日志类型设置不同的颜色和标记
                if "Application startup complete" in line:
                    print(f"{Colors.GREEN}✅ {line}{Colors.END}")
                elif "ERROR" in line.upper():
                    print(f"{Colors.RED}🔥 后端错误: {line}{Colors.END}")
                elif "WARNING" in line.upper():
                    print(f"{Colors.YELLOW}⚠️  后端警告: {line}{Colors.END}")
                elif "INFO" in line:
                    # 显示INFO级别的日志
                    print(f"{Colors.CYAN}ℹ️  {line}{Colors.END}")
                elif "GET" in line or "POST" in line or "PUT" in line or "DELETE" in line:
                    # 显示API请求日志
                    if "200 OK" in line:
                        print(f"{Colors.GREEN}📡 {line}{Colors.END}")
                    elif "307" in line:
                        print(f"{Colors.YELLOW}🔄 {line}{Colors.END}")
                    else:
                        print(f"{Colors.BLUE}📡 {line}{Colors.END}")
                elif line.startswith("Started"):
                    print(f"{Colors.GREEN}🚀 {line}{Colors.END}")
                elif line:
                    # 显示其他有内容的日志
                    print(f"{Colors.WHITE}📝 {line}{Colors.END}")

    def monitor_frontend(self):
        """监控前端服务输出"""
        if self.frontend_process:
            for line in iter(self.frontend_process.stdout.readline, ''):
                if not self.running:
                    break
                line = line.strip()
                if line:
                    # 显示前端服务器日志
                    print(f"{Colors.PURPLE}🌐 前端: {line}{Colors.END}")

    def wait_for_services(self):
        """等待服务启动"""
        self.print_status("等待服务完全启动...", Colors.BLUE)
        time.sleep(2)

    def print_access_info(self):
        """打印访问信息"""
        print(f"\n{Colors.BOLD}{Colors.GREEN}🎉 库存管理系统启动成功！{Colors.END}")
        print(f"{Colors.CYAN}{'='*60}{Colors.END}")
        print(f"📱 前端界面: {Colors.BLUE}http://localhost:3000{Colors.END}")
        print(f"🔧 后端API:  {Colors.BLUE}http://localhost:8000{Colors.END}")
        print(f"📖 API文档:  {Colors.BLUE}http://localhost:8000/docs{Colors.END}")
        print(f"💚 健康检查: {Colors.BLUE}http://localhost:8000/health{Colors.END}")
        print(f"{Colors.CYAN}{'='*60}{Colors.END}")
        print(f"\n{Colors.YELLOW}💡 使用提示:{Colors.END}")
        print(f"  • 按 {Colors.BOLD}Ctrl+C{Colors.END} 停止所有服务")
        print(f"  • 前端和后端会自动重启（代码修改时）")
        print(f"  • 后端API请求日志会实时显示（📡表示API请求）")
        print(f"  • 不同颜色表示不同类型的日志信息")
        print()

    def open_browser(self):
        """打开浏览器"""
        def delayed_open():
            time.sleep(3)
            try:
                webbrowser.open("http://localhost:3000")
                print(f"{Colors.GREEN}✅ 浏览器已打开前端界面{Colors.END}")
            except Exception as e:
                print(f"{Colors.YELLOW}⚠️ 无法自动打开浏览器: {e}{Colors.END}")

        threading.Thread(target=delayed_open, daemon=True).start()

    def cleanup(self):
        """清理资源"""
        self.print_status("正在停止服务...", Colors.YELLOW)

        if self.backend_process:
            self.backend_process.terminate()
            try:
                self.backend_process.wait(timeout=5)
                self.print_success("后端服务已停止")
            except subprocess.TimeoutExpired:
                self.backend_process.kill()
                self.print_warning("强制停止后端服务")

        if self.frontend_process:
            self.frontend_process.terminate()
            try:
                self.frontend_process.wait(timeout=5)
                self.print_success("前端服务已停止")
            except subprocess.TimeoutExpired:
                self.frontend_process.kill()
                self.print_warning("强制停止前端服务")

        self.print_success("所有服务已停止")

    def run(self):
        """运行主程序"""
        self.print_header()

        # 检查Python版本
        if not self.check_python_version():
            sys.exit(1)

        # 检查依赖
        if not self.check_dependencies():
            sys.exit(1)

        # 设置信号处理
        def signal_handler(signum, frame):
            print(f"\n{Colors.YELLOW}收到退出信号，正在停止服务...{Colors.END}")
            self.running = False
            self.cleanup()
            sys.exit(0)

        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)

        try:
            # 启动后端服务
            if not self.start_backend():
                sys.exit(1)

            # 启动前端服务
            if not self.start_frontend():
                self.cleanup()
                sys.exit(1)

            # 等待服务完全启动
            self.wait_for_services()

            # 打印访问信息
            self.print_access_info()

            # 打开浏览器
            self.open_browser()

            # 保持运行
            while self.running:
                time.sleep(1)

                # 检查进程状态
                if self.backend_process and self.backend_process.poll() is not None:
                    self.print_error("后端服务意外停止")
                    break

                if self.frontend_process and self.frontend_process.poll() is not None:
                    self.print_error("前端服务意外停止")
                    break

        except KeyboardInterrupt:
            pass
        except Exception as e:
            self.print_error(f"运行时错误: {e}")
        finally:
            self.cleanup()

def main():
    """主函数"""
    if sys.platform == "win32":
        # Windows系统设置
        os.system('chcp 65001 >nul')
        os.system('title 库存管理系统')

    manager = InventoryManager()
    manager.run()

if __name__ == "__main__":
    main()