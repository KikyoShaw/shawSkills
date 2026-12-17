# 已调整示例路径、输出文本与资源清理。
from pathlib import Path
import tempfile
from playwright.sync_api import sync_playwright

# 示例：列举页面中的按钮、链接和输入控件；请替换下方的页面 URL。

screenshot_path = Path(tempfile.gettempdir()) / 'page_discovery.png'

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    try:
        page = browser.new_page()

        # 打开目标页面并等待网络空闲
        page.goto('http://localhost:5173')  # 替换为待测试页面的 URL
        page.wait_for_load_state('networkidle')

        # 列出全部按钮；隐藏按钮只显示标记
        buttons = page.locator('button').all()
        print(f"找到 {len(buttons)} 个按钮：")
        for i, button in enumerate(buttons):
            text = button.inner_text() if button.is_visible() else "[隐藏]"
            print(f"  [{i}] {text}")

        # 统计链接，仅展示前 5 个
        links = page.locator('a[href]').all()
        print(f"\n找到 {len(links)} 个链接：")
        for link in links[:5]:
            text = link.inner_text().strip()
            href = link.get_attribute('href')
            print(f"  - {text} -> {href}")

        # 列出输入控件，优先显示 name，其次显示 id
        inputs = page.locator('input, textarea, select').all()
        print(f"\n找到 {len(inputs)} 个输入控件：")
        for input_elem in inputs:
            name = input_elem.get_attribute('name') or input_elem.get_attribute('id') or "[未命名]"
            input_type = input_elem.get_attribute('type') or 'text'
            print(f"  - {name} ({input_type})")

        # 将整页截图写入系统临时目录，覆盖同名文件
        page.screenshot(path=str(screenshot_path), full_page=True)
        print(f"\n截图已保存至：{screenshot_path}")
    finally:
        browser.close()
