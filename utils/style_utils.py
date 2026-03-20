"""
样式工具类
用于统一页面样式，增加紧凑感
"""

import streamlit as st

class StyleUtils:
    """样式工具类"""
    
    @staticmethod
    def markdown_title(text: str, level: int = 4):
        """
        渲染Markdown标题（优化版）
        
        Args:
            text: 标题文本
            level: 标题级别（3-6，数字越大越小）
        """
        if level < 3:
            level = 3
        elif level > 6:
            level = 6
        st.markdown(f"<h{level} style='margin-bottom: 10px;'>{text}</h{level}>", unsafe_allow_html=True)
    
    @staticmethod
    def markdown_subtitle(text: str):
        """渲染副标题"""
        st.markdown(f"<h5 style='margin-bottom: 8px; color: #666;'>{text}</h5>", unsafe_allow_html=True)
    
    @staticmethod
    def markdown_divider(thin: bool = True):
        """渲染分隔线"""
        if thin:
            st.markdown("<hr style='margin: 8px 0;'>", unsafe_allow_html=True)
        else:
            st.markdown("---")
    
    @staticmethod
    def markdown_spacing(height: int = 1):
        """渲染间距"""
        if height <= 0:
            return
        st.markdown(f"<div style='height: {height * 8}px;'></div>", unsafe_allow_html=True)
    
    @staticmethod
    def create_compact_columns(n: int, widths: list = None):
        """创建紧凑的列布局"""
        if widths and len(widths) == n:
            return st.columns(widths, gap="small")
        return st.columns(n, gap="small")
    
    @staticmethod
    def button_small(label: str, key: str = None, **kwargs):
        """小尺寸按钮"""
        return st.button(label, key=key, use_container_width=True, **kwargs)
    
    @staticmethod
    def button_primary(label: str, key: str = None):
        """主要按钮"""
        return st.button(label, key=key, type="primary", use_container_width=True)
    
    @staticmethod
    def button_secondary(label: str, key: str = None):
        """次要按钮"""
        return st.button(label, key=key, type="secondary", use_container_width=True)
    
    @staticmethod
    def info_compact(message: str):
        """紧凑的信息提示"""
        st.info(message, icon="ℹ️")
    
    @staticmethod
    def success_compact(message: str):
        """紧凑的成功提示"""
        st.success(message, icon="✅")
    
    @staticmethod
    def error_compact(message: str):
        """紧凑的错误提示"""
        st.error(message, icon="❌")
    
    @staticmethod
    def warning_compact(message: str):
        """紧凑的警告提示"""
        st.warning(message, icon="⚠️")
    
    @staticmethod
    def metric_compact(label: str, value, delta: str = None):
        """紧凑的指标卡片"""
        return st.metric(label, value, delta)
