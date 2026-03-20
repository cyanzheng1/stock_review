#!/usr/bin/env python3
"""
股票复盘系统命令行界面
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from stock_review.main import StockReviewSystem
from stock_review.utils import StockUtils
from stock_review.config import Config
import pandas as pd
from datetime import datetime, date
import argparse

class StockReviewCLI:
    """命令行界面类"""
    
    def __init__(self):
        self.system = StockReviewSystem()
        self.utils = StockUtils()
        self.config = Config()
    
    def run(self):
        """运行命令行界面"""
        parser = argparse.ArgumentParser(description='股票复盘系统')
        subparsers = parser.add_subparsers(dest='command', help='命令')
        
        # 导入命令
        import_parser = subparsers.add_parser('import', help='导入交易记录')
        import_parser.add_argument('file', help='交易记录文件路径')
        import_parser.add_argument('--format', choices=['csv', 'excel', 'json'], 
                                  default='auto', help='文件格式')
        
        # 添加交易命令
        add_trade_parser = subparsers.add_parser('add-trade', help='添加交易记录')
        add_trade_parser.add_argument('--date', required=True, help='交易日期 YYYY-MM-DD')
        add_trade_parser.add_argument('--code', required=True, help='股票代码')
        add_trade_parser.add_argument('--name', required=True, help='股票名称')
        add_trade_parser.add_argument('--action', required=True, choices=['BUY', 'SELL'], 
                                     help='操作类型')
        add_trade_parser.add_argument('--quantity', type=int, required=True, help='数量')
        add_trade_parser.add_argument('--price', type=float, required=True, help='价格')
        add_trade_parser.add_argument('--reason', help='操作原因')
        add_trade_parser.add_argument('--notes', help='备注')
        
        # 快速添加原因命令
        reason_parser = subparsers.add_parser('add-reason', help='快速添加操作原因')
        reason_parser.add_argument('trade_id', type=int, help='交易记录ID')
        reason_parser.add_argument('reason', help='操作原因')
        
        # 观察池命令
        watchlist_parser = subparsers.add_parser('watchlist', help='观察池管理')
        watchlist_subparsers = watchlist_parser.add_subparsers(dest='watchlist_command')
        
        # 添加到观察池
        add_watchlist_parser = watchlist_subparsers.add_parser('add', help='添加到观察池')
        add_watchlist_parser.add_argument('--code', required=True, help='股票代码')
        add_watchlist_parser.add_argument('--name', required=True, help='股票名称')
        add_watchlist_parser.add_argument('--reason', help='添加原因')
        
        # 移到历史观察池
        historical_parser = watchlist_subparsers.add_parser('historical', 
                                                          help='移到历史观察池')
        historical_parser.add_argument('--code', required=True, help='股票代码')
        
        # 查看观察池
        list_parser = watchlist_subparsers.add_parser('list', help='查看观察池')
        list_parser.add_argument('--status', choices=['active', 'historical', 'all'], 
                                default='active', help='状态筛选')
        
        # 复盘便签命令
        review_parser = subparsers.add_parser('review', help='复盘便签管理')
        review_subparsers = review_parser.add_subparsers(dest='review_command')
        
        # 添加复盘
        add_review_parser = review_subparsers.add_parser('add', help='添加复盘便签')
        add_review_parser.add_argument('--date', help='复盘日期 YYYY-MM-DD')
        add_review_parser.add_argument('--index', help='指数复盘')
        add_review_parser.add_argument('--market', help='市场分析')
        add_review_parser.add_argument('--strategy', help='策略笔记')
        add_review_parser.add_argument('--plan', help='明日计划')
        
        # 查看复盘
        view_review_parser = review_subparsers.add_parser('view', help='查看复盘便签')
        view_review_parser.add_argument('--date', help='复盘日期 YYYY-MM-DD')
        view_review_parser.add_argument('--latest', action='store_true', 
                                       help='查看最新复盘')
        
        # 统计命令
        stats_parser = subparsers.add_parser('stats', help='查看统计信息')
        
        # 导出命令
        export_parser = subparsers.add_parser('export', help='导出报告')
        export_parser.add_argument('--output', default='stock_review_report.xlsx', 
                                  help='输出文件路径')
        export_parser.add_argument('--format', choices=['excel', 'markdown', 'json'], 
                                  default='excel', help='输出格式')
        
        # 模板命令
        template_parser = subparsers.add_parser('template', help='模板管理')
        template_parser.add_argument('--type', choices=['trade', 'review'], 
                                    required=True, help='模板类型')
        template_parser.add_argument('--format', choices=['csv', 'excel', 'json', 'markdown'], 
                                    help='模板格式')
        
        # 备份命令
        backup_parser = subparsers.add_parser('backup', help='备份数据库')
        
        args = parser.parse_args()
        
        if not args.command:
            parser.print_help()
            return
        
        # 执行命令
        if args.command == 'import':
            self.handle_import(args)
        elif args.command == 'add-trade':
            self.handle_add_trade(args)
        elif args.command == 'add-reason':
            self.handle_add_reason(args)
        elif args.command == 'watchlist':
            self.handle_watchlist(args)
        elif args.command == 'review':
            self.handle_review(args)
        elif args.command == 'stats':
            self.handle_stats(args)
        elif args.command == 'export':
            self.handle_export(args)
        elif args.command == 'template':
            self.handle_template(args)
        elif args.command == 'backup':
            self.handle_backup(args)
    
    def handle_import(self, args):
        """处理导入命令"""
        if not os.path.exists(args.file):
            print(f"错误: 文件不存在: {args.file}")
            return
        
        success = self.system.import_trade_records(args.file, args.format)
        if success:
            print(f"成功导入交易记录")
    
    def handle_add_trade(self, args):
        """处理添加交易命令"""
        trade_data = {
            'trade_date': args.date,
            'stock_code': args.code,
            'stock_name': args.name,
            'action': args.action,
            'quantity': args.quantity,
            'price': args.price,
            'reason': args.reason or '',
            'notes': args.notes or ''
        }
        
        try:
            self.system.add_trade(trade_data)
        except ValueError as e:
            print(f"错误: {e}")
    
    def handle_add_reason(self, args):
        """处理添加原因命令"""
        self.system.quick_add_reason(args.trade_id, args.reason)
    
    def handle_watchlist(self, args):
        """处理观察池命令"""
        if args.watchlist_command == 'add':
            self.system.add_to_watchlist(args.code, args.name, args.reason or '')
        
        elif args.watchlist_command == 'historical':
            self.system.move_to_historical_watchlist(args.code)
        
        elif args.watchlist_command == 'list':
            import sqlite3
            conn = sqlite3.connect(self.system.db_path)
            
            query = "SELECT * FROM watchlist"
            if args.status != 'all':
                query += f" WHERE status = '{args.status}'"
            query += " ORDER BY added_date DESC"
            
            df = pd.read_sql_query(query, conn)
            conn.close()
            
            if df.empty:
                print(f"观察池为空")
            else:
                print(f"观察池 ({len(df)} 只股票):")
                print("=" * 80)
                for _, row in df.iterrows():
                    status_text = "活跃" if row['status'] == 'active' else "历史"
                    print(f"{row['stock_code']} {row['stock_name']} "
                          f"({status_text}) - 添加: {row['added_date']}")
                    if row['reason']:
                        print(f"  原因: {row['reason']}")
                    print()
    
    def handle_review(self, args):
        """处理复盘命令"""
        if args.review_command == 'add':
            self.system.add_daily_review(
                args.date,
                args.index or '',
                args.market or '',
                args.strategy or '',
                args.plan or ''
            )
        
        elif args.review_command == 'view':
            import sqlite3
            conn = sqlite3.connect(self.system.db_path)
            
            if args.latest:
                query = "SELECT * FROM review_notes ORDER BY review_date DESC LIMIT 1"
            elif args.date:
                query = f"SELECT * FROM review_notes WHERE review_date = '{args.date}'"
            else:
                query = "SELECT * FROM review_notes ORDER BY review_date DESC LIMIT 5"
            
            df = pd.read_sql_query(query, conn)
            conn.close()
            
            if df.empty:
                print(f"未找到复盘便签")
            else:
                for _, row in df.iterrows():
                    print(f"复盘日期: {row['review_date']}")
                    print("=" * 40)
                    
                    if row['index_review']:
                        print(f"指数复盘:\n{row['index_review']}\n")
                    
                    if row['market_analysis']:
                        print(f"市场分析:\n{row['market_analysis']}\n")
                    
                    if row['strategy_notes']:
                        print(f"策略笔记:\n{row['strategy_notes']}\n")
                    
                    if row['tomorrow_plan']:
                        print(f"明日计划:\n{row['tomorrow_plan']}\n")
                    
                    print()
    
    def handle_stats(self, args):
        """处理统计命令"""
        overview = self.system.get_overview()
        
        print("股票复盘系统统计")
        print("=" * 40)
        print(f"总交易记录: {overview.get('total_trades', 0)}")
        print(f"买入交易: {overview.get('buy_trades', 0)}")
        print(f"卖出交易: {overview.get('sell_trades', 0)}")
        print(f"总金额: {overview.get('total_amount', 0):,.2f}")
        print(f"活跃观察池: {overview.get('active_watchlist', 0)}")
        print(f"历史观察池: {overview.get('historical_watchlist', 0)}")
        print(f"最新复盘: {overview.get('latest_review', '无')}")
    
    def handle_export(self, args):
        """处理导出命令"""
        if args.format == 'excel':
            self.system.export_report(args.output)
        
        elif args.format == 'markdown':
            import sqlite3
            conn = sqlite3.connect(self.system.db_path)
            
            # 获取数据
            trades_df = pd.read_sql_query("SELECT * FROM trades ORDER BY trade_date DESC", conn)
            watchlist_df = pd.read_sql_query("SELECT * FROM watchlist", conn)
            review_df = pd.read_sql_query(
                "SELECT * FROM review_notes ORDER BY review_date DESC LIMIT 1", 
                conn
            )
            
            conn.close()
            
            # 准备数据
            data = {}
            
            if not trades_df.empty:
                trade_stats = self.utils.calculate_trade_stats(trades_df)
                data['trade_stats'] = {
                    'total_trades': trade_stats.get('total_trades', 0),
                    'buy_trades': trade_stats.get('buy_trades', 0),
                    'sell_trades': trade_stats.get('sell_trades', 0),
                    'total_amount': trade_stats.get('total_amount', 0)
                }
                data['recent_trades'] = trade_stats.get('recent_trades', [])[:10]
            
            if not watchlist_df.empty:
                watchlist_analysis = self.utils.analyze_watchlist_performance(watchlist_df, trades_df)
                data['watchlist_analysis'] = watchlist_analysis
            
            if not review_df.empty:
                data['latest_review'] = review_df.iloc[0].to_dict()
            
            # 导出Markdown
            self.utils.export_to_markdown(data, args.output)
        
        elif args.format == 'json':
            import sqlite3
            import json
            
            conn = sqlite3.connect(self.system.db_path)
            
            data = {}
            
            # 获取所有数据
            tables = ['trades', 'watchlist', 'review_notes']
            for table in tables:
                df = pd.read_sql_query(f"SELECT * FROM {table}", conn)
                if not df.empty:
                    data[table] = df.to_dict('records')
            
            conn.close()
            
            with open(args.output, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            print(f"JSON报告已保存到: {args.output}")
    
    def handle_template(self, args):
        """处理模板命令"""
        if args.type == 'trade':
            if args.format:
                self.config.save_trade_template(args.format)
            else:
                print("请指定模板格式: --format csv|excel|json")
        
        elif args.type == 'review':
            self.config.save_review_template()
    
    def handle_backup(self, args):
        """处理备份命令"""
        self.utils.backup_database(self.system.db_path)

def main():
    """主函数"""
    cli = StockReviewCLI()
    cli.run()

if __name__ == "__main__":
    main()