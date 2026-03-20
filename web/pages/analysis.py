"""
统计分析页面
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from ..base_page import BasePage

class AnalysisPage(BasePage):
    """统计分析页面"""
    
    def render(self):
        self.markdown_title("📊 统计分析", level=3)

        # 标签页
        tab1, tab2, tab3 = st.tabs(["📈 交易分析", "👀 观察池分析", "📋 综合报告"])

        with tab1:
            self._render_trade_analysis()

        with tab2:
            self._render_watchlist_analysis()

        with tab3:
            self._render_comprehensive_report()

    def _render_trade_analysis(self):
        """渲染交易分析"""
        self.markdown_title("交易统计分析", level=4)

        # 直接调用system获取数据
        trades_df = self.system.get_trades()

        if not trades_df.empty:
            # 转换为日期格式
            trades_df['trade_date'] = pd.to_datetime(trades_df['trade_date'])

            # 基础统计
            col1, col2, col3, col4 = self.create_columns(4)

            with col1:
                total_trades = len(trades_df)
                st.metric("总交易数", total_trades)

            with col2:
                buy_trades = len(trades_df[trades_df['action'] == 'BUY'])
                st.metric("买入交易", buy_trades)

            with col3:
                sell_trades = len(trades_df[trades_df['action'] == 'SELL'])
                st.metric("卖出交易", sell_trades)

            with col4:
                total_amount = trades_df['amount'].sum()
                # 格式化金额显示
                formatted_amount = f"¥{total_amount:,.2f}" if pd.notna(total_amount) else "-"
                st.metric("总金额", formatted_amount)

            self.markdown_divider()

            # 交易时间分布
            self.markdown_title("交易时间分布", level=4)

            # 按月份统计
            trades_df['month'] = trades_df['trade_date'].dt.to_period('M')
            monthly_stats = trades_df.groupby('month').agg({
                'id': 'count',
                'amount': 'sum'
            }).rename(columns={'id': 'trade_count'})

            if not monthly_stats.empty:
                fig1 = px.bar(
                    monthly_stats,
                    x=monthly_stats.index.astype(str),
                    y='trade_count',
                    title="每月交易数量",
                    labels={'x': '月份', 'trade_count': '交易数量'}
                )
                st.plotly_chart(fig1, use_container_width=True)

            # 交易金额分布
            self.markdown_title("交易金额分布", level=4)

            fig2 = px.histogram(
                trades_df,
                x='amount',
                nbins=20,
                title="交易金额分布",
                labels={'amount': '交易金额', 'count': '数量'}
            )
            st.plotly_chart(fig2, use_container_width=True)

            # 股票交易排行
            self.markdown_title("股票交易排行", level=4)

            stock_stats = trades_df.groupby(['stock_code', 'stock_name']).agg({
                'quantity': 'sum',
                'amount': 'sum',
                'id': 'count'
            }).rename(columns={'id': 'trade_count'})

            # 交易次数最多的股票
            top_trades = stock_stats.nlargest(10, 'trade_count')
            fig3 = px.bar(
                top_trades,
                x=top_trades.index.get_level_values(1),  # 股票名称
                y='trade_count',
                title="交易次数最多的股票",
                labels={'x': '股票名称', 'trade_count': '交易次数'}
            )
            st.plotly_chart(fig3, use_container_width=True)

            # 交易金额最多的股票
            top_amount = stock_stats.nlargest(10, 'amount')
            fig4 = px.bar(
                top_amount,
                x=top_amount.index.get_level_values(1),  # 股票名称
                y='amount',
                title="交易金额最多的股票",
                labels={'x': '股票名称', 'amount': '交易金额'}
            )
            st.plotly_chart(fig4, use_container_width=True)

        else:
            st.info("暂无交易记录可供分析")

    def _render_watchlist_analysis(self):
        """渲染观察池分析"""
        self.markdown_title("观察池分析", level=4)

        # 直接调用system获取数据
        watchlist_df = self.system.get_watchlist()
        trades_df = self.system.get_trades()

        if not watchlist_df.empty:
            # 观察池状态统计
            status_counts = watchlist_df['status'].value_counts()

            fig1 = px.pie(
                values=status_counts.values,
                names=status_counts.index,
                title="观察池状态分布",
                color_discrete_sequence=px.colors.qualitative.Set3
            )
            st.plotly_chart(fig1, use_container_width=True)

            # 观察池添加时间分布
            watchlist_df['added_date'] = pd.to_datetime(watchlist_df['added_date'])
            watchlist_df['month'] = watchlist_df['added_date'].dt.to_period('M')
            monthly_added = watchlist_df.groupby('month').size()

            if not monthly_added.empty:
                fig2 = px.line(
                    x=monthly_added.index.astype(str),
                    y=monthly_added.values,
                    title="每月新增观察股票",
                    labels={'x': '月份', 'y': '新增数量'}
                )
                st.plotly_chart(fig2, use_container_width=True)

            # 观察池与交易关联分析
            if not trades_df.empty:
                self.markdown_title("观察池与交易关联", level=4)

                watchlist_codes = set(watchlist_df['stock_code'])
                watchlist_trades = trades_df[trades_df['stock_code'].isin(watchlist_codes)]

                if not watchlist_trades.empty:
                    col1, col2 = self.create_columns(2)

                    with col1:
                        watchlist_trade_count = len(watchlist_trades)
                        total_trade_count = len(trades_df)
                        ratio = (watchlist_trade_count / total_trade_count * 100) if total_trade_count > 0 else 0
                        st.metric("观察池交易占比", f"{ratio:.1f}%")

                    with col2:
                        watchlist_amount = watchlist_trades['amount'].sum()
                        total_amount = trades_df['amount'].sum()
                        ratio_amount = (watchlist_amount / total_amount * 100) if total_amount > 0 else 0
                        st.metric("观察池金额占比", f"{ratio_amount:.1f}%")
        else:
            st.info("观察池为空")

    def _render_comprehensive_report(self):
        """渲染综合报告"""
        self.markdown_title("综合报告", level=4)

        # 直接调用system获取数据
        trades_df = self.system.get_trades()
        watchlist_df = self.system.get_watchlist()
        review_df = self.system.get_review_notes()

        if not trades_df.empty:
            # 总体统计
            st.markdown("### 📊 总体统计")

            total_trades = len(trades_df)
            buy_trades = len(trades_df[trades_df['action'] == 'BUY'])
            sell_trades = len(trades_df[trades_df['action'] == 'SELL'])
            total_amount = trades_df['amount'].sum()
            avg_trade_amount = trades_df['amount'].mean()

            col1, col2, col3, col4 = self.create_columns(4)

            with col1:
                st.metric("总交易数", total_trades)
            with col2:
                st.metric("买入/卖出", f"{buy_trades}/{sell_trades}")
            with col3:
                formatted_total = f"¥{total_amount:,.2f}" if pd.notna(total_amount) else "-"
                st.metric("总金额", formatted_total)
            with col4:
                formatted_avg = f"¥{avg_trade_amount:,.2f}" if pd.notna(avg_trade_amount) else "-"
                st.metric("平均交易", formatted_avg)

            # 观察池统计
            if not watchlist_df.empty:
                st.markdown("### 👀 观察池统计")

                active_count = len(watchlist_df[watchlist_df['status'] == 'active'])
                historical_count = len(watchlist_df[watchlist_df['status'] == 'historical'])

                col1, col2 = self.create_columns(2)

                with col1:
                    st.metric("活跃观察", active_count)
                with col2:
                    st.metric("历史观察", historical_count)

            # 复盘统计
            if not review_df.empty:
                st.markdown("### 📝 复盘统计")

                review_count = len(review_df)
                first_review = review_df['review_date'].min()
                latest_review = review_df['review_date'].max()

                col1, col2, col3 = self.create_columns(3)

                with col1:
                    st.metric("复盘次数", review_count)
                with col2:
                    st.metric("首次复盘", first_review)
                with col3:
                    st.metric("最新复盘", latest_review)

            # 导出报告按钮
            self.markdown_divider()
            if st.button("生成详细报告", type="primary"):
                report_data = self.utils.generate_trade_summary(trades_df)
                st.text_area("详细报告", report_data, height=300)

                # 导出选项
                col1, col2 = self.create_columns(2)

                with col1:
                    st.download_button(
                        label="下载文本报告",
                        data=report_data,
                        file_name="stock_review_report.txt",
                        mime="text/plain"
                    )

                with col2:
                    # 导出为Markdown
                    import tempfile
                    import os

                    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".md")
                    self.utils.export_to_markdown({
                        'trade_stats': {
                            'total_trades': total_trades,
                            'buy_trades': buy_trades,
                            'sell_trades': sell_trades,
                            'total_amount': total_amount
                        },
                        'watchlist_analysis': {
                            'active_count': active_count if 'active_count' in locals() else 0,
                            'historical_count': historical_count if 'historical_count' in locals() else 0
                        },
                        'latest_review': review_df.iloc[0].to_dict() if not review_df.empty else {}
                    }, temp_file.name)

                    with open(temp_file.name, "r") as f:
                        st.download_button(
                            label="下载Markdown报告",
                            data=f.read(),
                            file_name="stock_review_report.md",
                            mime="text/markdown"
                        )

                    os.unlink(temp_file.name)
        else:
            st.info("暂无数据生成报告")