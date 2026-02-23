#!/usr/bin/env python3
"""
Scribd 文档下载器 - 桌面应用 UI
使用 CustomTkinter 创建美观的界面
"""

import os
import sys
import threading
import queue
import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path
from typing import Optional

import customtkinter as ctk


# 消息队列用于线程安全的 UI 更新
class MessageQueue:
    def __init__(self):
        self.queue = queue.Queue()

    def put(self, msg_type, data):
        self.queue.put((msg_type, data))

    def get(self):
        try:
            return self.queue.get_nowait()
        except queue.Empty:
            return None


class ScribdDownloaderUI(ctk.CTk):
    def __init__(self):
        super().__init__()

        # 设置主题
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        # 窗口设置
        self.title("📚 Scribd 文档下载器")
        self.geometry("750x650")
        self.minsize(650, 550)

        # 变量
        self.url_var = ctk.StringVar()
        self.output_path_var = ctk.StringVar()
        self.is_downloading = False
        self.msg_queue = MessageQueue()

        # 创建界面
        self._create_ui()

        # 启动消息处理循环
        self._process_messages()

    def _create_ui(self):
        """创建用户界面"""
        # 主容器
        main_container = ctk.CTkFrame(self, corner_radius=15)
        main_container.pack(fill="both", expand=True, padx=25, pady=25)

        # 标题区域
        header_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        header_frame.pack(fill="x", pady=(20, 10))

        title_label = ctk.CTkLabel(
            header_frame,
            text="📚 Scribd 文档下载器",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title_label.pack()

        subtitle_label = ctk.CTkLabel(
            header_frame,
            text="下载完整文档并保存为 PDF • 支持图片页和文字页",
            font=ctk.CTkFont(size=14),
            text_color="#9ca3af"
        )
        subtitle_label.pack(pady=(5, 0))

        # 分隔线
        separator = ctk.CTkFrame(main_container, height=2, fg_color="#374151")
        separator.pack(fill="x", pady=20, padx=20)

        # URL 输入区域
        url_frame = ctk.CTkFrame(main_container, corner_radius=12)
        url_frame.pack(fill="x", padx=20, pady=(0, 15))

        url_label = ctk.CTkLabel(
            url_frame,
            text="📎  Scribd 文档链接",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        url_label.pack(anchor="w", padx=18, pady=(18, 8))

        url_entry = ctk.CTkEntry(
            url_frame,
            textvariable=self.url_var,
            placeholder_text="粘贴 Scribd 文档链接，例如：https://www.scribd.com/document/xxxxxx",
            font=ctk.CTkFont(size=13),
            height=45,
            corner_radius=10
        )
        url_entry.pack(fill="x", padx=18, pady=(0, 18))

        # 输出路径区域
        path_frame = ctk.CTkFrame(main_container, corner_radius=12)
        path_frame.pack(fill="x", padx=20, pady=(0, 15))

        path_label = ctk.CTkLabel(
            path_frame,
            text="📁  保存位置",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        path_label.pack(anchor="w", padx=18, pady=(18, 8))

        path_container = ctk.CTkFrame(path_frame, fg_color="transparent")
        path_container.pack(fill="x", padx=18, pady=(0, 18))

        path_entry = ctk.CTkEntry(
            path_container,
            textvariable=self.output_path_var,
            placeholder_text="选择 PDF 保存位置...",
            font=ctk.CTkFont(size=13),
            height=45,
            corner_radius=10
        )
        path_entry.pack(side="left", fill="x", expand=True)

        browse_button = ctk.CTkButton(
            path_container,
            text="📂  浏览...",
            width=100,
            height=45,
            command=self._browse_output_path,
            corner_radius=10,
            font=ctk.CTkFont(size=13)
        )
        browse_button.pack(side="left", padx=(12, 0))

        # 默认输出路径
        self.output_path_var.set(str(Path.home() / "Downloads"))

        # 下载按钮
        button_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        button_frame.pack(fill="x", padx=20, pady=(10, 15))

        self.download_button = ctk.CTkButton(
            button_frame,
            text="🚀  开始下载",
            font=ctk.CTkFont(size=17, weight="bold"),
            height=55,
            command=self._start_download,
            corner_radius=12
        )
        self.download_button.pack(fill="x")

        # 进度区域
        progress_frame = ctk.CTkFrame(main_container, corner_radius=12)
        progress_frame.pack(fill="x", padx=20, pady=(0, 15))

        # 状态标签
        self.status_label = ctk.CTkLabel(
            progress_frame,
            text="准备就绪",
            font=ctk.CTkFont(size=13),
            text_color="#9ca3af"
        )
        self.status_label.pack(pady=(18, 10))

        # 进度条
        self.progress_bar = ctk.CTkProgressBar(progress_frame, height=12)
        self.progress_bar.pack(fill="x", padx=20, pady=(0, 18))
        self.progress_bar.set(0)

        # 详细日志区域
        log_frame = ctk.CTkFrame(main_container, corner_radius=12)
        log_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        log_label = ctk.CTkLabel(
            log_frame,
            text="📋  详细日志",
            font=ctk.CTkFont(size=13, weight="bold")
        )
        log_label.pack(anchor="w", padx=18, pady=(12, 8))

        self.log_text = ctk.CTkTextbox(
            log_frame,
            height=120,
            font=ctk.CTkFont(size=12),
            corner_radius=8
        )
        self.log_text.pack(fill="both", expand=True, padx=18, pady=(0, 18))
        self.log_text.insert("0.0", "等待下载...\n")
        self.log_text.configure(state="disabled")

    def _log(self, message: str):
        """添加日志消息"""
        self.log_text.configure(state="normal")
        self.log_text.insert("end", message + "\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    def _browse_output_path(self):
        """浏览选择输出路径"""
        path = filedialog.askdirectory(
            title="选择 PDF 保存位置",
            initialdir=self.output_path_var.get()
        )
        if path:
            self.output_path_var.set(path)

    def _update_status(self, text: str, color: str = "#9ca3af"):
        """更新状态文本（线程安全）"""
        self.msg_queue.put("status", (text, color))

    def _update_progress(self, value: float):
        """更新进度条（线程安全）"""
        self.msg_queue.put("progress", value)

    def _log_safe(self, message: str):
        """添加日志（线程安全）"""
        self.msg_queue.put("log", message)

    def _process_messages(self):
        """处理消息队列中的 UI 更新"""
        while True:
            msg = self.msg_queue.get()
            if msg is None:
                break
            msg_type, data = msg
            if msg_type == "status":
                text, color = data
                self.status_label.configure(text=text, text_color=color)
            elif msg_type == "progress":
                self.progress_bar.set(data)
            elif msg_type == "log":
                self._log(data)

        # 继续处理
        self.after(50, self._process_messages)

    def _start_download(self):
        """开始下载"""
        if self.is_downloading:
            return

        url = self.url_var.get().strip()
        output_dir = self.output_path_var.get().strip()

        if not url:
            messagebox.showwarning("提示", "请输入 Scribd 文档链接！")
            return

        if not output_dir or not os.path.isdir(output_dir):
            messagebox.showwarning("提示", "请选择有效的保存位置！")
            return

        # 清空日志
        self.log_text.configure(state="normal")
        self.log_text.delete("0.0", "end")
        self.log_text.configure(state="disabled")

        # 在后台线程中运行下载
        self.is_downloading = True
        self.download_button.configure(state="disabled", text="⏳  下载中...")
        self._update_status("正在初始化...", "white")
        self._update_progress(0)

        thread = threading.Thread(
            target=self._download_thread,
            args=(url, output_dir)
        )
        thread.daemon = True
        thread.start()

    def _download_thread(self, url: str, output_dir: str):
        """下载线程"""
        try:
            import re
            import time
            import tempfile
            import shutil

            from selenium import webdriver
            from selenium.webdriver.chrome.service import Service
            from selenium.webdriver.chrome.options import Options
            from webdriver_manager.chrome import ChromeDriverManager
            from selenium.webdriver.common.by import By
            from PIL import Image

            self._log_safe("🚀 开始下载...")
            self._update_status("正在启动浏览器...", "white")
            self._update_progress(0.03)

            # 初始化浏览器
            chrome_options = Options()
            chrome_options.add_argument("--headless=new")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--window-size=1920,4000")
            chrome_options.add_argument(
                "user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            )

            service = Service(ChromeDriverManager().install())
            driver = webdriver.Chrome(service=service, options=chrome_options)

            try:
                self._log_safe("🌐 正在访问页面...")
                self._update_status("正在访问页面...", "white")
                self._update_progress(0.08)
                driver.get(url)

                self._log_safe("⏳ 等待页面加载...")
                self._update_status("等待页面加载...", "white")
                self._update_progress(0.12)
                time.sleep(5)

                self._log_safe("🧹 隐藏广告元素...")
                # 隐藏所有广告和悬浮元素
                driver.execute_script("""
                    // 隐藏常见的广告元素
                    var selectors = [
                        '[class*="ad"]',
                        '[id*="ad"]',
                        '[class*="banner"]',
                        '[id*="banner"]',
                        '[class*="promo"]',
                        '[id*="promo"]',
                        '.get_app_modal',
                        '.ad-container',
                        '.advertisement',
                        '#ad-container',
                        '.sticky',
                        '.fixed',
                        '[class*="sticky"]',
                        '[class*="fixed"]',
                        'iframe',
                        '.subscribe_modal',
                        '.subscribe-modal',
                        '[class*="subscribe"]',
                        '[class*="newsletter"]',
                        '[class*="popup"]',
                        '[class*="modal"]'
                    ];
                    selectors.forEach(function(selector) {
                        try {
                            var elements = document.querySelectorAll(selector);
                            elements.forEach(function(el) {
                                el.style.display = 'none';
                                el.style.visibility = 'hidden';
                                el.style.opacity = '0';
                                el.style.zIndex = '-1';
                            });
                        } catch(e) {}
                    });

                    // 移除悬浮元素
                    var allElements = document.querySelectorAll('*');
                    allElements.forEach(function(el) {
                        try {
                            var style = window.getComputedStyle(el);
                            if (style.position === 'fixed' || style.position === 'sticky') {
                                if (el.offsetHeight > 100 || el.offsetWidth > 200) {
                                    el.style.display = 'none';
                                }
                            }
                        } catch(e) {}
                    });

                    // 额外隐藏 Scribd 特定的元素
                    var scribdSelectors = [
                        '.between_page_portal_root',
                        '#signin_modal',
                        '.page_promo',
                        '.upsell_wrapper',
                        '.upgrade_button',
                        '.download_button'
                    ];
                    scribdSelectors.forEach(function(selector) {
                        try {
                            var elements = document.querySelectorAll(selector);
                            elements.forEach(function(el) {
                                el.style.display = 'none';
                            });
                        } catch(e) {}
                    });

                    return '广告已隐藏';
                """)

                self._log_safe("📜 正在滚动加载所有页面...")
                self._update_status("正在滚动加载所有页面...", "white")
                self._update_progress(0.15)

                # 滚动加载所有页面
                last_page_count = 0
                no_change_count = 0

                for round_num in range(50):
                    for _ in range(15):
                        driver.execute_script("window.scrollBy(0, 800);")
                        time.sleep(0.1)
                    time.sleep(0.3)

                    pages = driver.find_elements(By.CSS_SELECTOR, ".outer_page")
                    current_count = len(pages)

                    if current_count > last_page_count:
                        last_page_count = current_count
                        no_change_count = 0
                        self._log_safe(f"   ✓ 已加载 {current_count} 页")
                        self._update_status(f"已加载 {current_count} 页...", "white")
                    else:
                        no_change_count += 1
                        if no_change_count >= 5:
                            break

                    progress = 0.15 + (round_num / 50) * 0.15
                    self._update_progress(progress)

                driver.execute_script("window.scrollTo(0, 0);")
                time.sleep(1)

                # 获取标题
                title = driver.title
                title = title.replace(" | Scribd", "").strip()
                safe_title = re.sub(r'[<>:"/\\|?*]', '_', title).strip() or "document"
                output_path = os.path.join(output_dir, f"{safe_title}.pdf")

                # 获取所有页面
                pages = driver.find_elements(By.CSS_SELECTOR, ".outer_page")

                if len(pages) == 0:
                    raise Exception("未找到任何页面对象")

                self._log_safe(f"📄 共 {len(pages)} 页，准备截图...")
                self._update_status(f"共 {len(pages)} 页，准备截图...", "white")
                self._update_progress(0.3)

                # 创建临时目录
                temp_dir = tempfile.mkdtemp(prefix="scribd_download_")

                # 截图
                image_paths = []
                total_pages = len(pages)

                self._log_safe("🖼️  开始逐页截图...")

                for i, page in enumerate(pages):
                    # 每次截图前确保隐藏广告
                    driver.execute_script("""
                        var selectors = [
                            '[class*="ad"]', '[id*="ad"]',
                            '[class*="banner"]', '[id*="banner"]',
                            '[class*="promo"]', '[id*="promo"]',
                            '.get_app_modal', '.ad-container', '.advertisement',
                            '.sticky', '.fixed', '[class*="sticky"]', '[class*="fixed"]',
                            'iframe', '.subscribe_modal', '[class*="subscribe"]',
                            '[class*="popup"]', '[class*="modal"]',
                            '.between_page_portal_root', '#signin_modal',
                            '.page_promo', '.upsell_wrapper'
                        ];
                        selectors.forEach(function(selector) {
                            try {
                                var elements = document.querySelectorAll(selector);
                                elements.forEach(function(el) {
                                    el.style.display = 'none';
                                    el.style.visibility = 'hidden';
                                });
                            } catch(e) {}
                        });
                    """)

                    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", page)
                    time.sleep(0.2)

                    image_path = os.path.join(temp_dir, f"page_{i+1:04d}.png")
                    page.screenshot(image_path)
                    image_paths.append(image_path)

                    progress = 0.3 + (i / total_pages) * 0.55
                    self._update_progress(progress)
                    self._update_status(f"正在截图: {i+1}/{total_pages}", "white")

                    if (i + 1) % 20 == 0:
                        self._log_safe(f"   ✓ 已完成 {i+1}/{total_pages} 页")

                self._log_safe("✅ 截图完成！")
                self._update_status("正在生成 PDF...", "white")
                self._update_progress(0.9)

                # 合并为 PDF
                self._log_safe("📑  正在合并为 PDF...")
                images = []
                for path in image_paths:
                    img = Image.open(path)
                    if img.mode == "RGBA":
                        img = img.convert("RGB")
                    images.append(img)

                if images:
                    images[0].save(
                        output_path,
                        save_all=True,
                        append_images=images[1:],
                        resolution=100.0
                    )

                for img in images:
                    img.close()

                # 清理临时文件
                shutil.rmtree(temp_dir, ignore_errors=True)

                self._update_progress(1.0)
                self._update_status(f"✅ 下载完成！", "#4ade80")
                self._log_safe(f"🎉 下载完成！")
                self._log_safe(f"📄 PDF 已保存到: {output_path}")

                # 完成后的回调
                self.after(0, lambda: self._on_download_complete(output_path))

            finally:
                driver.quit()

        except Exception as e:
            self._update_status(f"❌ 下载失败: {str(e)[:40]}", "#f87171")
            self._log_safe(f"❌ 错误: {str(e)}")
            self.after(0, lambda: messagebox.showerror("错误", f"下载失败:\n{str(e)}"))
        finally:
            self.is_downloading = False
            self.after(0, lambda: self.download_button.configure(state="normal", text="🚀  开始下载"))

    def _on_download_complete(self, output_path: str):
        """下载完成回调"""
        result = messagebox.askyesno(
            "🎉 下载完成",
            f"PDF 已成功保存到:\n{output_path}\n\n是否打开文件所在位置？"
        )
        if result:
            # 打开文件夹
            if sys.platform == "darwin":
                os.system(f"open -R '{output_path}'")
            elif sys.platform == "win32":
                os.startfile(os.path.dirname(output_path))
            else:
                os.system(f"xdg-open '{os.path.dirname(output_path)}'")


def main():
    app = ScribdDownloaderUI()
    app.mainloop()


if __name__ == "__main__":
    main()
