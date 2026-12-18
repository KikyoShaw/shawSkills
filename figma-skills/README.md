# Figma 设计

查看、修改或创建设计稿，也可以把设计稿做成代码。可用于不同项目；只做设计时，不要求提供项目代码。

## 选哪个技能

| 技能 | 用途 |
|---|---|
| [sw-figma-use](sw-figma-use/SKILL.md) | 查看和修改 Figma 文件。 |
| [sw-figma-create-new-file](sw-figma-create-new-file/SKILL.md) | 新建 Figma 文件。 |
| [sw-figma-implement-design](sw-figma-implement-design/SKILL.md) | 把设计稿做成页面或组件代码。 |
| [sw-figma-generate-design](sw-figma-generate-design/SKILL.md) | 根据说明或代码，在 Figma 中创建、更新页面。 |
| [sw-figma-generate-library](sw-figma-generate-library/SKILL.md) | 整理颜色、字体、按钮等，建立可重复使用的设计库。 |
| [sw-figma-code-connect-components](sw-figma-code-connect-components/SKILL.md) | 关联设计组件和对应代码，方便查找和使用。 |
| [sw-figma-create-design-system-rules](sw-figma-create-design-system-rules/SKILL.md) | 整理设计稿转成代码时应遵守的项目规范。 |

## 安装与使用

1. 选择需要的技能，复制**整个技能目录**，保留里面的资料和许可文件。
2. Claude Code 用户可放到 `~/.claude/skills/`，Windows 通常是 `%USERPROFILE%\.claude\skills\`。其他工具按各自说明安装。
3. 如果没有识别到，重新打开对话或刷新技能列表。

下面四个技能需要和 `sw-figma-use` 一起安装，目录放在同一层：

- `sw-figma-implement-design`
- `sw-figma-generate-design`
- `sw-figma-generate-library`
- `sw-figma-code-connect-components`

例如：

```text
skills/
├── sw-figma-use/
└── sw-figma-implement-design/
```

`sw-figma-use` 可以单独使用。`sw-figma-create-new-file` 只创建文件时可以单独安装；创建后要查看或编辑，再补齐所需技能。`sw-figma-create-design-system-rules` 只分析本地项目时也可单独使用，需要读取 Figma 时再安装 `sw-figma-use`。更新时，把需要一起使用的目录一并更新。

使用时说明要处理的文件、目标和保存位置。实际读取或修改 Figma，需要能连接 Figma 的工具，以及对应文件的访问权限。

## 使用示例

把下面的文件和目标换成自己的：

```text
/sw-figma-use 看看这个文件有哪些页面、设计组件和颜色设置，先不修改。
/sw-figma-create-new-file 创建一个名为“产品概念”的设计文件。
/sw-figma-implement-design 把这个设计稿做成代码，沿用我的项目写法，只改指定区域。
/sw-figma-generate-design 根据说明设计旅行规划首页，没有现成设计库。
/sw-figma-generate-library 为这个产品整理颜色、字体和按钮样式。
/sw-figma-code-connect-components 将这些设计组件关联到已确定的代码，先列出对应关系。
/sw-figma-create-design-system-rules 看看这个项目的页面开发规范，先给建议，不写文件。
```

## 使用前知道这些

- 没有现成设计库，也可以从基本元素开始做页面。
- 关联设计和代码不代表两边会自动持续同步。
- 工具或权限不足时，可以先给方案，并说明还缺什么；不能把没做的修改说成已完成。
- 只要求查看或给建议时，不修改设计稿。运行、上传和发布按本次要求与项目规定处理。
- 具体操作方法见各技能的 SKILL.md；许可及测试阶段条款见对应目录的 LICENSE.txt。