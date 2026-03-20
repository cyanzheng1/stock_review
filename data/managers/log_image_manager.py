# 文件：data/managers/log_image_manager.py
"""
日志图片管理器
处理交易日志的图片上传和显示
"""

import os
import uuid
import json
from pathlib import Path
from typing import Optional, List, Dict
import streamlit as st
from PIL import Image
import io


class LogImageManager:
    """日志图片管理器"""

    def __init__(self, upload_dir: str = "./uploads/log_images"):
        """初始化日志图片管理器"""
        self.upload_dir = upload_dir
        self._ensure_upload_directory()

    def _ensure_upload_directory(self):
        """确保上传目录存在"""
        Path(self.upload_dir).mkdir(parents=True, exist_ok=True)

    def save_log_images(self, uploaded_files: List) -> List[str]:
        """
        保存日志图片

        Args:
            uploaded_files: Streamlit上传的文件对象列表

        Returns:
            图片保存路径列表
        """
        saved_paths = []

        for uploaded_file in uploaded_files:
            if uploaded_file is None:
                continue

            try:
                # 生成唯一文件名
                file_ext = Path(uploaded_file.name).suffix.lower()
                if file_ext not in ['.jpg', '.jpeg', '.png', '.gif', '.bmp']:
                    st.warning(f"不支持的文件格式: {file_ext}")
                    continue

                unique_filename = f"{uuid.uuid4().hex}{file_ext}"
                file_path = os.path.join(self.upload_dir, unique_filename)

                # 保存文件
                with open(file_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())

                saved_paths.append(file_path)

            except Exception as e:
                st.error(f"保存图片失败: {e}")
                continue

        return saved_paths

    def create_thumbnail(self, image_path: str, max_size: tuple = (150, 150)) -> Optional[Image.Image]:
        """创建缩略图"""
        try:
            if not os.path.exists(image_path):
                return None

            img = Image.open(image_path)
            img.thumbnail(max_size, Image.Resampling.LANCZOS)
            return img

        except Exception as e:
            print(f"创建缩略图失败: {e}")
            return None

    def display_images_with_modal(self, image_paths: List[str], caption: str = ""):
        """
        显示图片列表，点击缩略图弹出放大模态框

        Args:
            image_paths: 图片路径列表
            caption: 图片标题
        """
        if not image_paths:
            return

        # 显示图片网格
        cols = st.columns(min(4, len(image_paths)))

        for idx, img_path in enumerate(image_paths):
            if not os.path.exists(img_path):
                continue

            with cols[idx % len(cols)]:
                # 创建缩略图
                thumbnail = self.create_thumbnail(img_path, (150, 150))
                if thumbnail is None:
                    continue

                # 将PIL图像转换为bytes显示
                img_bytes = io.BytesIO()
                thumbnail.save(img_bytes, format="PNG")
                img_bytes = img_bytes.getvalue()

                # 显示缩略图
                if st.image(img_bytes, use_column_width=True):
                    # 点击后显示放大图片
                    with st.expander(f"查看图片 {idx + 1}", expanded=False):
                        # 显示原图
                        try:
                            original_img = Image.open(img_path)
                            img_bytes_original = io.BytesIO()
                            original_img.save(img_bytes_original, format="PNG")
                            img_bytes_original = img_bytes_original.getvalue()
                            st.image(img_bytes_original, caption=caption, use_column_width=True)
                        except Exception as e:
                            st.error(f"无法加载图片: {e}")

    def delete_images(self, image_paths: List[str]):
        """删除图片文件"""
        for img_path in image_paths:
            try:
                if os.path.exists(img_path):
                    os.remove(img_path)
            except Exception as e:
                print(f"删除图片失败 {img_path}: {e}")

    def cleanup_orphaned_images(self, valid_image_paths: List[str]):
        """清理孤儿图片"""
        try:
            all_files = os.listdir(self.upload_dir)
            for filename in all_files:
                file_path = os.path.join(self.upload_dir, filename)
                if file_path not in valid_image_paths:
                    os.remove(file_path)
                    print(f"已清理孤儿图片: {filename}")
        except Exception as e:
            print(f"清理孤儿图片失败: {e}")