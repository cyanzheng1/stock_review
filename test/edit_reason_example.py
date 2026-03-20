#!/usr/bin/env python3
"""
简洁版本：导入数据后弹出窗口编辑reason和备注
"""

import streamlit as st
import pandas as pd
from pathlib import Path

# 初始化session state
if 'edit_mode' not in st.session_state:
    st.session_state.edit_mode = False
if 'edit_data' not in st.session_state:
    st.session_state.edit_data = None
if 'edit_df' not in st.session_state:
    st.session_state.edit_df = None

def main():
    st.title("交易记录导入与编辑")
    
    # 文件上传
    uploaded_file = st.file_uploader(
        "上传交易记录文件",
        type=['csv', 'xlsx', 'json'],
        help="支持CSV、Excel、JSON格式"
    )
    
    if uploaded_file and not st.session_state.edit_mode:
        # 读取文件
        try:
            if uploaded_file.name.endswith('.csv'):
                df = pd.read_csv(uploaded_file)
            elif uploaded_file.name.endswith(('.xlsx', '.xls')):
                df = pd.read_excel(uploaded_file)
            elif uploaded_file.name.endswith('.json'):
                df = pd.read_json(uploaded_file)
            else:
                st.error("不支持的文件格式")
                return
            
            # 确保有reason和notes列
            if 'reason' not in df.columns:
                df['reason'] = ''
            if 'notes' not in df.columns:
                df['notes'] = ''
            
            # 显示预览
            st.markdown("<h4>数据预览</h4>", unsafe_allow_html=True)
            st.dataframe(df.head(), use_container_width=True)
            
            # 编辑按钮
            if st.button("✏️ 编辑reason和备注", type="primary"):
                st.session_state.edit_mode = True
                st.session_state.edit_df = df
                st.session_state.edit_data = df.to_dict('records')
                st.rerun()
            
            # 直接导入按钮
            if st.button("直接导入"):
                # 这里添加导入逻辑
                st.success(f"成功导入 {len(df)} 条记录")
                
        except Exception as e:
            st.error(f"读取文件失败: {str(e)}")
    
    # 编辑模式
    if st.session_state.edit_mode and st.session_state.edit_data:
        render_edit_interface()

def render_edit_interface():
    """渲染编辑界面"""
    st.markdown("<h4>✏️ 编辑交易记录</h4>", unsafe_allow_html=True)
    
    data = st.session_state.edit_data
    df = st.session_state.edit_df
    
    # 快速操作栏
    st.markdown("### 快速操作")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📊 技术突破", use_container_width=True):
            apply_batch_reason("技术突破")
    with col2:
        if st.button("💰 止盈", use_container_width=True):
            apply_batch_reason("止盈")
    with col3:
        if st.button("🛑 止损", use_container_width=True):
            apply_batch_reason("止损")
    
    st.markdown("---")
    
    # 批量编辑
    st.markdown("### 批量编辑")
    batch_col1, batch_col2 = st.columns(2)
    
    with batch_col1:
        batch_reason = st.text_input("批量设置原因:")
        if st.button("应用到所有记录", key="batch_reason_btn"):
            apply_batch_reason(batch_reason)
    
    with batch_col2:
        batch_notes = st.text_input("批量设置备注:")
        if st.button("应用到所有记录", key="batch_notes_btn"):
            apply_batch_notes(batch_notes)
    
    st.markdown("---")
    
    # 逐条编辑
    st.markdown("### 逐条编辑")
    
    edited_records = []
    
    for i, record in enumerate(data):
        # 创建可折叠的编辑区域
        with st.expander(f"记录 {i+1}: {record.get('stock_code', '')} {record.get('stock_name', '')} {record.get('action', '')}", 
                       expanded=(i < 3)):  # 前3条默认展开
            
            # 显示基本信息
            col_info1, col_info2 = st.columns(2)
            with col_info1:
                st.write(f"**日期:** {record.get('trade_date', '')}")
                st.write(f"**股票:** {record.get('stock_code', '')} {record.get('stock_name', '')}")
            with col_info2:
                st.write(f"**操作:** {record.get('action', '')}")
                st.write(f"**数量/价格:** {record.get('quantity', '')} @ {record.get('price', '')}")
            
            # 编辑区域
            col_edit1, col_edit2 = st.columns(2)
            
            with col_edit1:
                # 使用session state保存编辑状态
                reason_key = f"reason_{i}"
                if reason_key not in st.session_state:
                    st.session_state[reason_key] = record.get('reason', '')
                
                new_reason = st.text_area(
                    "操作原因:",
                    value=st.session_state[reason_key],
                    key=f"textarea_reason_{i}",
                    height=80
                )
                
                # 快速原因按钮
                btn_col1, btn_col2, btn_col3 = st.columns(3)
                with btn_col1:
                    if st.button("突破", key=f"quick_break_{i}"):
                        st.session_state[reason_key] = "技术突破"
                        st.rerun()
                with btn_col2:
                    if st.button("回调", key=f"quick_pullback_{i}"):
                        st.session_state[reason_key] = "回调买入"
                        st.rerun()
                with btn_col3:
                    if st.button("趋势", key=f"quick_trend_{i}"):
                        st.session_state[reason_key] = "趋势跟踪"
                        st.rerun()
            
            with col_edit2:
                # 备注编辑
                notes_key = f"notes_{i}"
                if notes_key not in st.session_state:
                    st.session_state[notes_key] = record.get('notes', '')
                
                new_notes = st.text_area(
                    "备注:",
                    value=st.session_state[notes_key],
                    key=f"textarea_notes_{i}",
                    height=80
                )
                
                # 快速备注按钮
                note_btn_col1, note_btn_col2 = st.columns(2)
                with note_btn_col1:
                    if st.button("观察", key=f"quick_watch_{i}"):
                        st.session_state[notes_key] = "需要继续观察"
                        st.rerun()
                with note_btn_col2:
                    if st.button("计划", key=f"quick_plan_{i}"):
                        st.session_state[notes_key] = "按计划执行"
                        st.rerun()
            
            # 更新记录
            updated_record = record.copy()
            updated_record['reason'] = st.session_state[reason_key]
            updated_record['notes'] = st.session_state[notes_key]
            edited_records.append(updated_record)
    
    st.markdown("---")
    
    # 保存和取消按钮
    col_save, col_preview, col_cancel = st.columns(3)
    
    with col_save:
        if st.button("💾 保存并导入", type="primary", use_container_width=True):
            # 更新数据
            updated_df = pd.DataFrame(edited_records)
            st.session_state.edit_df = updated_df
            
            # 这里添加保存到数据库的逻辑
            st.success(f"成功保存 {len(edited_records)} 条记录")
            
            # 重置编辑模式
            reset_edit_mode()
            st.rerun()
    
    with col_preview:
        if st.button("👁️ 预览编辑结果", use_container_width=True):
            updated_df = pd.DataFrame(edited_records)
            st.dataframe(updated_df[['stock_code', 'stock_name', 'action', 'reason', 'notes']], 
                        use_container_width=True)
    
    with col_cancel:
        if st.button("❌ 取消编辑", use_container_width=True):
            reset_edit_mode()
            st.rerun()

def apply_batch_reason(reason):
    """批量应用原因"""
    if not reason:
        return
    
    data_len = len(st.session_state.edit_data)
    for i in range(data_len):
        st.session_state[f"reason_{i}"] = reason
    st.rerun()

def apply_batch_notes(notes):
    """批量应用备注"""
    if not notes:
        return
    
    data_len = len(st.session_state.edit_data)
    for i in range(data_len):
        st.session_state[f"notes_{i}"] = notes
    st.rerun()

def reset_edit_mode():
    """重置编辑模式"""
    # 清理session state
    st.session_state.edit_mode = False
    st.session_state.edit_data = None
    st.session_state.edit_df = None
    
    # 清理所有编辑相关的session state
    keys_to_remove = [k for k in st.session_state.keys() 
                     if k.startswith('reason_') or k.startswith('notes_') 
                     or k.startswith('textarea_') or k.startswith('quick_')]
    for key in keys_to_remove:
        del st.session_state[key]

if __name__ == "__main__":
    main()