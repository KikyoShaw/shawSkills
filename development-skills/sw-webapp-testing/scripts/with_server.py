#!/usr/bin/env python3
# 已调整使用说明与提示文本。
"""
依次启动服务，等待端口可连接，执行命令，最后尝试清理已启动进程。

就绪仅表示 localhost TCP 连接成功，不检查 HTTP、页面或监听进程的归属。
服务输出接入管道但不读取或保存，输出过多可能阻塞。
只终止直接启动的进程，不保证清理其后代；清理异常可能中断后续清理。
服务命令交给平台默认 shell，主命令直接执行；下方续行示例采用 POSIX 写法。

用法：
    # 单个服务
    python scripts/with_server.py --server "npm run dev" --port 5173 -- python automation.py
    python scripts/with_server.py --server "npm start" --port 3000 -- python test.py

    # 多个服务；其他 shell 请合并为一行或使用对应的续行符
    python scripts/with_server.py \
      --server "cd backend && python server.py" --port 3000 \
      --server "cd frontend && npm run dev" --port 5173 \
      -- python test.py
"""

import subprocess
import socket
import time
import sys
import argparse

def is_server_ready(port, timeout=30):
    """轮询 localhost 端口，连接成功返回 True，超时返回 False。"""
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            with socket.create_connection(('localhost', port), timeout=1):
                return True
        except (socket.error, ConnectionRefusedError):
            time.sleep(0.5)
    return False


def main():
    parser = argparse.ArgumentParser(description='依次启动服务，端口可连接后执行命令')
    parser.add_argument('--server', action='append', dest='servers', required=True, help='服务命令，可重复指定')
    parser.add_argument('--port', action='append', dest='ports', type=int, required=True, help='服务端口，按顺序配对，数量须与 --server 相同')
    parser.add_argument('--timeout', type=int, default=30, help='每个服务的端口等待秒数，默认 30')
    parser.add_argument('command', nargs=argparse.REMAINDER, help='服务就绪后执行的命令，建议放在 -- 之后')

    args = parser.parse_args()

    # 移除命令开头可选的 -- 分隔符
    if args.command and args.command[0] == '--':
        args.command = args.command[1:]

    if not args.command:
        print("错误：未指定要执行的命令")
        sys.exit(1)

    # 按出现顺序配对服务命令和端口
    if len(args.servers) != len(args.ports):
        print("错误：--server 与 --port 的数量必须相同")
        sys.exit(1)

    servers = []
    for cmd, port in zip(args.servers, args.ports):
        servers.append({'cmd': cmd, 'port': port})

    server_processes = []

    try:
        # 逐个启动服务，并等待各自端口可连接
        for i, server in enumerate(servers):
            print(f"正在启动服务 {i+1}/{len(servers)}：{server['cmd']}")

            # shell=True 支持 cd 和 &&；服务输出接入管道但不会被读取
            process = subprocess.Popen(
                server['cmd'],
                shell=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            server_processes.append(process)

            # 当前服务端口可连接后，才继续启动下一个服务
            print(f"正在等待端口 {server['port']} 可连接……")
            if not is_server_ready(server['port'], timeout=args.timeout):
                raise RuntimeError(f"等待 {args.timeout} 秒后，端口 {server['port']} 仍不可连接")

            print(f"端口 {server['port']} 已可连接")

        print(f"\n全部 {len(servers)} 个服务端口已可连接")

        # 直接执行主命令，继承标准输出和标准错误，并返回其退出码
        print(f"正在执行：{' '.join(args.command)}\n")
        result = subprocess.run(args.command)
        sys.exit(result.returncode)

    finally:
        # 尝试清理已启动的直接子进程；不保证终止其后代进程
        print(f"\n正在停止 {len(server_processes)} 个服务进程……")
        for i, process in enumerate(server_processes):
            try:
                process.terminate()
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
            print(f"服务进程 {i+1} 已停止")
        print("全部服务进程已停止")


if __name__ == '__main__':
    main()
