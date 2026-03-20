#!/usr/bin/env python3
"""
股票复盘系统配置文件
"""

import os
from pathlib import Path
from typing import Dict, Any

class Config:
    """配置类"""
    
    def __init__(self):
        # 基础路径
        self.base_dir = Path(__file__).parent.parent
        self.data_dir = self.base_dir / "data"
        self.reports_dir = self.base_dir / "reports"
        self.templates_dir = self.base_dir / "templates"
        
        # 数据库配置
        self.db_name = "db/stock_review.db"
        self.db_path = self.data_dir / self.db_name
        
        # 创建必要的目录
        self._create_directories()
        
        # 交易记录导入配置
        self.trade_import_formats = {
            'csv': {
                'required_columns': ['成交日期','成交时间', '证券代码', '证券名称', '买卖方向', '成交数量', '价格'],
                'optional_columns': ['交易金额', '原因', '备注'],
                'encoding': 'utf-8'
            },
            'excel': {
                'required_columns': ['成交日期','成交时间', '证券代码', '证券名称', '买卖方向', '成交数量', '价格'],
                'optional_columns': ['交易金额', '原因', '备注'],
                'sheet_name': 0
            },
            'json': {
                'required_fields': ['trade_date', 'trade_time','stock_code', 'stock_name', 'action', 'quantity', 'price'],
                'optional_fields': ['amount', 'reason', 'notes']
            }
        }
        
        # 观察池配置
        self.watchlist_categories = {
            'hot': '热门关注',
            'value': '价值投资',
            'growth': '成长股',
            'dividend': '高股息',
            'speculative': '投机关注'
        }
        
        # 复盘模板
        self.review_template = {
            'index_review': {
                '上证指数': '',
                '深证成指': '',
                '创业板指': '',
                '北向资金': '',
                '市场情绪': ''
            },
            'market_analysis': {
                '热点板块': '',
                '资金流向': '',
                '成交量': '',
                '技术面': ''
            },
            'strategy_notes': {
                '成功操作': '',
                '失败教训': '',
                '改进点': ''
            },
            'tomorrow_plan': {
                '重点关注': '',
                '操作计划': '',
                '风险提示': ''
            }
        }
    
    def _create_directories(self):
        """创建必要的目录"""
        directories = [self.data_dir, self.reports_dir, self.templates_dir]
        
        for directory in directories:
            if not directory.exists():
                directory.mkdir(parents=True, exist_ok=True)
                print(f"创建目录: {directory}")
    
    def get_trade_template(self, format_type: str = 'csv') -> Dict[str, Any]:
        """获取交易记录模板"""
        templates = {
            'csv': """成交日期,成交时间, 证券代码, 证券名称, 买卖方向, 成交数量, 成交价格,交易金额,原因,备注
2024-01-15,2024-01-15 09:30:00,000001,平安银行,BUY,1000,10.50,10500.00,技术突破,突破前期高点
2024-01-16,2024-01-16 09:30:00,600519,贵州茅台,SELL,100,1800.00,180000.00,止盈,达到目标价位""",
            
            'excel': {
                'columns': ['成交日期', '成交时间','证券代码', '证券名称', '买卖方向', '成交数量', '成交价格', '交易金额', '原因', '备注'],
                'example_data': [
                    ['2024-01-15', '000001', '平安银行', 'BUY', 1000, 10.50, 10500.00, '技术突破', '突破前期高点'],
                    ['2024-01-16', '600519', '贵州茅台', 'SELL', 100, 1800.00, 180000.00, '止盈', '达到目标价位']
                ]
            },
            
            'json': {
                "trades": [
                    {
                        "trade_date": "2024-01-15",
                        "trade_time": "2024-01-15 09:30:30",
                        "stock_code": "000001",
                        "stock_name": "平安银行",
                        "action": "BUY",
                        "quantity": 1000,
                        "price": 10.50,
                        "amount": 10500.00,
                        "reason": "技术突破",
                        "notes": "突破前期高点"
                    },
                    {
                        "trade_date": "2024-01-16",
                        "trade_time": "2024-01-16 09:30:30",
                        "stock_code": "600519",
                        "stock_name": "贵州茅台",
                        "action": "SELL",
                        "quantity": 100,
                        "price": 1800.00,
                        "amount": 180000.00,
                        "reason": "止盈",
                        "notes": "达到目标价位"
                    }
                ]
            }
        }
        
        return templates.get(format_type, templates['csv'])
    
    def save_trade_template(self, format_type: str = 'csv'):
        """保存交易记录模板文件"""
        template = self.get_trade_template(format_type)
        template_dir = self.templates_dir / "trade_templates"
        template_dir.mkdir(exist_ok=True)
        
        if format_type == 'csv':
            file_path = template_dir / "trade_template.csv"
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(template)
            print(f"CSV模板已保存到: {file_path}")
        
        elif format_type == 'json':
            import json
            file_path = template_dir / "trade_template.json"
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(template, f, ensure_ascii=False, indent=2)
            print(f"JSON模板已保存到: {file_path}")
        
        elif format_type == 'excel':
            import pandas as pd
            file_path = template_dir / "trade_template.xlsx"
            df = pd.DataFrame(
                template['example_data'], 
                columns=template['columns']
            )
            df.to_excel(file_path, index=False)
            print(f"Excel模板已保存到: {file_path}")
    
    def get_review_template_text(self) -> str:
        """获取复盘便签模板文本"""
        template = """# 每日复盘便签

## 指数复盘
- 上证指数: 
- 深证成指: 
- 创业板指: 
- 北向资金: 
- 市场情绪: 

## 市场分析
- 热点板块: 
- 资金流向: 
- 成交量: 
- 技术面: 

## 策略笔记
- 成功操作: 
- 失败教训: 
- 改进点: 

## 明日计划
- 重点关注: 
- 操作计划: 
- 风险提示: 
"""
        return template
    
    def save_review_template(self):
        """保存复盘便签模板"""
        template_text = self.get_review_template_text()
        file_path = self.templates_dir / "review_template.md"
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(template_text)
        
        print(f"复盘模板已保存到: {file_path}")

# 全局配置实例
config = Config()

if __name__ == "__main__":
    # 测试配置
    print(f"基础目录: {config.base_dir}")
    print(f"数据目录: {config.data_dir}")
    print(f"报告目录: {config.reports_dir}")
    
    # 保存模板
    config.save_trade_template('csv')
    config.save_trade_template('json')
    config.save_trade_template('excel')
    config.save_review_template()