"""
页面基类 - 清理版
只包含页面通用功能，不包含数据获取
"""

import streamlit as st
from abc import ABC, abstractmethod
from pathlib import Path
import sys

# 添加父目录到Python路径
sys.path.append(str(Path(__file__).parent.parent))

# 导入样式工具
from utils.style_utils import StyleUtils

class BasePage(ABC):
    """页面基类"""
    
    def __init__(self, system, utils, config):
        self.system = system
        self.utils = utils
        self.config = config
        self.style = StyleUtils()

    @abstractmethod
    def render(self):
        """渲染页面内容"""
        pass
    
    def show_toast(self, message: str, type: str = 'info'):
        """显示提示消息"""
        if type == 'success':
            self.style.success_compact(message)
        elif type == 'error':
            self.style.error_compact(message)
        elif type == 'warning':
            self.style.warning_compact(message)
        else:
            self.style.info_compact(message)

    def get_session(self, key: str, default=None):
        """安全获取session状态"""
        return st.session_state.get(key, default)

    def set_session(self, key: str, value):
        """设置session状态"""
        st.session_state[key] = value

    def clear_session(self, key: str):
        """清除session状态"""
        if key in st.session_state:
            del st.session_state[key]

    def rerun(self):
        """重新运行页面"""
        st.rerun()

    def show_loading(self, message: str = "处理中..."):
        """显示加载状态"""
        return st.spinner(message)

    def create_columns(self, n: int, widths: list = None, compact: bool = True):
        """创建列布局"""
        if compact:
            return self.style.create_compact_columns(n, widths)
        if widths and len(widths) == n:
            return st.columns(widths)
        return st.columns(n)

    def markdown_title(self, text: str, level: int = 4):
        """渲染Markdown标题"""
        self.style.markdown_title(text, level)

    def markdown_subtitle(self, text: str):
        """渲染副标题"""
        self.style.markdown_subtitle(text)

    def markdown_divider(self, thin: bool = True):
        """渲染分隔线"""
        self.style.markdown_divider(thin)

    def markdown_spacing(self, height: int = 1):
        """渲染间距"""
        self.style.markdown_spacing(height)

    def button_small(self, label: str, key: str = None, **kwargs):
        """小尺寸按钮"""
        return self.style.button_small(label, key, **kwargs)

    def button_primary(self, label: str, key: str = None):
        """主要按钮"""
        return self.style.button_primary(label, key)

    def button_secondary(self, label: str, key: str = None):
        """次要按钮"""
        return self.style.button_secondary(label, key)

    def metric_compact(self, label: str, value, delta: str = None):
        """紧凑的指标卡片"""
        return self.style.metric_compact(label, value, delta)
