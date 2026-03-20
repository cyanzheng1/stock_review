"""
观察池页面
"""

import streamlit as st
from datetime import date
from ..base_page import BasePage
from .stock_detail.stock_detail import StockDetailPage

class WatchlistPage(BasePage):
    """观察池页面"""

    def __init__(self, system, utils, config):
        super().__init__(system, utils, config)
        self.stock_detail_page = StockDetailPage(system, utils, config)

    def render(self):
        # 检查是否显示股票详情
        if self.get_session('viewing_stock'):
            self.stock_detail_page.render()
            return

        # 正常显示观察池
        self._render_watchlist_main()

    def _render_watchlist_main(self):
        """渲染观察池主页面"""
        st.markdown("### 股票观察池管理")

        # 标签页
        tab1, tab2, tab3 = st.tabs(["活跃观察池", "添加观察", "历史观察池"])

        with tab1:
            self._render_view_tab()

        with tab2:
            self._render_add_tab()

        with tab3:
            self._render_history_tab()

    def _render_add_tab(self):
        """渲染添加标签页"""
        st.markdown("**添加股票到观察池**")

        with st.form("add_watchlist_form"):
            col1, col2 = self.create_columns(2)

            with col1:
                stock_code = st.text_input("股票代码*", placeholder="例如：000001")
                stock_name = st.text_input("股票名称*", placeholder="例如：平安银行")

            with col2:
                reason = st.text_area("添加原因", placeholder="为什么关注这只股票？", height=80)

            submitted = st.form_submit_button("添加到观察池", type="primary")

            if submitted:
                if not stock_code or not stock_name:
                    self.show_toast("请填写股票代码和名称", "error")
                else:
                    try:
                        success = self.system.add_to_watchlist(stock_code, stock_name, reason)
                        if success:
                            self.show_toast(f"已添加 {stock_code} {stock_name} 到观察池", "success")
                            self.rerun()
                        else:
                            self.show_toast("添加失败，请重试", "error")
                    except Exception as e:
                        self.show_toast(f"添加失败: {str(e)}", "error")

    def _render_view_tab(self):
        """渲染查看标签页"""
        st.markdown("**活跃观察池**")

        # 直接调用system获取数据
        watchlist_df = self.system.get_watchlist()
        active_df = watchlist_df[watchlist_df['status'] == 'active']

        if not active_df.empty:
            # 使用表格形式显示，更清晰
            for _, row in active_df.iterrows():
                with st.expander(f"{row['stock_code']} {row['stock_name']}", expanded=False):
                    col1, col2 = self.create_columns([3, 1])

                    with col1:
                        st.write(f"**添加日期:** {row['added_date']}")
                        if row['reason']:
                            st.write(f"**原因:** {row['reason']}")
                        if row['notes']:
                            st.write(f"**备注:** {row['notes']}")

                    with col2:
                        # 操作按钮列
                        if st.button("详情", key=f"detail_{row['stock_code']}", use_container_width=True):
                            self.set_session('viewing_stock', row['stock_code'])
                            self.rerun()

                        if st.button("移到历史", key=f"historical_{row['stock_code']}", use_container_width=True):
                            success = self.system.move_to_historical_watchlist(row['stock_code'])
                            if success:
                                self.show_toast(f"已将 {row['stock_code']} 移到历史观察池", "success")
                                self.rerun()
                            else:
                                self.show_toast("操作失败", "error")

            # 统计信息
            st.markdown("---")
            st.metric("活跃观察股票数量", len(active_df))

        else:
            st.info("活跃观察池为空")

    def _render_history_tab(self):
        """渲染历史标签页"""
        st.markdown("**历史观察池**")

        # 直接调用system获取数据
        watchlist_df = self.system.get_watchlist()
        historical_df = watchlist_df[watchlist_df['status'] == 'historical']

        if not historical_df.empty:
            # 使用表格形式显示，更清晰
            for _, row in historical_df.iterrows():
                with st.expander(f"{row['stock_code']} {row['stock_name']}", expanded=False):
                    col1, col2 = self.create_columns([3, 1])

                    with col1:
                        st.write(f"**添加日期:** {row['added_date']}")
                        if row['reason']:
                            st.write(f"**原因:** {row['reason']}")
                        if row['notes']:
                            st.write(f"**备注:** {row['notes']}")

                    with col2:
                        # 操作按钮列
                        if st.button("详情", key=f"hist_detail_{row['stock_code']}", use_container_width=True):
                            self.set_session('viewing_stock', row['stock_code'])
                            self.rerun()

                        if st.button("设为活跃", key=f"activate_{row['stock_code']}", use_container_width=True):
                            success = self.system.move_to_active_watchlist(row['stock_code'])
                            if success:
                                self.show_toast(f"已将 {row['stock_code']} 设为活跃观察", "success")
                                self.rerun()
                            else:
                                self.show_toast("操作失败", "error")

            # 统计信息
            st.markdown("---")
            st.metric("历史观察股票数量", len(historical_df))

        else:
            st.info("历史观察池为空")
