#!/usr/bin/env python3
"""零依赖、只读的 MDMP minidump 概览工具（Python 3.10+）。

示例：
  python minidump_overview.py dump.dmp
  python minidump_overview.py dump.dmp --modules
  python minidump_overview.py dump.dmp --regions
  python minidump_overview.py dump.dmp --find "allocation"
  python minidump_overview.py dump.dmp --hex 0x10000000 --len 256

内存段来自 Memory64List / MemoryList，不是 PRIVATE、堆对象或显存统计。
维护说明：字段、CLI 与限制和 references/minidump-format.md 同步维护；
不根据模块名推断进程身份或运行时。示例地址和关键词仅用于说明参数。
"""
import argparse
import os
import struct
import sys
import uuid
from datetime import datetime, timezone

STREAM_EXCEPTION = 6
STREAM_SYSTEM_INFO = 7
STREAM_MODULE_LIST = 4
STREAM_MEMORY_LIST = 5
STREAM_MEMORY_64_LIST = 9
STREAM_THREAD_LIST = 3
STREAM_HANDLE_DATA = 12
STREAM_MISC_INFO = 15
STREAM_NAMES = {
    0: "Unused", 3: "ThreadList", 4: "ModuleList", 5: "MemoryList",
    6: "Exception", 7: "SystemInfo", 9: "Memory64List", 12: "HandleData",
    14: "UnloadedModuleList", 15: "MiscInfo", 16: "MemoryInfoList",
    17: "ThreadInfoList", 10: "CommentA", 11: "CommentW",
}
DUMP_FLAG_NAMES = {
    0x2: "WithFullMemory", 0x4: "WithHandleData", 0x20: "WithUnloadedModules",
    0x200: "WithPrivateReadWriteMemory", 0x800: "WithFullMemoryInfo",
    0x1000: "WithThreadInfo",
}
EXCEPTION_CODE_NAMES = {
    0xC0000005: "STATUS_ACCESS_VIOLATION",
    0xC0000006: "STATUS_IN_PAGE_ERROR",
    0xC0000017: "STATUS_NO_MEMORY",
    0xC00000FD: "STATUS_STACK_OVERFLOW",
    0xC0000409: "STATUS_STACK_BUFFER_OVERRUN / fastfail",
    0xC000010A: "STATUS_PROCESS_IS_TERMINATING",
    0x80000003: "STATUS_BREAKPOINT",
    0xE06D7363: "C++ 实现异常（需核实际运行时）",
    0xE0434352: "托管异常（需核实际运行时）",
    0xC0000135: "STATUS_DLL_NOT_FOUND",
    0xC0000139: "STATUS_ENTRYPOINT_NOT_FOUND",
    0xC0000142: "STATUS_DLL_INIT_FAILED",
    0xC0000374: "STATUS_HEAP_CORRUPTION",
    0x80000004: "STATUS_SINGLE_STEP",
}


class MiniDump:
    def __init__(self, path):
        self.path = path
        self.f = open(path, "rb")
        self.size = os.fstat(self.f.fileno()).st_size
        try:
            self._parse_header()
            self._parse_streams()
        except Exception:
            self.f.close()
            raise

    def read_at(self, rva, size):
        if rva < 0 or size < 0 or rva + size > self.size:
            raise ValueError(f"dump 数据越界/不完整：offset={rva:#x}, size={size:#x}, file={self.size:#x}")
        self.f.seek(rva)
        data = self.f.read(size)
        if len(data) != size:
            raise ValueError(f"dump 短读：offset={rva:#x}, expected={size}, actual={len(data)}")
        return data

    def u32_at(self, rva):
        return struct.unpack("<I", self.read_at(rva, 4))[0]

    def _parse_header(self):
        signature, _version, self.nstreams, self.dir_rva, _checksum, self.timestamp, self.flags = struct.unpack(
            "<IIIIIIQ", self.read_at(0, 32))
        if signature != 0x504D444D:
            raise ValueError(f"不是 MDMP minidump（signature={signature:#x}），请核文件类型/完整性")

    def _parse_streams(self):
        self.streams = {}
        raw = self.read_at(self.dir_rva, 12 * self.nstreams)
        for index in range(self.nstreams):
            kind, size, rva = struct.unpack_from("<III", raw, index * 12)
            self.read_at(rva, 0)
            if rva + size > self.size:
                raise ValueError(f"流 {kind} 超出文件：offset={rva:#x}, size={size:#x}")
            self.streams.setdefault(kind, []).append((rva, size))

    def has(self, kind):
        return kind in self.streams

    def _stream(self, kind, minimum):
        rva, size = self.streams[kind][0]
        if size < minimum:
            raise ValueError(f"{STREAM_NAMES.get(kind, kind)} 流不足 {minimum} 字节")
        return rva, size

    def _string(self, rva):
        if not rva:
            return ""
        length = self.u32_at(rva)
        if length % 2:
            raise ValueError(f"MINIDUMP_STRING UTF-16 长度为奇数：{rva:#x}")
        return self.read_at(rva + 4, length).decode("utf-16-le", "replace")

    def system_info(self):
        if not self.has(STREAM_SYSTEM_INFO):
            return None
        rva, _ = self._stream(STREAM_SYSTEM_INFO, 28)
        arch, _level, _revision, _cpus, _product, major, minor, build, _platform, csd_rva = struct.unpack(
            "<HHHBBIIIII", self.read_at(rva, 28))
        names = {0: "x86", 5: "ARM", 6: "Itanium", 9: "x64", 12: "ARM64"}
        return {"arch": names.get(arch, hex(arch)), "os": f"{major}.{minor}.{build}", "sp": self._string(csd_rva)}

    def misc_info(self):
        if not self.has(STREAM_MISC_INFO):
            return None
        rva, size = self._stream(STREAM_MISC_INFO, 24)
        declared_size, flags, pid = struct.unpack("<III", self.read_at(rva, 12))
        if declared_size < 24 or declared_size > size:
            raise ValueError("MiscInfo 声明大小与流长度不一致")
        return {"pid": pid if flags & 1 else None}

    def exception(self):
        if not self.has(STREAM_EXCEPTION):
            return None
        rva, size = self._stream(STREAM_EXCEPTION, 168)
        tid, _alignment, code, flags, record, address, count, _unused = struct.unpack(
            "<IIIIQQII", self.read_at(rva, 40))
        if count > 15 or 40 + count * 8 > size:
            raise ValueError("异常参数表越界")
        parameters = list(struct.unpack("<" + "Q" * count, self.read_at(rva + 40, count * 8)))
        return {"tid": tid, "code": code, "addr": address, "flags": flags,
                "record": record, "parameters": parameters}

    def thread_count(self):
        if not self.has(STREAM_THREAD_LIST):
            return None
        rva, size = self._stream(STREAM_THREAD_LIST, 4)
        count = self.u32_at(rva)
        if 4 + count * 48 > size:
            raise ValueError("ThreadList 条目表不完整")
        return count

    def handle_stats(self):
        if not self.has(STREAM_HANDLE_DATA):
            return None
        rva, size = self._stream(STREAM_HANDLE_DATA, 16)
        # MINIDUMP_HANDLE_DATA_STREAM：头大小、描述符大小、数量、保留字段。
        header_size, descriptor_size, count, _reserved = struct.unpack("<IIII", self.read_at(rva, 16))
        if header_size < 16 or descriptor_size < 32 or header_size + count * descriptor_size > size:
            raise ValueError("HandleData 头或描述符表不完整")
        return count

    def modules(self):
        if not self.has(STREAM_MODULE_LIST):
            return []
        rva, size = self._stream(STREAM_MODULE_LIST, 4)
        count = self.u32_at(rva)
        if 4 + count * 108 > size:
            raise ValueError("ModuleList 条目表不完整")
        modules = []
        for index in range(count):
            raw = self.read_at(rva + 4 + index * 108, 108)
            base, image_size, checksum, stamp, name_rva, _signature, _structure, fms, fls = struct.unpack_from(
                "<QIIIIIIII", raw, 0)
            module = {"name": self._string(name_rva), "base": base, "size": image_size,
                      "timestamp": stamp, "checksum": checksum,
                      "version": f"{fms >> 16}.{fms & 0xFFFF}.{fls >> 16}.{fls & 0xFFFF}"}
            cv_size, cv_rva = struct.unpack_from("<II", raw, 76)
            if cv_size >= 24:
                cv = self.read_at(cv_rva, cv_size)
                if cv[:4] == b"RSDS":
                    module["pdb_guid"] = str(uuid.UUID(bytes_le=cv[4:20]))
                    module["pdb_age"] = struct.unpack_from("<I", cv, 20)[0]
                    module["pdb_path"] = cv[24:].split(b"\0", 1)[0].decode("utf-8", "replace")
            modules.append(module)
        return modules

    def regions64(self):
        """返回文件offset、虚拟地址、捕获字节数；不包含区域类型属性。"""
        if not self.has(STREAM_MEMORY_64_LIST):
            return []
        rva, size = self._stream(STREAM_MEMORY_64_LIST, 16)
        count, data_rva = struct.unpack("<QQ", self.read_at(rva, 16))
        if 16 + count * 16 > size:
            raise ValueError("Memory64List 描述符表不完整")
        ranges = []
        current = data_rva
        for index in range(count):
            address, length = struct.unpack("<QQ", self.read_at(rva + 16 + index * 16, 16))
            if current + length > self.size:
                raise ValueError("Memory64List 的捕获内容超出文件")
            ranges.append((current, address, length))
            current += length
        return ranges

    def memory_ranges(self):
        if self.has(STREAM_MEMORY_64_LIST):
            return self.regions64()
        if not self.has(STREAM_MEMORY_LIST):
            return []
        rva, size = self._stream(STREAM_MEMORY_LIST, 4)
        count = self.u32_at(rva)
        if 4 + count * 16 > size:
            raise ValueError("MemoryList 描述符表不完整")
        ranges = []
        for index in range(count):
            address, length, data_rva = struct.unpack("<QII", self.read_at(rva + 4 + index * 16, 16))
            if data_rva + length > self.size:
                raise ValueError("MemoryList 的捕获内容超出文件")
            ranges.append((data_rva, address, length))
        return ranges

    def read_range(self, address, length):
        for rva, start, size in self.memory_ranges():
            if start <= address < start + size:
                offset = address - start
                return self.read_at(rva + offset, min(length, size - offset))
        return None


def fmt_size(number):
    for unit in ("B", "KiB", "MiB", "GiB"):
        if number < 1024 or unit == "GiB":
            return f"{number:.1f}{unit}" if unit != "B" else f"{int(number)}B"
        number /= 1024


def print_overview(dump):
    print(f"=== minidump: {dump.path} ===")
    print(f"文件大小: {fmt_size(dump.size)}；流数: {dump.nstreams}；flags={dump.flags:#x}")
    stamp = datetime.fromtimestamp(dump.timestamp, timezone.utc).isoformat()
    print(f"Dump 头时间（UTC）: {stamp}；仅为头元数据，请与故障时间核对")
    names = [name for flag, name in DUMP_FLAG_NAMES.items() if dump.flags & flag]
    print("捕获标记: " + (", ".join(names) if names else "未设置本工具列出的扩展标记"))
    print("流: " + ", ".join(STREAM_NAMES.get(kind, str(kind)) for kind in sorted(dump.streams)))
    info = dump.system_info()
    if info:
        print(f"系统: {info['os']}；SystemInfo 架构: {info['arch']}；SP: {info['sp'] or '-'}")
    misc = dump.misc_info()
    if misc and misc["pid"] is not None:
        print(f"MiscInfo 记录的进程 PID: {misc['pid']}")
    exception = dump.exception()
    if exception:
        print(f"异常上下文: {exception['code']:#010x} {EXCEPTION_CODE_NAMES.get(exception['code'], '')} "
              f"@ {exception['addr']:#x}；线程 {exception['tid']}")
        if exception["parameters"]:
            print("异常参数: " + ", ".join(hex(value) for value in exception["parameters"]))
        print("存在异常流；需结合捕获方式和异常栈确认是否为实际崩溃，不能仅凭流名定案。")
    else:
        print("未记录异常流；不能据此判定为手动全内存 dump，也不能排除崩溃。")
    threads = dump.thread_count()
    print(f"线程数: {threads if threads is not None else '未知（无ThreadList）'}")
    handles = dump.handle_stats()
    print(f"句柄描述符数: {handles if handles is not None else '未知（无HandleData）'}；不等于已排除句柄泄漏")
    modules = dump.modules()
    if modules:
        print(f"模块数: {len(modules)}")
    ranges = dump.memory_ranges()
    if ranges:
        print(f"捕获内存段: {len(ranges)}；捕获字节合计: {fmt_size(sum(size for _, _, size in ranges))}")
        print("这不是工作集、总提交、PRIVATE 类型或显存统计；区域类型需 MemoryInfo / !address。")
    else:
        print("无 Memory64List / MemoryList；不能将缺少捕获内容解释为进程没有内存占用。")


def print_modules(dump):
    modules = sorted(dump.modules(), key=lambda module: -module["size"])
    if not modules:
        print("无模块列表")
    for module in modules:
        print(f"{module['name']}\n  base={module['base']:#x} image={fmt_size(module['size'])} "
              f"version={module['version']} PE timestamp={module['timestamp']:#x}")
        if "pdb_guid" in module:
            print(f"  CodeView PDB: GUID={module['pdb_guid']} age={module['pdb_age']} path={module['pdb_path']}")
    print("本工具只显示模块/CodeView身份，不加载或验证PDB；目录同名和版本号相同不能代替GUID/age匹配。")


def print_regions(dump, top=40):
    ranges = dump.memory_ranges()
    if not ranges:
        print("无可用 Memory64List / MemoryList，无法列捕获内存段")
        return
    total = sum(size for _, _, size in ranges)
    print(f"捕获段 {len(ranges)} 个，合计 {fmt_size(total)}；不是PRIVATE、显存或堆对象统计。")
    grouped = {}
    for _, address, size in ranges:
        grouped.setdefault(size, []).append(address)
    groups = sorted(grouped.items(), key=lambda item: -item[0] * len(item[1]))
    print(f"尺寸×段数 top {top}；等大聚集是分配线索，不能单凭它判泄漏：")
    for size, addresses in groups[:top]:
        first, last = min(addresses), max(addresses)
        ordered = sorted(addresses)
        sequential = len(ordered) > 2 and all(right == left + size for left, right in zip(ordered, ordered[1:]))
        print(f"{fmt_size(size):>12} {len(addresses):>6} {fmt_size(size * len(addresses)):>12} "
              f"{first:#x}-{last:#x}{' 连续' if sequential else ''}")


def scan_find(dump, needle):
    if not needle:
        raise ValueError("--find 关键词不能为空")
    # 全部关键词都保留UTF-8字节，不能ascii(ignore)把混合关键词悄悄缩短。
    utf8 = needle.encode("utf-8")
    patterns = [("ASCII" if needle.isascii() else "UTF-8", utf8), ("UTF-16LE", needle.encode("utf-16-le"))]
    ranges = dump.memory_ranges()
    if not ranges:
        print("无可用捕获内存段，不能执行字符串扫描")
        return
    chunk_size = max(1024 * 1024, max(len(pattern) for _, pattern in patterns))
    # 每个描述符独立保留，避免重复虚拟范围覆盖前一次扫描结果。
    hits = []
    print(f"扫描 {len(ranges)} 个捕获段，关键词 {needle!r}；分块扫描避免整段载入。")
    for rva, address, size in ranges:
        counts = [0] * len(patterns)
        tails = [b""] * len(patterns)
        next_allowed = [0] * len(patterns)
        offset = 0
        while offset < size:
            length = min(chunk_size, size - offset)
            chunk = dump.read_at(rva + offset, length)
            for index, (_label, pattern) in enumerate(patterns):
                data = tails[index] + chunk
                base = offset - len(tails[index])
                search_from = max(0, next_allowed[index] - base)
                while True:
                    found = data.find(pattern, search_from)
                    if found < 0:
                        break
                    counts[index] += 1
                    next_allowed[index] = base + found + len(pattern)
                    search_from = found + len(pattern)
                keep = min(len(pattern) - 1, len(data))
                tails[index] = data[-keep:] if keep else b""
            offset += length
        if any(counts):
            hits.append((address, size, rva, counts))
    for index, (label, _pattern) in enumerate(patterns):
        print(f"{label} 命中: {sum(item[3][index] for item in hits)}")
    ordered = sorted(hits, key=lambda item: -sum(item[3]))
    for address, size, rva, counts in ordered[:20]:
        detail = " ".join(f"{patterns[index][0]}={value}" for index, value in enumerate(counts))
        print(f"  段 {address:#x} ({fmt_size(size)}, 文件偏移={rva:#x}): {detail}")
    if len(ordered) > 20:
        print(f"另有 {len(ordered) - 20} 个命中段未展开；上方命中总数包含全部扫描段。")
    if ordered:
        print(f"可用 --hex {ordered[0][0]:#x} --len 256 查看段起始内容；关键词不一定在段首。")
    print("命中按描述符分别计数，重复或重叠的虚拟范围未去重；--hex按首个覆盖段读取。")
    print("字符串命中可来自静态映像、旧缓冲或业务数据；次数不等于对象数、活引用数或泄漏量。")


def hex_dump(dump, address, length):
    if length < 1:
        raise ValueError("--len 必须大于0")
    data = dump.read_range(address, length)
    if data is None:
        print(f"地址 {address:#x} 未包含在已捕获的内存段；不等于该地址在原进程中未分配。")
        return
    for offset in range(0, len(data), 16):
        chunk = data[offset:offset + 16]
        hexadecimal = " ".join(f"{value:02x}" for value in chunk)
        printable = "".join(chr(value) if 32 <= value < 127 else "." for value in chunk)
        print(f"{address + offset:#016x}  {hexadecimal:<48}  {printable}")
    if len(data) < length:
        print(f"仅显示所在捕获段中可用的 {len(data)} 字节；未跨越段边界。")


def main():
    parser = argparse.ArgumentParser(description="零依赖只读minidump概览（不将快照线索当作根因）")
    parser.add_argument("dump", help="MDMP 文件路径（只读）")
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--modules", action="store_true", help="模块完整路径、版本及可用的CodeView PDB身份")
    actions.add_argument("--regions", action="store_true", help="捕获内存段按尺寸聚合，非PRIVATE分类")
    actions.add_argument("--find", metavar="STR", help="捕获内存中的ASCII/UTF-8及UTF-16LE字符串扫描")
    actions.add_argument("--hex", metavar="ADDR", help="指定虚拟地址的hex内容")
    parser.add_argument("--len", type=lambda value: int(value, 0), default=256, help="hex字节数，默认256，支持0x前缀")
    args = parser.parse_args()
    dump = None
    try:
        dump = MiniDump(args.dump)
        if args.modules:
            print_modules(dump)
        elif args.regions:
            print_regions(dump)
        elif args.find is not None:
            scan_find(dump, args.find)
        elif args.hex is not None:
            hex_dump(dump, int(args.hex, 0), args.len)
        else:
            print_overview(dump)
    except (OSError, ValueError, struct.error) as error:
        print(f"无法完整解析/读取：{error}", file=sys.stderr)
        return 2
    finally:
        if dump is not None:
            dump.f.close()
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
