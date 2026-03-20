"""
交易记录管理器
"""

import sqlite3
from typing import Dict, Any, Optional, List
import pandas as pd
from ..base_manager import BaseManager

class TradeManager(BaseManager):
    """交易记录管理器"""
    
    def __init__(self, database):
        super().__init__(database)
    
    def add(self, trade_data: Dict[str, Any]) -> int:
        """
        添加交易记录
        
        Args:
            trade_data: 交易数据字典
            
        Returns:
            插入的交易ID
            
        Raises:
            ValueError: 数据验证失败
            sqlite3.IntegrityError: 唯一约束冲突
        """
        # 验证必要字段
        required_fields = ['trade_date', 'trade_time', 'stock_code', 'stock_name', 
                          'action', 'quantity', 'price']
        self._validate_required_fields(trade_data, required_fields)
        
        # 标准化股票代码
        trade_data['stock_code'] = self._normalize_stock_code(trade_data['stock_code'])
        
        # 计算金额
        amount = trade_data['quantity'] * trade_data['price']
        
        def transaction_func(conn: sqlite3.Connection):
            cursor = conn.cursor()
            
            # 检查是否已存在相同记录
            cursor.execute('''
                SELECT id FROM trades 
                WHERE trade_date = ? AND trade_time = ? AND stock_code = ? AND quantity = ?
            ''', (
                trade_data['trade_date'],
                trade_data['trade_time'],
                trade_data['stock_code'],
                trade_data['quantity']
            ))
            
            if cursor.fetchone():
                raise sqlite3.IntegrityError("交易记录已存在")
            
            # 插入新记录
            cursor.execute('''
                INSERT INTO trades 
                (trade_date, trade_time, stock_code, stock_name, action, 
                 quantity, price, amount, reason, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                trade_data['trade_date'],
                trade_data['trade_time'],
                trade_data['stock_code'],
                trade_data['stock_name'],
                trade_data['action'],
                trade_data['quantity'],
                trade_data['price'],
                amount,
                trade_data.get('reason', ''),
                trade_data.get('notes', '')
            ))
            
            return self._get_last_insert_id(conn)
        
        try:
            trade_id = self.execute_in_transaction(transaction_func)
            print(f"交易记录添加成功: {trade_data['stock_code']} {trade_data['action']} (ID: {trade_id})")
            return trade_id
            
        except sqlite3.IntegrityError as e:
            print(f"添加交易记录失败（唯一约束冲突）: {e}")
            raise
            
        except Exception as e:
            print(f"添加交易记录失败: {e}")
            raise
    
    def update(self, trade_id: int, update_data: Dict[str, Any]) -> bool:
        """
        更新交易记录
        
        Args:
            trade_id: 交易记录ID
            update_data: 要更新的数据字典
            
        Returns:
            是否更新成功
        """
        if not update_data:
            print("更新数据为空")
            return False
        
        # 只允许更新特定字段
        allowed_fields = ['reason', 'notes']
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
        
        update_values.append(trade_id)
        update_query = f"UPDATE trades SET {', '.join(update_fields)} WHERE id = ?"
        
        def transaction_func(conn: sqlite3.Connection):
            cursor = conn.cursor()
            cursor.execute(update_query, update_values)
            return cursor.rowcount > 0
        
        try:
            success = self.execute_in_transaction(transaction_func)
            if success:
                print(f"成功更新交易记录 #{trade_id}")
            else:
                print(f"未找到交易记录 #{trade_id}")
            return success
            
        except Exception as e:
            print(f"更新交易记录失败: {e}")
            return False
    
    def get(self, trade_id: int) -> Optional[Dict[str, Any]]:
        """
        获取单条交易记录
        
        Args:
            trade_id: 交易记录ID
            
        Returns:
            交易记录字典，如果不存在则返回None
        """
        query = "SELECT * FROM trades WHERE id = ?"
        result = self.execute_query(query, (trade_id,), fetch=True)
        
        if result:
            columns = ['id', 'trade_date', 'trade_time', 'stock_code', 'stock_name', 
                      'action', 'quantity', 'price', 'amount', 'reason', 'notes', 
                      'created_at', 'updated_at']
            return dict(zip(columns, result[0]))
        return None
    
    def get_all(self, limit: int = 100, offset: int = 0) -> pd.DataFrame:
        """
        获取所有交易记录
        
        Args:
            limit: 返回条数限制
            offset: 偏移量
            
        Returns:
            交易记录DataFrame
        """
        conn = self.db.get_connection()
        try:
            query = "SELECT * FROM trades ORDER BY trade_date DESC LIMIT ? OFFSET ?"
            df = pd.read_sql_query(query, conn, params=(limit, offset))
            return df
        finally:
            conn.close()
    
    def get_by_stock(self, stock_code: str) -> pd.DataFrame:
        """
        获取指定股票的交易记录
        
        Args:
            stock_code: 股票代码
            
        Returns:
            交易记录DataFrame
        """
        stock_code = self._normalize_stock_code(stock_code)
        conn = self.db.get_connection()
        try:
            query = "SELECT * FROM trades WHERE stock_code = ? ORDER BY trade_date DESC"
            df = pd.read_sql_query(query, conn, params=(stock_code,))
            return df
        finally:
            conn.close()
    
    def delete(self, trade_id: int) -> bool:
        """
        删除交易记录
        
        Args:
            trade_id: 交易记录ID
            
        Returns:
            是否删除成功
        """
        def transaction_func(conn: sqlite3.Connection):
            cursor = conn.cursor()
            cursor.execute("DELETE FROM trades WHERE id = ?", (trade_id,))
            return cursor.rowcount > 0
        
        try:
            success = self.execute_in_transaction(transaction_func)
            if success:
                print(f"成功删除交易记录 #{trade_id}")
            else:
                print(f"未找到交易记录 #{trade_id}")
            return success
            
        except Exception as e:
            print(f"删除交易记录失败: {e}")
            return False
    
    def search(self, filters: Dict[str, Any] = None, limit: int = 100) -> pd.DataFrame:
        """
        搜索交易记录
        
        Args:
            filters: 筛选条件字典
            limit: 返回条数限制
            
        Returns:
            交易记录DataFrame
        """
        conn = self.db.get_connection()
        try:
            query = "SELECT * FROM trades WHERE 1=1"
            params = []
            
            if filters:
                if 'stock_code' in filters:
                    query += " AND stock_code = ?"
                    params.append(self._normalize_stock_code(filters['stock_code']))
                
                if 'action' in filters:
                    query += " AND action = ?"
                    params.append(filters['action'])
                
                if 'start_date' in filters:
                    query += " AND trade_date >= ?"
                    params.append(filters['start_date'])
                
                if 'end_date' in filters:
                    query += " AND trade_date <= ?"
                    params.append(filters['end_date'])
            
            query += " ORDER BY trade_date DESC LIMIT ?"
            params.append(limit)
            
            df = pd.read_sql_query(query, conn, params=params)
            return df
        finally:
            conn.close()
    
    def get_stats(self) -> Dict[str, Any]:
        """
        获取交易统计信息
        
        Returns:
            统计信息字典
        """
        conn = self.db.get_connection()
        try:
            cursor = conn.cursor()
            
            # 总交易记录数
            cursor.execute("SELECT COUNT(*) FROM trades")
            total_count = cursor.fetchone()[0]
            
            # 买入交易数
            cursor.execute("SELECT COUNT(*) FROM trades WHERE action = 'BUY'")
            buy_count = cursor.fetchone()[0]
            
            # 卖出交易数
            cursor.execute("SELECT COUNT(*) FROM trades WHERE action = 'SELL'")
            sell_count = cursor.fetchone()[0]
            
            # 总交易金额
            cursor.execute("SELECT SUM(amount) FROM trades")
            total_amount = cursor.fetchone()[0] or 0
            
            return {
                'total_count': total_count,
                'buy_count': buy_count,
                'sell_count': sell_count,
                'total_amount': total_amount
            }
        finally:
            conn.close()
