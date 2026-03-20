"""
数据处理工具类
"""
from datetime import datetime, date
import pandas as pd
from typing import Dict, Any, List, Optional
from pathlib import Path


class DataProcessor:
    """数据处理工具类"""

    @staticmethod
    def clean_input(value: Any) -> str:
        """
        清理输入值

        Args:
            value: 原始输入值

        Returns:
            清理后的字符串（去除前后空格）
        """
        if value is None:
            return ""
        return str(value).strip()

    @staticmethod
    def normalize_stock_code(stock_code: str) -> str:
        """
        标准化股票代码

        Args:
            stock_code: 原始股票代码

        Returns:
            标准化后的股票代码
        """
        stock_code = DataProcessor.clean_input(stock_code)
        if not stock_code:
            return stock_code

        if stock_code.isdigit() and len(stock_code) <= 6:
            stock_code = stock_code.zfill(6)
        return stock_code

    @staticmethod
    def normalize_date(date_str: str) -> str:
        """
        标准化日期格式为 YYYY-MM-DD

        Args:
            date_str: 原始日期字符串

        Returns:
            标准化后的日期字符串
        """
        date_str = DataProcessor.clean_input(date_str)
        if not date_str:
            return date_str

        try:
            # 尝试解析各种日期格式
            dt = pd.to_datetime(date_str, errors='coerce')
            if pd.isna(dt):
                return date_str
            return dt.strftime('%Y-%m-%d')
        except:
            return date_str

    @staticmethod
    def validate_trade_data(trade_data: Dict[str, Any]) -> List[str]:
        """
        验证交易数据

        Args:
            trade_data: 交易数据字典

        Returns:
            错误消息列表，空列表表示验证通过
        """
        errors = []
        required_fields = ['trade_date', 'trade_time', 'stock_code', 'stock_name',
                           'action', 'quantity', 'price']

        # 检查必要字段
        for field in required_fields:
            if field not in trade_data or not trade_data[field]:
                errors.append(f"缺少必要字段: {field}")

        # 检查操作类型
        if 'action' in trade_data and trade_data['action'] not in ['BUY', 'SELL']:
            errors.append("操作类型必须是 'BUY' 或 'SELL'")

        # 检查数量
        if 'quantity' in trade_data:
            try:
                quantity = int(trade_data['quantity'])
                if quantity <= 0:
                    errors.append("数量必须大于0")
            except (ValueError, TypeError):
                errors.append("数量必须是整数")

        # 检查价格
        if 'price' in trade_data:
            try:
                price = float(trade_data['price'])
                if price <= 0:
                    errors.append("价格必须大于0")
            except (ValueError, TypeError):
                errors.append("价格必须是数字")

        return errors

    @staticmethod
    def validate_log_data(log_data: Dict[str, Any]) -> List[str]:
        """
        验证日志数据

        Args:
            log_data: 日志数据字典

        Returns:
            错误消息列表，空列表表示验证通过
        """
        errors = []
        required_fields = ['log_date', 'stock_code', 'stock_name', 'log_type', 'content']

        # 检查必要字段
        for field in required_fields:
            if field not in log_data or not log_data[field]:
                errors.append(f"缺少必要字段: {field}")

        # 检查日志类型
        valid_log_types = ['observation', 'why_not_buy', 'why_not_sell', 'insight', 'reflection']
        if 'log_type' in log_data and log_data['log_type'] not in valid_log_types:
            errors.append(f"日志类型必须是: {', '.join(valid_log_types)}")

        return errors

    @staticmethod
    def process_import_data(file_path: str, format_type: str = "auto") -> pd.DataFrame:
        """
        处理导入的交易记录数据

        Args:
            file_path: 文件路径
            format_type: 文件格式 (auto, csv, excel, json)

        Returns:
            处理后的DataFrame
        """
        if format_type == "auto":
            if file_path.endswith('.csv'):
                format_type = 'csv'
            elif file_path.endswith('.xlsx') or file_path.endswith('.xls'):
                format_type = 'excel'
            elif file_path.endswith('.json'):
                format_type = 'json'
            else:
                raise ValueError("不支持的文件格式")

        try:
            # 读取数据
            if format_type == 'csv':
                df = pd.read_csv(file_path, encoding='utf-8', dtype={'证券代码': str, 'stock_code': str})
            elif format_type == 'excel':
                df = pd.read_excel(file_path, dtype={'证券代码': str, 'stock_code': str})
            elif format_type == 'json':
                df = pd.read_json(file_path, dtype={'证券代码': str, 'stock_code': str})
            else:
                raise ValueError(f"不支持的格式: {format_type}")

            # 标准化列名
            column_mapping = {
                '成交日期': 'trade_date',
                '成交时间': 'trade_time',
                '证券代码': 'stock_code',
                '证券名称': 'stock_name',
                '买卖方向': 'action',
                '成交数量': 'quantity',
                '成交价格': 'price',
                '交易金额': 'amount',
                '原因': 'reason',
                '备注': 'notes'
            }

            df = df.rename(columns={k: v for k, v in column_mapping.items() if k in df.columns})

            if 'trade_date' not in df.columns:
                df['trade_date'] = date.today().strftime('%Y-%m-%d')
            else:
                df['trade_date'] =  pd.to_datetime(df['trade_date'], format='%Y%m%d').dt.strftime('%Y-%m-%d')

            # 确保所有必要列都存在
            column_list = ['trade_date', 'trade_time', 'stock_code', 'stock_name',
                           'action', 'quantity', 'price', 'amount', 'reason', 'notes']
            df = df.reindex(columns=column_list, fill_value='')


            # 处理股票代码
            if 'stock_code' in df.columns:
                df['stock_code'] = df['stock_code'].apply(DataProcessor.normalize_stock_code)

            # 处理数值列
            if 'quantity' in df.columns:
                df['quantity'] = pd.to_numeric(df['quantity'], errors='coerce').fillna(0).astype(int)
            if 'price' in df.columns:
                df['price'] = pd.to_numeric(df['price'], errors='coerce').fillna(0)
            if 'amount' in df.columns:
                df['amount'] = pd.to_numeric(df['amount'], errors='coerce').fillna(0)

            return df

        except Exception as e:
            print(f"处理导入数据失败: {e}")
            raise

    @staticmethod
    def calculate_trade_amount(quantity: int, price: float) -> float:
        """
        计算交易金额

        Args:
            quantity: 数量
            price: 价格

        Returns:
            交易金额
        """
        return quantity * price

    @staticmethod
    def format_tags(tags_str: str) -> str:
        """
        格式化标签字符串

        Args:
            tags_str: 原始标签字符串

        Returns:
            格式化后的标签字符串
        """
        tags_str = DataProcessor.clean_input(tags_str)
        if not tags_str:
            return ''

        # 分割标签，去除空格，去重
        tags = [tag.strip() for tag in tags_str.split(',') if tag.strip()]
        tags = list(dict.fromkeys(tags))  # 去重并保持顺序
        return ', '.join(tags)

    @staticmethod
    def parse_tags(tags_str: str) -> List[str]:
        """
        解析标签字符串为列表

        Args:
            tags_str: 标签字符串

        Returns:
            标签列表
        """
        tags_str = DataProcessor.clean_input(tags_str)
        if not tags_str:
            return []

        tags = [tag.strip() for tag in tags_str.split(',') if tag.strip()]
        return list(dict.fromkeys(tags))  # 去重并保持顺序


