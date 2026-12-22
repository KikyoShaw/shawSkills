---
name: sw-network-analysis
description: >-
  当用户要求使用 Wireshark/tshark 捕获、过滤或分析网络流量，读取 PCAP/PCAPNG，重构 TCP/UDP/HTTP/TLS 流，排查 DNS/TCP/HTTP 性能问题，
  或进行授权的网络安全调查时使用。保留协议分析、统计图表、重传/零窗口/RST、ARP/DNS、端口扫描、可疑流量和 C2 模式分析能力。
  默认优先分析已有抓包，实时抓包需要明确授权和限定范围；不自动扫描、爆破、攻击、外发 PCAP 或执行破坏性网络操作。
---

# Wireshark 网络流量分析

使用 Wireshark 或 tshark 分析实时捕获和 PCAP/PCAPNG 文件。它覆盖网络故障排查、性能分析、协议学习和授权安全调查；不把单个网络现象直接写成根因或攻击结论。

## 适用请求

```text
/sw-network-analysis 分析这份 PCAP 的 DNS、TCP 重传和连接失败。
/sw-network-analysis 捕获指定主机和端口的流量，先给出过滤范围和敏感数据风险。
/sw-network-analysis 重构这个 TCP/HTTP 流，查找请求和响应之间的异常。
/sw-network-analysis 调查授权网络中的可疑 DNS、端口扫描或周期性 C2 流量。
```

## 输入和授权

输入可以是：

- 已有 `.pcap` 或 `.pcapng`；
- 用户明确授权的网卡实时捕获；
- 过滤条件、目标主机/网段、端口、协议和时间范围；
- 相关日志、应用错误、版本、部署或故障时间线。

开始前确认网络/设备所有权或调查授权、抓包范围、时间窗、网卡、目标主机/端口和输出位置。实时捕获通常需要管理员/root 权限；加载已有 PCAP 不一定需要管理员权限。

默认优先读取已有 PCAP。没有过滤范围时不默认抓整张网卡；对长时间或高速网络捕获，先设置 host/port/net、文件大小/时间轮转和保存位置。PCAP 可能包含密码、Cookie、Token、请求参数、用户数据、内部地址和业务内容，按敏感证据处理，不自动外发。

## 核心工作流

### 1. 捕获或打开

- 启动 Wireshark，选择实际网卡后开始/停止捕获；
- 使用 `Ctrl+E` 切换、`Ctrl+R` 重启、`Ctrl+O` 打开 PCAP、`Ctrl+S` 保存；
- 长时间捕获定期保存，并记录网卡、过滤器、时区和采集时间；
- 捕获过滤器限制采集范围，显示过滤器只改变分析视图，不删除原始数据。

常见 capture filter：

```text
host 192.168.1.100
port 80
net 192.168.1.0/24
not arp
host 192.168.1.100 and port 443
```

### 2. 过滤和定位

常见 display filter：

```text
ip.addr == 192.168.1.1
ip.src == 192.168.1.1
ip.dst == 192.168.1.1
tcp.port == 80
udp.port == 53
tcp.dstport == 443

http
https or ssl or tls
dns
ftp
ssh
icmp
arp
dhcp
smb or smb2

tcp.flags.syn == 1
tcp.flags.reset == 1
tcp.analysis.retransmission
tcp.analysis.duplicate_ack
tcp.analysis.zero_window
tcp.analysis.flags
dns.flags.rcode != 0

frame contains "password"
http.request.uri contains "login"
tcp contains "GET"
```

逻辑组合：

```text
ip.addr == 192.168.1.1 && tcp.port == 80
dns || http
!(arp || icmp)
(ip.src == 192.168.1.1 || ip.src == 192.168.1.2) && tcp.port == 443
```

### 3. 重构流

对目标包使用 **Follow → TCP/UDP/HTTP/TLS Stream**，检查完整会话的方向、请求/响应、时间、长度和内容。TLS 内部内容只有在拥有合法会话密钥并按授权配置解密时才能查看；没有密钥时只分析握手、证书、地址、时序、包大小和异常。

输出或导出流内容前先确认敏感信息范围，必要时只保留脱敏摘要、哈希、偏移和时间点。

### 4. 统计和可视化

使用：

- **Protocol Hierarchy**：协议分布、包数、字节数；
- **Conversations**：Ethernet、IPv4/IPv6、TCP、UDP 的通信对；
- **Endpoints**：源/目标地址、包数和字节；
- **Flow Graph**：包序列、方向和时间；
- **I/O Graph**：包/秒、字节/秒和自定义过滤曲线；
- **Expert Information**：错误、警告、提示和正常会话事件。

统计时记录过滤条件、时间窗、是否含重传和是否存在捕获丢包，避免把聚合结果当成完整网络事实。

## 故障排查

### TCP/连接问题

检查 SYN/SYN-ACK、RST、重传、Duplicate ACK、Zero Window、乱序、连接时延和方向。重传可能与丢包、拥塞、捕获点、网卡或服务端处理有关，不能单独证明某一方是根因。

### DNS

```text
dns
dns.flags.response == 0
dns.flags.response == 1
dns.flags.rcode != 0
dns.qry.name contains "domain.com"
```

检查查询/响应配对、失败码、延迟、重复查询、异常域名和缓存行为。可疑域名模式需要结合主机、时间线和其他证据判断，不因随机字符串直接判定 C2。

### HTTP/TLS

检查请求/响应配对、状态、重定向、握手失败、证书、SNI、协议版本和时序。明文 HTTP 可能暴露凭据或业务数据；报告时只截取必要脱敏证据。TLS 加密内容不能凭抓包本身恢复。

### 性能

检查服务响应时间、往返时延、吞吐、重传、零窗口、包大小、连接建立和并发。对慢 Web 应用可使用：

```text
ip.addr == WEB_SERVER
tcp.analysis.retransmission
```

再结合 Statistics、Flow Graph、I/O Graph 和应用日志。网络指标与应用 CPU、内存、磁盘或服务端处理时间需要分别取证。

## 安全调查

在授权范围内可以分析：

### 端口扫描

检查同一源地址在短时间内命中多个目标端口的 SYN 流量，并结合 Conversations、时间窗和资产清单。

### ARP 欺骗

```text
arp
arp.duplicate-address-frame
```

检查同一 IP 对应多个 MAC、gratuitous ARP 洪泛和异常时序。捕获点不在目标网段时，结论可能不完整。

### 可疑流量和 C2 模式

检查非预期端口、外部地址、周期性 beacon、异常 DNS、编码/加密载荷、固定时序和大规模外传。网络模式只能形成候选，必须与主机、日志、进程和样本证据对齐。

### 文件和明文内容

可按授权分析 HTTP 文件下载、Follow Stream 和 Export Objects。不要把导出的文件、凭据或 Token 直接外发；对恶意样本和安全事件保留原始证据、哈希、来源、时间和处理记录。

## 限制和证据边界

- 大型 PCAP 会消耗磁盘和内存；高速网卡可能丢包；
- 加密流量无合法会话密钥时无法查看业务内容；
- 协议完整解码可能需要插件或正确的 Wireshark 版本；
- 捕获位置会影响可见的包、方向、重传和 NAT 结果；
- 统计相关性不等于应用根因；
- 单次抓包不代表长期趋势；
- 没有原始捕获、过滤条件或时间窗时，不宣称排除了网络问题；
- Wireshark 专家信息是线索，不是自动定案。

## 交付格式

报告至少包含：

- 授权范围、捕获来源、网卡/接口、时间窗和时区；
- PCAP 文件名、哈希（如适用）、过滤器和 Wireshark/tshark 版本；
- 协议、端点、通信流和统计摘要；
- 观察到的重传、DNS/TLS/HTTP/ARP/连接异常；
- 已确认事实、候选原因、反证和未覆盖项；
- 脱敏后的必要证据和后续最小取证；
- 是否使用了会话密钥、导出对象或外部日志。

不要把“抓包完成”写成“根因已确认”，不要把可疑流量写成已证实攻击，不要报告未执行的捕获、解密、导出或动态验证。

## 与其他技能分工

- `sw-network-analysis`：网络抓包、协议、PCAP、流量统计和网络证据；
- `sw-debugging`：结合源码、日志和调用链定位应用根因；
- `sw-performance-monitor`：本机 CPU、内存、GPU 和进程指标；
- `sw-security-review`：代码和系统安全风险、权限与攻击路径；
- `sw-dump-analysis`：崩溃、卡死、内存和 dump 现场；
- `huya-log-analysis`：虎牙专用日志时间线（如当前项目提供）。

## 执行边界

默认分析已有 PCAP 或用户提供的导出结果。实时抓包、解密配置、文件导出、敏感内容查看、管理员权限和安全调查操作均需要明确授权；不自动扫描、爆破、攻击、强制解密、外发 PCAP 或修改网络配置。

## 参考

完整的 Wireshark 阶段流程、过滤器、协议、流重构、统计、安全分析和 Expert Information 说明见 [references/detailed-guide.md](references/detailed-guide.md)。
