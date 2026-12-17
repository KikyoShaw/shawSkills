# 已调整示例路径、日志编码与资源清理。
from pathlib import Path
import tempfile
from playwright.sync_api import sync_playwright

# 示例：采集浏览器控制台日志；请按目标页面调整 URL 和下方的定位器。

url = 'http://localhost:5173'  # 替换为待测试页面的 URL
log_path = Path(tempfile.gettempdir()) / 'console.log'

console_logs = []

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    try:
        page = browser.new_page(viewport={'width': 1920, 'height': 1080})

        # 监听 console 事件，记录消息类型与内容
        def handle_console_message(msg):
            console_logs.append(f"[{msg.type}] {msg.text}")
            print(f"控制台：[{msg.type}] {msg.text}")

        page.on("console", handle_console_message)

        # 打开页面并等待网络空闲
        page.goto(url)
        page.wait_for_load_state('networkidle')

        # 点击示例中的 Dashboard，触发页面控制台消息
        page.click('text=Dashboard')
        page.wait_for_timeout(1000)
    finally:
        browser.close()

# 正常完成后写入系统临时目录，覆盖同名日志；页面操作失败时不会写入
with open(log_path, 'w', encoding='utf-8') as f:
    f.write('\n'.join(console_logs))

print(f"\n已采集 {len(console_logs)} 条控制台消息")
print(f"日志已保存至：{log_path}")
