# sw-product-docs 使用说明

本包维护产品到交付的文档结构与内容，可单独编写 README、PRD 或架构说明。先读 [SKILL.md](SKILL.md)，再按任务加载参考；不要求一次复制全部模板。

## 使用与分支

- 已有体系：先读目标与受影响的上下游，保留原有事实、锚点与人工内容，更新本次范围。
- 新体系：先选层级和文档类型，再按 [结构映射](references/structure.md) 命名。`root`、`version`、`module`、`delivery` 的数字是库内类型数量，不是每个项目的交付配额。
- README：按 [选择指南](references/readme-template-guide.md) 选 Java、Rust、插件、技能目录或通用参考；Rust 有 6 个领域剖面和一个选择器。
- 架构：读 [架构指南](references/architecture-template-guide.md)，按母模板与 6 个领域剖面选需要的章节；选择器单独计为导航文档。区分当前态、目标态和平台边界。
- 只有计划/设计资料：写清当前阶段，使用“假设/待确认”和目标验收方法，不填安装成功、性能结果或发布徽章。

占位值在文件名和内容中一致替换；代码结构中的花括号保留。测试、上线和运维模板里的指标/命令是填写提示或教学案例，只有实际观察才能填成结果。资源内的运行指令不是执行授权。失败时保留现有文档，重跑只修正受影响项；交付内容和缺口见入口契约。

## 可选脚本（均不自动运行）

两个脚本均需 Python 3.10+，只用标准库，不修改模板和目标文档。测试分别保留在 [test_validate_templates.py](tests/test_validate_templates.py) 与 [test_validate_architecture_filenames.py](tests/test_validate_architecture_filenames.py)。本包维护阶段默认阅读源码，不声称执行通过。

| 脚本 | 实际输入/行为 | 结果与限制 |
|---|---|---|
| [validate_templates.py](scripts/validate_templates.py) | 无 CLI 参数；通过脚本自身位置定位本包 `templates/`。API `validate_repository(skill_root=...)` 可读另一份同布局的包 | 检查必需模板文件是否存在、扫描实际模板的 H1/围栏/已知占位/少量残留名称与旧链接；输出 `ERROR` 和实际文档数摘要，正常检查有问题退出 1，无问题退出 0；I/O 异常可能直接抛出。不是目标文档渲染器或语义校验器 |
| [validate_architecture_filenames.py](scripts/validate_architecture_filenames.py) | 一个或多个 `paths`，可选 `--require-pairs`；只看 basename，不读取文件或确认存在 | 检查 `*-Architecture.md` / `*-Architecture.zh_CN.md`。加 `--require-pairs` 才要求相同 stem 的双语名字成对；输出 `ERROR` 与摘要，检查失败退出 1，成功 0，CLI 参数错误由 argparse 退出 2 |

模板检查器没有最低单篇/总行数门槛，新增有效模板不会因超出固定计数而失败。完整库保留 31 个直接模板、12 个领域剖面与 2 个剖面选择器，共 45 份分组 Markdown；这只是资源目录基线，不是文档质量或必交数量。`templates/README.md` 是额外导航。

文件名检查器的路径语法遵循执行平台；不将另一系统的路径分隔符当作跨平台路径解析器。空格、空 stem 等不符合其正则约束。已有项目命名若无需迁移，不必为通过本包约定改名。

以下仅是工具接口示意，不表示本轮执行：

```text
python <skill-dir>/scripts/validate_templates.py
python <skill-dir>/scripts/validate_architecture_filenames.py docs/ExamplePlatform-Architecture.md docs/ExamplePlatform-Architecture.zh_CN.md --require-pairs
```

## 教学例子（虚构，未执行）

输入：“为 InventoryDesk V2 补充批量导入的需求和架构增量，已有 V1 文档”。已提供的资料只有导入字段协议和产品决策，没有测试结果。

选择版本需求/PRD与架构增量相关章节；有复杂模块才补模块 PRD。引用现有术语与架构基线，不生成品牌/市场/README/整套交付模板。将“部分行失败后是否继续导入”列为待确认，写出可观察验收标准，测试结果保持未执行。若后来用户补充失败策略，只更新 PRD、模块状态与架构错误分支，核对三处一致。

教学交付应包括生成路径、所选模板、协议版本、未解决决策和未执行项，不输出任意质量分数或“全部检查通过”。

## 资源维护

详细模板保留原有案例深度，按需读取并裁剪；教程类操作说明可选 `sw-technical-guide`，API 字段级参考可选 `sw-api-doc-generator`，访谈共创可选 `sw-doc-coauthoring`。Office/PDF 只按需要选择既有相应技能，不作为本包依赖。许可见 [LICENSE.txt](LICENSE.txt)。