#!/usr/bin/env python3
"""
启动股票复盘系统Web应用
"""

import os
import sys
import subprocess
from pathlib import Path

def check_dependencies():
    """检查Web应用依赖"""
    print("检查Web应用依赖...")
    
    dependencies = [
        ('streamlit', 'Streamlit Web框架'),
        ('pandas', '数据处理'),
        ('plotly', '数据可视化'),
        ('openpyxl', 'Excel支持')
    ]
    
    missing = []
    for package, description in dependencies:
        try:
            __import__(package)
            print(f"  ✓ {package} - {description}")
        except ImportError:
            print(f"  ✗ {package} - {description} (未安装)")
            missing.append(package)
    
    return missing

def install_dependencies(missing_packages):
    """安装缺失的依赖"""
    if not missing_packages:
        return True
    
    print(f"\n安装缺失的依赖: {', '.join(missing_packages)}")
    
    try:
        # 尝试使用pip安装
        for package in missing_packages:
            print(f"正在安装 {package}...")
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])
        return True
    except subprocess.CalledProcessError as e:
        print(f"安装失败: {e}")
        print("\n请手动安装缺失的依赖:")
        print(f"pip install {' '.join(missing_packages)}")
        return False

def create_web_directories():
    """创建Web应用需要的目录"""
    print("\n创建Web应用目录...")
    
    base_dir = Path(__file__).parent
    web_dir = base_dir / "web"
    
    # 确保web目录存在
    if not web_dir.exists():
        print(f"  ✗ Web目录不存在: {web_dir}")
        return False
    
    print(f"  ✓ Web目录: {web_dir}")
    
    # 检查页面文件
    pages_dir = web_dir / "pages"
    required_pages = [
        'dashboard.py',
        'trades.py', 
        'watchlist.py',
        'review.py',
        'analysis.py',
        'settings.py'
    ]
    
    missing_pages = []
    for page in required_pages:
        page_path = pages_dir / page
        if page_path.exists():
            print(f"  ✓ 页面: {page}")
        else:
            print(f"  ✗ 页面缺失: {page}")
            missing_pages.append(page)
    
    if missing_pages:
        print(f"\n缺失页面文件: {', '.join(missing_pages)}")
        print("请确保所有页面文件都已创建")
        return False
    
    return True

def start_web_app():
    """启动Web应用"""
    print("\n启动股票复盘系统Web应用...")
    print("=" * 60)
    
    web_app_path = Path(__file__).parent / "web" / "main.py"
    
    if not web_app_path.exists():
        print(f"错误: Web应用文件不存在: {web_app_path}")
        return False
    
    print(f"Web应用文件: {web_app_path}")
    print("\nStreamlit应用即将启动...")
    print("请稍等，浏览器将自动打开")
    print("如果浏览器没有自动打开，请访问: http://localhost:8501")
    print("\n按 Ctrl+C 停止应用")
    print("=" * 60)
    
    try:
        # 启动Streamlit应用
        subprocess.run([
            sys.executable, '-m', 'streamlit', 'run',
            str(web_app_path),
            '--server.port', '8501',
            '--server.address', 'localhost',
            '--theme.base', 'light',
            '--browser.serverAddress', 'localhost'
        ])
        return True
    except KeyboardInterrupt:
        print("\nWeb应用已停止")
        return True
    except Exception as e:
        print(f"启动Web应用失败: {e}")
        return False

def main():
    """主函数"""
    print("股票复盘系统 - Web应用启动器")
    print("=" * 60)
    
    # 检查依赖
    missing = check_dependencies()
    
    if missing:
        if not install_dependencies(missing):
            print("\n依赖安装失败，无法启动Web应用")
            return
    
    # 创建目录结构
    if not create_web_directories():
        print("\n目录结构不完整，无法启动Web应用")
        return
    
    # 启动Web应用
    start_web_app()

if __name__ == "__main__":
    main()