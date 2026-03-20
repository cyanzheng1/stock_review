"""
读书笔记页面 - 与复盘便签样式一致，图片处理参考trade_log_component
"""

import streamlit as st
from datetime import date
from pathlib import Path
import sys
import json
import os

# 添加父目录到Python路径
sys.path.append(str(Path(__file__).parent.parent.parent))

from web.base_page import BasePage
from utils.image_utils import ImageUtils
from web.components.enhanced_image_display import EnhancedImageDisplay

class BookNotesPage(BasePage):
    """读书笔记页面"""

    def __init__(self, system, utils, config):
        super().__init__(system, utils, config)
        self.image_utils = ImageUtils()
        self.enhanced_image_display = EnhancedImageDisplay()

    def render(self):
        """渲染页面内容"""
        st.markdown("### 读书笔记")

        # 检查是否有正在编辑的笔记
        editing_note_id = self.get_session('editing_note_id')

        if editing_note_id:
            # 显示编辑表单
            self._render_edit_form(editing_note_id)
            return

        # 创建标签页
        tab1, tab2, tab3 = st.tabs([ "查看笔记","添加笔记", "标题浏览"])
        with tab1:
            self._render_view_tab()
        with tab2:
            self._render_add_tab()
        with tab3:
            self._render_note_title_browser()

    def _render_add_tab(self):
        """渲染添加标签页"""
        st.markdown("**添加读书笔记**")

        with st.form("add_book_note_form"):
            col1, col2 = st.columns(2)

            with col1:
                note_date = st.date_input(
                    "笔记日期",
                    value=date.today(),
                    help="记录笔记的日期"
                )

                book_title = st.text_input(
                    "书名",
                    placeholder="输入书名",
                    help="必填项"
                )

                # 添加笔记标题
                note_title = st.text_input(
                    "笔记标题",
                    placeholder="如：第1章笔记、核心观点总结等",
                    help="必须填"
                )

            with col2:
                content_type = st.selectbox(
                    "内容类型",
                    options=["note", "highlight", "summary"],
                    format_func=lambda x: {
                        "note": "📝 笔记",
                        "highlight": "🌟 摘要",
                        "summary": "📋 总结"
                    }[x],
                    help="选择内容类型"
                )

                # 图片上传 - 参考trade_log_component
                st.markdown("**上传图片 (可选):**")
                uploaded_files = st.file_uploader(
                    "选择图片文件",
                    type=['jpg', 'jpeg', 'png', 'gif', 'bmp'],
                    accept_multiple_files=True,
                    help="支持 JPG, PNG, GIF, BMP 格式，最多5张",
                    key="book_note_image_upload"
                )

                # 显示已选择的图片预览
                if uploaded_files:
                    self.enhanced_image_display.display_upload_preview(uploaded_files, max_previews=3)

                if uploaded_files and len(uploaded_files) > 5:
                    st.warning("最多只能上传5张图片")

            # 内容输入框
            content = st.text_area(
                "内容",
                placeholder="输入笔记内容、摘要或总结...",
                height=150,
                help="必填项，支持Markdown格式"
            )

            # 提交按钮
            col_submit, col_clear = self.create_columns(2)
            with col_submit:
                submitted = st.form_submit_button("保存笔记", type="primary", use_container_width=True)
            with col_clear:
                cleared = st.form_submit_button("清空内容", use_container_width=True)

            if submitted:
                if not book_title or not note_title or not content:
                    self.show_toast("请填写书名、笔记标题和内容！", "error")
                    return

                with self.show_loading("正在保存..."):
                    try:
                        # 保存图片
                        image_paths = []
                        if uploaded_files:
                            for uploaded_file in uploaded_files:
                                file_path = self.image_utils.save_uploaded_image(uploaded_file)
                                if file_path:
                                    image_paths.append(file_path)

                        # 保存笔记 - 使用image_paths参数
                        success = self.system.add_book_note(
                            note_date=note_date.isoformat(),
                            book_title=book_title,
                            note_title=note_title,  # 新增：必填参数
                            content=content,
                            content_type=content_type,
                            image_paths=image_paths
                        )

                        if success:
                            self.show_toast("读书笔记保存成功！", "success")
                            self.rerun()
                        else:
                            self.show_toast("保存失败，请重试", "error")

                    except Exception as e:
                        self.show_toast(f"保存失败: {str(e)}", "error")

            if cleared:
                self.rerun()

    def _render_view_tab(self):
        """渲染查看标签页"""
        st.markdown("**读书笔记列表**")

        # 搜索和筛选
        col_search, col_filter,col_title, col_limit = self.create_columns(4)

        with col_search:
            search_keyword = st.text_input(
                "搜索",
                placeholder="搜索书名或内容",
                help="支持模糊搜索"
            )

        with col_filter:
            filter_type = st.selectbox(
                "类型筛选",
                options=[None, "note", "highlight", "summary"],
                format_func=lambda x: {
                    None: "全部",
                    "note": "📝 笔记",
                    "highlight": "🌟 摘要",
                    "summary": "📋 总结"
                }[x]
            )

        with col_title:
            # 笔记标题筛选
            filter_note_title = st.text_input(
                "笔记标题筛选",
                placeholder="输入笔记标题关键词",
                help="支持模糊搜索"
            )

        with col_limit:
            limit = st.slider("显示条数", min_value=5, max_value=30, value=10)

        # 获取笔记数据
        if search_keyword:
            notes_df = self.system.search_book_notes(
                keyword=search_keyword,
                as_dict=False
            )
        else:
            notes_df = self.system.get_book_notes(
                content_type=filter_type,
                note_title=filter_note_title if filter_note_title else None,
                limit=limit,
                as_dict=False
            )

        if not notes_df.empty:
            # 显示笔记列表
            for _, row in notes_df.iterrows():
                self._render_note_expander(row)

            # 统计信息
            st.markdown("---")
            self._render_statistics()

            # 导出选项
            st.download_button(
                label="导出为CSV",
                data=notes_df.to_csv(index=False),
                file_name="book_notes_export.csv",
                mime="text/csv"
            )
        else:
            st.info("暂无读书笔记")

    def _render_note_expander(self, note):
        """渲染笔记展开器（与复盘便签样式一致）"""
        # 类型图标和标题
        type_emoji = {
            "note": "📝",
            "highlight": "🌟",
            "summary": "📋"
        }.get(note['content_type'], "📚")

        expander_title = f"{type_emoji} {note['note_title']} - 📚 {note['book_title']} ({note['note_date']})"

        with st.expander(expander_title):
            # 显示详细信息
            col_info1, col_info2 = st.columns(2)
            with col_info1:
                st.markdown(f"**书名:** {note['book_title']}")
            with col_info2:
                st.markdown(f"**笔记标题:** {note['note_title']}")

            st.markdown("**内容:**")
            st.write(note['content'])

            # 显示图片 - 参考trade_log_component的显示方式
            if 'image_paths' in note and note['image_paths']:
                try:
                    image_paths = note['image_paths'] if isinstance(note['image_paths'], list) else []
                    if image_paths:
                        st.markdown("**图片:**")
                        self.enhanced_image_display.display_simple_image_grid(
                            image_paths,
                            columns=3,
                            thumbnail_size=(150, 150)
                        )
                except Exception as e:
                    st.warning(f"无法显示图片: {str(e)}")

            # 操作按钮
            if st.button("编辑", key=f"edit_{note['id']}", use_container_width=True):
                # 设置编辑状态
                self.set_session('editing_note_id', note['id'])
                self.set_session('edit_book_title', note['book_title'])
                self.set_session('edit_note_title', note.get('note_title', ''))
                self.set_session('edit_note_date', note['note_date'])
                self.set_session('edit_content_type', note['content_type'])
                self.set_session('edit_content', note['content'])
                self.set_session('edit_image_paths', note.get('image_paths', []))
                self.rerun()

    def _render_edit_form(self, note_id: int):
        """渲染编辑表单"""
        st.markdown(f"#### 编辑读书笔记")

        # 获取当前编辑的数据
        book_title = self.get_session('edit_book_title', '')
        note_title = self.get_session('edit_note_title', '')
        note_date = self.get_session('edit_note_date', '')
        content_type = self.get_session('edit_content_type', '')
        content = self.get_session('edit_content', '')
        image_paths = self.get_session('edit_image_paths', [])


        with st.form(key=f"edit_note_form_{note_id}"):
            col1, col2 = st.columns(2)

            with col1:
                # 书名
                edit_book_title = st.text_input(
                    "书名",
                    value=book_title,
                    help="必填项"
                )

                # 笔记标题（新增）
                edit_note_title = st.text_input(
                    "笔记标题",
                    value=note_title,
                    placeholder="输入笔记标题",
                    help="必填项"
                )

                # 笔记日期
                edit_note_date = st.date_input(
                    "笔记日期",
                    value=date.fromisoformat(note_date) if note_date else date.today(),
                    help="记录笔记的日期"
                )

            with col2:
                # 内容类型
                edit_content_type = st.selectbox(
                    "内容类型",
                    options=["note", "highlight", "summary"],
                    index=["note", "highlight", "summary"].index(content_type) if content_type in ["note", "highlight", "summary"] else 0,
                    format_func=lambda x: {
                        "note": "📝 笔记",
                        "highlight": "🌟 摘要",
                        "summary": "📋 总结"
                    }[x]
                )

                # 显示现有图片
                images_to_keep = []
                if image_paths:
                    st.markdown("**现有图片:**")
                    self.enhanced_image_display.display_simple_image_grid(
                        image_paths,
                        columns=3
                    )

                    # 添加复选框让用户选择保留哪些图片
                    st.markdown("**选择要保留的图片:**")
                    for idx, img_path in enumerate(image_paths):
                        filename = os.path.basename(img_path)
                        keep = st.checkbox(f"保留: {filename}", value=True, key=f"keep_img_{note_id}_{idx}")
                        if keep:
                            images_to_keep.append(img_path)

                # 上传新图片
                st.markdown("**上传新图片 (可选):**")
                new_files = st.file_uploader(
                    "选择图片文件",
                    type=['jpg', 'jpeg', 'png', 'gif', 'bmp'],
                    accept_multiple_files=True,
                    help="支持 JPG, PNG, GIF, BMP 格式",
                    key=f"edit_new_images_{note_id}"
                )

            # 内容
            edit_content = st.text_area(
                "内容",
                value=content,
                height=150,
                help="必填项，支持Markdown格式"
            )

            # 按钮
            col_save, col_cancel = self.create_columns(2)

            with col_save:
                save_btn = st.form_submit_button("保存修改", type="primary", use_container_width=True)
            with col_cancel:
                cancel_btn = st.form_submit_button("取消", use_container_width=True)


            if save_btn:
                if not edit_book_title or not edit_note_title or not edit_content:
                    self.show_toast("请填写书名、笔记标题和内容！", "error")
                    return

                with self.show_loading("正在保存修改..."):
                    try:
                        # 保存新图片
                        new_images = []
                        if new_files:
                            for uploaded_file in new_files:
                                file_path = self.image_utils.save_uploaded_image(uploaded_file)
                                if file_path:
                                    new_images.append(file_path)

                        # 合并图片路径
                        all_images = images_to_keep + new_images

                        # 准备更新数据
                        update_data = {
                            'book_title': edit_book_title,
                            'note_title': edit_note_title,  # 新增：必填
                            'note_date': edit_note_date.isoformat(),
                            'content_type': edit_content_type,
                            'content': edit_content,
                            'image_paths': all_images
                        }

                        # 调用更新方法
                        success = self.system.update_book_note(note_id, **update_data)

                        if success:
                            # 清理编辑状态
                            self._clear_edit_session()
                            self.show_toast("读书笔记修改成功！", "success")
                            self.rerun()
                        else:
                            self.show_toast("修改失败，请重试", "error")

                    except Exception as e:
                        self.show_toast(f"修改失败: {str(e)}", "error")

            if cancel_btn:
                # 清理编辑状态
                self._clear_edit_session()
                self.rerun()


    def _render_statistics(self):
        """渲染统计信息"""
        stats = self.system.get_book_statistics()

        if not stats:
            return

        st.markdown("**📊 阅读统计**")

        col1, col2, col3 = self.create_columns(3)

        with col1:
            self.metric_compact("📚 总书籍数", stats.get('total_books', 0))

        with col2:
            self.metric_compact("📝 总笔记数", stats.get('total_notes', 0))

        with col3:
            # 按类型统计
            type_stats = stats.get('by_type', {})
            note_count = type_stats.get('note', 0)
            self.metric_compact("📝 笔记数量", note_count)

    def _clear_edit_session(self):
        """清理编辑相关的session状态"""
        self.clear_session('editing_note_id')
        self.clear_session('edit_book_title')
        self.clear_session('edit_note_title')
        self.clear_session('edit_note_date')
        self.clear_session('edit_content_type')
        self.clear_session('edit_content')
        self.clear_session('edit_image_paths')

    # 修改方法名和逻辑：
    def _render_note_title_browser(self):
        """按笔记标题浏览"""
        st.markdown("### 按笔记标题浏览")

        # 获取所有笔记
        notes_df = self.system.get_book_notes(limit=100, as_dict=False)

        if notes_df.empty:
            st.info("暂无读书笔记")
            return

        # 按笔记标题分组
        note_titles = sorted(notes_df['note_title'].unique())

        for title in note_titles:
            # 获取该标题的所有笔记
            title_notes = notes_df[notes_df['note_title'] == title]

            with st.expander(f"📌 {title} ({len(title_notes)}篇笔记)"):
                for _, note in title_notes.iterrows():
                    self._render_note_title_card(note)
    def _render_note_title_card(self, note):
        """渲染笔记标题浏览中的卡片"""
        col1, col2 = st.columns([3, 1])

        with col1:
            st.markdown(f"**📚 {note['book_title']}**")
            st.caption(f"📅 {note['note_date']} | 📝 {note['content_type']}")

            # 内容预览
            content_preview = note['content'][:150] + ("..." if len(note['content']) > 150 else "")
            st.markdown(f"> {content_preview}")

        with col2:
            if st.button("查看详情", key=f"view_title_{note['id']}", use_container_width=True):
                self.set_session('editing_note_id', note['id'])
                self.set_session('edit_book_title', note['book_title'])
                self.set_session('edit_note_title', note['note_title'])
                self.set_session('edit_note_date', note['note_date'])
                self.set_session('edit_content_type', note['content_type'])
                self.set_session('edit_content', note['content'])
                self.set_session('edit_image_paths', note.get('image_paths', []))
                self.rerun()

        st.divider()