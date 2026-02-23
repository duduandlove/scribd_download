#!/usr/bin/env python3
"""
Scribd 文档下载器
使用 Selenium 浏览器自动化下载 Scribd 文档并保存为 PDF
通过对每个页面元素截图来获取完整的 262 页
"""

import os
import sys
import time
import re
import argparse
from typing import Optional, List
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from PIL import Image
from tqdm import tqdm


class ScribdDownloader:
    def __init__(self, headless: bool = True, output_dir: str = "."):
        self.headless = headless
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.driver = None

    def __enter__(self):
        self._init_driver()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.driver:
            self.driver.quit()

    def _init_driver(self):
        """初始化 Chrome 浏览器"""
        chrome_options = Options()
        if self.headless:
            chrome_options.add_argument("--headless=new")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--window-size=1920,4000")
        chrome_options.add_argument(
            "user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )

        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)

    def sanitize_filename(self, title: str) -> str:
        """清理文件名中的非法字符"""
        title = re.sub(r'[<>:"/\\|?*]', '_', title)
        title = title.strip()
        return title or "document"

    def scroll_to_load_all_pages(self):
        """滚动页面以加载所有 262 个页面元素"""
        print("正在滚动页面加载所有内容...")

        last_page_count = 0
        no_change_count = 0

        for round_num in range(50):
            # 滚动
            for _ in range(15):
                self.driver.execute_script("window.scrollBy(0, 800);")
                time.sleep(0.1)

            time.sleep(0.3)

            # 检查当前页面数量
            pages = self.driver.find_elements(By.CSS_SELECTOR, ".outer_page")
            current_count = len(pages)

            if current_count > last_page_count:
                print(f"  回合 {round_num + 1}: 已加载 {current_count} 页")
                last_page_count = current_count
                no_change_count = 0
            else:
                no_change_count += 1
                if no_change_count >= 5:
                    print("  页面数量不再增加，停止滚动")
                    break

        # 滚动回顶部
        self.driver.execute_script("window.scrollTo(0, 0);")
        time.sleep(1)

        return last_page_count

    def download(self, url: str, output_path: Optional[str] = None) -> str:
        """
        下载 Scribd 文档

        Args:
            url: Scribd 文档 URL
            output_path: 输出 PDF 文件路径（可选）

        Returns:
            保存的 PDF 文件路径
        """
        print(f"正在访问: {url}")
        self.driver.get(url)

        # 等待页面加载
        print("等待页面加载...")
        time.sleep(5)

        # 滚动加载所有页面
        total_pages = self.scroll_to_load_all_pages()

        # 获取文档标题
        title = self.driver.title
        title = title.replace(" | Scribd", "").strip()
        safe_title = self.sanitize_filename(title)

        if output_path is None:
            output_path = str(self.output_dir / f"{safe_title}.pdf")

        print(f"\n文档标题: {title}")
        print(f"总页数: {total_pages}")
        print(f"输出路径: {output_path}")

        # 获取所有页面对象
        pages = self.driver.find_elements(By.CSS_SELECTOR, ".outer_page")
        print(f"\n找到 {len(pages)} 个页面对象")

        if len(pages) == 0:
            raise Exception("未找到任何页面对象")

        # 创建临时目录
        temp_dir = self.output_dir / f"temp_{safe_title}"
        temp_dir.mkdir(exist_ok=True)

        # 对每个页面进行截图
        print("\n正在对页面进行截图...")
        image_paths = []

        for i, page in enumerate(tqdm(pages, desc="截图进度")):
            # 滚动到该页面可见
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", page)
            time.sleep(0.2)

            # 截图
            image_path = temp_dir / f"page_{i+1:04d}.png"
            page.screenshot(str(image_path))
            image_paths.append(str(image_path))

        print(f"\n成功截图 {len(image_paths)} 页")

        # 合并为 PDF
        print("正在生成 PDF...")
        self._images_to_pdf(image_paths, output_path)

        # 清理临时文件
        print("清理临时文件...")
        import shutil
        shutil.rmtree(temp_dir, ignore_errors=True)

        return output_path

    def _images_to_pdf(self, image_paths: List[str], output_path: str):
        """使用 Pillow 将图片合并为 PDF"""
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


def main():
    parser = argparse.ArgumentParser(
        description="Scribd 文档下载器 - 将 Scribd 文档保存为 PDF"
    )
    parser.add_argument("url", help="Scribd 文档 URL")
    parser.add_argument("-o", "--output", help="输出 PDF 文件路径")
    parser.add_argument("--no-headless", action="store_true", help="显示浏览器窗口（用于调试）")
    parser.add_argument("--output-dir", default=".", help="输出目录（默认: 当前目录）")

    args = parser.parse_args()

    url = args.url
    if not url.startswith("http"):
        url = "https://" + url

    try:
        with ScribdDownloader(
            headless=not args.no_headless,
            output_dir=args.output_dir
        ) as downloader:
            pdf_path = downloader.download(url, args.output)
            print(f"\n✅ 下载完成!")
            print(f"📄 PDF 已保存到: {pdf_path}")
    except KeyboardInterrupt:
        print("\n\n⏹️  已取消下载")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 下载失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
