"""
复盘便签管理器
"""

import sqlite3
from typing import Dict, Any, Optional, List
import pandas as pd
from datetime import date
from ..base_manager import BaseManager

class ReviewManager(BaseManager):
    """复盘便签管理器"""

    def __init__(self, database):
        super().__init__(database)

    def add(self,
            review_date: str = None,
            index_review: str = "",
            market_analysis: str = "",
            strategy_notes: str = "",
            tomorrow_plan: str = "") -> bool:
        """
        添加每日复盘便签

        Args:
            review_date: 复盘日期，默认为今天
            index_review: 指数复盘
            market_analysis: 市场分析
            strategy_notes: 策略笔记
            tomorrow_plan: 明日计划

        Returns:
            是否添加成功
        """
        if review_date is None:
            review_date = date.today().isoformat()

        def transaction_func(conn: sqlite3.Connection):
            cursor = conn.cursor()

            try:
                cursor.execute('''
                    INSERT INTO review_notes 
                    (review_date, index_review, market_analysis, strategy_notes, tomorrow_plan)
                    VALUES (?, ?, ?, ?, ?)
                ''', (
                    review_date,
                    index_review,
                    market_analysis,
                    strategy_notes,
                    tomorrow_plan
                ))
                return True

            except sqlite3.IntegrityError:
                # 日期已存在，更新内容
                cursor.execute('''
                    UPDATE review_notes 
                    SET index_review = ?, market_analysis = ?, strategy_notes = ?, tomorrow_plan = ?
                    WHERE review_date = ?
                ''', (
                    index_review,
                    market_analysis,
                    strategy_notes,
                    tomorrow_plan,
                    review_date
                ))
                return cursor.rowcount > 0

        try:
            success = self.execute_in_transaction(transaction_func)
            if success:
                print(f"已添加 {review_date} 的复盘便签")
            return success

        except Exception as e:
            print(f"添加复盘便签失败: {e}")
            return False

    def get(self, review_date: str) -> Optional[Dict[str, Any]]:
        """
        获取指定日期的复盘便签

        Args:
            review_date: 复盘日期

        Returns:
            复盘便签字典，如果不存在则返回None
        """
        query = "SELECT * FROM review_notes WHERE review_date = ?"
        result = self.execute_query(query, (review_date,), fetch=True)

        if result:
            columns = ['id', 'review_date', 'index_review', 'market_analysis',
                      'strategy_notes', 'tomorrow_plan', 'created_at', 'updated_at']
            return dict(zip(columns, result[0]))
        return None

    def get_all(self, limit: int = 100) -> pd.DataFrame:
        """
        获取所有复盘便签

        Args:
            limit: 返回条数限制

        Returns:
            复盘便签DataFrame
        """
        conn = self.db.get_connection()
        try:
            query = "SELECT * FROM review_notes ORDER BY review_date DESC LIMIT ?"
            df = pd.read_sql_query(query, conn, params=(limit,))
            return df
        finally:
            conn.close()

    def get_latest(self) -> Optional[Dict[str, Any]]:
        """
        获取最新复盘便签

        Returns:
            最新复盘便签字典
        """
        conn = self.db.get_connection()
        try:
            query = "SELECT * FROM review_notes ORDER BY review_date DESC LIMIT 1"
            df = pd.read_sql_query(query, conn)

            if not df.empty:
                return df.iloc[0].to_dict()
            return None
        finally:
            conn.close()

    def update(self, review_date: str, update_data: Dict[str, Any]) -> bool:
        """
        更新复盘便签

        Args:
            review_date: 复盘日期
            update_data: 要更新的数据字典

        Returns:
            是否更新成功
        """
        if not update_data:
            print("更新数据为空")
            return False

        # 允许更新的字段
        allowed_fields = ['index_review', 'market_analysis', 'strategy_notes', 'tomorrow_plan']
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

        update_values.append(review_date)
        update_query = f"UPDATE review_notes SET {', '.join(update_fields)} WHERE review_date = ?"

        def transaction_func(conn: sqlite3.Connection):
            cursor = conn.cursor()
            cursor.execute(update_query, update_values)
            return cursor.rowcount > 0

        try:
            success = self.execute_in_transaction(transaction_func)
            if success:
                print(f"成功更新复盘便签 {review_date}")
            else:
                print(f"未找到复盘便签 {review_date}")
            return success

        except Exception as e:
            print(f"更新复盘便签失败: {e}")
            return False

    def delete(self, review_date: str) -> bool:
        """
        删除复盘便签

        Args:
            review_date: 复盘日期

        Returns:
            是否删除成功
        """
        def transaction_func(conn: sqlite3.Connection):
            cursor = conn.cursor()
            cursor.execute("DELETE FROM review_notes WHERE review_date = ?", (review_date,))
            return cursor.rowcount > 0

        try:
            success = self.execute_in_transaction(transaction_func)
            if success:
                print(f"成功删除复盘便签 {review_date}")
            else:
                print(f"未找到复盘便签 {review_date}")
            return success

        except Exception as e:
            print(f"删除复盘便签失败: {e}")
            return False

    def search(self, start_date: str = None, end_date: str = None, limit: int = 100) -> pd.DataFrame:
        """
        搜索复盘便签

        Args:
            start_date: 开始日期
            end_date: 结束日期
            limit: 返回条数限制

        Returns:
            复盘便签DataFrame
        """
        conn = self.db.get_connection()
        try:
            query = "SELECT * FROM review_notes WHERE 1=1"
            params = []

            if start_date:
                query += " AND review_date >= ?"
                params.append(start_date)

            if end_date:
                query += " AND review_date <= ?"
                params.append(end_date)

            query += " ORDER BY review_date DESC LIMIT ?"
            params.append(limit)

            df = pd.read_sql_query(query, conn, params=params)
            return df
        finally:
            conn.close()

    def get_stats(self) -> Dict[str, Any]:
        """
        获取复盘便签统计信息

        Returns:
            统计信息字典
        """
        conn = self.db.get_connection()
        try:
            cursor = conn.cursor()

            # 总复盘便签数
            cursor.execute("SELECT COUNT(*) FROM review_notes")
            total_count = cursor.fetchone()[0]

            # 最早复盘日期
            cursor.execute("SELECT MIN(review_date) FROM review_notes")
            earliest_date = cursor.fetchone()[0]

            # 最新复盘日期
            cursor.execute("SELECT MAX(review_date) FROM review_notes")
            latest_date = cursor.fetchone()[0]

            return {
                'total_count': total_count,
                'earliest_date': earliest_date,
                'latest_date': latest_date
            }
        finally:
            conn.close()
