"""
仪表盘页面
"""

import streamlit as st
import pandas as pd
from ..base_page import BasePage

class DashboardPage(BasePage):
    """仪表盘页面"""
    
    def render(self):
        # 使用更紧凑的标题
        self.markdown_title("🏠 股票复盘系统仪表盘", level=4)

        # 直接调用system获取数据
        trades_df = self.system.get_trades()
        watchlist_df = self.system.get_watchlist()
        review_df = self.system.get_review_notes()

        # 创建紧凑的指标卡片
        col1, col2, col3, col4, col5 = self.create_columns(5)

        with col1:
            total_trades = len(trades_df) if not trades_df.empty else 0
            self.metric_compact("总交易记录", total_trades)

        with col2:
            buy_trades = len(trades_df[trades_df['action'] == '买入']) if not trades_df.empty else 0
            self.metric_compact("买入交易", buy_trades)

        with col3:
            sell_trades = len(trades_df[trades_df['action'] == '卖出']) if not trades_df.empty else 0
            self.metric_compact("卖出交易", sell_trades)

        with col4:
            active_watchlist = len(watchlist_df[watchlist_df['status'] == 'active']) if not watchlist_df.empty else 0
            self.metric_compact("活跃观察池", active_watchlist)

        with col5:
            latest_review = review_df.iloc[0]['review_date'] if not review_df.empty else "无"
            self.metric_compact("最新复盘", latest_review)

        self.markdown_divider()

        # 最近交易记录
        self._render_recent_trades(trades_df)
        
        # 活跃观察池
        self._render_active_watchlist(watchlist_df)
        
        # 最新复盘
        self._render_latest_review(review_df)
    
    def _render_recent_trades(self, trades_df):
        """渲染最近交易记录"""
        self.markdown_title("📋 最近交易记录", level=5)

        if not trades_df.empty:
            recent_trades = trades_df.head(8)  # 显示更少的记录

            # 格式化显示
            display_df = recent_trades.copy()
            if 'price' in display_df.columns:
                display_df['price'] = display_df['price'].apply(
                    lambda x: f"¥{x:.2f}" if pd.notna(x) else "-"
                )
            if 'amount' in display_df.columns:
                display_df['amount'] = display_df['amount'].apply(
                    lambda x: f"¥{x:,.2f}" if pd.notna(x) else "-"
                )

            # 使用更紧凑的表格
            st.dataframe(
                display_df[['trade_date', 'stock_code', 'stock_name', 'action', 'quantity', 'price', 'amount']],
                use_container_width=True,
                height=250  # 更小的高度
            )
        else:
            self.show_toast("暂无交易记录", "info")

    def _render_active_watchlist(self, watchlist_df):
        """渲染活跃观察池"""
        self.markdown_title("👀 活跃观察池", level=5)

        if not watchlist_df.empty:
            active_stocks = watchlist_df[watchlist_df['status'] == 'active'].head(6)  # 显示更少的记录

            # 使用紧凑的表格显示
            st.dataframe(
                active_stocks[['stock_code', 'stock_name', 'added_date', 'reason']],
                use_container_width=True,
                height=200  # 更小的高度
            )
        else:
            self.show_toast("观察池为空", "info")

    def _render_latest_review(self, review_df):
        """渲染最新复盘"""
        self.markdown_title("📝 最新复盘便签", level=5)

        if not review_df.empty:
            latest_review = review_df.iloc[0]
            with st.expander(f"查看 {latest_review['review_date']} 的复盘", expanded=False):
                if latest_review['index_review']:
                    st.markdown("**指数复盘:**")
                    st.write(latest_review['index_review'])
                    self.markdown_spacing(1)
                if latest_review['market_analysis']:
                    st.markdown("**市场分析:**")
                    st.write(latest_review['market_analysis'])
                    self.markdown_spacing(1)
                if latest_review['strategy_notes']:
                    st.markdown("**策略笔记:**")
                    st.write(latest_review['strategy_notes'])
                    self.markdown_spacing(1)

                if latest_review['tomorrow_plan']:
                    st.markdown("**明日计划:**")
                    st.write(latest_review['tomorrow_plan'])
        else:
            self.show_toast("暂无复盘便签", "info")
