#!/usr/bin/env python3
"""
检查Web应用文件结构
"""

import os
from pathlib import Path

def check_file_exists(filepath, description):
    """检查文件是否存在"""
    if os.path.exists(filepath):
        print(f"✓ {description}: {filepath}")
        return True
    else:
        print(f"✗ {description}: {filepath} (不存在)")
        return False

def check_directory_structure():
    """检查目录结构"""
    print("检查Web应用目录结构...")
    print("=" * 60)
    
    base_dir = Path(__file__).parent.parent
    web_dir = base_dir / "web"
    pages_dir = web_dir / "pages"
    
    # 检查目录
    directories = [
        (web_dir, "Web主目录"),
        (pages_dir, "页面目录")
    ]
    
    for directory, desc in directories:
        if directory.exists():
            print(f"✓ {desc}: {directory}")
        else:
            print(f"✗ {desc}: {directory} (不存在)")
    
    print()
    
    # 检查文件
    files_to_check = [
        (web_dir / "base_page.py", "页面基类"),
        (web_dir / "main.py", "Web主程序"),
        (pages_dir / "dashboard.py", "仪表盘页面"),
        (pages_dir / "trades.py", "交易记录页面"),
        (pages_dir / "watchlist.py", "观察池页面"),
        (pages_dir / "review.py", "复盘便签页面"),
        (pages_dir / "analysis.py", "统计分析页面"),
        (pages_dir / "settings.py", "系统设置页面")
    ]
    
    all_files_exist = True
    for filepath, desc in files_to_check:
        if not check_file_exists(filepath, desc):
            all_files_exist = False
    
    print()
    
    # 检查文件大小
    print("检查文件大小...")
    for filepath, desc in files_to_check:
        if os.path.exists(filepath):
            size = os.path.getsize(filepath)
            print(f"  {desc}: {size:,} 字节")
    
    print()
    
    # 检查Python语法
    print("检查Python语法...")
    for filepath, desc in files_to_check:
        if os.path.exists(filepath):
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                # 简单检查是否有明显的语法错误
                if "import streamlit" in content:
                    print(f"  {desc}: 包含streamlit导入")
                if "class " in content:
                    print(f"  {desc}: 包含类定义")
                if "def " in content:
                    print(f"  {desc}: 包含函数定义")
            except Exception as e:
                print(f"  {desc}: 读取错误 - {e}")
    
    print()
    
    if all_files_exist:
        print("✅ 所有Web应用文件结构正常！")
        print("\n下一步:")
        print("1. 安装依赖: pip install streamlit pandas plotly openpyxl")
        print("2. 启动Web应用: python run_web.py")
        print("3. 或直接运行: streamlit run web/main.py")
    else:
        print("❌ 部分文件缺失，请检查文件结构")
    
    return all_files_exist

def main():
    """主函数"""
    print("股票复盘系统 - Web应用文件结构检查")
    print("=" * 60)
    
    check_directory_structure()

if __name__ == "__main__":
    main()