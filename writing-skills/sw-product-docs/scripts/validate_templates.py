#!/usr/bin/env python3
"""检查 sw-product-docs 模板源码结构；不渲染或执行目标项目。

变更说明：按必需文件清单而非固定总数检查，允许增加模板；移除最低行数
门槛，路径标签统一为 POSIX 形式。结构检查不代表语义质量或运行通过。
"""

from __future__ import annotations

import re
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_ROOT = SKILL_ROOT / "templates"
REQUIRED_FILES = {
    "root": (
        "1、命名与品牌说明.md", "2、术语表与词汇表.md", "3、市场与商业分析.md",
        "4、技术与可行性分析.md", "5、技术方案与路线.md", "6、产品与版本规划.md",
        "7、领域模型设计.md", "8、系统架构设计.md", "9、视觉与交互DNA规范.md",
        "10、功能菜单与版本规划.md",
    ),
    "version": (
        "1、需求调研文档.md", "2、需求分析文档.md", "3、系统架构设计.md",
        "4、功能与界面规划.md", "5、PRD文档.md", "6、功能菜单与版本规划.md", "7、UI设计说明.md",
    ),
    "module": ("模块-PRD.md", "模块-Stitch设计提示词.md", "模块-UI设计说明.md"),
    "delivery": (
        "1、技术细分模板.md", "2、功能提测模板.md", "3、测试结果模板.md",
        "4、上线通知模板.md", "5、项目运维模板.md",
    ),
    "readme": (
        "README模板.md", "README-Java项目模板.md", "README-Rust项目模板.md",
        "README-插件项目模板.md", "README-技能包与生态目录模板.md",
    ),
    "readme/rust-profiles": (
        "README.md", "文档与文件格式处理剖面.md", "上游兼容与移植剖面.md",
        "大型工具箱Workspace剖面.md", "认证与安全框架剖面.md", "纯设计阶段剖面.md",
        "多语言README布局剖面.md",
    ),
    "architecture": ("架构设计文档模板.md",),
    "architecture/profiles": (
        "README.md", "运行时与应用平台架构剖面.md", "插件与扩展体系架构剖面.md",
        "边缘与嵌入式架构剖面.md", "消息与事件驱动架构剖面.md",
        "AI-Agent与RAG架构剖面.md", "可观测性与控制面架构剖面.md",
    ),
}
ALLOWED_TOKENS = {
    "API_BASE_URL", "ARTIFACT_ID", "BOM_ARTIFACT_ID", "CONFIG_PATH", "CONFIG_PREFIX",
    "CRATE_NAME", "DEFAULT_FEATURES", "DATETIME", "DATE", "DOC_ROOT", "GROUP_ID",
    "HOST_NAME", "HOST_VERSION", "INSTALL_SCOPE", "JAVA_VERSION", "MAIN_CLASS",
    "MANIFEST_PATH", "MAVEN_VERSION", "MODULE_INDEX", "MODULE_NAME", "OPEN_SOURCE_NAME",
    "ORGANIZATION", "OWNER", "PACKAGE_MANAGER", "PACKAGE_NAME", "PREPROD_BASE_URL",
    "PRIMARY_LANGUAGE", "PROJECT_DESCRIPTION", "PROJECT_NAME", "PROJECT_TAGLINE",
    "PLUGIN_ID", "PRODUCT_NAME", "PROD_BASE_URL", "REPOSITORY_URL", "RUNTIME_NAME",
    "RUNTIME_VERSION", "RUST_EDITION", "RUST_VERSION", "SECURITY_CONTACT", "START_COMMAND",
    "SKILL_COUNT", "SPRING_BOOT_VERSION", "SWAGGER_URL", "TEST_BASE_URL", "TEST_PASSWORD",
    "TEST_USERNAME", "TEST_COMMAND", "BUILD_COMMAND", "CI_BADGE_URL", "CI_URL",
    "CONFIG_FILE", "CURRENT_VERSION", "DOCS_URL", "INSTALL_COMMAND", "ISSUES_URL",
    "LICENSE_NAME", "LICENSE_URL", "VERSION", "WORKSPACE_RESOLVER",
}
TOKEN_RE = re.compile(r"\{\{([A-Z][A-Z0-9_]*)\}\}")
ABSOLUTE_LOCAL_PATH_RE = re.compile(
    "/" + r"Users/[^/\s`]+/(?:workspaces?|projects?)/|"
    "/" + r"home/[^/\s`]+/(?:workspaces?|projects?)/"
)
# 保留原始残留名称回归检查；不是完整的隐私或秘密检测器。
PRIVATE_PATTERNS = (
    re.compile("Part" + "Me", re.IGNORECASE),
    re.compile(r"(?<![A-Za-z])" + "Oc" + r"to[A-Za-z]*", re.IGNORECASE),
    re.compile("Open" + "Ecom", re.IGNORECASE),
    re.compile("Open" + "Mem", re.IGNORECASE),
)
STALE_LINK_NAMES = (
    "4、需求分析模板.md", "5、PRD文档模板.md", "6、视觉与交互%20DNA%20规范模板.md",
    "9、系统架构设计模板.md", "10、技术细分模板.md", "11、功能提测模板.md",
    "12、测试结果模板.md", "14、项目运维模板.md",
)


def outside_fences(text: str) -> list[tuple[int, str]]:
    """返回围栏外 Markdown 的行号与内容；不是完整 Markdown 解析器。"""
    result: list[tuple[int, str]] = []
    fence: str | None = None
    for number, line in enumerate(text.splitlines(), start=1):
        match = re.match(r"^\s*(`{3,}|~{3,})", line)
        if match:
            marker = match.group(1)[0]
            if fence is None:
                fence = marker
            elif fence == marker:
                fence = None
            continue
        if fence is None:
            result.append((number, line))
    return result


def validate_template_text(label: str, text: str) -> list[str]:
    errors: list[str] = []
    visible = outside_fences(text)
    fence_lines = [line for line in text.splitlines() if re.match(r"^\s*(`{3,}|~{3,})", line)]
    if len(fence_lines) % 2:
        errors.append(f"{label}: unbalanced fenced code block")

    h1_lines = [number for number, line in visible if re.match(r"^#\s+", line)]
    if len(h1_lines) != 1:
        errors.append(f"{label}: expected one H1 outside code fences, found {len(h1_lines)}")

    unknown = sorted(set(TOKEN_RE.findall(text)) - ALLOWED_TOKENS)
    if unknown:
        errors.append(f"{label}: unknown global placeholders {unknown}")

    for pattern in PRIVATE_PATTERNS:
        match = pattern.search(text)
        if match:
            errors.append(f"{label}: private product name {match.group(0)!r}")
    match = ABSOLUTE_LOCAL_PATH_RE.search(text)
    if match:
        errors.append(f"{label}: local absolute path {match.group(0)!r}")
    if "123456" in text:
        errors.append(f"{label}: hard-coded sample password")
    for stale in STALE_LINK_NAMES:
        if stale in text:
            errors.append(f"{label}: stale template link {stale!r}")
    if label.startswith("templates/version/") and "{{VERSION}}/" in text:
        errors.append(f"{label}: version document must not prefix same-folder links with {{{{VERSION}}}}/")
    return errors


def validate_repository(skill_root: Path = SKILL_ROOT) -> list[str]:
    errors: list[str] = []
    template_root = skill_root / "templates"
    for group, filenames in REQUIRED_FILES.items():
        for filename in filenames:
            if not (template_root / group / filename).is_file():
                errors.append(f"templates/{group}/{filename}: required template missing")

    # 扫描实际文件，包含后续扩展；没有精确计数或最低行数门槛。
    for path in sorted(template_root.rglob("*.md")):
        text = path.read_text(encoding="utf-8")
        label = path.relative_to(skill_root).as_posix()
        errors.extend(validate_template_text(label, text))

    for path in [skill_root / "SKILL.md", *sorted((skill_root / "references").glob("*.md"))]:
        if path.is_file():
            text = path.read_text(encoding="utf-8")
            label = path.relative_to(skill_root).as_posix()
            for pattern in PRIVATE_PATTERNS:
                match = pattern.search(text)
                if match:
                    errors.append(f"{label}: private product name {match.group(0)!r}")
            match = ABSOLUTE_LOCAL_PATH_RE.search(text)
            if match:
                errors.append(f"{label}: local absolute path {match.group(0)!r}")
    return errors


def main() -> int:
    errors = validate_repository()
    for error in errors:
        print(f"ERROR    {error}")
    actual = sum(1 for _ in TEMPLATE_ROOT.rglob("*.md"))
    required = sum(len(filenames) for filenames in REQUIRED_FILES.values())
    print(f"SUMMARY  markdown_files={actual} required_files={required} errors={len(errors)}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())