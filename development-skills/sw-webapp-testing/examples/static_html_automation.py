# 已调整文件 URL、截图路径与资源清理。
from playwright.sync_api import sync_playwright
from pathlib import Path
import tempfile

# 示例：通过 file:// URL 操作本地 HTML；请替换文件路径，并按页面调整定位器。

# 相对路径以执行时的工作目录为基准，请改为实际 HTML 文件
html_file_path = Path('path/to/your/file.html').resolve()
file_url = html_file_path.as_uri()
output_dir = Path(tempfile.gettempdir())

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    try:
        page = browser.new_page(viewport={'width': 1920, 'height': 1080})

        # 打开本地 HTML 文件
        page.goto(file_url)

        # 保存操作前的整页截图；临时目录中的同名文件会被覆盖
        page.screenshot(path=str(output_dir / 'static_page.png'), full_page=True)

        # 点击示例按钮，填写姓名和邮箱
        page.click('text=Click Me')
        page.fill('#name', 'John Doe')
        page.fill('#email', 'john@example.com')

        # 提交表单并等待 500 毫秒
        page.click('button[type="submit"]')
        page.wait_for_timeout(500)

        # 保存提交后的整页截图
        page.screenshot(path=str(output_dir / 'after_submit.png'), full_page=True)
    finally:
        browser.close()

print(f"静态 HTML 操作已完成。截图：{output_dir / 'static_page.png'}、{output_dir / 'after_submit.png'}")
