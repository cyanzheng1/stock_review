"""
交易日志管理器
"""

import sqlite3
from typing import Dict, Any, Optional, List
import pandas as pd
from ..base_manager import BaseManager
from utils.image_utils import ImageUtils

class TradeLogManager(BaseManager):
    """交易日志管理器"""

    def __init__(self, database):
        super().__init__(database)
        self.image_utils = ImageUtils()

    def add(self, log_data: Dict[str, Any]) -> int:
        """
        添加交易日志

        Args:
            log_data: 日志数据字典，包含字段:
                - log_date: 日志日期 (YYYY-MM-DD)
                - stock_code: 股票代码
                - stock_name: 股票名称
                - log_type: 日志类型
                - content: 日志内容
                - related_trade_id: 关联的交易ID (可选)
                - tags: 标签，逗号分隔 (可选)
                - image_path: 图片路径 (可选)

        Returns:
            插入的日志ID

        Raises:
            ValueError: 数据验证失败
        """
        # 验证必要字段
        required_fields = ['log_date', 'stock_code', 'stock_name', 'log_type', 'content']
        self._validate_required_fields(log_data, required_fields)

        # 标准化股票代码
        log_data['stock_code'] = self._normalize_stock_code(log_data['stock_code'])

        def transaction_func(conn: sqlite3.Connection):
            cursor = conn.cursor()

            cursor.execute('''
                INSERT INTO trade_logs 
                (log_date, stock_code, stock_name, log_type, content, 
                 related_trade_id, tags, image_paths)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                log_data['log_date'],
                log_data['stock_code'],
                log_data['stock_name'],
                log_data['log_type'],
                log_data['content'],
                log_data.get('related_trade_id'),
                log_data.get('tags', ''),
                log_data.get('image_paths', '')  # 新增
            ))

            return self._get_last_insert_id(conn)

        try:
            log_id = self.execute_in_transaction(transaction_func)
            print(f"交易日志添加成功: {log_data['stock_code']} - {log_data['log_type']} (ID: {log_id})")
            return log_id

        except Exception as e:
            print(f"添加交易日志失败: {e}")
            raise

    def get(self, log_id: int) -> Optional[Dict[str, Any]]:
        """
        获取单条交易日志

        Args:
            log_id: 日志ID

        Returns:
            日志字典，如果不存在则返回None
        """
        query = "SELECT * FROM trade_logs WHERE id = ?"
        result = self.execute_query(query, (log_id,), fetch=True)

        if result:
            columns = ['id', 'log_date', 'stock_code', 'stock_name', 'log_type',
                      'content', 'related_trade_id', 'tags', 'image_path',
                      'created_at', 'updated_at']
            return dict(zip(columns, result[0]))
        return None

    def get_all(self, limit: int = 100, offset: int = 0) -> pd.DataFrame:
        """
        获取所有交易日志

        Args:
            limit: 返回条数限制
            offset: 偏移量

        Returns:
            交易日志DataFrame
        """
        conn = self.db.get_connection()
        try:
            query = "SELECT * FROM trade_logs ORDER BY log_date DESC, created_at DESC LIMIT ? OFFSET ?"
            df = pd.read_sql_query(query, conn, params=(limit, offset))
            return df
        finally:
            conn.close()

    def get_by_stock(self, stock_code: str, limit: int = 50) -> pd.DataFrame:
        """
        获取指定股票的交易日志

        Args:
            stock_code: 股票代码
            limit: 返回条数限制

        Returns:
            交易日志DataFrame
        """
        stock_code = self._normalize_stock_code(stock_code)
        conn = self.db.get_connection()
        try:
            query = """
                SELECT * FROM trade_logs 
                WHERE stock_code = ? 
                ORDER BY log_date DESC, created_at DESC 
                LIMIT ?
            """
            df = pd.read_sql_query(query, conn, params=(stock_code, limit))
            return df
        finally:
            conn.close()

    def get_by_trade(self, trade_id: int, limit: int = 20) -> pd.DataFrame:
        """
        获取关联到指定交易的日志

        Args:
            trade_id: 交易ID
            limit: 返回条数限制

        Returns:
            交易日志DataFrame
        """
        conn = self.db.get_connection()
        try:
            query = """
                SELECT * FROM trade_logs 
                WHERE related_trade_id = ? 
                ORDER BY log_date DESC, created_at DESC 
                LIMIT ?
            """
            df = pd.read_sql_query(query, conn, params=(trade_id, limit))
            return df
        finally:
            conn.close()

    def search(self,
               start_date: str = None,
               end_date: str = None,
               stock_code: str = None,
               log_type: str = None,
               limit: int = 100) -> pd.DataFrame:
        """
        搜索交易日志

        Args:
            start_date: 开始日期
            end_date: 结束日期
            stock_code: 股票代码
            log_type: 日志类型
            limit: 返回条数限制

        Returns:
            交易日志DataFrame
        """
        conn = self.db.get_connection()
        try:
            query = "SELECT * FROM trade_logs WHERE 1=1"
            params = []

            if start_date:
                query += " AND log_date >= ?"
                params.append(start_date)

            if end_date:
                query += " AND log_date <= ?"
                params.append(end_date)

            if stock_code:
                query += " AND stock_code = ?"
                params.append(self._normalize_stock_code(stock_code))

            if log_type:
                query += " AND log_type = ?"
                params.append(log_type)

            query += " ORDER BY log_date DESC, created_at DESC LIMIT ?"
            params.append(limit)

            df = pd.read_sql_query(query, conn, params=params)
            return df
        finally:
            conn.close()

    def update(self, log_id: int, update_data: Dict[str, Any]) -> bool:
        """
        更新交易日志

        Args:
            log_id: 日志ID
            update_data: 要更新的数据字典

        Returns:
            是否更新成功
        """
        if not update_data:
            print("更新数据为空")
            return False

        # 允许更新的字段（新增image_path）
        allowed_fields = ['content', 'tags', 'log_type', 'related_trade_id', 'image_path']
        update_fields = []
        update_values = []

        for field, value in update_data.items():
            if field in allowed_fields:
                update_fields.append(f"{field} = ?")
                update_values.append(value)
            else:
                print(f"警告: 字段 '{field}' 不允许更新，已跳过")

        if not update_fields:
            print("没有有效的字段需要更新")
            return False

        update_values.append(log_id)
        update_query = f"UPDATE trade_logs SET {', '.join(update_fields)} WHERE id = ?"

        def transaction_func(conn: sqlite3.Connection):
            cursor = conn.cursor()
            cursor.execute(update_query, update_values)
            return cursor.rowcount > 0

        try:
            success = self.execute_in_transaction(transaction_func)
            if success:
                print(f"成功更新交易日志 #{log_id}")
            else:
                print(f"未找到交易日志 #{log_id}")
            return success

        except Exception as e:
            print(f"更新交易日志失败: {e}")
            return False

    def delete(self, log_id: int) -> bool:
        """
        删除交易日志

        Args:
            log_id: 日志ID

        Returns:
            是否删除成功
        """
        # 先获取日志信息，以便删除关联的图片
        log_info = self.get(log_id)

        def transaction_func(conn: sqlite3.Connection):
            cursor = conn.cursor()
            cursor.execute("DELETE FROM trade_logs WHERE id = ?", (log_id,))
            return cursor.rowcount > 0

        try:
            success = self.execute_in_transaction(transaction_func)
            if success:
                print(f"成功删除交易日志 #{log_id}")
                # 删除关联的图片文件
                if log_info and log_info.get('image_path'):
                    self.image_utils.delete_image(log_info['image_path'])
            else:
                print(f"未找到交易日志 #{log_id}")
            return success

        except Exception as e:
            print(f"删除交易日志失败: {e}")
            return False

    def get_stats(self) -> Dict[str, Any]:
        """
        获取交易日志统计信息

        Returns:
            统计信息字典
        """
        conn = self.db.get_connection()
        try:
            cursor = conn.cursor()

            # 总日志数
            cursor.execute("SELECT COUNT(*) FROM trade_logs")
            total_count = cursor.fetchone()[0]

            # 按类型统计
            cursor.execute("SELECT log_type, COUNT(*) FROM trade_logs GROUP BY log_type")
            type_stats = dict(cursor.fetchall())

            # 最早日志日期
            cursor.execute("SELECT MIN(log_date) FROM trade_logs")
            earliest_date = cursor.fetchone()[0]

            # 最新日志日期
            cursor.execute("SELECT MAX(log_date) FROM trade_logs")
            latest_date = cursor.fetchone()[0]

            # 有图片的日志数量
            cursor.execute("SELECT COUNT(*) FROM trade_logs WHERE image_path IS NOT NULL AND image_path != ''")
            with_images = cursor.fetchone()[0]

            return {
                'total_count': total_count,
                'type_stats': type_stats,
                'earliest_date': earliest_date,
                'latest_date': latest_date,
                'with_images': with_images
            }
        finally:
            conn.close()

    def get_log_types(self) -> List[str]:
        """
        获取所有日志类型

        Returns:
            日志类型列表
        """
        conn = self.db.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT DISTINCT log_type FROM trade_logs ORDER BY log_type")
            return [row[0] for row in cursor.fetchall()]
        finally:
            conn.close()

    def update_log_image(self, log_id: int, image_path: str) -> bool:
        """
        更新日志的图片

        Args:
            log_id: 日志ID
            image_path: 图片路径

        Returns:
            是否更新成功
        """
        return self.update(log_id, {'image_path': image_path})

    def update(self, log_id: int, update_data: Dict[str, Any]) -> bool:
        """
        更新交易日志

        Args:
            log_id: 日志ID
            update_data: 要更新的数据字典

        Returns:
            是否更新成功
        """
        if not update_data:
            print("更新数据为空")
            return False

        # 只允许更新特定字段
        allowed_fields = ['content', 'tags', 'image_paths']
        update_fields = []
        update_values = []

        for field, value in update_data.items():
            if field in allowed_fields:
                update_fields.append(f"{field} = ?")
                update_values.append(value)
            else:
                print(f"警告: 字段 '{field}' 不允许更新，已跳过")

        if not update_fields:
            print("没有有效的字段需要更新")
            return False

        update_values.append(log_id)
        update_query = f"UPDATE trade_logs SET {', '.join(update_fields)} WHERE id = ?"

        def transaction_func(conn: sqlite3.Connection):
            cursor = conn.cursor()
            cursor.execute(update_query, update_values)
            return cursor.rowcount > 0

        try:
            success = self.execute_in_transaction(transaction_func)
            if success:
                print(f"成功更新交易日志 #{log_id}")
            else:
                print(f"未找到交易日志 #{log_id}")
            return success

        except Exception as e:
            print(f"更新交易日志失败: {e}")
            return False

    def delete(self, log_id: int) -> bool:
        """
        删除交易日志

        Args:
            log_id: 日志ID

        Returns:
            是否删除成功
        """

        def transaction_func(conn: sqlite3.Connection):
            cursor = conn.cursor()
            cursor.execute("DELETE FROM trade_logs WHERE id = ?", (log_id,))
            return cursor.rowcount > 0

        try:
            success = self.execute_in_transaction(transaction_func)
            if success:
                print(f"成功删除交易日志 #{log_id}")
            else:
                print(f"未找到交易日志 #{log_id}")
            return success

        except Exception as e:
            print(f"删除交易日志失败: {e}")
            return False