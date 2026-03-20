"""
复盘便签页面
"""

import streamlit as st
import pandas as pd
from datetime import date
from ..base_page import BasePage

class ReviewPage(BasePage):
    """复盘便签页面"""

    def render(self):
        st.markdown("### 每日复盘便签")

        # 标签页
        tab1, tab2 = st.tabs(["查看复盘", "添加复盘"])

        with tab1:
            self._render_view_tab()

        with tab2:
            self._render_add_tab()


    def _render_add_tab(self):
        """渲染添加标签页"""
        st.markdown("**添加每日复盘**")

        with st.form("add_review_form"):
            # 复盘日期
            review_date = st.date_input(
                "复盘日期",
                value=date.today()
            )

            # 指数复盘
            index_review = st.text_area(
                "指数复盘",
                placeholder="今日指数表现如何？主要指数涨跌情况？",
                height=80
            )

            # 市场分析
            market_analysis = st.text_area(
                "市场分析",
                placeholder="市场整体情绪如何？热点板块是什么？",
                height=80
            )

            # 策略笔记
            strategy_notes = st.text_area(
                "策略笔记",
                placeholder="今日操作策略执行情况？有什么经验教训？",
                height=80
            )

            # 明日计划
            tomorrow_plan = st.text_area(
                "明日计划",
                placeholder="明天计划如何操作？关注哪些股票？",
                height=80
            )

            # 提交按钮
            col_submit, col_clear = self.create_columns(2)
            with col_submit:
                submitted = st.form_submit_button("保存复盘", type="primary", use_container_width=True)
            with col_clear:
                cleared = st.form_submit_button("清空内容", use_container_width=True)

            if submitted:
                with self.show_loading("正在保存..."):
                    try:
                        success = self.system.add_daily_review(
                            review_date=review_date.strftime("%Y-%m-%d"),
                            index_review=index_review,
                            market_analysis=market_analysis,
                            strategy_notes=strategy_notes,
                            tomorrow_plan=tomorrow_plan
                        )

                        if success:
                            self.show_toast("复盘便签保存成功！", "success")
                            self.rerun()
                        else:
                            self.show_toast("保存失败，请重试", "error")

                    except Exception as e:
                        self.show_toast(f"保存失败: {str(e)}", "error")

            if cleared:
                self.rerun()

    def _render_view_tab(self):
        """渲染查看标签页"""
        st.markdown("**历史复盘记录**")

        # 检查是否有正在编辑的复盘
        editing_review_date = self.get_session('editing_review_date')

        if editing_review_date:
            # 显示编辑表单
            self._render_edit_form(editing_review_date)
            return

        # 直接调用system获取数据
        review_df = self.system.get_review_notes()

        if not review_df.empty:
            # 搜索和筛选
            col_search, col_limit = self.create_columns(2)

            with col_search:
                search_date = st.date_input(
                    "搜索日期",
                    value=None,
                    help="选择日期查看特定日期的复盘"
                )

            with col_limit:
                limit = st.slider("显示条数", min_value=5, max_value=30, value=10)

            # 应用筛选
            display_df = review_df.copy()

            if search_date:
                search_date_str = search_date.strftime("%Y-%m-%d")
                display_df = display_df[display_df['review_date'] == search_date_str]
            else:
                display_df = display_df.head(limit)

            # 显示复盘记录
            for _, row in display_df.iterrows():
                with st.expander(f"{row['review_date']} 复盘记录"):
                    if row['index_review']:
                        st.markdown("**指数复盘:**")
                        st.write(row['index_review'])
                        st.markdown("---")

                    if row['market_analysis']:
                        st.markdown("**市场分析:**")
                        st.write(row['market_analysis'])
                        st.markdown("---")

                    if row['strategy_notes']:
                        st.markdown("**策略笔记:**")
                        st.write(row['strategy_notes'])
                        st.markdown("---")

                    if row['tomorrow_plan']:
                        st.markdown("**明日计划:**")
                        st.write(row['tomorrow_plan'])

                    # 操作按钮
                    if st.button("编辑", key=f"edit_{row['review_date']}", use_container_width=True):
                        # 设置编辑状态
                        self.set_session('editing_review_date', row['review_date'])
                        self.set_session('edit_index_review', row['index_review'] or '')
                        self.set_session('edit_market_analysis', row['market_analysis'] or '')
                        self.set_session('edit_strategy_notes', row['strategy_notes'] or '')
                        self.set_session('edit_tomorrow_plan', row['tomorrow_plan'] or '')
                        self.rerun()


            # 导出选项
            st.markdown("---")
            st.download_button(
                label="导出为CSV",
                data=review_df.to_csv(index=False),
                file_name="review_notes_export.csv",
                mime="text/csv"
            )

        else:
            st.info("暂无复盘记录")

    def _render_edit_form(self, review_date: str):
        """渲染编辑表单"""
        st.markdown(f"#### 编辑复盘记录 ({review_date})")

        # 获取当前编辑的数据
        index_review = self.get_session('edit_index_review', '')
        market_analysis = self.get_session('edit_market_analysis', '')
        strategy_notes = self.get_session('edit_strategy_notes', '')
        tomorrow_plan = self.get_session('edit_tomorrow_plan', '')

        with st.form(key=f"edit_review_form_{review_date}"):
            # 复盘日期（只读显示）
            st.write(f"**复盘日期:** {review_date}")

            # 指数复盘
            edit_index_review = st.text_area(
                "指数复盘",
                value=index_review,
                placeholder="今日指数表现如何？主要指数涨跌情况？",
                height=80,
                key=f"edit_index_{review_date}"
            )

            # 市场分析
            edit_market_analysis = st.text_area(
                "市场分析",
                value=market_analysis,
                placeholder="市场整体情绪如何？热点板块是什么？",
                height=80,
                key=f"edit_market_{review_date}"
            )

            # 策略笔记
            edit_strategy_notes = st.text_area(
                "策略笔记",
                value=strategy_notes,
                placeholder="今日操作策略执行情况？有什么经验教训？",
                height=80,
                key=f"edit_strategy_{review_date}"
            )

            # 明日计划
            edit_tomorrow_plan = st.text_area(
                "明日计划",
                value=tomorrow_plan,
                placeholder="明天计划如何操作？关注哪些股票？",
                height=80,
                key=f"edit_tomorrow_{review_date}"
            )

            # 按钮
            col_save, col_cancel = self.create_columns(2)
            with col_save:
                save_btn = st.form_submit_button("保存修改", type="primary", use_container_width=True)
            with col_cancel:
                cancel_btn = st.form_submit_button("取消", use_container_width=True)

            if save_btn:
                with self.show_loading("正在保存修改..."):
                    try:
                        # 准备更新数据
                        update_data = {
                            'index_review': edit_index_review,
                            'market_analysis': edit_market_analysis,
                            'strategy_notes': edit_strategy_notes,
                            'tomorrow_plan': edit_tomorrow_plan
                        }

                        # 调用更新方法
                        success = self.system.review_manager.update(review_date, update_data)

                        if success:
                            # 清理编辑状态
                            self.clear_session('editing_review_date')
                            self.clear_session('edit_index_review')
                            self.clear_session('edit_market_analysis')
                            self.clear_session('edit_strategy_notes')
                            self.clear_session('edit_tomorrow_plan')

                            self.show_toast("复盘记录修改成功！", "success")
                            self.rerun()
                        else:
                            self.show_toast("修改失败，请重试", "error")

                    except Exception as e:
                        self.show_toast(f"修改失败: {str(e)}", "error")

            if cancel_btn:
                # 清理编辑状态
                self.clear_session('editing_review_date')
                self.clear_session('edit_index_review')
                self.clear_session('edit_market_analysis')
                self.clear_session('edit_strategy_notes')
                self.clear_session('edit_tomorrow_plan')
                self.rerun()
