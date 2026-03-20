"""
图片管理器
处理图片的上传、存储、显示
"""

import os
import uuid
from pathlib import Path
from typing import Optional, Tuple
import streamlit as st
from PIL import Image
import io

class ImageUtils:
    """图片管理器"""
    
    def __init__(self, upload_dir: str = "./uploads/images"):
        """初始化图片管理器"""
        self.upload_dir = upload_dir
        self._ensure_upload_directory()
    
    def _ensure_upload_directory(self):
        """确保上传目录存在"""
        Path(self.upload_dir).mkdir(parents=True, exist_ok=True)
    
    def save_uploaded_image(self, uploaded_file) -> Optional[str]:
        """
        保存上传的图片
        
        Args:
            uploaded_file: Streamlit上传的文件对象
            
        Returns:
            图片保存路径，如果失败返回None
        """
        if uploaded_file is None:
            return None
        
        try:
            # 生成唯一文件名
            file_ext = Path(uploaded_file.name).suffix.lower()
            if file_ext not in ['.jpg', '.jpeg', '.png', '.gif', '.bmp']:
                st.warning(f"不支持的文件格式: {file_ext}")
                return None
            
            unique_filename = f"{uuid.uuid4().hex}{file_ext}"
            file_path = os.path.join(self.upload_dir, unique_filename)
            
            # 保存文件
            with open(file_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            
            return file_path
            
        except Exception as e:
            st.error(f"保存图片失败: {e}")
            return None
    
    def get_image_path(self, filename: str) -> Optional[str]:
        """获取图片完整路径"""
        file_path = os.path.join(self.upload_dir, filename)
        if os.path.exists(file_path):
            return file_path
        return None
    
    def create_thumbnail(self, image_path: str, max_size: Tuple[int, int] = (200, 200)) -> Optional[Image.Image]:
        """
        创建缩略图
        
        Args:
            image_path: 图片路径
            max_size: 最大尺寸 (宽, 高)
            
        Returns:
            PIL Image对象或None
        """
        try:
            if not os.path.exists(image_path):
                return None
            
            img = Image.open(image_path)
            img.thumbnail(max_size, Image.Resampling.LANCZOS)
            return img
            
        except Exception as e:
            print(f"创建缩略图失败: {e}")
            return None
    
    def display_image_with_modal(self, image_path: str, caption: str = "", thumbnail_size: Tuple[int, int] = (200, 200)):
        """
        显示图片，点击缩略图弹出放大模态框
        
        Args:
            image_path: 图片路径
            caption: 图片标题
            thumbnail_size: 缩略图尺寸
        """
        if not os.path.exists(image_path):
            st.warning("图片文件不存在")
            return
        
        # 创建缩略图
        thumbnail = self.create_thumbnail(image_path, thumbnail_size)
        if thumbnail is None:
            return
        
        # 显示缩略图
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            # 将PIL图像转换为bytes显示
            img_bytes = io.BytesIO()
            thumbnail.save(img_bytes, format="PNG")
            img_bytes = img_bytes.getvalue()
            
            # 使用st.image显示缩略图
            if st.image(img_bytes, caption=caption, use_column_width=True):
                # 点击后显示放大图片（使用expander模拟模态框）
                with st.expander("点击查看大图", expanded=False):
                    # 显示原图
                    original_img = Image.open(image_path)
                    img_bytes_original = io.BytesIO()
                    original_img.save(img_bytes_original, format="PNG")
                    img_bytes_original = img_bytes_original.getvalue()
                    st.image(img_bytes_original, caption=caption, use_column_width=True)
    
    def delete_image(self, image_path: str) -> bool:
        """删除图片文件"""
        try:
            if os.path.exists(image_path):
                os.remove(image_path)
                return True
            return False
        except Exception as e:
            print(f"删除图片失败: {e}")
            return False
    
    def cleanup_orphaned_images(self, valid_image_paths: list):
        """清理孤儿图片（数据库中不存在的图片）"""
        try:
            all_files = os.listdir(self.upload_dir)
            for filename in all_files:
                file_path = os.path.join(self.upload_dir, filename)
                if file_path not in valid_image_paths:
                    os.remove(file_path)
                    print(f"已清理孤儿图片: {filename}")
        except Exception as e:
            print(f"清理孤儿图片失败: {e}")
