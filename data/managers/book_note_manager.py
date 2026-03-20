"""
简化版读书笔记管理器
"""

import json
from typing import List, Dict, Optional
from datetime import date
from ..database import Database

class BookNoteManager:
    """读书笔记管理器"""

    def __init__(self, db: Database = None):
        """初始化读书笔记管理器"""
        self.db = db or Database()

    def add_book_note(self,
                      note_date: date,
                      book_title: str,
                      note_title: str,  # 修改：笔记标题
                      content: str,
                      content_type: str = "note",
                      image_paths: List[str] = None) -> int:
        """
        添加读书笔记

        Args:
            note_date: 笔记日期
            book_title: 书名
            note_title: 笔记主题
            content: 内容
            content_type: 内容类型 (note/highlight/summary)
            image_paths: 图片路径列表

        Returns:
            插入的记录ID
        """
        # 处理图片路径
        image_paths_json = json.dumps(image_paths) if image_paths else None

        query = """
            INSERT INTO book_notes 
            (note_date, book_title, note_title, content_type, content, image_paths)
            VALUES (?, ?, ?, ?, ?, ?)
        """

        params = (
            note_date.isoformat(),
            book_title,
            note_title,  # 修改
            content_type,
            content,
            image_paths_json
        )

        self.db.execute_query(query, params, fetch=False)
        result = self.db.execute_query(
            "SELECT last_insert_rowid()", fetch=True
        )
        return result[0][0] if result else None

    def get_book_notes(self,
                      book_title: str = None,
                      note_title: str = None,
                      content_type: str = None,
                      theme: str = None,
                      start_date: date = None,
                      end_date: date = None,
                      limit: int = 100) -> List[Dict]:
        """
        获取读书笔记

        Args:
            book_title: 书名筛选
            note_title
            content_type: 内容类型筛选
            theme: 主题筛选
            start_date: 开始日期
            end_date: 结束日期
            limit: 返回条数限制

        Returns:
            读书笔记列表
        """
        query = "SELECT * FROM book_notes WHERE 1=1"
        params = []

        if book_title:
            query += " AND book_title LIKE ?"
            params.append(f"%{book_title}%")

        if note_title:
            query += " AND note_title = ?"
            params.append(theme)

        if content_type:
            query += " AND content_type = ?"
            params.append(content_type)

        if start_date:
            query += " AND note_date >= ?"
            params.append(start_date.isoformat())

        if end_date:
            query += " AND note_date <= ?"
            params.append(end_date.isoformat())

        query += " ORDER BY note_date DESC, created_at DESC LIMIT ?"
        params.append(limit)

        result = self.db.execute_query(query, tuple(params), fetch=True)
        return self._rows_to_dicts(result)

    def get_book_titles(self) -> List[str]:
        """获取所有不重复的书名"""
        query = "SELECT DISTINCT book_title FROM book_notes ORDER BY book_title"
        result = self.db.execute_query(query, fetch=True)
        return [row[0] for row in result if row[0]]

    def update_book_note(self, note_id: int, **kwargs) -> bool:
        """
        更新读书笔记

        Args:
            note_id: 笔记ID
            **kwargs: 要更新的字段

        Returns:
            是否成功
        """
        if not kwargs:
            return False

        # 处理图片路径
        if 'image_paths' in kwargs and isinstance(kwargs['image_paths'], list):
            kwargs['image_paths'] = json.dumps(kwargs['image_paths'])

        set_clause = ", ".join([f"{key} = ?" for key in kwargs.keys()])
        query = f"UPDATE book_notes SET {set_clause} WHERE id = ?"

        params = list(kwargs.values())
        params.append(note_id)

        try:
            self.db.execute_query(query, tuple(params), fetch=False)
            return True
        except Exception as e:
            print(f"更新读书笔记失败: {e}")
            return False

    def delete_book_note(self, note_id: int) -> bool:
        """删除读书笔记"""
        query = "DELETE FROM book_notes WHERE id = ?"
        try:
            self.db.execute_query(query, (note_id,), fetch=False)
            return True
        except Exception as e:
            print(f"删除读书笔记失败: {e}")
            return False

    def get_statistics(self) -> Dict:
        """获取统计信息"""
        stats = {}

        # 总笔记数
        query = "SELECT COUNT(*) FROM book_notes"
        result = self.db.execute_query(query, fetch=True)
        stats['total_notes'] = result[0][0] if result else 0

        # 不同书籍数量
        query = "SELECT COUNT(DISTINCT book_title) FROM book_notes"
        result = self.db.execute_query(query, fetch=True)
        stats['total_books'] = result[0][0] if result else 0

        # 按内容类型统计
        query = """
            SELECT content_type, COUNT(*) 
            FROM book_notes 
            GROUP BY content_type
        """
        result = self.db.execute_query(query, fetch=True)
        stats['by_type'] = {row[0]: row[1] for row in result}

        # 最近笔记
        query = """
            SELECT book_title,note_title,note_date, content_type, 
            FROM book_notes 
            ORDER BY note_date DESC 
            LIMIT 5
        """
        result = self.db.execute_query(query, fetch=True)
        stats['recent_notes'] = [
            {'title': row[0], 'note_title':row[1],'date': row[2], 'type': row[3]}
            for row in result
        ]

        return stats

    def search_notes(self, keyword: str) -> List[Dict]:
        """搜索读书笔记"""
        query = """
            SELECT * FROM book_notes 
            WHERE book_title LIKE ? 
               OR content LIKE ?
               OR note_title LIKE ?
            ORDER BY note_date DESC
        """

        search_term = f"%{keyword}%"
        params = (search_term, search_term, search_term)

        result = self.db.execute_query(query, params, fetch=True)
        return self._rows_to_dicts(result)

    def _rows_to_dicts(self, rows) -> List[Dict]:
        """将数据库行转换为字典列表"""
        if not rows:
            return []

        columns = ['id', 'note_date', 'book_title', 'note_title', 'content_type',
                   'content', 'image_paths', 'created_at', 'updated_at']

        notes = []
        for row in rows:
            note = dict(zip(columns, row))

            # 解析图片路径
            try:
                if note['image_paths']:
                    note['image_paths'] = json.loads(note['image_paths'])
                else:
                    note['image_paths'] = []
            except:
                note['image_paths'] = []

            notes.append(note)

        return notes