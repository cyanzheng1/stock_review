#!/usr/bin/env python3
"""
测试股票复盘系统基本功能
"""

import os
import sys
import tempfile
import shutil
from pathlib import Path

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_basic_functionality():
    """测试基本功能"""
    print("测试股票复盘系统基本功能...")
    print("=" * 60)
    
    # 创建临时目录
    temp_dir = tempfile.mkdtemp(prefix="stock_review_test_")
    print(f"使用临时目录: {temp_dir}")
    
    try:
        # 复制必要文件到临时目录
        test_files = ["main.py", "config.py", "utils.py", "example_trades.csv"]
        for file in test_files:
            src = Path(__file__).parent / file
            if src.exists():
                dst = Path(temp_dir) / file
                shutil.copy2(src, dst)
        
        # 切换到临时目录
        original_dir = os.getcwd()
        os.chdir(temp_dir)
        
        # 测试导入模块
        print("\n1. 测试导入模块...")
        try:
            from data.stock_review_system_back import StockReviewSystem
            from utils import StockUtils
            from config import Config
            print("✓ 模块导入成功")
        except ImportError as e:
            print(f"✗ 模块导入失败: {e}")
            return False
        
        # 测试系统初始化
        print("\n2. 测试系统初始化...")
        try:
            system = StockReviewSystem("test.db")
            print("✓ 系统初始化成功")
        except Exception as e:
            print(f"✗ 系统初始化失败: {e}")
            return False
        
        # 测试导入交易记录
        print("\n3. 测试导入交易记录...")
        if Path("../templates/trade_templates/example_trades.csv").exists():
            try:
                success = system.import_trade_records("example_trades.csv")
                if success:
                    print("✓ 交易记录导入成功")
                else:
                    print("✗ 交易记录导入失败")
                    return False
            except Exception as e:
                print(f"✗ 交易记录导入异常: {e}")
                return False
        else:
            print("⚠ 示例文件不存在，跳过导入测试")
        
        # 测试添加交易记录
        print("\n4. 测试添加交易记录...")
        try:
            trade_data = {
                'trade_date': '2024-01-25',
                'stock_code': '000001',
                'stock_name': '平安银行',
                'action': 'BUY',
                'quantity': 1000,
                'price': 10.50,
                'reason': '测试交易',
                'notes': '测试备注'
            }
            system.add_trade(trade_data)
            print("✓ 添加交易记录成功")
        except Exception as e:
            print(f"✗ 添加交易记录失败: {e}")
            return False
        
        # 测试添加观察池
        print("\n5. 测试添加观察池...")
        try:
            system.add_to_watchlist("000001", "平安银行", "测试观察")
            print("✓ 添加观察池成功")
        except Exception as e:
            print(f"✗ 添加观察池失败: {e}")
            return False
        
        # 测试添加复盘便签
        print("\n6. 测试添加复盘便签...")
        try:
            system.add_daily_review(
                "2024-01-25",
                "指数测试",
                "市场测试",
                "策略测试",
                "计划测试"
            )
            print("✓ 添加复盘便签成功")
        except Exception as e:
            print(f"✗ 添加复盘便签失败: {e}")
            return False
        
        # 测试获取全局预览
        print("\n7. 测试获取全局预览...")
        try:
            overview = system.get_overview()
            print(f"✓ 获取全局预览成功")
            print(f"  交易记录: {overview.get('total_trades', 0)}")
            print(f"  观察池: {overview.get('active_watchlist', 0)}")
        except Exception as e:
            print(f"✗ 获取全局预览失败: {e}")
            return False
        
        # 测试工具函数
        print("\n8. 测试工具函数...")
        try:
            utils = StockUtils()
            
            # 测试股票代码验证
            assert utils.validate_stock_code("000001") == True
            assert utils.validate_stock_code("AAPL") == True
            assert utils.validate_stock_code("123") == False
            
            # 测试日期解析
            date_obj = utils.parse_trade_date("2024-01-25")
            assert date_obj is not None
            
            print("✓ 工具函数测试成功")
        except Exception as e:
            print(f"✗ 工具函数测试失败: {e}")
            return False
        
        # 测试配置
        print("\n9. 测试配置...")
        try:
            config = Config()
            template = config.get_review_template_text()
            assert "每日复盘便签" in template
            print("✓ 配置测试成功")
        except Exception as e:
            print(f"✗ 配置测试失败: {e}")
            return False
        
        print("\n" + "=" * 60)
        print("所有测试通过! ✓")
        print("系统基本功能正常")
        return True
        
    finally:
        # 切换回原始目录
        os.chdir(original_dir)
        
        # 清理临时目录
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)
            print(f"\n已清理临时目录: {temp_dir}")

def main():
    """主函数"""
    print("股票复盘系统功能测试")
    print("=" * 60)
    
    # 检查依赖
    print("检查Python依赖...")
    try:
        import pandas
        print("✓ pandas 已安装")
    except ImportError:
        print("✗ pandas 未安装，测试需要pandas")
        print("请运行: pip install pandas")
        return
    
    try:
        import sqlite3
        print("✓ sqlite3 已安装")
    except ImportError:
        print("✗ sqlite3 未安装")
        return
    
    # 运行测试
    success = test_basic_functionality()
    
    if success:
        print("\n系统测试完成，可以正常使用!")
        print("\n下一步:")
        print("1. 运行 'python start.py' 启动系统")
        print("2. 运行 'python cli.py --help' 查看命令行帮助")
        print("3. 运行 'python main.py' 启动交互式界面")
    else:
        print("\n测试失败，请检查错误信息")
        sys.exit(1)

if __name__ == "__main__":
    main()