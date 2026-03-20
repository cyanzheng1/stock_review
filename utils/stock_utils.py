#!/usr/bin/env python3
"""
股票复盘系统工具函数
"""

import pandas as pd
import numpy as np
from datetime import datetime, date, timedelta
import re
from typing import List, Dict, Any, Optional, Tuple
import json
import sqlite3

class StockUtils:
    """股票工具类"""
    
    @staticmethod
    def validate_stock_code(code: str) -> bool:
        """验证股票代码格式"""
        # A股代码: 6位数字
        if re.match(r'^\d{6}$', code):
            return True
        # 港股代码: 5位数字
        elif re.match(r'^\d{5}$', code):
            return True
        # 美股代码: 1-5位字母
        elif re.match(r'^[A-Z]{1,5}$', code):
            return True
        return False
    
    @staticmethod
    def parse_trade_date(date_str: str) -> Optional[date]:
        """解析交易日期"""
        formats = [
            '%Y-%m-%d',
            '%Y/%m/%d',
            '%Y%m%d',
            '%Y年%m月%d日',
            '%m/%d/%Y',
            '%d/%m/%Y'
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt).date()
            except ValueError:
                continue
        
        return None
    
    @staticmethod
    def calculate_trade_stats(trades_df: pd.DataFrame) -> Dict[str, Any]:
        """计算交易统计"""
        if trades_df.empty:
            return {}
        
        stats = {}
        
        # 基础统计
        stats['total_trades'] = len(trades_df)
        stats['buy_trades'] = len(trades_df[trades_df['action'] == 'BUY'])
        stats['sell_trades'] = len(trades_df[trades_df['action'] == 'SELL'])
        stats['total_amount'] = trades_df['amount'].sum()
        stats['avg_trade_amount'] = trades_df['amount'].mean()
        
        # 按股票统计
        stock_stats = trades_df.groupby(['stock_code', 'stock_name']).agg({
            'quantity': 'sum',
            'amount': 'sum',
            'id': 'count'
        }).rename(columns={'id': 'trade_count'})
        
        stats['stock_stats'] = stock_stats.to_dict('index')
        
        # 按日期统计
        trades_df['trade_date'] = pd.to_datetime(trades_df['trade_date'])
        date_stats = trades_df.groupby(trades_df['trade_date'].dt.date).agg({
            'amount': 'sum',
            'id': 'count'
        }).rename(columns={'id': 'trade_count'})
        
        stats['date_stats'] = date_stats.to_dict('index')
        
        # 最近交易
        recent_trades = trades_df.sort_values('trade_date', ascending=False).head(10)
        stats['recent_trades'] = recent_trades.to_dict('records')
        
        return stats
    
    @staticmethod
    def analyze_watchlist_performance(watchlist_df: pd.DataFrame, 
                                     trades_df: pd.DataFrame) -> Dict[str, Any]:
        """分析观察池表现"""
        if watchlist_df.empty:
            return {}
        
        analysis = {}
        
        # 活跃观察池
        active_stocks = watchlist_df[watchlist_df['status'] == 'active']
        analysis['active_count'] = len(active_stocks)
        analysis['active_stocks'] = active_stocks[['stock_code', 'stock_name', 'added_date', 'reason']].to_dict('records')
        
        # 历史观察池
        historical_stocks = watchlist_df[watchlist_df['status'] == 'historical']
        analysis['historical_count'] = len(historical_stocks)
        analysis['historical_stocks'] = historical_stocks[['stock_code', 'stock_name', 'added_date', 'reason']].to_dict('records')
        
        # 观察池中的交易记录
        if not trades_df.empty:
            watchlist_codes = set(watchlist_df['stock_code'])
            watchlist_trades = trades_df[trades_df['stock_code'].isin(watchlist_codes)]
            
            analysis['watchlist_trade_count'] = len(watchlist_trades)
            analysis['watchlist_trade_amount'] = watchlist_trades['amount'].sum()
            
            # 按股票统计
            stock_trade_stats = watchlist_trades.groupby(['stock_code', 'stock_name']).agg({
                'quantity': 'sum',
                'amount': 'sum',
                'id': 'count'
            }).rename(columns={'id': 'trade_count'})
            
            analysis['stock_trade_stats'] = stock_trade_stats.to_dict('index')
        
        return analysis
    
    @staticmethod
    def generate_trade_summary(trades_df: pd.DataFrame) -> str:
        """生成交易摘要"""
        if trades_df.empty:
            return "暂无交易记录"
        
        summary_lines = []
        
        # 总体统计
        total_trades = len(trades_df)
        buy_trades = len(trades_df[trades_df['action'] == 'BUY'])
        sell_trades = len(trades_df[trades_df['action'] == 'SELL'])
        total_amount = trades_df['amount'].sum()
        
        summary_lines.append(f"交易统计:")
        summary_lines.append(f"  总交易数: {total_trades}")
        summary_lines.append(f"  买入交易: {buy_trades}")
        summary_lines.append(f"  卖出交易: {sell_trades}")
        summary_lines.append(f"  总金额: ¥{total_amount:,.2f}")
        
        # 最近5笔交易
        recent_trades = trades_df.sort_values('trade_date', ascending=False).head(5)
        summary_lines.append(f"\n最近交易:")
        for _, trade in recent_trades.iterrows():
            summary_lines.append(
                f"  {trade['trade_date']} {trade['stock_code']} {trade['stock_name']} "
                f"{trade['action']} {trade['quantity']}股 @¥{trade['price']:.2f}"
            )
        
        # 交易最多的股票
        if not trades_df.empty:
            top_stocks = trades_df.groupby(['stock_code', 'stock_name']).size().nlargest(3)
            summary_lines.append(f"\n交易最多的股票:")
            for (code, name), count in top_stocks.items():
                summary_lines.append(f"  {code} {name}: {count}次")
        
        return "\n".join(summary_lines)
    
    @staticmethod
    def export_to_markdown(data: Dict[str, Any], output_path: str):
        """导出数据到Markdown格式"""
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(f"# 股票复盘报告\n")
            f.write(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            # 交易统计
            if 'trade_stats' in data:
                f.write(f"## 交易统计\n")
                stats = data['trade_stats']
                f.write(f"- 总交易数: {stats.get('total_trades', 0)}\n")
                f.write(f"- 买入交易: {stats.get('buy_trades', 0)}\n")
                f.write(f"- 卖出交易: {stats.get('sell_trades', 0)}\n")
                f.write(f"- 总金额: ¥{stats.get('total_amount', 0):,.2f}\n\n")
            
            # 观察池
            if 'watchlist_analysis' in data:
                analysis = data['watchlist_analysis']
                f.write(f"## 观察池\n")
                f.write(f"- 活跃股票: {analysis.get('active_count', 0)}\n")
                f.write(f"- 历史股票: {analysis.get('historical_count', 0)}\n\n")
                
                if 'active_stocks' in analysis and analysis['active_stocks']:
                    f.write(f"### 活跃观察池\n")
                    for stock in analysis['active_stocks']:
                        f.write(f"- {stock['stock_code']} {stock['stock_name']} ")
                        f.write(f"(添加: {stock['added_date']}, 原因: {stock.get('reason', '无')})\n")
                    f.write(f"\n")
            
            # 复盘便签
            if 'latest_review' in data:
                review = data['latest_review']
                f.write(f"## 最新复盘便签\n")
                f.write(f"日期: {review.get('review_date', '')}\n\n")
                
                if review.get('index_review'):
                    f.write(f"### 指数复盘\n{review['index_review']}\n\n")
                
                if review.get('market_analysis'):
                    f.write(f"### 市场分析\n{review['market_analysis']}\n\n")
                
                if review.get('strategy_notes'):
                    f.write(f"### 策略笔记\n{review['strategy_notes']}\n\n")
                
                if review.get('tomorrow_plan'):
                    f.write(f"### 明日计划\n{review['tomorrow_plan']}\n\n")
            
            # 交易记录
            if 'recent_trades' in data and data['recent_trades']:
                f.write(f"## 最近交易记录\n")
                f.write(f"| 日期 | 股票代码 | 股票名称 | 操作 | 数量 | 价格 | 金额 | 原因 |\n")
                f.write(f"|------|----------|----------|------|------|------|------|------|\n")
                
                for trade in data['recent_trades']:
                    f.write(
                        f"| {trade.get('trade_date', '')} | "
                        f"{trade.get('stock_code', '')} | "
                        f"{trade.get('stock_name', '')} | "
                        f"{trade.get('action', '')} | "
                        f"{trade.get('quantity', 0)} | "
                        f"¥{trade.get('price', 0):.2f} | "
                        f"¥{trade.get('amount', 0):,.2f} | "
                        f"{trade.get('reason', '')} |\n"
                    )
        
        print(f"Markdown报告已保存到: {output_path}")
    
    @staticmethod
    def backup_database(db_path: str, backup_dir: str = "backups"):
        """备份数据库"""
        import shutil
        from pathlib import Path
        
        backup_path = Path(backup_dir)
        backup_path.mkdir(exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = backup_path / f"stock_review_{timestamp}.db"
        
        shutil.copy2(db_path, backup_file)
        print(f"数据库已备份到: {backup_file}")

# 全局工具实例
utils = StockUtils()

if __name__ == "__main__":
    # 测试工具函数
    print("股票代码验证:")
    print(f"000001: {utils.validate_stock_code('000001')}")
    print(f"00700: {utils.validate_stock_code('00700')}")
    print(f"AAPL: {utils.validate_stock_code('AAPL')}")
    print(f"12345: {utils.validate_stock_code('12345')}")
    
    print("\n日期解析:")
    test_dates = ["2024-01-15", "2024/01/15", "20240115", "2024年01月15日"]
    for d in test_dates:
        parsed = utils.parse_trade_date(d)
        print(f"{d} -> {parsed}")