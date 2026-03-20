"""
股票详情页面
显示指定股票的完整信息：基本信息、交易记录、交易日志
"""

import streamlit as st
import pandas as pd
from datetime import date
from web.base_page import BasePage
from web.components.trade_log_component import TradeLogComponent

class StockDetailPage(BasePage):
    """股票详情页面"""

    def __init__(self, system, utils, config):
        super().__init__(system, utils, config)
        self.log_component = TradeLogComponent(system, utils, config, self)

    def render(self):
        """渲染股票详情页面"""
        # 获取要查看的股票代码
        stock_code = self.get_session('viewing_stock')

        if not stock_code:
            self.show_toast("未指定要查看的股票", "error")
            if st.button("返回观察池"):
                self.clear_session('viewing_stock')
                self.rerun()
            return

        # 获取股票基本信息
        stock_info = self.system.watchlist_manager.get(stock_code)

        if not stock_info:
            self.show_toast(f"未找到股票 {stock_code} 的信息", "error")
            if st.button("返回观察池"):
                self.clear_session('viewing_stock')
                self.rerun()
            return

        # 获取股票交易记录
        trades_df = self.system.get_stock_trades(stock_code)

        # 计算统计信息
        stats = self._calculate_stats(trades_df)

        # 渲染页面
        self._render_header(stock_info)
        self._render_basic_info(stock_info)
        self._render_stats(stats)
        self._render_tabs(stock_code, stock_info, trades_df)
        self._render_quick_actions(stock_code, stock_info)

    def _calculate_stats(self, trades_df):
        """计算统计信息"""
        if trades_df.empty:
            return {
                'trade_count': 0,
                'buy_count': 0,
                'sell_count': 0,
                'total_quantity': 0,
                'total_amount': 0,
                'avg_price': 0
            }

        buy_count = len(trades_df[trades_df['action'] == 'BUY'])
        sell_count = len(trades_df[trades_df['action'] == 'SELL'])
        total_quantity = trades_df['quantity'].sum()
        total_amount = trades_df['amount'].sum()

        avg_price = total_amount / total_quantity if total_quantity > 0 else 0

        return {
            'trade_count': len(trades_df),
            'buy_count': buy_count,
            'sell_count': sell_count,
            'total_quantity': total_quantity,
            'total_amount': total_amount,
            'avg_price': avg_price
        }

    def _render_header(self, stock_info):
        """渲染页面头部"""
        st.markdown(f"### 股票详情：{stock_info['stock_name']} ({stock_info['stock_code']})")

        if st.button("返回观察池"):
            self.clear_session('viewing_stock')
            self.clear_session('show_add_log_form')
            self.rerun()

        st.markdown("---")

    def _render_basic_info(self, stock_info):
        """渲染基本信息卡片"""
        st.markdown("**基本信息**")

        col1, col2, col3, col4 = self.create_columns(4)

        with col1:
            st.write("**股票代码:**")
            st.write(stock_info['stock_code'])

        with col2:
            st.write("**股票名称:**")
            st.write(stock_info['stock_name'])

        with col3:
            st.write("**添加日期:**")
            st.write(stock_info['added_date'])

        with col4:
            st.write("**当前状态:**")
            status_display = "活跃" if stock_info['status'] == "active" else "历史"
            st.write(status_display)

        if stock_info['reason']:
            st.write(f"**添加原因:** {stock_info['reason']}")

        if stock_info['notes']:
            st.write(f"**备注:** {stock_info['notes']}")

        st.markdown("---")

    def _render_stats(self, stats):
        """渲染统计信息卡片"""
        st.markdown("**交易统计**")

        col1, col2, col3 = self.create_columns(3)

        with col1:
            st.write("**交易次数:**")
            st.write(f"{stats['trade_count']}次")

        with col2:
            st.write("**总交易金额:**")
            st.write(f"¥{stats['total_amount']:,.2f}")

        with col3:
            st.write("**平均价格:**")
            st.write(f"¥{stats['avg_price']:.2f}")

        if stats['trade_count'] > 0:
            st.write(f"**买入:** {stats['buy_count']}次 ({stats['buy_count']/stats['trade_count']*100:.1f}%)")
            st.write(f"**卖出:** {stats['sell_count']}次 ({stats['sell_count']/stats['trade_count']*100:.1f}%)")

        st.markdown("---")

    def _render_tabs(self, stock_code, stock_info, trades_df):
        """渲染标签页"""
        tab1, tab2 = st.tabs(["交易记录", "交易日志"])

        with tab1:
            self._render_trades_tab(trades_df)

        with tab2:
            self.log_component.render_full_page(stock_code=stock_code,
            stock_name=stock_info['stock_name'])
            # self._render_logs_tab(logs_df)

    def _render_trades_tab(self, trades_df):
        """渲染交易记录标签页"""
        if not trades_df.empty:
            display_columns = ['trade_date', 'action', 'quantity', 'price', 'amount', 'reason']
            display_columns = [col for col in display_columns if col in trades_df.columns]

            st.dataframe(
                trades_df[display_columns],
                use_container_width=True,
                height=300
            )

            st.caption(f"共 {len(trades_df)} 条交易记录")
        else:
            st.info("暂无交易记录")

    def _render_quick_actions(self, stock_code, stock_info):
        """渲染快速操作按钮"""
        st.markdown("**快速操作**")

        if st.button("导出数据"):
            self._export_stock_data(stock_code, stock_info)

    def _export_stock_data(self, stock_code, stock_info):
        """导出股票数据"""
        try:
            trades_df = self.system.get_stock_trades(stock_code)
            logs_df = self.system.get_trade_logs(stock_code=stock_code, limit=1000)

            from io import BytesIO
            import pandas as pd

            output = BytesIO()
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                info_df = pd.DataFrame([stock_info])
                info_df.to_excel(writer, sheet_name='基本信息', index=False)

                if not trades_df.empty:
                    trades_df.to_excel(writer, sheet_name='交易记录', index=False)

                if not logs_df.empty:
                    logs_df.to_excel(writer, sheet_name='交易日志', index=False)

            output.seek(0)

            st.download_button(
                label="下载Excel文件",
                data=output,
                file_name=f"{stock_code}_{stock_info['stock_name']}_数据导出.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

        except Exception as e:
            self.show_toast(f"导出失败: {str(e)}", "error")
