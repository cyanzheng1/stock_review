"""
编辑交易记录页面
"""

import streamlit as st
import pandas as pd
from web.base_page import BasePage
from web.components.trade_log_component import TradeLogComponent


class EditPage(BasePage):
    """编辑交易记录页面"""
    
    def __init__(self, system, utils, config):
        super().__init__(system, utils, config)
        self.log_component = TradeLogComponent(system, utils, config, self)
    
    def render(self):
        """渲染编辑页面"""
        trade_id = self.get_session('editing_trade_id')

        if not trade_id:
            self.show_toast("未找到编辑记录", "error")
            self.clear_session('editing_trade_id')
            self.rerun()
            return

        # 直接调用system获取数据
        trades_df = self.system.get_trades()

        # 查找对应的交易记录
        trade_record = None
        for _, row in trades_df.iterrows():
            current_id = row.get('id', _)
            if str(current_id) == str(trade_id):
                trade_record = row
                break

        if trade_record is None:
            self.show_toast("未找到对应的交易记录", "error")
            self.clear_session('editing_trade_id')
            self.rerun()
            return

        # 检查股票是否已在观察池
        is_in_watchlist = self._check_in_watchlist(trade_record['stock_code'])

        # 编辑页面标题
        st.markdown("#### 编辑交易记录")

        # 显示基本信息
        st.markdown("**基本信息:**")
        info_cols = self.create_columns(4)
        info_cols[0].write(f"**ID:** {trade_id}")
        info_cols[1].write(f"**日期:** {trade_record['trade_date']}")

        # 股票信息区域，包含快速加入观察池按钮
        with info_cols[2]:
            st.write(f"**股票:** {trade_record['stock_code']}")

        with info_cols[3]:
            st.write(f"**名称:** {trade_record['stock_name']}")

            # 快速加入观察池按钮
            if not is_in_watchlist:
                if st.button("👀 加入观察池",
                           key=f"add_to_watchlist_{trade_id}",
                           use_container_width=True,
                           help="快速将此股票添加到观察池"):
                    with self.show_loading("正在添加到观察池..."):
                        success = self.system.add_to_watchlist(
                            trade_record['stock_code'],
                            trade_record['stock_name'],
                            "从交易记录添加"
                        )
                        if success:
                            self.show_toast(f"已添加 {trade_record['stock_code']} 到观察池", "success")
                            self.rerun()
                        else:
                            self.show_toast("添加失败，请重试", "error")
            else:
                st.success("✅ 已在观察池")

        info_cols2 = self.create_columns(4)
        info_cols2[0].write(f"**操作:** {trade_record['action']}")
        info_cols2[1].write(f"**数量:** {trade_record['quantity']}")
        info_cols2[2].write(f"**价格:** {trade_record['price']:.2f}")
        info_cols2[3].write(f"**金额:** {trade_record['amount']:.2f}")

        st.markdown("---")

        # 创建标签页：编辑交易记录和添加日志
        tab1, tab2 = st.tabs(["编辑交易记录", "添加交易日志"])

        with tab1:
            self._render_edit_tab(trade_id, trade_record)

        with tab2:
            self._render_log_tab(trade_id, trade_record)

        # 返回按钮
        st.markdown("---")
        if st.button("返回列表"):
            self.clear_session('editing_trade_id')
            self.clear_session('edit_reason')
            self.clear_session('edit_notes')
            if 'log_tags' in st.session_state:
                del st.session_state['log_tags']
            self.rerun()

    def _check_in_watchlist(self, stock_code: str) -> bool:
        """检查股票是否已在观察池"""
        try:
            # 获取观察池数据
            watchlist_df = self.system.get_watchlist()
            if watchlist_df.empty:
                return False

            # 检查股票是否在观察池中
            return stock_code in watchlist_df['stock_code'].values

        except Exception as e:
            print(f"检查观察池失败: {e}")
            return False

    def _render_edit_tab(self, trade_id, trade_record):
        """渲染编辑交易记录标签页"""
        # 编辑表单
        with st.form(key="edit_form"):
            # 编辑原因
            reason = st.text_area(
                "操作原因:",
                value=self.get_session('edit_reason', ''),
                height=80
            )

            # 编辑备注
            notes = st.text_area(
                "备注:",
                value=self.get_session('edit_notes', ''),
                height=80
            )

            # 操作按钮
            col_save, col_cancel = self.create_columns(2)
            with col_save:
                save = st.form_submit_button("保存", type="primary", use_container_width=True)
            with col_cancel:
                cancel = st.form_submit_button("取消", use_container_width=True)

            if save:
                with self.show_loading("正在保存..."):
                    try:
                        # 更新数据库
                        update_data = {
                            'reason': reason,
                            'notes': notes
                        }

                        # 使用系统方法更新
                        success = self.system.update_trade(trade_id, update_data)

                        if success:
                            self.show_toast("修改已保存！", "success")
                            # 清理session state
                            self.clear_session('editing_trade_id')
                            self.clear_session('edit_reason')
                            self.clear_session('edit_notes')
                            self.rerun()
                        else:
                            self.show_toast("保存失败，请重试", "error")

                    except Exception as e:
                        self.show_toast(f"保存失败: {str(e)}", "error")

            if cancel:
                # 清理session state
                self.clear_session('editing_trade_id')
                self.clear_session('edit_reason')
                self.clear_session('edit_notes')
                self.rerun()

    def _render_log_tab(self, trade_id, trade_record):

        # 使用组件渲染完整的日志页面
        self.log_component.render_full_page(
            stock_code=trade_record['stock_code'],
            stock_name=trade_record['stock_name'],
            related_trade_id=trade_id,
            default_date=trade_record['trade_date']
        )

        # # 或者单独调用日志列表，启用操作按钮
        # st.markdown("---")
        # self.log_component.render_logs_list(
        #     stock_code=trade_record['stock_code'],
        #     related_trade_id=trade_id,
        #     show_title=True,
        #     show_actions=True,
        #     context=context  # 传递context参数
        # )
