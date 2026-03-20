"""
交易记录主页面
整合导入、添加、查看三个标签页
"""

import streamlit as st
from .trades.import_tab import ImportTab
from .trades.add_tab import AddTab
from .trades.view_tab import ViewTab

class TradesPage:
    """交易记录主页面"""

    def __init__(self, system, utils, config):
        self.system = system
        self.utils = utils
        self.config = config
        self.import_tab = ImportTab(system, utils, config)
        self.add_tab = AddTab(system, utils, config)
        self.view_tab = ViewTab(system, utils, config)

    def render(self):
        """渲染主页面"""
        # 使用h2标题，比默认的h1小一档
        st.markdown("<h3>💹 交易记录管理</h3>", unsafe_allow_html=True)
        # 标签页
        tab1, tab2, tab3 = st.tabs(["📋 查看记录","📥 导入交易", "➕ 添加交易"])

        with tab1:
            self.view_tab.render()

        with tab2:
            self.import_tab.render()

        with tab3:
            self.add_tab.render()
