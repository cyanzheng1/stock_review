"""
导入交易标签页
"""

import streamlit as st
import pandas as pd
from pathlib import Path
import json

class ImportTab:
    """导入交易标签页"""
    
    def __init__(self, system, utils, config):
        self.system = system
        self.utils = utils
        self.config = config
    
    def render(self):
        """渲染导入标签页"""
        st.markdown("<h4>导入交易记录</h4>", unsafe_allow_html=True)
        # 确保upload目录存在
        upload_dir = Path("./uploads/transaction")
        upload_dir.mkdir(exist_ok=True)

        # 文件上传
        uploaded_file = st.file_uploader(
            "选择交易记录文件",
            type=['csv', 'xlsx', 'xls', 'json'],
            help="支持CSV、Excel、JSON格式"
        )

        if uploaded_file is not None:
            # 保存上传的文件
            timestamp = pd.Timestamp.now().strftime("%Y%m%d_%H%M%S")
            file_name = f"{timestamp}_{uploaded_file.name}"
            file_path = upload_dir / file_name

            with open(file_path, "wb") as f:
                f.write(uploaded_file.getbuffer())

            st.success(f"文件已保存到: {file_path}")

            # 确定文件格式
            if uploaded_file.name.endswith('.csv'):
                format_type = 'csv'
            elif uploaded_file.name.endswith(('.xlsx', '.xls')):
                format_type = 'excel'
            elif uploaded_file.name.endswith('.json'):
                format_type = 'json'
            else:
                format_type = 'auto'

            # 预览数据
            if st.checkbox("预览数据"):
                preview_df = self.system.deal_data(file_path, format_type)
                if preview_df is not None:
                    st.dataframe(preview_df, use_container_width=True)

            # 导入按钮
            col1, col2 = st.columns(2)
            with col1:
                if st.button("直接导入", type="secondary"):
                    with st.spinner("正在导入交易记录..."):
                        try:
                            success = self.system.import_trade_records(str(file_path), format_type)
                            if success:
                                st.success("交易记录导入成功！")
                                st.rerun()
                            else:
                                st.error("导入失败，请检查文件格式")
                        except Exception as e:
                            st.error(f"导入失败: {str(e)}")

            with col2:
                if st.button("编辑后导入", type="primary"):
                    # 读取数据用于编辑
                    edit_df = self.system.deal_data(file_path, format_type)
                    print(file_path)
                    print(edit_df)
                    if edit_df is not None:
                        # 保存到session state以便在弹出窗口中编辑
                        st.session_state['import_data'] = edit_df.to_dict('records')
                        st.session_state['import_file_path'] = str(file_path)
                        st.session_state['import_format_type'] = format_type
                        st.session_state['show_edit_modal'] = True
                        st.rerun()

        # 显示编辑模态窗口
        if st.session_state.get('show_edit_modal', False):
            self._render_edit_modal()

        # 模板下载
        st.markdown("---")
        self._render_templates()
    
    def _render_edit_modal(self):
        """渲染编辑模态窗口"""
        # 从原trades.py中复制编辑模态窗口代码
        # 这里暂时留空，后续可以重构
        st.markdown("---")
        st.markdown("<h4>✏️ 编辑交易记录</h4>", unsafe_allow_html=True)

        if 'import_data' not in st.session_state:
            st.error("没有可编辑的数据")
            return
        
        st.info("编辑功能正在重构中，请稍后使用...")
        
        if st.button("关闭编辑"):
            for key in ['import_data', 'import_file_path', 'import_format_type', 'show_edit_modal']:
                if key in st.session_state:
                    del st.session_state[key]
            st.rerun()
    
    def _render_templates(self):
        """渲染模板下载"""
        st.markdown("<h4>下载模板</h4>", unsafe_allow_html=True)

        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("CSV模板"):
                template = self.config.get_trade_template('csv')
                st.download_button(
                    label="下载CSV模板",
                    data=template,
                    file_name="trade_template.csv",
                    mime="text/csv"
                )
        
        with col2:
            if st.button("Excel模板"):
                self.config.save_trade_template('excel')
                template_path = self.config.templates_dir / "trade_templates" / "trade_template.xlsx"
                if template_path.exists():
                    with open(template_path, "rb") as f:
                        st.download_button(
                            label="下载Excel模板",
                            data=f,
                            file_name="trade_template.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                        )
        
        with col3:
            if st.button("JSON模板"):
                template = self.config.get_trade_template('json')
                st.download_button(
                    label="下载JSON模板",
                    data=json.dumps(template, ensure_ascii=False, indent=2),
                    file_name="trade_template.json",
                    mime="application/json"
                )
