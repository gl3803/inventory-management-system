#!/usr/bin/env python3
"""
库存管理系统Docker启动脚本
专门为Docker容器环境优化的启动脚本
"""

import os
import sys
import subprocess
import time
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

class DockerInventoryManager:
    def __init__(self):
        self.backend_process = None
        self.frontend_process = None
        self.running = True
        self.is_docker = os.getenv('DOCKER_ENV', 'false').lower() == 'true'

    def print_header(self):
        """打印启动头部信息"""
        print(f"\n{Colors.BOLD}{Colors.CYAN}{'='*60}")
        if self.is_docker:
            print(f"🐳 库存管理系统 - Docker容器版本")
        else:
            print(f"📦 库存管理系统 - 一键启动脚本")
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

    def check_environment(self):
        """检查运行环境"""
        if self.is_docker:
            self.print_success("Docker环境检测通过")
            print(f"   🐳 容器运行中")
        else:
            self.print_status("本地环境", Colors.BLUE)

        # 检查必要的目录
        if not Path("backend").exists():
            self.print_error("后端目录不存在")
            return False

        if not Path("frontend/src").exists():
            self.print_error("前端目录不存在")
            return False

        return True

    def start_backend(self):
        """启动后端服务"""
        self.print_status("启动后端服务...", Colors.BLUE)

        try:
            # 在Docker环境中，绑定到0.0.0.0
            self.backend_process = subprocess.Popen(
                [sys.executable, "-m", "uvicorn", "src.main:app",
                 "--host", "0.0.0.0", "--port", "8000"],
                cwd="backend",
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True,
                bufsize=1
            )

            # 启动线程监控后端输出
            threading.Thread(target=self.monitor_backend, daemon=True).start()

            # 等待后端启动
            time.sleep(5)

            if self.backend_process.poll() is None:
                self.print_success("后端服务启动成功")
                if self.is_docker:
                    print(f"   📍 API地址: {Colors.CYAN}http://0.0.0.0:8000{Colors.END}")
                    print(f"   📚 API文档: {Colors.CYAN}http://0.0.0.0:8000/docs{Colors.END}")
                else:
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
            # 在Docker环境中，绑定到0.0.0.0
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
                if self.is_docker:
                    print(f"   🌐 前端地址: {Colors.CYAN}http://0.0.0.0:3000{Colors.END}")
                else:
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
        time.sleep(3)

    def print_access_info(self):
        """打印访问信息"""
        print(f"\n{Colors.BOLD}{Colors.GREEN}🎉 库存管理系统启动成功！{Colors.END}")
        print(f"{Colors.CYAN}{'='*60}{Colors.END}")

        if self.is_docker:
            print(f"📱 前端界面: {Colors.BLUE}http://0.0.0.0:3000{Colors.END}")
            print(f"🔧 后端API:  {Colors.BLUE}http://0.0.0.0:8000{Colors.END}")
            print(f"📖 API文档:  {Colors.BLUE}http://0.0.0.0:8000/docs{Colors.END}")
            print(f"💚 健康检查: {Colors.BLUE}http://0.0.0.0:8000/health{Colors.END}")
            print(f"\n{Colors.YELLOW}🐳 Docker访问说明:{Colors.END}")
            print(f"  • 主机访问前端: http://localhost:3000")
            print(f"  • 主机访问后端: http://localhost:8000")
        else:
            print(f"📱 前端界面: {Colors.BLUE}http://localhost:3000{Colors.END}")
            print(f"🔧 后端API:  {Colors.BLUE}http://localhost:8000{Colors.END}")
            print(f"📖 API文档:  {Colors.BLUE}http://localhost:8000/docs{Colors.END}")
            print(f"💚 健康检查: {Colors.BLUE}http://localhost:8000/health{Colors.END}")

        print(f"{Colors.CYAN}{'='*60}{Colors.END}")
        print(f"\n{Colors.YELLOW}💡 使用提示:{Colors.END}")
        print(f"  • 按 {Colors.BOLD}Ctrl+C{Colors.END} 停止所有服务")
        if self.is_docker:
            print(f"  • 容器会自动重启服务")
        else:
            print(f"  • 前端和后端会自动重启（代码修改时）")
        print(f"  • 后端API请求日志会实时显示（📡表示API请求）")
        print(f"  • 不同颜色表示不同类型的日志信息")
        print()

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

        # 检查环境
        if not self.check_environment():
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
    # 设置Python路径
    os.environ['PYTHONPATH'] = '/app/backend'

    # 创建管理器并运行
    manager = DockerInventoryManager()
    manager.run()

if __name__ == "__main__":
    main()