"""
查看交易记录标签页
"""

import streamlit as st
import pandas as pd
from web.base_page import BasePage
from .edit_page import EditPage

class ViewTab(BasePage):
    """查看交易记录标签页"""
    
    def __init__(self, system, utils, config):
        super().__init__(system, utils, config)
        self.edit_page = EditPage(system, utils, config)
    
    def render(self):
        """渲染查看标签页"""
        # 检查是否显示编辑页面
        if self.get_session('editing_trade_id') is not None:
            self.edit_page.render()
            return
        
        # 正常显示列表
        self._render_trade_list()
    
    def _render_trade_list(self):
        """渲染交易记录列表"""
        # 使用更小的标题
        st.markdown("#### 交易记录列表")

        # 直接调用system获取数据
        trades_df = self.system.get_trades()

        if not trades_df.empty:
            # 筛选选项 - 简单布局
            with st.container():
                col1, col2, col3 = self.create_columns(3)

                with col1:
                    stock_filter = st.multiselect(
                        "按股票筛选",
                        options=trades_df['stock_code'].unique(),
                        placeholder="选择股票..."
                    )

                with col2:
                    action_filter = st.multiselect(
                        "按操作筛选",
                        options=['BUY', 'SELL'],
                        placeholder="选择操作..."
                    )

                with col3:
                    date_range = st.date_input(
                        "日期范围",
                        value=(trades_df['trade_date'].min(), trades_df['trade_date'].max())
                    )

            # 应用筛选
            filtered_df = trades_df.copy()

            if stock_filter:
                filtered_df = filtered_df[filtered_df['stock_code'].isin(stock_filter)]

            if action_filter:
                filtered_df = filtered_df[filtered_df['action'].isin(action_filter)]

            if len(date_range) == 2:
                start_date, end_date = date_range
                filtered_df = filtered_df[
                    (filtered_df['trade_date'] >= start_date.isoformat()) &
                    (filtered_df['trade_date'] <= end_date.isoformat())
                ]

            # 显示记录数量
            st.caption(f"共找到 {len(filtered_df)} 条记录")

            # 添加CSS样式 - 修复紫色边框并优化间距
            st.markdown("""
            <style>
            /* 修复紫色边框问题 */
            .st-emotion-cache-1n6tfoc {
                border: none !important;
                outline: none !important;
                box-shadow: none !important;
                background: none !important;
            }
            
            /* 交易记录行专用样式 */
            .trade-record-container {
                margin: 0 !important;
                padding: 0 !important;
                line-height: 1.0 !important;
            }
            
            /* 列内边距优化 */
            .trade-record-container .stColumn {
                padding: 1px 2px !important;
                margin: 0 !important;
            }
            
            /* 更细的分隔线 */
            .trade-record-divider {
                margin: 0.5px 0 !important;
                height: 0.5px !important;
                background-color: #e0e0e0 !important;
                border: none !important;
            }
            
            /* 保持原有的字体和按钮样式 */
            .smaller-font {
                font-size: 0.85em !important;
                line-height: 1.2 !important;
            }
            .smaller-font .stButton button {
                font-size: 0.8em !important;
                padding: 0.1em 0.3em !important;
                min-height: 1.8em !important;
            }
            /* 专门针对编辑图标的按钮样式 */
            div[data-testid="column"]:last-child button {
                display: flex !important;
                align-items: center !important;
                justify-content: center !important;
                padding: 0 !important;
                margin: 0 !important;
                min-width: 2em !important;
                min-height: 1.8em !important;
                width: 100% !important;
                height: 100% !important;
            }
            /* 确保图标在按钮中居中 */
            div[data-testid="column"]:last-child button span {
                display: flex !important;
                align-items: center !important;
                justify-content: center !important;
                width: 100% !important;
                height: 100% !important;
                margin: 0 !important;
                padding: 0 !important;
            }
            </style>
            """, unsafe_allow_html=True)

            # 创建简单的表格显示
            for index, row in filtered_df.iterrows():
                trade_id = row.get('id', index)

                # 创建一行，使用专用容器
                with st.container():
                    st.markdown('<div class="smaller-font trade-record-container">', unsafe_allow_html=True)

                    # 使用你调整的列宽比例 [3, 2, 2, 3, 2, 2, 2, 2, 2, 2, 1.4]
                    cols = self.create_columns([3, 2, 2, 3, 2, 2, 2, 2, 2, 2, 1.4])

                    cols[0].write(f"{row['trade_date']}")
                    cols[1].write(f"{row['trade_time'] or '-'}")
                    cols[2].write(f"{row['stock_code']}")
                    cols[3].write(f"{row['stock_name']}")
                    cols[4].write(f"{row['action']}")
                    cols[5].write(f"{row['quantity']}")
                    cols[6].write(f"{row['price']:.2f}")
                    cols[7].write(f"{row['amount']:.2f}")

                    # 原因和备注
                    reason_display = row['reason'][:15] if row['reason'] else '-'
                    if row['reason'] and len(row['reason']) > 15:
                        reason_display += "..."
                    cols[8].write(f"{reason_display}")

                    notes_display = row['notes'][:15] if row['notes'] else '-'
                    if row['notes'] and len(row['notes']) > 15:
                        notes_display += "..."
                    cols[9].write(f"{notes_display}")

                    with cols[10]:
                        # 使用图标按钮
                        if st.button("✏️",
                                   key=f"edit_btn_{trade_id}",
                                   help="编辑此记录",
                                   use_container_width=True):
                            # 设置编辑状态
                            self.set_session('editing_trade_id', trade_id)
                            self.set_session('edit_reason', row['reason'] or '')
                            self.set_session('edit_notes', row['notes'] or '')
                            self.rerun()

                    st.markdown('</div>', unsafe_allow_html=True)

                # 使用专用分隔线
                st.markdown("<div class='trade-record-divider'></div>", unsafe_allow_html=True)

            # 导出选项
            st.markdown("---")
            st.download_button(
                label="导出为CSV",
                data=filtered_df.to_csv(index=False),
                file_name="trades_export.csv",
                mime="text/csv"
            )

        else:
            st.info("暂无交易记录")
