# minidump 格式与解析器契约

配套 [minidump_overview.py](../scripts/minidump_overview.py)，用于读取 MDMP 文件的结构、元数据和已捕获字节。本文按当前源码说明能力与限制；不包含真实 dump 的分析结论。维护时同步核对字段偏移、命令参数和输出含义，避免把捕获结构解释成分配器、进程身份或泄漏结论。

## 1. 依赖、调用与输出

依赖 Python 3.10+ 与标准库，无需第三方包。脚本不调用 Windows API；本次未运行脚本，也未做跨平台验证，不能据此宣称各平台均已验证。仅处理 MDMP 容器，不支持 Linux ELF core、Java HPROF 或压缩归档的直接解析。

```text
python scripts/minidump_overview.py dump.dmp
python scripts/minidump_overview.py dump.dmp --modules
python scripts/minidump_overview.py dump.dmp --regions
python scripts/minidump_overview.py dump.dmp --find "allocation"
python scripts/minidump_overview.py dump.dmp --hex 0x10000000 --len 0x100
```

这些是教学调用示例，文件、关键词和虚拟地址均需替换；没有执行或匹配结果的承诺。

| 参数 | 实际行为 |
|---|---|
| `dump` | 必填位置参数，MDMP 文件路径，以 `rb` 打开 |
| 无动作参数 | 概览：文件大小、头时间、原始 flags、已识别标记、流类型、可用系统/PID/异常元数据、线程/句柄描述符/模块/捕获段统计 |
| `--modules` | 列出全部模块，按映像大小降序；显示记录中的路径、基址、映像大小、版本、PE 时间戳及可用 RSDS 身份 |
| `--regions` | 将选用捕获段按字节大小分组，按“尺寸 × 段数”降序显示前 40 组 |
| `--find STR` | 在选用的全部捕获段中扫描关键词的 UTF-8 与 UTF-16LE 字节模式；纯 ASCII 词的 UTF-8 结果标记为 `ASCII` |
| `--hex ADDR` | 将虚拟地址起始的已捕获字节按每行 16 字节输出为十六进制和可打印 ASCII |
| `--len N` | `--hex` 的请求字节数，默认 `256`；使用 `int(value, 0)`，可写十进制或 `0x` 十六进制，实际读取时要求大于 0 |

`--modules`、`--regions`、`--find`、`--hex` 互斥；`--len` 在其他模式下不参与读取。`--hex` 地址也使用 `int(value, 0)`。本工具没有 JSON、CSV、输出文件或自动脱敏选项。结果写标准输出，脚本入口将标准输出设为 UTF-8（接口可用时）；捕获的解析/读取错误写标准错误。

脚本只进行文件 `seek/read` 和元数据读取，不修改输入，不主动联网、下载符号或写缓存。输出可能原样包含 dump 路径、模块/PDB 路径、关键词和内存内容；对外分享前需人工裁剪与脱敏。

## 2. MDMP 头、流目录与读取范围

文件头为 32 字节，小端布局：

```text
Signature            uint32   0x504D444D（文件字节为 MDMP）
Version              uint32
NumberOfStreams      uint32
StreamDirectoryRva   uint32
CheckSum             uint32
TimeDateStamp        uint32   Unix 秒
Flags                uint64   MINIDUMP_TYPE
```

脚本验证签名并读取头字段，不验证 `Version` 或 `CheckSum` 的语义。头时间输出为 UTC，仅代表文件头记录时间，需与故障和采集时间核对。

每个流目录项为 12 字节：`StreamType:uint32, DataSize:uint32, Rva:uint32`。这里的 RVA 是文件内偏移，不能与进程虚拟地址混用。`read_at` 检查请求是否位于文件边界内，并检查短读；目录读取还检查每个流声明范围是否超出文件。

目录按类型保存全部条目；各专项解析函数使用该类型的第一条流。概览的“流数”是头部 `NumberOfStreams`；流名称列表按类型去重并排序，因此列表长度不一定等于目录条目数。未知类型显示数值。目录出现某流，不代表该流内容已被当前动作解析或验证。

脚本保留原始 flags 数值，只为下列部分标记显示名称：

| 值 | 名称 |
|---|---|
| `0x2` | `WithFullMemory` |
| `0x4` | `WithHandleData` |
| `0x20` | `WithUnloadedModules` |
| `0x200` | `WithPrivateReadWriteMemory` |
| `0x800` | `WithFullMemoryInfo` |
| `0x1000` | `WithThreadInfo` |

标记描述捕获选项；是否存在可读数据仍以实际流和内容为准。用户态全内存 dump 也可以采用 MDMP 容器，它与内核 full dump 不是同一种格式分类。

## 3. Memory64List 与 MemoryList

`Memory64List`（type `9`）：

```text
NumberOfMemoryRanges  uint64
BaseRva               uint64
描述符[count]：StartOfMemoryRange:uint64, DataSize:uint64
```

描述符每项 16 字节。字节内容从 `BaseRva` 开始，按描述符顺序连续存放；第 N 段的文件偏移为 `BaseRva` 加前面各段长度。数量按 64 位读取，脚本检查描述符表长度及每段累计内容是否越过文件边界。

`MemoryList`（type `5`）：

```text
NumberOfMemoryRanges  uint32
描述符[count]：StartOfMemoryRange:uint64, DataSize:uint32, Rva:uint32
```

描述符每项 16 字节，各自指向字节内容。脚本检查表长度与各段的文件范围。

`memory_ranges()` 返回 `(文件偏移, 虚拟起始地址, 捕获字节数)` 元组列表。只要目录有 `Memory64List` 就选用它；只有该流缺失时才 fallback 到 `MemoryList`，不合并两者。空的 `Memory64List` 不触发 fallback，损坏的 `Memory64List` 会报错，也不会静默改读另一个流。线程栈或其他流可能另存字节，本工具不将它们拼成统一地址空间。

“捕获字节合计”是选用描述符长度之和，没有按虚拟地址去重；它不是工作集、进程总提交、PRIVATE 总量、堆对象大小或设备显存。缺少某地址只说明选用的捕获段未覆盖该地址，不证明原进程没有分配它。

`--regions` 以段长分组，显示每组段长、段数、乘积和最小/最大**起始地址**。只有同组至少 3 段，且排序后每个起始地址都等于前一个起始地址加该组段长时，才附加“连续”。这不是分配器连续性判定。前 40 组是显示上限，未显示的组仍计入顶部总段数和字节合计；不能将未展开解释为不存在。

## 4. ModuleList 与 CodeView RSDS

`ModuleList`（type `4`）先有 `count:uint32`，之后每项 108 字节。脚本检查条目表是否完整。

```text
offset 0    BaseOfImage:uint64
       8    SizeOfImage:uint32
      12    CheckSum:uint32
      16    TimeDateStamp:uint32
      20    ModuleNameRva:uint32
      24    VS_FIXEDFILEINFO（52 字节）
      76    CvRecord：DataSize:uint32, Rva:uint32
      84    MiscRecord：DataSize:uint32, Rva:uint32
      92    Reserved0:uint64
     100    Reserved1:uint64
```

`ModuleNameRva` 指向 `MINIDUMP_STRING`：先是 `uint32` 字节长度，再是 UTF-16LE 内容，不要求尾部 NUL。脚本拒绝奇数字节长度，检查内容的文件范围；解码异常字符采用替换，不意味着字符串语义完整。版本从固定版本结构的 `FileVersionMS/FileVersionLS` 解码；不验证该结构内所有字段。

当 `CvRecord.DataSize >= 24` 且记录前 4 字节为 `RSDS` 时，读取：

```text
'RSDS'   4 字节
GUID     16 字节（使用 uuid.UUID(bytes_le=...)）
Age      uint32
PdbPath  后续字节串，按第一个 NUL 截取
```

脚本以 UTF-8、替换错误字符的方式解码 PDB 路径；不额外要求一定找到 NUL。它展示 GUID、age 和记录中的路径，不加载、下载或验证 PDB，不保证解码后的路径可用。同名文件、相同目录或相同版本号不能替代相应 CodeView 身份匹配。较短或非 RSDS 的 CodeView 记录不会被解码为 PDB 身份；缺少输出不代表符号已经匹配。

模块名与路径是记录数据；本工具不根据它们自动判断进程类型、运行时、责任层或根因。

## 5. Exception 与系统元数据

`Exception`（type `6`）的固定 `MINIDUMP_EXCEPTION_STREAM` 为 168 字节：

```text
offset 0    ThreadId:uint32, Alignment:uint32
       8    ExceptionCode:uint32, ExceptionFlags:uint32
      16    ExceptionRecord:uint64
      24    ExceptionAddress:uint64
      32    NumberParameters:uint32, Alignment:uint32
      40    ExceptionInformation[15]:uint64（固定 120 字节槽位）
     160    ThreadContext：DataSize:uint32, Rva:uint32
```

脚本要求流长至少 168 字节，参数数目不超过 15，并检查有效参数范围。概览输出异常码、地址、线程 ID 与有效参数；不解码或展开 `ThreadContext`，不还原调用栈，也不验证其中指向的上下文内容。异常流存在表示记录了异常上下文，不足以单独认定真实崩溃；缺失同样不能排除崩溃或认定为手动全内存采集。异常代码名称仅辅助阅读，不能代替运行时及异常语义核对。

`SystemInfo`（type `7`）读取前 28 字节：

```text
ProcessorArchitecture:uint16
ProcessorLevel:uint16, ProcessorRevision:uint16
NumberOfProcessors:uint8, ProductType:uint8
MajorVersion:uint32, MinorVersion:uint32, BuildNumber:uint32
PlatformId:uint32, CSDVersionRva:uint32
```

输出系统版本、架构与 CSD 字符串；架构映射为 `0=x86`、`5=ARM`、`6=Itanium`、`9=x64`、`12=ARM64`，未知值显示十六进制。脚本没有验证完整系统信息结构，也不把系统架构当作目标进程架构的定论。

`MiscInfo`（type `15`）要求流长至少 24 字节，`SizeOfInfo` 不小于 24 且不大于声明流长。仅当 `Flags1 & 0x1` 时使用 `ProcessId`。脚本不输出该结构中的进程创建时间或 CPU 时间，不获取命令行；PID 未知不能解释成 PID 为 0。

## 6. ThreadList 与 HandleData 计数

`ThreadList`（type `3`）包含 `count:uint32` 和每项 48 字节的线程描述符。脚本验证表长后只返回条目数，不读取线程栈、上下文、CPU 时间或锁关系。

`HandleData`（type `12`）的头为 16 字节：

```text
SizeOfHeader:uint32
SizeOfDescriptor:uint32
NumberOfDescriptors:uint32
Reserved:uint32
```

数量位于 offset `8`；描述符从 `SizeOfHeader` 开始。脚本要求头长至少 16 字节、描述符长至少 32 字节，且 `SizeOfHeader + NumberOfDescriptors × SizeOfDescriptor` 不超过流长。只返回描述符数量，不解析句柄类型、对象引用或后续扩展记录。

这两个数均来自流内声明并经过表长检查，不是实时采样。流不存在时为未知；单份计数不能排除或确认线程/句柄泄漏。

## 7. `--find` 与 `--hex` 的实际范围

`--find` 拒绝空字符串，使用区分大小写的原始字节查找。UTF-8 与 UTF-16LE 分别统计，不去掉非 ASCII 字符，也不做文本规范化、编码探测或对象识别。同一编码内按非重叠出现次数计数，不要求 UTF-16LE 命中位置按 2 字节对齐。

扫描按段进行，块大小为 `max(1 MiB, 最长模式字节数)`，每种模式保留最多“模式长度 − 1”的上块尾部，因此能匹配**同一段内**跨块的关键词。段与段之间不拼接，即使虚拟地址相邻也不跨段匹配。未捕获内容、不同编码或文本变体都可能导致无命中。

输出各编码汇总次数，再按两种编码次数之和降序展开前 20 个命中描述符；更多命中项有未展开提示，总数仍包含全部选用描述符的扫描结果。每项保留独立计数，并显示段起始虚拟地址、段长与文件偏移；相同地址和长度的描述符不会互相覆盖。重复或重叠的虚拟范围未去重，汇总不是唯一虚拟地址的命中数。

这些条目不提供关键词的精确地址；随后建议的 `--hex` 从对应虚拟地址的首个覆盖段起始读取。重复或重叠描述符下，`--hex` 不按本次命中条目的文件偏移选择，不据它的内容否定其他描述符的命中。字符串可能来自静态映像、旧字节或数据副本，次数不能当作对象数、活引用数或泄漏量。

`--hex` 使用虚拟地址查找按描述符顺序遇到的第一个覆盖段，最多读取 `min(请求长度, 段末剩余长度)`，不会跨段拼接。读不满时打印截断提示；地址未捕获时打印说明并正常结束。这不是地址有效性或对象边界验证。

分块扫描避免把整个捕获段一次读入，但元数据、模式尾部和命中摘要仍占用内存。`--hex` 会先将实际读取的全部字节载入内存，再逐行输出；没有长度上限，巨大 `--len` 遇到大捕获段会放大分析进程的内存占用，段边界限制不能替代合理长度选择。

## 8. 未支持内容与失败语义

`MemoryInfoList`、`ThreadInfoList`、`UnloadedModuleList`、`CommentA/CommentW` 可以在概览列出流名称，但不解析内容；其他未知流仅显示类型数值。不提供 PRIVATE/IMAGE/MAPPED 分类、内存保护、堆对象/GC 引用图、符号化栈、设备资源图或分配栈分析。

命令行由 `argparse` 处理，缺少必填参数、互斥动作同时出现或 `--len` 格式错误等会报用法错误并退出 `2`。主体捕获 `OSError`、`ValueError`、`struct.error`，输出“无法完整解析/读取”并退出 `2`；包括文件打不开、检测到越界/短读、已解析结构不完整、签名错误、非法 `--hex`、空关键词或十六进制读取长度非正数等路径。错误前可能已有部分标准输出，不能将该部分当作一次完整成功结果。

正常完成退出 `0`；没有相应可用流、字符串未命中、地址未捕获等也可退出 `0`，应结合提示解读。构造时的结构解析异常会关闭已打开文件；构造成功后由 `finally` 关闭。脚本没有为所有 Python 异常或资源耗尽统一映射退出码，也没有完整验证每个嵌套结构、版本、流间关系或恶意输入的资源上限；不能宣称它处理所有损坏文件。

本次维护仅核对源码与文档，未运行解析器、调试器、测试或真实 dump，未下载符号，也未测量性能、内存占用或跨平台行为。
