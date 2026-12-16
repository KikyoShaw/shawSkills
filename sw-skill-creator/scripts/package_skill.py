#!/usr/bin/env python3
# 变更说明：基于 skill-creator 原稿中文化，保留接口与行为。
"""
技能打包工具——将技能文件夹打包为可分发的 .skill 文件。

用法：
    python -m scripts.package_skill <path/to/skill-folder> [output-directory]

示例：
    python -m scripts.package_skill skills/public/my-skill
    python -m scripts.package_skill skills/public/my-skill ./dist
"""

import fnmatch
import sys
import zipfile
from pathlib import Path
from scripts.quick_validate import validate_skill

# Patterns to exclude when packaging skills.
EXCLUDE_DIRS = {"__pycache__", "node_modules"}
EXCLUDE_GLOBS = {"*.pyc"}
EXCLUDE_FILES = {".DS_Store"}
# Directories excluded only at the skill root (not when nested deeper).
ROOT_EXCLUDE_DIRS = {"evals"}


def should_exclude(rel_path: Path) -> bool:
    """判断打包时是否应排除此路径。"""
    parts = rel_path.parts
    if any(part in EXCLUDE_DIRS for part in parts):
        return True
    # rel_path is relative to skill_path.parent, so parts[0] is the skill
    # folder name and parts[1] (if present) is the first subdir.
    if len(parts) > 1 and parts[1] in ROOT_EXCLUDE_DIRS:
        return True
    name = rel_path.name
    if name in EXCLUDE_FILES:
        return True
    return any(fnmatch.fnmatch(name, pat) for pat in EXCLUDE_GLOBS)


def package_skill(skill_path, output_dir=None):
    """
    将技能文件夹打包为 .skill 文件。

    参数：
        skill_path: 技能文件夹路径
        output_dir: 可选的 .skill 文件输出目录（默认为当前目录）

    返回：
        生成的 .skill 文件路径；出错时返回 None。
    """
    skill_path = Path(skill_path).resolve()

    # Validate skill folder exists
    if not skill_path.exists():
        print(f"错误：未找到技能文件夹：{skill_path}")
        return None

    if not skill_path.is_dir():
        print(f"错误：路径不是目录：{skill_path}")
        return None

    # Validate SKILL.md exists
    skill_md = skill_path / "SKILL.md"
    if not skill_md.exists():
        print(f"错误：在 {skill_path} 中未找到 SKILL.md")
        return None

    # Run validation before packaging
    print("正在校验技能...")
    valid, message = validate_skill(skill_path)
    if not valid:
        print(f"校验失败：{message}")
        print("   请先修复校验错误，再进行打包。")
        return None
    print(f"{message}\n")

    # Determine output location
    skill_name = skill_path.name
    if output_dir:
        output_path = Path(output_dir).resolve()
        output_path.mkdir(parents=True, exist_ok=True)
    else:
        output_path = Path.cwd()

    skill_filename = output_path / f"{skill_name}.skill"

    # Create the .skill file (zip format)
    try:
        with zipfile.ZipFile(skill_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
            # Walk through the skill directory, excluding build artifacts
            for file_path in skill_path.rglob('*'):
                if not file_path.is_file():
                    continue
                arcname = file_path.relative_to(skill_path.parent)
                if should_exclude(arcname):
                    print(f"  已跳过：{arcname}")
                    continue
                zipf.write(file_path, arcname)
                print(f"  已加入：{arcname}")

        print(f"\n技能已成功打包至：{skill_filename}")
        return skill_filename

    except Exception as e:
        print(f"创建 .skill 文件时出错：{e}")
        return None


def main():
    if len(sys.argv) < 2:
        print("用法：python -m scripts.package_skill <path/to/skill-folder> [output-directory]")
        print("\n示例：")
        print("  python -m scripts.package_skill skills/public/my-skill")
        print("  python -m scripts.package_skill skills/public/my-skill ./dist")
        sys.exit(1)

    skill_path = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else None

    print(f"正在打包技能：{skill_path}")
    if output_dir:
        print(f"   输出目录：{output_dir}")
    print()

    result = package_skill(skill_path, output_dir)

    if result:
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()