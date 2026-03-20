#!/usr/bin/env python3
"""
股票复盘系统启动脚本
简化启动流程
"""

import sys
import subprocess
from pathlib import Path

def print_banner():
    """打印欢迎横幅"""
    banner = """
    ╔══════════════════════════════════════════════════════╗
    ║                股票复盘系统 v1.0                      ║
    ║                                                      ║
    ║  功能:                                              ║
    ║  1. 导入交易记录     2. 添加操作原因                ║
    ║  3. 指数复盘便签     4. 股票观察池                  ║
    ║  5. 历史观察池       6. 全局预览                    ║
    ╚══════════════════════════════════════════════════════╝
    """
    print(banner)

def check_dependencies():
    """检查依赖"""
    try:
        import pandas
        print("✓ pandas 已安装")
    except ImportError:
        print("✗ pandas 未安装，正在安装...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pandas"])
    
    try:
        import sqlite3
        print("✓ sqlite3 已安装")
    except ImportError:
        print("✗ sqlite3 未安装")
    
    # 检查openpyxl（可选）
    try:
        import openpyxl
        print("✓ openpyxl 已安装（Excel支持）")
    except ImportError:
        print("⚠ openpyxl 未安装（Excel导出功能受限）")

def setup_directories():
    """设置目录结构"""
    base_dir = Path(__file__).parent
    directories = [
        base_dir / "data",
        base_dir / "reports",
        base_dir / "templates",
        base_dir / "templates/trade_templates",
        base_dir / "backups"
    ]
    
    for directory in directories:
        if not directory.exists():
            directory.mkdir(parents=True, exist_ok=True)
            print(f"创建目录: {directory.relative_to(base_dir)}")

def generate_templates():
    """生成模板文件"""
    from config import Config
    
    config = Config()
    
    # 生成交易模板
    formats = ['csv', 'excel', 'json']
    for fmt in formats:
        try:
            config.save_trade_template(fmt)
        except Exception as e:
            print(f"生成{fmt}模板失败: {e}")
    
    # 生成复盘模板
    try:
        config.save_review_template()
    except Exception as e:
        print(f"生成复盘模板失败: {e}")

def show_quick_start():
    """显示快速开始指南"""
    print("\n" + "="*60)
    print("快速开始指南")
    print("="*60)
    
    print("\n1. 交互式模式:")
    print("   python main.py")
    
    print("\n2. 命令行模式:")
    print("   python cli.py --help")
    
    print("\n3. 常用命令:")
    print("   # 导入示例数据")
    print("   python cli.py import example_trades.csv")
    print("   ")
    print("   # 查看统计")
    print("   python cli.py stats")
    print("   ")
    print("   # 导出报告")
    print("   python cli.py export --output 我的复盘报告.xlsx")
    
    print("\n4. 模板文件位置:")
    print("   templates/trade_templates/ - 交易记录模板")
    print("   templates/review_template.md - 复盘模板")
    
    print("\n5. 数据文件位置:")
    print("   data/stock_review.db - 数据库文件")
    print("   reports/ - 报告输出目录")
    print("   backups/ - 备份文件目录")

def main():
    """主函数"""
    print_banner()
    
    print("\n正在初始化系统...")
    print("-" * 40)
    
    # 检查依赖
    print("检查依赖:")
    check_dependencies()
    
    # 设置目录
    print("\n设置目录结构:")
    setup_directories()
    
    # 生成模板
    print("\n生成模板文件:")
    generate_templates()
    
    # 显示快速开始指南
    show_quick_start()
    
    # 询问用户要做什么
    print("\n" + "="*60)
    print("请选择操作:")
    print("1. 启动交互式界面")
    print("2. 查看命令行帮助")
    print("3. 导入示例数据")
    print("4. 退出")
    
    choice = input("\n请输入选项 (1-4): ").strip()
    
    if choice == '1':
        print("\n启动交互式界面...")
        from data.stock_review_system import main as main_app
        main_app()
    
    elif choice == '2':
        print("\n显示命令行帮助...")
        subprocess.run([sys.executable, "cli.py", "--help"])
    
    elif choice == '3':
        print("\n导入示例数据...")
        from data.stock_review_system import StockReviewSystem
        system = StockReviewSystem()
        
        example_file = Path(__file__).parent / "example_trades.csv"
        if example_file.exists():
            success = system.import_trade_records(str(example_file))
            if success:
                print("示例数据导入成功!")
                
                # 添加一些示例观察池
                system.add_to_watchlist("000001", "平安银行", "银行龙头")
                system.add_to_watchlist("600036", "招商银行", "零售银行")
                system.add_to_watchlist("600519", "贵州茅台", "白酒龙头")
                
                # 添加示例复盘
                system.add_daily_review(
                    "2024-01-24",
                    "上证指数上涨0.8%，创业板指上涨1.2%",
                    "金融、消费板块领涨，科技股表现分化",
                    "持有银行股表现良好，白酒股获利了结",
                    "关注成交量变化，控制仓位在70%以下"
                )
                
                print("\n系统已准备好，可以开始使用了!")
                print("运行 'python cli.py stats' 查看统计")
        else:
            print("示例文件不存在")
    
    elif choice == '4':
        print("\n感谢使用股票复盘系统!")
    
    else:
        print("\n无效选项")

if __name__ == "__main__":
    main()