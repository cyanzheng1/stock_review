"""
系统设置页面
"""

import streamlit as st
import os
import shutil
from pathlib import Path
from datetime import datetime
from ..base_page import BasePage

class SettingsPage(BasePage):
    """系统设置页面"""
    
    def render(self):
        st.markdown("<h3>⚙️ 系统设置</h3>", unsafe_allow_html=True)
        # 标签页
        tab1, tab2, tab3, tab4 = st.tabs(["📁 文件管理", "🔄 数据维护", "🔧 系统配置", "ℹ️ 关于系统"])
        
        with tab1:
            self._render_file_management()
        
        with tab2:
            self._render_data_maintenance()
        
        with tab3:
            self._render_system_config()
        
        with tab4:
            self._render_about()
    
    def _render_file_management(self):
        """渲染文件管理"""
        st.markdown("<h4>文件管理</h4>", unsafe_allow_html=True)

        # 显示目录信息
        st.markdown("### 目录结构")
        
        directories = {
            "数据目录": self.config.data_dir,
            "报告目录": self.config.reports_dir,
            "模板目录": self.config.templates_dir,
            "备份目录": Path("backups")
        }
        
        for name, path in directories.items():
            col1, col2, col3 = st.columns([2, 2, 1])
            
            with col1:
                st.write(f"**{name}:**")
            
            with col2:
                st.code(str(path))
            
            with col3:
                if path.exists():
                    file_count = len(list(path.rglob("*"))) if path.is_dir() else 1
                    st.write(f"({file_count} 个文件)")
                else:
                    st.write("(不存在)")
        
        # 清理临时文件
        st.markdown("---")
        st.markdown("<h4>清理临时文件</h4>", unsafe_allow_html=True)

        if st.button("扫描临时文件"):
            temp_files = []
            for root, dirs, files in os.walk("."):
                for file in files:
                    if file.startswith("temp_") or file.endswith(".tmp"):
                        temp_files.append(Path(root) / file)
            
            if temp_files:
                st.warning(f"找到 {len(temp_files)} 个临时文件")
                for temp_file in temp_files[:10]:  # 只显示前10个
                    st.write(f"- {temp_file}")
                
                if st.button("清理所有临时文件", type="primary"):
                    cleaned = 0
                    for temp_file in temp_files:
                        try:
                            os.remove(temp_file)
                            cleaned += 1
                        except:
                            pass
                    st.success(f"已清理 {cleaned} 个临时文件")
            else:
                st.info("未找到临时文件")
    
    def _render_data_maintenance(self):
        """渲染数据维护"""
        st.markdown("<h4>数据维护</h4>", unsafe_allow_html=True)
        # 数据库信息
        st.markdown("### 数据库信息")
        
        db_path = Path(self.system.db_path)
        if db_path.exists():
            db_size = db_path.stat().st_size / 1024 / 1024  # MB
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric("数据库大小", f"{db_size:.2f} MB")
            
            with col2:
                # 获取表数量和数据量
                import sqlite3
                conn = sqlite3.connect(self.system.db_path)
                cursor = conn.cursor()
                
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
                tables = cursor.fetchall()
                table_count = len(tables)
                
                total_records = 0
                for table in tables:
                    cursor.execute(f"SELECT COUNT(*) FROM {table[0]}")
                    count = cursor.fetchone()[0]
                    total_records += count
                
                conn.close()
                
                st.metric("总记录数", total_records)
        else:
            st.error("数据库文件不存在")
        
        # 备份功能
        st.markdown("---")
        st.markdown("<h4>数据备份</h4>", unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("立即备份", type="primary"):
                try:
                    self.utils.backup_database(self.system.db_path)
                    st.success("备份成功！")
                except Exception as e:
                    st.error(f"备份失败: {str(e)}")
        
        with col2:
            # 显示备份文件
            backup_dir = Path("backups")
            if backup_dir.exists():
                backup_files = list(backup_dir.glob("*.db"))
                if backup_files:
                    st.write(f"已有 {len(backup_files)} 个备份")
                    latest_backup = max(backup_files, key=lambda x: x.stat().st_mtime)
                    st.write(f"最新备份: {latest_backup.name}")
                else:
                    st.info("暂无备份文件")
            else:
                st.info("备份目录不存在")
        
        # 数据清理
        st.markdown("---")
        st.markdown("<h4>数据清理</h4>", unsafe_allow_html=True)

        warning_container = st.container()
        
        with warning_container:
            st.warning("⚠️ 危险操作：清理数据将不可恢复！")
            
            if st.button("清理所有数据", type="secondary"):
                st.session_state['show_confirm'] = True
                
        if st.session_state.get('show_confirm', False):
            st.error("确认要清理所有数据吗？此操作不可撤销！")
            
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("确认清理", type="primary"):
                    try:
                        # 这里可以添加清理逻辑
                        st.success("数据清理完成（演示模式）")
                        st.session_state['show_confirm'] = False
                    except Exception as e:
                        st.error(f"清理失败: {str(e)}")
            
            with col2:
                if st.button("取消", type="secondary"):
                    st.session_state['show_confirm'] = False
    
    def _render_system_config(self):
        """渲染系统配置"""
        st.markdown("<h4>系统配置</h4>", unsafe_allow_html=True)
        # 显示当前配置
        st.markdown("### 当前配置")
        
        config_info = {
            "数据库路径": str(self.config.db_path),
            "数据目录": str(self.config.data_dir),
            "报告目录": str(self.config.reports_dir),
            "模板目录": str(self.config.templates_dir),
            "支持的文件格式": ", ".join(self.config.trade_import_formats.keys()),
            "观察池分类": ", ".join(self.config.watchlist_categories.keys())
        }
        
        for key, value in config_info.items():
            st.write(f"**{key}:** {value}")
        
        # 配置修改（演示）
        st.markdown("---")
        st.markdown("<h4>配置修改</h4>", unsafe_allow_html=True)
        st.info("配置修改功能正在开发中...")
        
        # 示例：修改观察池分类
        with st.expander("管理观察池分类"):
            categories = list(self.config.watchlist_categories.items())
            
            for i, (key, name) in enumerate(categories):
                col1, col2 = st.columns(2)
                
                with col1:
                    new_key = st.text_input(f"键 {i+1}", value=key, key=f"key_{i}")
                
                with col2:
                    new_name = st.text_input(f"名称 {i+1}", value=name, key=f"name_{i}")
            
            if st.button("保存分类设置", type="primary"):
                st.success("分类设置已保存（演示）")
    
    def _render_about(self):
        """渲染关于页面"""
        st.markdown("<h4>关于股票复盘系统</h4>", unsafe_allow_html=True)
        st.markdown("""
        ### 📈 系统简介
        
        股票复盘系统是一个专业的股票交易记录管理、复盘分析和观察池管理工具。
        
        ### 🎯 主要功能
        
        1. **交易记录管理** - 导入、添加、查看交易记录
        2. **观察池管理** - 活跃/历史观察池管理
        3. **复盘便签** - 每日复盘记录和分析
        4. **统计分析** - 交易数据可视化分析
        5. **报告导出** - 多种格式报告生成
        
        ### 🛠️ 技术架构
        
        - **后端**: Python + SQLite
        - **前端**: Streamlit
        - **数据处理**: Pandas
        - **可视化**: Plotly
        
        ### 📋 版本信息
        
        - 版本: 1.0.0
        - 最后更新: 2024年
        - 开发者: 股票复盘系统团队
        
        ### 📞 支持与反馈
        
        如有问题或建议，请通过以下方式联系我们：
        
        1. 查看文档和示例
        2. 提交Issue报告问题
        3. 参与项目开发
        """)
        
        # 系统信息
        st.markdown("---")
        st.markdown("<h4>系统信息</h4>", unsafe_allow_html=True)

        import platform
        import sys
        
        sys_info = {
            "Python版本": sys.version,
            "操作系统": platform.system(),
            "操作系统版本": platform.version(),
            "处理器": platform.processor(),
            "当前时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        for key, value in sys_info.items():
            st.write(f"**{key}:** {value}")
        
        # 依赖检查
        st.markdown("---")
        st.markdown("<h4>依赖检查</h4>", unsafe_allow_html=True)

        dependencies = [
            ("pandas", "数据处理"),
            ("streamlit", "Web界面"),
            ("plotly", "数据可视化"),
            ("openpyxl", "Excel支持")
        ]
        
        for package, description in dependencies:
            try:
                __import__(package)
                status = "✅ 已安装"
            except ImportError:
                status = "❌ 未安装"
            
            st.write(f"- **{package}** ({description}): {status}")