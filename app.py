"""
股票复盘系统Web应用主入口
"""

import streamlit as st
from pathlib import Path
import sys

# 添加父目录到Python路径
sys.path.append(str(Path(__file__).parent.parent))

# 导入系统组件
from data.stock_review_system import StockReviewSystem
from utils.stock_utils import StockUtils
from config import Config

# 导入页面组件
from web.pages.dashboard import DashboardPage
from web.pages.trade import TradesPage  # 修改这里
from web.pages.watchlist import WatchlistPage
from web.pages.review import ReviewPage
from web.pages.analysis import AnalysisPage
from web.pages.settings import SettingsPage
from web.pages.book_notes import BookNotesPage  # 新增

# 页面配置
st.set_page_config(
    page_title="股票复盘系统",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 初始化系统
@st.cache_resource
def init_system():
    """初始化系统"""
    return StockReviewSystem()

@st.cache_resource
def init_utils():
    """初始化工具"""
    return StockUtils()

@st.cache_resource  
def init_config():
    """初始化配置"""
    return Config()

# 创建系统实例
config = init_config()
utils = init_utils()
system = init_system()

# 页面映射
PAGE_CLASSES = {
    "🏠 仪表盘": DashboardPage,
    "💹 交易记录": TradesPage,
    "👀 观察池": WatchlistPage,
    "📝 复盘便签": ReviewPage,
    "📚 读书笔记": BookNotesPage,  # 新增
    "📊 统计分析": AnalysisPage,
    "⚙️ 系统设置": SettingsPage
}

# 侧边栏导航
def render_sidebar():
    """渲染侧边栏"""
    st.sidebar.title("📈 股票复盘系统")
    st.sidebar.markdown("---")
    
    # 显示系统状态
    with st.sidebar.expander("系统状态", expanded=False):
        try:
            overview = system.get_overview()
            st.write(f"📊 交易记录: {overview.get('total_trades', 0)}")
            st.write(f"👀 活跃观察: {overview.get('active_watchlist', 0)}")
            st.write(f"📝 最新复盘: {overview.get('latest_review', '无')}")
            st.write(f"📚 总读书数: {overview.get('total_books', 0)}")  # 新增
        except:
            st.write("系统初始化中...")
    
    st.sidebar.markdown("---")
    
    # 导航菜单
    page_options = list(PAGE_CLASSES.keys())
    selected_page = st.sidebar.radio(
        "导航菜单",
        page_options,
        index=0
    )
    
    st.sidebar.markdown("---")
    
    # 快捷操作
    with st.sidebar.expander("快捷操作", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🔄 刷新数据"):
                st.cache_data.clear()
                st.rerun()
        
        with col2:
            if st.button("📥 快速导入"):
                st.session_state['quick_import'] = True
                st.rerun()
    
    st.sidebar.markdown("---")
    
    # 系统信息
    st.sidebar.caption("股票复盘系统 v1.0.0")
    
    return selected_page

# 主应用
def main():
    """主应用函数"""
    
    # 渲染侧边栏并获取选中的页面
    selected_page = render_sidebar()
    
    # 获取对应的页面类
    page_class = PAGE_CLASSES.get(selected_page)
    
    if page_class:
        # 创建页面实例
        page_instance = page_class(system, utils, config)
        
        # 渲染页面内容
        try:
            page_instance.render()
        except Exception as e:
            st.error(f"页面渲染错误: {str(e)}")
            st.exception(e)
    else:
        st.error(f"未找到页面: {selected_page}")
    
    # 处理快捷操作
    if st.session_state.get('quick_import', False):
        with st.sidebar:
            st.info("快捷导入功能")
            # 这里可以添加快捷导入的逻辑
            if st.button("关闭"):
                st.session_state['quick_import'] = False
                st.rerun()

# 运行应用
if __name__ == "__main__":
    main()