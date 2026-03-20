"""
增强图片展示组件
提供更好的图片预览、轮播、缩略图等功能
"""

import streamlit as st
from PIL import Image
import io
import base64
from typing import List, Optional, Tuple
import os


class EnhancedImageDisplay:
    """增强图片展示组件"""

    def __init__(self):
        """初始化增强图片展示组件"""
        st.markdown("""
        <style>
        /* 控制所有图片的宽度 - 更精确的控制 */
        div[data-testid="stImage"] img {
            max-width: 100% !important;
            height: auto !important;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }

        /* 图片容器样式 */
        .image-preview-container {
            border: 1px solid #e0e0e0;
            border-radius: 10px;
            padding: 15px;
            margin: 10px 0;
            background: #f9f9f9;
        }

        /* 图片标题样式 */
        .image-caption {
            font-size: 14px;
            color: #666;
            margin-top: 8px;
            text-align: center;
            font-weight: 500;
        }
        </style>
        """, unsafe_allow_html=True)

    def create_image_gallery(self, image_paths: List[str],
                             columns: int = 4,
                             thumbnail_size: Tuple[int, int] = (200, 200),
                             show_captions: bool = True) -> None:
        """
        创建图片画廊，支持缩略图预览和点击放大
        """
        if not image_paths:
            return

        # 创建列布局
        cols = st.columns(min(columns, len(image_paths)))

        for idx, img_path in enumerate(image_paths):
            if not os.path.exists(img_path):
                continue

            with cols[idx % len(cols)]:
                # 创建缩略图
                thumbnail = self._create_thumbnail(img_path, thumbnail_size)
                if thumbnail is None:
                    continue

                # 显示缩略图
                img_bytes = io.BytesIO()
                thumbnail.save(img_bytes, format="PNG")

                # 使用卡片样式
                with st.container():
                    st.markdown('<div class="image-preview-container">', unsafe_allow_html=True)

                    # 显示缩略图 - 使用更稳定的方式
                    st.image(
                        img_bytes.getvalue(),
                        caption=f"图片 {idx + 1}" if show_captions else None,
                        use_container_width=True  # 这是Streamlit 1.54.0推荐的方式
                    )

                    # 添加查看大图按钮
                    if st.button(f"🔍 查看大图 {idx + 1}", key=f"view_full_{idx}"):
                        with st.expander(f"大图预览 - 图片 {idx + 1}", expanded=True):
                            self._display_full_image(img_path)

                    st.markdown('</div>', unsafe_allow_html=True)

    def create_image_carousel(self, image_paths: List[str],
                            height: int = 400,
                            show_indicators: bool = True) -> None:
        """
        创建图片轮播组件

        Args:
            image_paths: 图片路径列表
            height: 轮播高度
            show_indicators: 是否显示指示器
        """
        if not image_paths:
            return

        # 使用HTML/CSS创建简单的轮播
        carousel_html = self._create_carousel_html(image_paths, height, show_indicators)
        st.markdown(carousel_html, unsafe_allow_html=True)

    def create_thumbnail_grid(self, image_paths: List[str],
                            grid_columns: int = 3,
                            thumbnail_size: Tuple[int, int] = (150, 150)) -> None:
        """
        创建缩略图网格

        Args:
            image_paths: 图片路径列表
            grid_columns: 网格列数
            thumbnail_size: 缩略图尺寸
        """
        if not image_paths:
            return

        # 使用CSS网格布局
        grid_html = self._create_thumbnail_grid_html(image_paths, grid_columns, thumbnail_size)
        st.markdown(grid_html, unsafe_allow_html=True)

    def display_image_with_modal(self, image_path: str,
                               thumbnail_size: Tuple[int, int] = (200, 200),
                               modal_title: str = "图片预览") -> None:
        """
        显示单张图片，支持模态框预览

        Args:
            image_path: 图片路径
            thumbnail_size: 缩略图尺寸
            modal_title: 模态框标题
        """
        if not os.path.exists(image_path):
            return

        # 创建缩略图
        thumbnail = self._create_thumbnail(image_path, thumbnail_size)
        if thumbnail is None:
            return

        # 显示缩略图，点击后弹出模态框
        img_bytes = io.BytesIO()
        thumbnail.save(img_bytes, format="PNG")

        # 使用按钮触发模态框
        col1, col2 = st.columns([3, 1])
        with col1:
            st.image(img_bytes.getvalue(),use_container_width=True)
        with col2:
            if st.button("🔍 放大", key=f"zoom_{os.path.basename(image_path)}"):
                # 显示模态框
                with st.expander(modal_title, expanded=True):
                    self._display_full_image(image_path)

    def _create_thumbnail(self, image_path: str, max_size: Tuple[int, int]) -> Optional[Image.Image]:
        """创建缩略图"""
        try:
            img = Image.open(image_path)
            img.thumbnail(max_size, Image.Resampling.LANCZOS)
            return img
        except Exception as e:
            st.error(f"创建缩略图失败: {e}")
            return None

    def _display_full_image(self, image_path: str) -> None:
        """显示完整图片"""
        try:
            img = Image.open(image_path)
            st.image(img,use_container_width=True)
        except Exception as e:
            st.error(f"无法加载图片: {e}")

    def _create_carousel_html(self, image_paths: List[str], height: int, show_indicators: bool) -> str:
        """创建轮播HTML"""
        # 将图片转换为base64
        images_base64 = []
        for img_path in image_paths:
            try:
                with open(img_path, "rb") as f:
                    img_data = f.read()
                    img_base64 = base64.b64encode(img_data).decode()
                    images_base64.append(img_base64)
            except:
                images_base64.append("")

        # 生成轮播HTML
        carousel_id = f"carousel_{hash(str(image_paths))}"

        html = f"""
        <style>
        #{carousel_id} {{
            position: relative;
            width: 100%;
            height: {height}px;
            overflow: hidden;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }}
        #{carousel_id} .carousel-slide {{
            position: absolute;
            width: 100%;
            height: 100%;
            opacity: 0;
            transition: opacity 0.5s ease;
            display: flex;
            align-items: center;
            justify-content: center;
            background: #f5f5f5;
        }}
        #{carousel_id} .carousel-slide.active {{
            opacity: 1;
        }}
        #{carousel_id} .carousel-slide img {{
            max-width: 100%;
            max-height: 100%;
            object-fit: contain;
        }}
        #{carousel_id} .carousel-indicators {{
            position: absolute;
            bottom: 10px;
            left: 0;
            right: 0;
            display: flex;
            justify-content: center;
            gap: 8px;
        }}
        #{carousel_id} .carousel-indicator {{
            width: 10px;
            height: 10px;
            border-radius: 50%;
            background: rgba(255,255,255,0.5);
            cursor: pointer;
        }}
        #{carousel_id} .carousel-indicator.active {{
            background: white;
        }}
        #{carousel_id} .carousel-nav {{
            position: absolute;
            top: 50%;
            transform: translateY(-50%);
            background: rgba(0,0,0,0.5);
            color: white;
            border: none;
            padding: 10px;
            cursor: pointer;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            display: flex;
            align-items: center;
            justify-content: center;
        }}
        #{carousel_id} .carousel-prev {{
            left: 10px;
        }}
        #{carousel_id} .carousel-next {{
            right: 10px;
        }}
        </style>
        
        <div id="{carousel_id}">
        """

        # 添加图片
        for idx, img_base64 in enumerate(images_base64):
            if img_base64:
                active_class = "active" if idx == 0 else ""
                html += f"""
                <div class="carousel-slide {active_class}" data-index="{idx}">
                    <img src="data:image/png;base64,{img_base64}" alt="图片 {idx+1}">
                </div>
                """

        # 添加导航按钮
        html += """
            <button class="carousel-nav carousel-prev" onclick="prevSlide(this)">❮</button>
            <button class="carousel-nav carousel-next" onclick="nextSlide(this)">❯</button>
        """

        # 添加指示器
        if show_indicators and len(images_base64) > 1:
            html += '<div class="carousel-indicators">'
            for idx in range(len(images_base64)):
                active_class = "active" if idx == 0 else ""
                html += f'<div class="carousel-indicator {active_class}" onclick="goToSlide(this, {idx})"></div>'
            html += '</div>'

        # 添加JavaScript
        html += """
        <script>
        function getCarousel(element) {
            return element.closest('.carousel');
        }
        
        function prevSlide(button) {
            const carousel = button.parentElement;
            const slides = carousel.querySelectorAll('.carousel-slide');
            const indicators = carousel.querySelectorAll('.carousel-indicator');
            let currentIndex = -1;
            
            slides.forEach((slide, index) => {
                if (slide.classList.contains('active')) {
                    currentIndex = index;
                }
            });
            
            if (currentIndex >= 0) {
                slides[currentIndex].classList.remove('active');
                if (indicators[currentIndex]) indicators[currentIndex].classList.remove('active');
                
                const newIndex = (currentIndex - 1 + slides.length) % slides.length;
                slides[newIndex].classList.add('active');
                if (indicators[newIndex]) indicators[newIndex].classList.add('active');
            }
        }
        
        function nextSlide(button) {
            const carousel = button.parentElement;
            const slides = carousel.querySelectorAll('.carousel-slide');
            const indicators = carousel.querySelectorAll('.carousel-indicator');
            let currentIndex = -1;
            
            slides.forEach((slide, index) => {
                if (slide.classList.contains('active')) {
                    currentIndex = index;
                }
            });
            
            if (currentIndex >= 0) {
                slides[currentIndex].classList.remove('active');
                if (indicators[currentIndex]) indicators[currentIndex].classList.remove('active');
                
                const newIndex = (currentIndex + 1) % slides.length;
                slides[newIndex].classList.add('active');
                if (indicators[newIndex]) indicators[newIndex].classList.add('active');
            }
        }
        
        function goToSlide(indicator, index) {
            const carousel = indicator.parentElement.parentElement;
            const slides = carousel.querySelectorAll('.carousel-slide');
            const indicators = carousel.querySelectorAll('.carousel-indicator');
            
            slides.forEach(slide => slide.classList.remove('active'));
            indicators.forEach(ind => ind.classList.remove('active'));
            
            slides[index].classList.add('active');
            indicators[index].classList.add('active');
        }
        
        // 自动轮播
        setInterval(() => {
            document.querySelectorAll('.carousel').forEach(carousel => {
                const nextBtn = carousel.querySelector('.carousel-next');
                if (nextBtn) nextSlide(nextBtn);
            });
        }, 5000);
        </script>
        </div>
        """

        return html

    def _create_thumbnail_grid_html(self, image_paths: List[str], grid_columns: int,
                                    thumbnail_size: Tuple[int, int]) -> str:
        """创建缩略图网格HTML - 简化版本"""
        # 将图片转换为base64缩略图
        thumbnails_base64 = []
        for img_path in image_paths:
            try:
                thumbnail = self._create_thumbnail(img_path, thumbnail_size)
                if thumbnail:
                    img_bytes = io.BytesIO()
                    thumbnail.save(img_bytes, format="PNG")
                    img_base64 = base64.b64encode(img_bytes.getvalue()).decode()
                    thumbnails_base64.append((img_base64, img_path))
            except:
                continue

        if not thumbnails_base64:
            return ""

        # 生成简单的网格HTML，不使用JavaScript
        html = f"""
        <style>
        .thumbnail-grid {{
            display: grid;
            grid-template-columns: repeat({grid_columns}, 1fr);
            gap: 10px;
            margin: 10px 0;
        }}
        .thumbnail-grid .grid-item {{
            overflow: hidden;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            aspect-ratio: 1;
        }}
        .thumbnail-grid .grid-item img {{
            width: 100%;
            height: 100%;
            object-fit: cover;
            cursor: pointer;
            transition: transform 0.3s ease;
        }}
        .thumbnail-grid .grid-item img:hover {{
            transform: scale(1.05);
        }}
        </style>

        <div class="thumbnail-grid">
        """

        for idx, (img_base64, img_path) in enumerate(thumbnails_base64):
            filename = os.path.basename(img_path)
            html += f"""
            <div class="grid-item">
                <img src="data:image/png;base64,{img_base64}" 
                     alt="{filename}"
                     title="点击查看大图">
            </div>
            """

        html += "</div>"
        return html

    def display_upload_preview(self, uploaded_files, max_previews: int = 3) -> None:
        """
        显示上传图片预览

        Args:
            uploaded_files: 上传的文件列表
            max_previews: 最大预览数量
        """
        if not uploaded_files:
            return

        st.info(f"已选择 {len(uploaded_files)} 张图片")

        # 显示预览
        preview_cols = st.columns(min(3, len(uploaded_files[:max_previews])))

        for idx, uploaded_file in enumerate(uploaded_files[:max_previews]):
            with preview_cols[idx % len(preview_cols)]:
                # 使用卡片样式显示预览
                with st.container():
                    st.markdown("""
                    <div style="border: 1px solid #ddd; border-radius: 8px; padding: 10px; margin: 5px 0;">
                    """, unsafe_allow_html=True)

                    # 显示图片
                    st.image(uploaded_file,
                            caption=f"预览 {idx+1}",use_container_width=True)
                    
                    # 显示文件信息
                    file_size = len(uploaded_file.getvalue()) / 1024  # KB
                    st.caption(f"{uploaded_file.name} ({file_size:.1f} KB)")
                    
                    st.markdown("</div>", unsafe_allow_html=True)
        
        if len(uploaded_files) > max_previews:
            st.caption(f"... 还有 {len(uploaded_files) - max_previews} 张图片未显示")


    def display_simple_image_grid(self, image_paths: List[str],
                                  columns: int = 3,
                                  thumbnail_size: Tuple[int, int] = (150, 150)) -> None:
        """
        使用Streamlit原生方式显示图片网格

        Args:
            image_paths: 图片路径列表
            columns: 列数
            thumbnail_size: 缩略图尺寸
        """
        if not image_paths:
            return

        # 创建列
        cols = st.columns(columns)

        for idx, img_path in enumerate(image_paths):
            if not os.path.exists(img_path):
                continue

            with cols[idx % columns]:
                self._display_full_image(img_path)
                # # 创建缩略图
                # thumbnail = self._create_thumbnail(img_path, thumbnail_size)
                # if thumbnail:
                #     img_bytes = io.BytesIO()
                #     thumbnail.save(img_bytes, format="PNG")
                #
                #     # 显示图片，点击可以查看大图
                #     if st.image(img_bytes.getvalue(), use_container_width=True):
                #         # 使用expander查看大图
                #         with st.expander(f"查看大图 {idx + 1}", expanded=False):
                #             self._display_full_image(img_path)