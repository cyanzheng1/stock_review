"""
交易日志组件
提供交易日志的添加、显示功能，支持图片上传
"""

import streamlit as st
import pandas as pd
import json
from typing import Optional, List, Dict, Tuple
from web.base_page import BasePage
from web.components.enhanced_image_display import EnhancedImageDisplay
import os

class TradeLogComponent:
    """交易日志组件"""
    
    def __init__(self, system, utils, config, parent_page: BasePage):
        """
        初始化交易日志组件
        
        Args:
            system: StockReviewSystem实例
            utils: 工具类实例
            config: 配置实例
            parent_page: 父页面实例（用于访问BasePage方法）
        """
        self.system = system
        self.utils = utils
        self.config = config
        self.parent_page = parent_page
        self.enhanced_image_display = EnhancedImageDisplay()
    
    # ========== 公共方法 ==========
    
    def get_session(self, key, default=None):
        """获取session state"""
        return self.parent_page.get_session(key, default)
    
    def set_session(self, key, value):
        """设置session state"""
        return self.parent_page.set_session(key, value)
    
    def clear_session(self, key):
        """清除session state"""
        return self.parent_page.clear_session(key)
    
    def show_toast(self, message, type="info"):
        """显示提示消息"""
        return self.parent_page.show_toast(message, type)
    
    def show_loading(self, message):
        """显示加载状态"""
        return self.parent_page.show_loading(message)
    
    def rerun(self):
        """重新运行页面"""
        return self.parent_page.rerun()
    
    def create_columns(self, n):
        """创建列布局"""
        return self.parent_page.create_columns(n)
    
    # ========== 日志添加功能 ==========
    
    def render_add_form(self, 
                       stock_code: str, 
                       stock_name: str, 
                       related_trade_id: Optional[int] = None,
                       default_date: Optional[str] = None) -> Tuple[bool, Dict]:
        """
        渲染日志添加表单

        Args:
            stock_code: 股票代码
            stock_name: 股票名称
            related_trade_id: 关联的交易ID（可选）
            default_date: 默认日期（可选）

        Returns:
            Tuple[是否提交成功, 日志数据字典]
        """
        # 初始化标签状态
        if 'log_tags' not in st.session_state:
            st.session_state['log_tags'] = ""

        # 添加交易日志标题
        st.markdown("**添加交易日志**")

        # 快速标签按钮（在表单外部）
        st.markdown("**快速标签:**")
        quick_tag_cols = self.create_columns(5)

        tag_options = [
            ("技术分析", "tag_tech"),
            ("基本面", "tag_fund"),
            ("情绪面", "tag_sent"),
            ("风险控制", "tag_risk"),
            ("趋势跟踪", "tag_trend")
        ]

        for i, (tag_name, tag_key) in enumerate(tag_options):
            with quick_tag_cols[i]:
                if st.button(tag_name, key=f"quick_{tag_key}_{stock_code}", use_container_width=True):
                    current_tags = st.session_state['log_tags'].split(",") if st.session_state['log_tags'] else []
                    if tag_name not in current_tags:
                        current_tags.append(tag_name)
                    st.session_state['log_tags'] = ",".join(current_tags)
                    self.rerun()

        # 显示当前标签
        if st.session_state['log_tags']:
            tags_list = [tag.strip() for tag in st.session_state['log_tags'].split(",") if tag.strip()]
            tags_display = ", ".join(tags_list)
            st.info(f"已选标签: {tags_display}")

            # 清除所有标签按钮
            if st.button("清除所有标签", key=f"clear_tags_{stock_code}"):
                st.session_state['log_tags'] = ""
                self.rerun()

        st.markdown("---")

        submitted = False
        log_data = {}

        with st.form(key=f"log_form_{stock_code}"):
            # 日志日期和类型
            col_date, col_type = self.create_columns(2)
            with col_date:
                # 设置默认日期
                if default_date:
                    default_date_obj = pd.to_datetime(default_date).date()
                else:
                    default_date_obj = pd.Timestamp.now().date()

                log_date = st.date_input(
                    "日志日期:",
                    value=default_date_obj,
                    key=f"log_date_{stock_code}"
                )

            with col_type:
                # 日志类型
                log_type = st.selectbox(
                    "日志类型:",
                    options=["observation", "why_not_buy", "why_not_sell", "insight", "reflection"],
                    format_func=lambda x: {
                        "observation": "观察记录",
                        "why_not_buy": "为什么没买",
                        "why_not_sell": "为什么没卖",
                        "insight": "市场洞察",
                        "reflection": "反思总结"
                    }[x],
                    key=f"log_type_{stock_code}"
                )

            # 日志内容
            content = st.text_area(
                "日志内容:",
                height=120,
                placeholder="记录你的想法、观察或反思...",
                key=f"content_{stock_code}"
            )

            # 图片上传
            st.markdown("**上传图片 (可选):**")
            uploaded_files = st.file_uploader(
                "选择图片文件",
                type=['jpg', 'jpeg', 'png', 'gif', 'bmp'],
                accept_multiple_files=True,
                help="支持 JPG, PNG, GIF, BMP 格式，最多5张",
                key=f"image_upload_{stock_code}"
            )

            # 显示已选择的图片预览
            # 显示已选择的图片预览
            if uploaded_files:
                # 使用增强的图片预览
                self.enhanced_image_display.display_upload_preview(uploaded_files, max_previews=3)

            if uploaded_files and len(uploaded_files) > 5:
                st.warning("最多只能上传5张图片")

            # 手动输入标签
            manual_tags = st.text_input(
                "手动添加标签 (逗号分隔):",
                placeholder="例如: 突破,回调,量价关系",
                value=st.session_state['log_tags'],
                key=f"manual_tags_{stock_code}"
            )

            # 更新session state中的标签
            if manual_tags != st.session_state['log_tags']:
                st.session_state['log_tags'] = manual_tags

            # 提交按钮
            col_submit, col_clear = self.create_columns(2)
            with col_submit:
                submit = st.form_submit_button("添加日志", type="primary", use_container_width=True)
            with col_clear:
                clear = st.form_submit_button("清空内容", use_container_width=True)

            if submit and content:
                submitted = True
                # 准备日志数据
                log_data = {
                    'log_date': log_date.strftime("%Y-%m-%d"),
                    'stock_code': stock_code,
                    'stock_name': stock_name,
                    'log_type': log_type,
                    'content': content,
                    'related_trade_id': related_trade_id,
                    'tags': st.session_state['log_tags'],
                    'uploaded_files': uploaded_files
                }

            if clear:
                # 只清空内容，不清除标签
                self.rerun()

        return submitted, log_data
    
    def add_log(self, log_data: Dict) -> bool:
        """
        添加交易日志
        
        Args:
            log_data: 日志数据字典
            
        Returns:
            是否添加成功
        """
        try:
            # 提取上传的文件
            uploaded_files = log_data.pop('uploaded_files', [])
            
            # 使用系统方法添加带图片的日志
            success = self.system.add_log_with_images(log_data, uploaded_files)
            
            if success:
                # 清理标签状态
                st.session_state['log_tags'] = ""
                return True
            else:
                return False
                
        except Exception as e:
            print(f"添加日志失败: {e}")
            return False
    
    # ========== 日志显示功能 ==========

    def render_logs_list(self,
                         stock_code: Optional[str] = None,
                         related_trade_id: Optional[int] = None,
                         limit: int = 10,
                         show_title: bool = True,
                         show_actions: bool = True):
        """
        渲染日志列表

        Args:
            stock_code: 股票代码（可选）
            related_trade_id: 关联的交易ID（可选）
            limit: 显示条数限制
            show_title: 是否显示标题
            show_actions: 是否显示操作按钮（编辑/删除）
        """
        if show_title:
            st.markdown("**相关日志记录**")

        try:
            # 检查是否有正在编辑的日志
            editing_log_id = st.session_state.get('editing_log_id')

            if editing_log_id:
                # 显示编辑表单
                log_data = st.session_state.get('editing_log_data')
                if log_data:
                    # 编辑表单也需要唯一key
                    saved, update_data = self.render_edit_form(editing_log_id, log_data)
                    if saved:
                        with self.show_loading("正在保存修改..."):
                            success = self.update_log(editing_log_id, update_data)
                            if success:
                                self.show_toast("日志修改成功！", "success")
                                self.rerun()
                            else:
                                self.show_toast("修改失败", "error")
                    return

            # 获取日志数据
            logs_df = self.system.get_trade_logs(
                stock_code=stock_code,
                limit=limit
            )

            # 如果有相关交易ID，进一步筛选
            if related_trade_id is not None and not logs_df.empty:
                logs_df = logs_df[logs_df['related_trade_id'] == related_trade_id]

            if not logs_df.empty:
                for _, log_row in logs_df.iterrows():
                    if show_actions:
                        self._render_single_log_with_actions(log_row)
                    else:
                        self._render_single_log(log_row)
            else:
                st.info("暂无相关日志记录")

        except Exception as e:
            self.show_toast(f"获取日志失败: {str(e)}", "error")
            st.info("暂无相关日志记录")
    
    def _render_single_log(self, log_row: pd.Series):
        """
        渲染单条日志
        
        Args:
            log_row: 日志数据行
        """
        type_name = {
            "observation": "观察记录",
            "why_not_buy": "为什么没买",
            "why_not_sell": "为什么没卖",
            "insight": "市场洞察",
            "reflection": "反思总结"
        }.get(log_row['log_type'], "日志")
        with st.expander(f"{log_row['log_date']} - {type_name}", expanded=False):
            # 显示日志内容
            # content = str(log_row['content']).replace('\n', '<br>')
            st.markdown(log_row['content'])
            
            # 显示标签
            if log_row['tags']:
                st.write(f"**标签:** {log_row['tags']}")
            
            # 显示图片
            if log_row.get('image_paths'):
                try:
                    image_paths = json.loads(log_row['image_paths'])
                    if image_paths:
                        st.markdown("**关联图片:**")
                        self.enhanced_image_display.display_simple_image_grid(image_paths)

                except Exception as e:
                    print(f"显示图片失败: {e}")
            
            st.write(f"**时间:** {log_row['created_at']}")
    
    # ========== 完整日志页面功能 ==========
    
    def render_full_page(self, 
                        stock_code: str, 
                        stock_name: str,
                        related_trade_id: Optional[int] = None,
                        default_date: Optional[str] = None):
        """
        渲染完整的日志页面（包含添加表单和日志列表）
        
        Args:
            stock_code: 股票代码
            stock_name: 股票名称
            related_trade_id: 关联的交易ID（可选）
            default_date: 默认日期（可选）
        """
        # 添加日志表单
        submitted, log_data = self.render_add_form(
            stock_code, stock_name, related_trade_id, default_date
        )
        
        if submitted:
            with self.show_loading("正在添加日志..."):
                success = self.add_log(log_data)
                if success:
                    self.show_toast("日志添加成功！", "success")
                    self.rerun()
                else:
                    self.show_toast("添加日志失败", "error")
        
        st.markdown("---")
        
        # 显示日志列表
        self.render_logs_list(stock_code, related_trade_id, show_title=True)
    
    # ========== 便捷方法 ==========
    
    def render_simple_add_form(self, stock_code: str, stock_name: str):
        """
        渲染简化的日志添加表单（用于紧凑布局）
        
        Args:
            stock_code: 股票代码
            stock_name: 股票名称
        """
        with st.expander("📝 添加交易日志", expanded=False):
            submitted, log_data = self.render_add_form(stock_code, stock_name)
            
            if submitted:
                with self.show_loading("正在添加日志..."):
                    success = self.add_log(log_data)
                    if success:
                        self.show_toast("日志添加成功！", "success")
                        self.rerun()
                    else:
                        self.show_toast("添加日志失败", "error")
    
    def render_compact_logs(self, stock_code: str, limit: int = 5):
        """
        渲染紧凑的日志列表
        
        Args:
            stock_code: 股票代码
            limit: 显示条数限制
        """
        st.markdown("**最近日志**")
        self.render_logs_list(stock_code, limit=limit, show_title=False)

    def _render_single_log_with_actions(self, log_row: pd.Series):
        """
        渲染单条日志（带操作按钮）

        Args:
            log_row: 日志数据行
            context: 上下文标识符，用于确保key唯一性
        """
        log_id = log_row['id']

        col1, col2 = st.columns([4, 1])

        with col1:
            # 原有的日志显示逻辑
            self._render_single_log(log_row)

        with col2:
            # 编辑按钮 - 添加唯一前缀
            edit_key = f"edit_log_{log_id}"
            if st.button("编辑", key=edit_key, use_container_width=True):
                st.session_state[f'editing_log_id'] = log_id
                st.session_state[f'editing_log_data'] = log_row.to_dict()
                st.rerun()


    def render_edit_form(self, log_id: int, log_data: Dict) -> Tuple[bool, Dict]:
        """
        渲染日志编辑表单

        Args:
            log_id: 日志ID
            log_data: 原始日志数据
            key_prefix: key前缀，确保唯一性

        Returns:
            Tuple[是否保存成功, 更新后的日志数据]
        """
        # 使用key_prefix确保表单元素key唯一
        form_key = f"edit_log_form_{log_id}"

        st.markdown(f"#### 编辑日志 (ID: {log_id})")

        # 初始化编辑状态
        edit_key = f"edit_log_{log_id}"
        print(st.session_state)
        if edit_key not in st.session_state:
            st.session_state[edit_key] = {
                'content': log_data.get('content', ''),
                'tags': log_data.get('tags', ''),
                'image_paths': log_data.get('image_paths', '[]')
            }

        saved = False
        updated_data = {}

        with st.form(key=form_key):
            # 日志日期（只读显示）
            st.write(f"**日志日期:** {log_data['log_date']}")

            # 日志类型（只读显示）
            type_map = {
                "observation": "观察记录",
                "why_not_buy": "为什么没买",
                "why_not_sell": "为什么没卖",
                "insight": "市场洞察",
                "reflection": "反思总结"
            }
            st.write(f"**日志类型:** {type_map.get(log_data['log_type'], log_data['log_type'])}")

            # 编辑内容 - 使用唯一key
            content_key = f"edit_content_{log_id}"
            content = st.text_area(
                "日志内容:",
                value=st.session_state["editing_log_data"]['content'],
                height=120,
                key=content_key
            )

            # 编辑标签 - 使用唯一key
            tags_key = f"edit_tags_{log_id}"
            tags = st.text_input(
                "标签 (逗号分隔):",
                value=st.session_state["editing_log_data"]['tags'],
                placeholder="例如: 突破,回调,量价关系",
                key=tags_key
            )

            # 显示现有图片
            existing_images = []
            try:
                if log_data.get('image_paths'):
                    import json
                    existing_images = json.loads(log_data['image_paths'])
            except:
                existing_images = []
            images_to_keep = []
            if existing_images:
                st.markdown("**现有图片:**")
                self.enhanced_image_display.display_simple_image_grid(
                    existing_images,
                    columns=3,
                    thumbnail_size=(100, 100)
                )

                # 添加复选框让用户选择保留哪些图片
                st.markdown("**选择要保留的图片:**")
                for idx, img_path in enumerate(existing_images):
                    filename = os.path.basename(img_path)
                    keep = st.checkbox(f"保留: {filename}", value=True, key=f"keep_img_{log_id}_{idx}")
                    if keep:
                        images_to_keep.append(img_path)

            # 上传新图片
            st.markdown("**上传新图片 (可选):**")
            edit_new_images_key = f"edit_new_images_{log_id}"
            new_files = st.file_uploader(
                "选择图片文件",
                type=['jpg', 'jpeg', 'png', 'gif', 'bmp'],
                accept_multiple_files=True,
                help="支持 JPG, PNG, GIF, BMP 格式",
                key=edit_new_images_key
            )

            # 按钮也要使用唯一key
            save_key = f"save_btn_{log_id}"
            cancel_key = f"cancel_btn_{log_id}"

            col_save, col_cancel = st.columns(2)
            with col_save:
                save_btn = st.form_submit_button("保存修改", type="primary", key=save_key)
            with col_cancel:
                cancel_btn = st.form_submit_button("取消", key=cancel_key)

            if save_btn:
                # 准备更新数据
                updated_data = {
                    'content': content,
                    'tags': tags,
                    'images_to_keep': images_to_keep,
                    'new_files': new_files
                }
                saved = True

            if cancel_btn:
                # 清理编辑状态
                if edit_key in st.session_state:
                    del st.session_state[edit_key]
                if f'editing_log_id' in st.session_state:
                    del st.session_state[f'editing_log_id']
                st.rerun()

        return saved, updated_data

    def update_log(self, log_id: int, update_data: Dict) -> bool:
        """
        更新交易日志

        Args:
            log_id: 日志ID
            update_data: 更新数据

        Returns:
            是否更新成功
        """
        try:
            # 1. 处理图片
            import json
            import os

            # 获取现有图片路径
            existing_images = update_data.get('images_to_keep', [])

            # 保存新图片
            new_images = []
            new_files = update_data.get('new_files', [])
            if new_files:
                new_images = self.system.log_image_manager.save_log_images(new_files)

            # 合并图片路径
            all_images = existing_images + new_images

            # 2. 准备更新数据
            update_payload = {
                'content': update_data['content'],
                'tags': update_data['tags'],
                'image_paths': json.dumps(all_images) if all_images else ''
            }

            # 3. 调用系统方法更新日志
            # 需要先在system中添加update_trade_log方法
            print(self.system)
            success = self.system.update_trade_log(log_id, update_payload)

            if success:
                # 清理编辑状态
                edit_key = f"edit_log_{log_id}"
                if edit_key in st.session_state:
                    del st.session_state[edit_key]
                if f'editing_log_id' in st.session_state:
                    del st.session_state[f'editing_log_id']

            return success

        except Exception as e:
            print(f"更新日志失败: {e}")
            return False

    def delete_log(self, log_id: int) -> bool:
        """
        删除交易日志

        Args:
            log_id: 日志ID

        Returns:
            是否删除成功
        """
        try:
            # 调用系统方法删除日志
            success = self.system.delete_trade_log(log_id)
            return success
        except Exception as e:
            print(f"删除日志失败: {e}")
            return False
