"""
股票复盘系统主类（重构版）
作为门面类，组合所有管理器
"""

import pandas as pd
from .database import Database
from .managers.trade_manager import TradeManager
from .managers.watchlist_manager import WatchlistManager
from .managers.review_manager import ReviewManager
from .managers.trade_log_manager import TradeLogManager
from .managers.db_image_manager import DBImageManager
from utils.image_utils import ImageUtils
from .data_processor import DataProcessor
from .managers.log_image_manager import LogImageManager
from .managers.book_note_manager import BookNoteManager
from typing import List
import json


class StockReviewSystem:
    """股票复盘系统主类"""

    def __init__(self, db_path: str = "./db/stock_review.db"):
        """初始化系统"""
        self.db = Database(db_path)
        self.db_path = db_path

        # 初始化管理器
        self.trade_manager = TradeManager(self.db)
        self.watchlist_manager = WatchlistManager(self.db)
        self.review_manager = ReviewManager(self.db)
        self.log_manager = TradeLogManager(self.db)
        self.db_image_util = DBImageManager(self.db)
        self.image_utilss = ImageUtils()
        self.log_image_manager = LogImageManager()
        self.book_note_manager = BookNoteManager(self.db)  # 新增

        # 初始化数据处理器
        self.data_processor = DataProcessor()

        # 初始化数据库
        self.init_database()

    def init_database(self):
        """初始化数据库"""
        self.db.init_database()

    # ========== 交易记录相关方法 ==========

    def add_trade(self, trade_data: dict) -> bool:
        """添加交易记录"""
        try:
            trade_id = self.trade_manager.add(trade_data)
            return trade_id is not None
        except Exception as e:
            print(f"添加交易记录失败: {e}")
            return False

    def update_trade(self, trade_id: int, update_data: dict) -> bool:
        """更新交易记录"""
        return self.trade_manager.update(trade_id, update_data)

    def get_trades(self, limit: int = 100, as_dict: bool = False):
        """
        获取交易记录

        Args:
            limit: 返回条数限制
            as_dict: 是否返回字典格式（向后兼容）

        Returns:
            DataFrame 或 dict 列表
        """
        df = self.trade_manager.get_all(limit)
        if as_dict:
            return df.to_dict('records') if not df.empty else []
        return df

    def get_stock_trades(self, stock_code: str, as_dict: bool = False):
        """
        获取股票交易记录

        Args:
            stock_code: 股票代码
            as_dict: 是否返回字典格式（向后兼容）

        Returns:
            DataFrame 或 dict 列表
        """
        df = self.trade_manager.get_by_stock(stock_code)
        if as_dict:
            return df.to_dict('records') if not df.empty else []
        return df

    def quick_add_reason(self, trade_id: int, reason: str):
        """快速添加操作原因"""
        return self.trade_manager.update(trade_id, {'reason': reason})

    # ========== 观察池相关方法 ==========

    def add_to_watchlist(self, stock_code: str, stock_name: str, reason: str = ""):
        """添加股票到观察池"""
        return self.watchlist_manager.add(stock_code, stock_name, reason)

    def move_to_historical_watchlist(self, stock_code: str):
        """将清仓股票移到历史观察池"""
        return self.watchlist_manager.move_to_historical(stock_code)

    def move_to_active_watchlist(self, stock_code: str):
        """将股票移到活跃观察池"""
        return self.watchlist_manager.move_to_active(stock_code)

    def get_watchlist(self, status: str = None, as_dict: bool = False):
        """
        获取观察池

        Args:
            status: 状态筛选 ('active', 'historical', None表示全部)
            as_dict: 是否返回字典格式（向后兼容）

        Returns:
            DataFrame 或 dict 列表
        """
        df = self.watchlist_manager.get_all(status)
        if as_dict:
            return df.to_dict('records') if not df.empty else []
        return df

    # ========== 复盘便签相关方法 ==========

    def add_daily_review(self,
                        review_date: str = None,
                        index_review: str = "",
                        market_analysis: str = "",
                        strategy_notes: str = "",
                        tomorrow_plan: str = ""):
        """添加每日复盘便签"""
        return self.review_manager.add(
            review_date, index_review, market_analysis, strategy_notes, tomorrow_plan
        )

    def get_review_notes(self, limit: int = 100, as_dict: bool = False):
        """
        获取复盘便签

        Args:
            limit: 返回条数限制
            as_dict: 是否返回字典格式（向后兼容）

        Returns:
            DataFrame 或 dict 列表
        """
        df = self.review_manager.get_all(limit)
        if as_dict:
            return df.to_dict('records') if not df.empty else []
        return df

    # ========== 交易日志相关方法 ==========

    def add_trade_log(self, log_data: dict) -> bool:
        """添加交易日志"""
        try:
            log_id = self.log_manager.add(log_data)
            return log_id is not None
        except Exception as e:
            print(f"添加交易日志失败: {e}")
            return False

    def get_trade_logs(self,
                      start_date: str = None,
                      end_date: str = None,
                      stock_code: str = None,
                      log_type: str = None,
                      limit: int = 100,
                      as_dict: bool = False):
        """
        获取交易日志

        Args:
            start_date: 开始日期
            end_date: 结束日期
            stock_code: 股票代码
            log_type: 日志类型
            limit: 返回条数限制
            as_dict: 是否返回字典格式（向后兼容）

        Returns:
            DataFrame 或 dict 列表
        """
        df = self.log_manager.search(start_date, end_date, stock_code, log_type, limit)
        if as_dict:
            return df.to_dict('records') if not df.empty else []
        return df

    def update_trade_log(self, log_id: int, update_data: dict) -> bool:
        """
        更新交易日志

        Args:
            log_id: 日志ID
            update_data: 更新数据

        Returns:
            是否更新成功
        """
        try:
            # 需要先在TradeLogManager中添加update方法
            success = self.log_manager.update(log_id, update_data)
            return success
        except Exception as e:
            print(f"更新交易日志失败: {e}")
            return False

    def delete_trade_log(self, log_id: int) -> bool:
        """
        删除交易日志

        Args:
            log_id: 日志ID

        Returns:
            是否删除成功
        """
        try:
            # 需要先在TradeLogManager中添加delete方法
            success = self.log_manager.delete(log_id)
            return success
        except Exception as e:
            print(f"删除交易日志失败: {e}")
            return False
    # ========== 图片管理相关方法 ==========

    def upload_trade_image(self, trade_id: int, uploaded_file, image_type: str = 'attachment',
                          caption: str = '', description: str = '') -> bool:
        """
        上传交易图片

        Args:
            trade_id: 交易ID
            uploaded_file: Streamlit上传的文件对象
            image_type: 图片类型 ('attachment', 'chart', 'screenshot')
            caption: 图片标题
            description: 图片描述

        Returns:
            是否上传成功
        """
        try:
            # 1. 保存图片文件
            file_path = self.image_utils.save_uploaded_image(uploaded_file)
            if not file_path:
                return False

            # 2. 准备图片数据
            from pathlib import Path
            import os

            image_data = {
                'filename': Path(file_path).name,
                'original_filename': uploaded_file.name,
                'file_path': file_path,
                'file_size': uploaded_file.size,
                'mime_type': uploaded_file.type,
                'description': description,
                'uploaded_by': 'user'  # 这里可以根据实际需求获取用户名
            }

            # 3. 保存图片记录到数据库
            image_id = self.db_image_util.add_image(image_data)
            if not image_id:
                # 如果数据库保存失败，删除已保存的文件
                self.image_utils.delete_image(file_path)
                return False

            # 4. 创建交易图片关联
            relation_id = self.db_image_util.add_trade_image(trade_id, image_id, image_type, caption)
            if not relation_id:
                # 如果关联失败，删除数据库记录和文件
                self.db_image_util.delete_image(image_id)
                self.image_utils.delete_image(file_path)
                return False

            print(f"交易图片上传成功: trade_id={trade_id}, image_id={image_id}, relation_id={relation_id}")
            return True

        except Exception as e:
            print(f"上传交易图片失败: {e}")
            return False

    def get_trade_images(self, trade_id: int, as_dict: bool = False):
        """
        获取交易的所有图片

        Args:
            trade_id: 交易ID
            as_dict: 是否返回字典格式

        Returns:
            DataFrame 或 dict 列表
        """
        df = self.db_image_util.get_trade_images(trade_id)
        if as_dict:
            return df.to_dict('records') if not df.empty else []
        return df

    def delete_trade_image(self, relation_id: int) -> bool:
        """
        删除交易图片（包括数据库记录和文件）

        Args:
            relation_id: 关联ID

        Returns:
            是否删除成功
        """
        try:
            # 获取图片信息
            trade_images_df = self.db_image_util.get_trade_images(None)  # 获取所有交易图片
            image_info = trade_images_df[trade_images_df['relation_id'] == relation_id]

            if image_info.empty:
                print(f"未找到关联记录 #{relation_id}")
                return False

            image_id = image_info.iloc[0]['id']
            file_path = image_info.iloc[0]['file_path']

            # 删除数据库记录
            success = self.db_image_util.delete_image(image_id)

            # 删除文件
            if success and file_path:
                self.image_utils.delete_image(file_path)

            return success

        except Exception as e:
            print(f"删除交易图片失败: {e}")
            return False

    def update_image_caption(self, relation_id: int, caption: str) -> bool:
        """
        更新图片标题

        Args:
            relation_id: 关联ID
            caption: 新标题

        Returns:
            是否更新成功
        """
        return self.db_image_util.update_image_caption(relation_id, caption)

    def get_image_stats(self, trade_id: int = None) -> dict:
        """
        获取图片统计信息

        Args:
            trade_id: 交易ID（可选）

        Returns:
            统计信息字典
        """
        return self.db_image_util.get_image_stats(trade_id)

    # ========== 日志图片相关方法 ==========

    def add_log_with_images(self, log_data: dict, uploaded_files: List = None) -> bool:
        """
        添加带图片的交易日志

        Args:
            log_data: 日志数据
            uploaded_files: 上传的图片文件列表

        Returns:
            是否添加成功
        """
        try:
            # 保存图片
            image_paths = []
            if uploaded_files:
                image_paths = self.log_image_util.save_log_images(uploaded_files)

            # 将图片路径保存到日志数据中
            if image_paths:
                log_data['image_paths'] = json.dumps(image_paths)

            # 添加日志
            log_id = self.log_manager.add(log_data)
            return log_id is not None

        except Exception as e:
            print(f"添加带图片的日志失败: {e}")
            # 如果失败，删除已保存的图片
            if image_paths:
                self.log_image_util.delete_images(image_paths)
            return False

    def get_log_images(self, log_id: int) -> List[str]:
        """
        获取日志的图片路径

        Args:
            log_id: 日志ID

        Returns:
            图片路径列表
        """
        try:
            log = self.log_manager.get(log_id)
            if log and log.get('image_paths'):
                return json.loads(log['image_paths'])
            return []
        except Exception as e:
            print(f"获取日志图片失败: {e}")
            return []

    def delete_log_with_images(self, log_id: int) -> bool:
        """
        删除日志及其关联的图片

        Args:
            log_id: 日志ID

        Returns:
            是否删除成功
        """
        try:
            # 获取图片路径
            image_paths = self.get_log_images(log_id)

            # 删除日志
            success = self.log_manager.delete(log_id)

            # 如果日志删除成功，删除图片文件
            if success and image_paths:
                self.log_image_util.delete_images(image_paths)

            return success

        except Exception as e:
            print(f"删除日志及图片失败: {e}")
            return False

    # ========== 数据导入导出相关方法 ==========

    def deal_data(self, file_path: str, format_type: str = "auto"):
        """
        读取和预处理交易记录

        Args:
           file_path: 交易记录文件路径
           format_type: 文件格式 (auto, csv, excel, json)
        """
        return self.data_processor.process_import_data(file_path, format_type)

    def import_trade_records(self, file_path: str, format_type: str = "auto") -> bool:
        """
        导入交易记录

        Args:
           file_path: 交易记录文件路径
           format_type: 文件格式 (auto, csv, excel, json)

        Returns:
            bool: 导入是否成功
        """
        df = self.deal_data(file_path, format_type)

        if df is False or df.empty:
            print("没有可导入的数据")
            return False

        success_count = 0
        error_count = 0

        for _, row in df.iterrows():
            try:
                trade_data = {
                    'trade_date': str(row['trade_date']),
                    'trade_time': str(row.get('trade_time', '')),
                    'stock_code': str(row['stock_code']),
                    'stock_name': str(row['stock_name']),
                    'action': str(row['action']),
                    'quantity': int(row['quantity']),
                    'price': float(row['price']),
                    'reason': str(row.get('reason', '')),
                    'notes': str(row.get('notes', ''))
                }

                trade_id = self.trade_manager.add(trade_data)
                if trade_id:
                    success_count += 1
                else:
                    error_count += 1

            except Exception as e:
                error_count += 1
                print(f"导入记录失败 ({row['stock_code']} {row['trade_date']}): {e}")

        print(f"导入完成: 成功 {success_count} 条, 失败 {error_count} 条")
        return success_count > 0

    def add_book_note(self,
                      note_date: str,
                      book_title: str,
                      note_title: str,  # 新增：必填参数
                      content: str,
                      content_type: str = "note",
                      image_paths: List[str] = None) -> bool:
        """
        添加读书笔记

        Args:
            note_date: 笔记日期 (YYYY-MM-DD)
            book_title: 书名
            note_title: 笔记标题
            content: 内容
            content_type: 内容类型 (note/highlight/summary)
            image_paths: 图片路径列表

        Returns:
            是否成功
        """
        try:
            from datetime import date
            note_date_obj = date.fromisoformat(note_date) if isinstance(note_date, str) else note_date

            note_id = self.book_note_manager.add_book_note(
                note_date=note_date_obj,
                book_title=book_title,
                note_title=note_title,  # 新增
                content=content,
                content_type=content_type,
                image_paths=image_paths
            )
            return note_id is not None
        except Exception as e:
            print(f"添加读书笔记失败: {e}")
            return False

    def get_book_notes(self,
                       book_title: str = None,
                       note_title: str = None,  # 新增
                       content_type: str = None,
                       start_date: str = None,
                       end_date: str = None,
                       limit: int = 100,
                       as_dict: bool = False):
        """
        获取读书笔记

        Args:
            book_title: 书名筛选
            note_title: 笔记标题
            content_type: 内容类型筛选
            start_date: 开始日期 (YYYY-MM-DD)
            end_date: 结束日期 (YYYY-MM-DD)
            limit: 返回条数限制
            as_dict: 是否返回字典格式

        Returns:
            读书笔记列表
        """
        try:
            from datetime import date

            start_date_obj = date.fromisoformat(start_date) if start_date else None
            end_date_obj = date.fromisoformat(end_date) if end_date else None

            notes = self.book_note_manager.get_book_notes(
                book_title=book_title,
                note_title=note_title,  # 新增
                content_type=content_type,
                start_date=start_date_obj,
                end_date=end_date_obj,
                limit=limit
            )

            if as_dict:
                return notes
            else:
                # 转换为DataFrame
                if notes:
                    df = pd.DataFrame(notes)
                    # 处理图片路径列表
                    if 'image_paths' in df.columns:
                        df['image_count'] = df['image_paths'].apply(lambda x: len(x) if isinstance(x, list) else 0)
                    return df
                else:
                    return pd.DataFrame()

        except Exception as e:
            print(f"获取读书笔记失败: {e}")
            return [] if as_dict else pd.DataFrame()

    def get_book_titles(self) -> List[str]:
        """获取所有不重复的书名"""
        try:
            return self.book_note_manager.get_book_titles()
        except Exception as e:
            print(f"获取书名列表失败: {e}")
            return []

    def get_themes(self) -> List[str]:
        """获取所有不重复的主题"""
        try:
            return self.book_note_manager.get_themes()
        except Exception as e:
            print(f"获取主题列表失败: {e}")
            return []

    def get_notes_by_theme(self, theme: str, as_dict: bool = False):
        """
        按主题获取笔记

        Args:
            theme: 主题
            as_dict: 是否返回字典格式

        Returns:
            笔记列表
        """
        try:
            notes = self.book_note_manager.get_notes_by_theme(theme)

            if as_dict:
                return notes
            else:
                # 转换为DataFrame
                if notes:
                    df = pd.DataFrame(notes)
                    # 处理图片路径列表
                    if 'image_paths' in df.columns:
                        df['image_count'] = df['image_paths'].apply(lambda x: len(x) if isinstance(x, list) else 0)
                    return df
                else:
                    return pd.DataFrame()

        except Exception as e:
            print(f"按主题获取笔记失败: {e}")
            return [] if as_dict else pd.DataFrame()

    def update_book_note(self, note_id: int, **kwargs) -> bool:
        """
        更新读书笔记

        Args:
            note_id: 笔记ID
            **kwargs: 要更新的字段

        Returns:
            是否成功
        """
        return self.book_note_manager.update_book_note(note_id, **kwargs)

    def delete_book_note(self, note_id: int) -> bool:
        """删除读书笔记"""
        return self.book_note_manager.delete_book_note(note_id)

    def get_book_statistics(self) -> dict:
        """获取读书统计信息"""
        try:
            return self.book_note_manager.get_statistics()
        except Exception as e:
            print(f"获取读书统计信息失败: {e}")
            return {}

    def search_book_notes(self, keyword: str, as_dict: bool = False):
        """
        搜索读书笔记

        Args:
            keyword: 搜索关键词
            as_dict: 是否返回字典格式

        Returns:
            搜索结果
        """
        try:
            results = self.book_note_manager.search_notes(keyword)

            if as_dict:
                return results
            else:
                # 转换为DataFrame
                if results:
                    df = pd.DataFrame(results)
                    # 处理图片路径列表
                    if 'image_paths' in df.columns:
                        df['image_count'] = df['image_paths'].apply(lambda x: len(x) if isinstance(x, list) else 0)
                    return df
                else:
                    return pd.DataFrame()

        except Exception as e:
            print(f"搜索读书笔记失败: {e}")
            return [] if as_dict else pd.DataFrame()

    # ========== 统计信息相关方法 ==========

    def get_overview(self) -> dict:
        """获取全局预览"""
        overview = {}

        try:
            # 交易统计
            trade_stats = self.trade_manager.get_stats()
            overview.update({
                'total_trades': trade_stats.get('total_count', 0),
                'buy_trades': trade_stats.get('buy_count', 0),
                'sell_trades': trade_stats.get('sell_count', 0),
                'total_amount': trade_stats.get('total_amount', 0)
            })

            # 观察池统计
            watchlist_stats = self.watchlist_manager.get_stats()
            overview.update({
                'active_watchlist': watchlist_stats.get('active_count', 0),
                'historical_watchlist': watchlist_stats.get('historical_count', 0)
            })

            # 最新复盘
            latest_review = self.review_manager.get_latest()
            overview['latest_review'] = latest_review['review_date'] if latest_review else '无'

            # 读书统计
            book_stats = self.get_book_statistics()
            overview.update({
                'total_books': book_stats.get('total_books', 0),
                'total_book_notes': book_stats.get('total_notes', 0),
                'recent_book_notes': len(book_stats.get('recent_notes', [])),
                'popular_themes': book_stats.get('by_theme', {})
            })

        except Exception as e:
            print(f"获取全局预览失败: {e}")
            overview = {
                'total_trades': 0,
                'buy_trades': 0,
                'sell_trades': 0,
                'total_amount': 0,
                'active_watchlist': 0,
                'historical_watchlist': 0,
                'latest_review': '无',
                'total_books': 0,
                'total_book_notes': 0,
                'recent_book_notes': 0,
                'popular_themes': {}
            }

        return overview

    def export_report(self, output_path: str = "stock_review_report.xlsx"):
        """导出报告"""
        import pandas as pd

        try:
            with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
                # 导出交易记录
                trades_df = self.trade_manager.get_all(limit=1000)
                if not trades_df.empty:
                    trades_df.to_excel(writer, sheet_name='交易记录', index=False)

                # 导出观察池
                watchlist_df = self.watchlist_manager.get_all(limit=1000)
                if not watchlist_df.empty:
                    watchlist_df.to_excel(writer, sheet_name='观察池', index=False)

                # 导出复盘便签
                review_df = self.review_manager.get_all(limit=1000)
                if not review_df.empty:
                    review_df.to_excel(writer, sheet_name='复盘便签', index=False)

                # 导出交易日志
                logs_df = self.log_manager.get_all(limit=1000)
                if not logs_df.empty:
                    logs_df.to_excel(writer, sheet_name='交易日志', index=False)

                # 导出读书笔记
                book_notes_df = self.get_book_notes(limit=1000)
                if not book_notes_df.empty:
                    book_notes_df.to_excel(writer, sheet_name='读书笔记', index=False)

            print(f"报告已导出到: {output_path}")
            return True

        except Exception as e:
            print(f"导出报告失败: {e}")
            return False
    # ========== 便捷方法（保持向后兼容） ==========

    def get_trades_data(self, limit: int = 100) -> pd.DataFrame:
        """获取交易数据（兼容BasePage）"""
        return self.get_trades(limit)

    def get_watchlist_data(self, status: str = None) -> pd.DataFrame:
        """获取观察池数据（兼容BasePage）"""
        return self.get_watchlist(status)

    def get_review_data(self, limit: int = 100) -> pd.DataFrame:
        """获取复盘数据（兼容BasePage）"""
        return self.get_review_notes(limit)
