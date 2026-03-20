"""
数据库图片管理器
处理图片的数据库操作
"""

import sqlite3
from pathlib import Path
from typing import Dict, Any, Optional, List, Tuple
import pandas as pd
from ..base_manager import BaseManager

class DBImageManager(BaseManager):
    """数据库图片管理器"""
    
    def __init__(self, database):
        super().__init__(database)
    
    def add_image(self, image_data: Dict[str, Any]) -> int:
        """
        添加图片记录到数据库
        
        Args:
            image_data: 图片数据字典，包含：
                - filename: 唯一文件名
                - original_filename: 原始文件名
                - file_path: 文件路径
                - file_size: 文件大小（字节）
                - mime_type: MIME类型
                - description: 描述（可选）
                - uploaded_by: 上传者（可选）
                
        Returns:
            图片ID，失败返回None
        """
        # 验证必要字段
        required_fields = ['filename', 'original_filename', 'file_path', 'file_size', 'mime_type']
        self._validate_required_fields(image_data, required_fields)
        
        def transaction_func(conn: sqlite3.Connection):
            cursor = conn.cursor()
            
            # 检查是否已存在相同文件名的记录
            cursor.execute('''
                SELECT id FROM images WHERE filename = ?
            ''', (image_data['filename'],))
            
            if cursor.fetchone():
                raise sqlite3.IntegrityError("图片记录已存在")
            
            # 插入新记录
            cursor.execute('''
                INSERT INTO images 
                (filename, original_filename, file_path, file_size, mime_type, description, uploaded_by)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                image_data['filename'],
                image_data['original_filename'],
                image_data['file_path'],
                image_data['file_size'],
                image_data['mime_type'],
                image_data.get('description', ''),
                image_data.get('uploaded_by', '')
            ))
            
            return self._get_last_insert_id(conn)
        
        try:
            image_id = self.execute_in_transaction(transaction_func)
            print(f"图片记录添加成功: {image_data['original_filename']} (ID: {image_id})")
            return image_id
            
        except sqlite3.IntegrityError as e:
            print(f"添加图片记录失败（唯一约束冲突）: {e}")
            raise
            
        except Exception as e:
            print(f"添加图片记录失败: {e}")
            raise
    
    def add_trade_image(self, trade_id: int, image_id: int, image_type: str = 'attachment', caption: str = '') -> int:
        """
        添加交易图片关联
        
        Args:
            trade_id: 交易ID
            image_id: 图片ID
            image_type: 图片类型 ('attachment', 'chart', 'screenshot')
            caption: 图片标题
            
        Returns:
            关联ID，失败返回None
        """
        def transaction_func(conn: sqlite3.Connection):
            cursor = conn.cursor()
            
            # 检查是否已存在相同关联
            cursor.execute('''
                SELECT id FROM trade_images WHERE trade_id = ? AND image_id = ?
            ''', (trade_id, image_id))
            
            if cursor.fetchone():
                raise sqlite3.IntegrityError("交易图片关联已存在")
            
            # 获取当前最大display_order
            cursor.execute('''
                SELECT MAX(display_order) FROM trade_images WHERE trade_id = ?
            ''', (trade_id,))
            result = cursor.fetchone()
            display_order = (result[0] or 0) + 1 if result else 1
            
            # 插入新关联
            cursor.execute('''
                INSERT INTO trade_images 
                (trade_id, image_id, image_type, caption, display_order)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                trade_id,
                image_id,
                image_type,
                caption,
                display_order
            ))
            
            return self._get_last_insert_id(conn)
        
        try:
            relation_id = self.execute_in_transaction(transaction_func)
            print(f"交易图片关联添加成功: trade_id={trade_id}, image_id={image_id} (ID: {relation_id})")
            return relation_id
            
        except sqlite3.IntegrityError as e:
            print(f"添加交易图片关联失败（唯一约束冲突）: {e}")
            raise
            
        except Exception as e:
            print(f"添加交易图片关联失败: {e}")
            raise
    
    def get_trade_images(self, trade_id: int) -> pd.DataFrame:
        """
        获取交易的所有图片
        
        Args:
            trade_id: 交易ID
            
        Returns:
            图片DataFrame
        """
        conn = self.db.get_connection()
        try:
            query = '''
                SELECT 
                    ti.id as relation_id,
                    ti.image_type,
                    ti.caption,
                    ti.display_order,
                    ti.created_at as attached_at,
                    i.*
                FROM trade_images ti
                JOIN images i ON ti.image_id = i.id
                WHERE ti.trade_id = ?
                ORDER BY ti.display_order, ti.created_at
            '''
            df = pd.read_sql_query(query, conn, params=(trade_id,))
            return df
        finally:
            conn.close()
    
    def get_image(self, image_id: int) -> Optional[Dict[str, Any]]:
        """
        获取单张图片信息
        
        Args:
            image_id: 图片ID
            
        Returns:
            图片信息字典，如果不存在则返回None
        """
        query = "SELECT * FROM images WHERE id = ?"
        result = self.execute_query(query, (image_id,), fetch=True)
        
        if result:
            columns = ['id', 'filename', 'original_filename', 'file_path', 'file_size', 
                      'mime_type', 'description', 'uploaded_by', 'created_at', 'updated_at']
            return dict(zip(columns, result[0]))
        return None
    
    def delete_trade_image(self, relation_id: int) -> bool:
        """
        删除交易图片关联（但不删除图片文件）
        
        Args:
            relation_id: 关联ID
            
        Returns:
            是否删除成功
        """
        def transaction_func(conn: sqlite3.Connection):
            cursor = conn.cursor()
            cursor.execute("DELETE FROM trade_images WHERE id = ?", (relation_id,))
            return cursor.rowcount > 0
        
        try:
            success = self.execute_in_transaction(transaction_func)
            if success:
                print(f"成功删除交易图片关联 #{relation_id}")
            else:
                print(f"未找到交易图片关联 #{relation_id}")
            return success
            
        except Exception as e:
            print(f"删除交易图片关联失败: {e}")
            return False
    
    def delete_image(self, image_id: int) -> bool:
        """
        删除图片记录（同时删除关联记录）
        
        Args:
            image_id: 图片ID
            
        Returns:
            是否删除成功
        """
        def transaction_func(conn: sqlite3.Connection):
            cursor = conn.cursor()
            
            # 先删除关联记录
            cursor.execute("DELETE FROM trade_images WHERE image_id = ?", (image_id,))
            
            # 再删除图片记录
            cursor.execute("DELETE FROM images WHERE id = ?", (image_id,))
            
            return cursor.rowcount > 0
        
        try:
            success = self.execute_in_transaction(transaction_func)
            if success:
                print(f"成功删除图片记录 #{image_id}")
            else:
                print(f"未找到图片记录 #{image_id}")
            return success
            
        except Exception as e:
            print(f"删除图片记录失败: {e}")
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
        def transaction_func(conn: sqlite3.Connection):
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE trade_images SET caption = ? WHERE id = ?
            ''', (caption, relation_id))
            return cursor.rowcount > 0
        
        try:
            success = self.execute_in_transaction(transaction_func)
            if success:
                print(f"成功更新图片标题 #{relation_id}")
            else:
                print(f"未找到关联记录 #{relation_id}")
            return success
            
        except Exception as e:
            print(f"更新图片标题失败: {e}")
            return False
    
    def reorder_images(self, trade_id: int, image_order: List[int]) -> bool:
        """
        重新排序交易图片
        
        Args:
            trade_id: 交易ID
            image_order: 关联ID的顺序列表
            
        Returns:
            是否更新成功
        """
        def transaction_func(conn: sqlite3.Connection):
            cursor = conn.cursor()
            
            for display_order, relation_id in enumerate(image_order, 1):
                cursor.execute('''
                    UPDATE trade_images 
                    SET display_order = ? 
                    WHERE id = ? AND trade_id = ?
                ''', (display_order, relation_id, trade_id))
            
            return True
        
        try:
            success = self.execute_in_transaction(transaction_func)
            if success:
                print(f"成功重新排序交易 #{trade_id} 的图片")
            return success
            
        except Exception as e:
            print(f"重新排序图片失败: {e}")
            return False
    
    def get_image_stats(self, trade_id: int = None) -> Dict[str, Any]:
        """
        获取图片统计信息
        
        Args:
            trade_id: 交易ID（可选）
            
        Returns:
            统计信息字典
        """
        conn = self.db.get_connection()
        try:
            cursor = conn.cursor()
            
            if trade_id:
                # 获取特定交易的图片统计
                cursor.execute('''
                    SELECT 
                        COUNT(*) as total_images,
                        COUNT(DISTINCT image_type) as type_count
                    FROM trade_images 
                    WHERE trade_id = ?
                ''', (trade_id,))
            else:
                # 获取全局图片统计
                cursor.execute('''
                    SELECT 
                        COUNT(*) as total_images,
                        COUNT(DISTINCT trade_id) as trades_with_images
                    FROM trade_images
                ''')
            
            result = cursor.fetchone()
            if result:
                return dict(zip([desc[0] for desc in cursor.description], result))
            return {}
            
        finally:
            conn.close()
