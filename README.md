# Scribd 文档下载器

使用 Selenium 浏览器自动化下载 Scribd 文档并保存为 PDF 文件。

## ✨ 功能特点

- 🖥️ **美观的桌面 UI 界面** - 使用 CustomTkinter 打造的现代深色主题界面
- 📚 **完整下载所有页面** - 支持图片页和文字页，完整下载Scribd整页PDF
- 🔒 **绕过反爬保护** - 使用真实浏览器自动化
- 📄 **高质量 PDF 输出** - 逐页截图后合并
- 🖱️ **简单易用** - 图形化界面，无需命令行

---

## 🚀 快速开始

### 方法一：使用图形界面（推荐）

```bash
# 安装依赖
pip3 install -r requirements.txt

# 启动图形界面
python3 run_gui.py

# 或者直接运行
python3 app.py
```

### 方法二：使用命令行

```bash
# 基本用法
python3 scribd_downloader.py https://www.scribd.com/document/912767343

# 指定输出位置
python3 scribd_downloader.py https://www.scribd.com/document/912767343 --output-dir ~/Downloads
```

---

## 📦 安装

### 1. 克隆或下载本项目

```bash
git clone https://github.com/duduandlove/scribd_download.git
cd scribd_download
```

### 2. 安装 Python 依赖

```bash
pip3 install -r requirements.txt
```

### 3. 安装 Chrome 浏览器

确保你的电脑上已安装 **Google Chrome** 浏览器。

---

## 🖥️ 图形界面使用指南

1. **启动应用**
   ```bash
   python3 run_gui.py
   ```

2. **输入 Scribd 链接**
   - 在第一个输入框中粘贴文档链接
   - 例如：`https://www.scribd.com/document/912767343`

3. **选择保存位置**
   - 点击「浏览...」选择 PDF 保存位置
   - 默认保存到「下载」文件夹

4. **开始下载**
   - 点击「🚀 开始下载」按钮
   - 观察进度条和状态信息

5. **完成**
   - 下载完成后会询问是否打开文件所在位置

---

## ⌨️ 命令行参数

| 参数 | 说明 |
|------|------|
| `url` | Scribd 文档 URL（必填） |
| `-o, --output` | 输出 PDF 文件路径（可选） |
| `--output-dir` | 输出目录（默认: 当前目录） |
| `--no-headless` | 显示浏览器窗口（用于调试） |

### 命令行示例

```bash
# 下载文档，文件名自动提取
python3 scribd_downloader.py https://www.scribd.com/document/912767343

# 指定输出文件名
python3 scribd_downloader.py https://www.scribd.com/document/912767343 -o my_document.pdf

# 指定输出目录
python3 scribd_downloader.py https://www.scribd.com/document/912767343 --output-dir ./downloads
```

---

## 🔧 工作原理

1. **启动 Chrome 浏览器** - 使用 Selenium + headless 模式
2. **访问文档页面** - 等待内容加载完成
3. **滚动加载所有页面** - 逐页滚动触发内容加载
4. **逐页截图** - 对每个 `.outer_page` 元素截图
5. **合并为 PDF** - 使用 Pillow 将所有截图合并

---

## ⚠️ 注意事项

- 本工具仅供学习和研究使用
- 请尊重 Scribd 的服务条款和版权规定
- 不要下载受版权保护的内容用于商业用途
- 不要频繁下载以免对服务器造成压力

---

## 🛠️ 技术栈

- **Python 3.8+** - 编程语言
- **CustomTkinter** - 现代化 GUI 框架
- **Selenium** - 浏览器自动化
- **Pillow** - 图像处理
- **Chrome/Chromium** - 页面渲染
- **webdriver-manager** - ChromeDriver 自动管理

---

## ❓ 故障排除

### Chrome 浏览器相关错误

确保已安装最新版的 **Google Chrome** 浏览器。

### 界面无法启动

确保已安装 `customtkinter`：
```bash
pip3 install customtkinter
```

### 网络超时

如果页面加载较慢，可以尝试：
1. 检查网络连接
2. 使用命令行时添加 `--no-headless` 参数观察实际加载情况

---

## 📄 许可证

本项目仅供学习使用。
