#!/usr/bin/env python3
"""
简洁版本：文件上传并保存到upload目录
"""

import streamlit as st
import pandas as pd
from pathlib import Path
import shutil
from datetime import datetime

# 创建upload目录
UPLOAD_DIR = Path("upload")
UPLOAD_DIR.mkdir(exist_ok=True)

def save_to_upload_dir(file_obj, original_name=None):
    """保存文件到upload目录"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    if original_name:
        filename = f"{timestamp}_{original_name}"
    else:
        filename = f"{timestamp}_{file_obj.name}"
    
    file_path = UPLOAD_DIR / filename
    
    if hasattr(file_obj, 'read'):  # 上传的文件对象
        with open(file_path, "wb") as f:
            f.write(file_obj.getbuffer())
    else:  # 本地文件路径
        shutil.copy2(file_obj, file_path)
    
    return file_path

def import_from_anywhere():
    """从任意位置导入文件"""
    st.title("文件导入系统")
    
    # 方法1：上传文件
    uploaded_file = st.file_uploader(
        "上传文件",
        type=['csv', 'xlsx', 'xls', 'json'],
        help="支持CSV、Excel、JSON格式"
    )
    
    if uploaded_file:
        # 保存到upload目录
        saved_path = save_to_upload_dir(uploaded_file)
        st.success(f"文件已保存到: {saved_path}")
        
        # 处理文件...
        if st.button("处理文件"):
            process_file(saved_path, uploaded_file.type)
    
    st.markdown("---")
    
    # 方法2：从本地文件系统选择
    st.markdown("<h4>或从本地文件系统选择</h4>", unsafe_allow_html=True)
    
    # 输入根目录
    root_path = st.text_input(
        "输入根目录路径:",
        value=str(Path.home()),
        help="例如: /Users/username, C:\\Users\\username"
    )
    
    if root_path and Path(root_path).exists():
        root_dir = Path(root_path)
        
        # 查找支持的文件
        import glob
        file_types = ['csv', 'xlsx', 'xls', 'json']
        files = []
        
        for ext in file_types:
            pattern = str(root_dir / f"*.{ext}")
            files.extend(glob.glob(pattern))
        
        if files:
            selected = st.selectbox("选择文件:", files)
            
            if selected and st.button("导入选中文件"):
                # 复制到upload目录
                saved_path = save_to_upload_dir(selected, Path(selected).name)
                st.success(f"文件已复制到: {saved_path}")
                
                # 处理文件...
                process_file(saved_path, Path(selected).suffix)
        else:
            st.info("该目录中没有找到支持的文件")
    
    # 显示upload目录内容
    st.markdown("---")
    show_upload_contents()

def process_file(file_path, file_type):
    """处理文件"""
    try:
        if file_type.endswith('csv') or str(file_path).endswith('.csv'):
            df = pd.read_csv(file_path)
        elif file_type in ['xlsx', 'xls'] or str(file_path).endswith(('.xlsx', '.xls')):
            df = pd.read_excel(file_path)
        elif file_type.endswith('json') or str(file_path).endswith('.json'):
            df = pd.read_json(file_path)
        else:
            st.error("不支持的文件格式")
            return
        
        st.success(f"成功读取文件，共 {len(df)} 行数据")
        st.dataframe(df.head(), use_container_width=True)
        
    except Exception as e:
        st.error(f"处理文件失败: {str(e)}")

def show_upload_contents():
    """显示upload目录内容"""
    st.markdown("<h4>📁 Upload目录内容</h4>", unsafe_allow_html=True)
    
    files = list(UPLOAD_DIR.glob("*"))
    if files:
        for file_path in files:
            col1, col2 = st.columns([3, 1])
            with col1:
                st.write(f"• {file_path.name}")
            with col2:
                if st.button("删除", key=f"del_{file_path.name}"):
                    file_path.unlink()
                    st.rerun()
    else:
        st.info("Upload目录为空")

if __name__ == "__main__":
    import_from_anywhere()