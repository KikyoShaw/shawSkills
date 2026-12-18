# 占位协议

> 变更说明：明确待确认、命令状态与按场景填写，避免将模板默认值当项目事实。

复制模板、重命名文件或批量替换前读取。`{{TOKEN}}` 用于跨文档一致的机器占位；单花括号如 `{例如：订单中心}` 是作者提示，不能盲目全局替换。代码、JSON、正则、Mermaid 和类型中的结构花括号保留。

## 通用占位

| 占位 | 含义与适用条件 |
|---|---|
| `{{PRODUCT_NAME}}` | 产品/品牌名称 |
| `{{OPEN_SOURCE_NAME}}` | 仅双轨产品的开源发行名 |
| `{{VERSION}}` | 版本目录与版本名；版本文档需要 |
| `{{MODULE_NAME}}` / `{{MODULE_INDEX}}` | 模块显示名与目录序号 |
| `{{DATE}}` / `{{DATETIME}}` | 文档日期；需要时含时区的日期时间 |
| `{{OWNER}}` | 实际作者、评审者或责任人；未知则待确认 |
| `{{ORGANIZATION}}` | 需要时填写组织 |
| `{{DOC_ROOT}}` | 目标文档根目录，例如 `product-docs/ExampleProduct` |

文件名需要按 [结构映射](structure.md) 从源模板名转换，不能认为仅替换占位就能得到带产品名的输出名。

## 交付环境占位

| 占位 | 含义 |
|---|---|
| `{{TEST_BASE_URL}}` | 测试环境地址 |
| `{{PREPROD_BASE_URL}}` | 预发布地址 |
| `{{PROD_BASE_URL}}` | 生产地址，仅在交付范围和信息许可内填写 |
| `{{API_BASE_URL}}` | 已指明环境的 API base URL |
| `{{SWAGGER_URL}}` | 接口文档地址 |
| `{{TEST_USERNAME}}` | 非生产测试账号或获取渠道 |
| `{{TEST_PASSWORD}}` | 秘密存储引用或发放渠道；不提交真实密码 |

## README 占位

值来自 manifests、源码、CI、发布与治理资料；“找到配置/命令”不等于运行通过。

| 占位 | 含义 |
|---|---|
| `{{PROJECT_NAME}}` | 项目/仓库名称 |
| `{{PROJECT_TAGLINE}}` / `{{PROJECT_DESCRIPTION}}` | 一句话价值与有证据的简介 |
| `{{PACKAGE_NAME}}` | 实际发布的 package、artifact、crate、image 或 binary |
| `{{CURRENT_VERSION}}` | 文档覆盖的当前版本 |
| `{{PRIMARY_LANGUAGE}}` | 代码块的真实语言标识 |
| `{{RUNTIME_NAME}}` / `{{RUNTIME_VERSION}}` | 运行时/工具链与支持版本 |
| `{{PACKAGE_MANAGER}}` | 项目采用的包/构建工具 |
| `{{CONFIG_FILE}}` | 主要配置文件 |
| `{{CI_BADGE_URL}}` / `{{CI_URL}}` | 有证据的 CI 徽章与工作流地址；不能虚构通过状态 |
| `{{REPOSITORY_URL}}` / `{{DOCS_URL}}` / `{{ISSUES_URL}}` | 仓库、文档、问题入口 |
| `{{LICENSE_NAME}}` / `{{LICENSE_URL}}` | 真实许可标识与文件/规范链接 |
| `{{SECURITY_CONTACT}}` | 项目定义的漏洞私下报告渠道 |
| `{{INSTALL_COMMAND}}` / `{{START_COMMAND}}` | 最小安装与启动命令，并标注来自源码还是已实际验证 |
| `{{BUILD_COMMAND}}` / `{{TEST_COMMAND}}` | 项目真实构建/测试命令，与执行记录分开 |

### Java

| 占位 | 含义 |
|---|---|
| `{{GROUP_ID}}` / `{{ARTIFACT_ID}}` | Maven group 与主要 artifact |
| `{{BOM_ARTIFACT_ID}}` | 实际存在的 BOM |
| `{{JAVA_VERSION}}` / `{{MAVEN_VERSION}}` | 支持基线 |
| `{{SPRING_BOOT_VERSION}}` | 仅适用时填写 Spring Boot 版本线 |
| `{{CONFIG_PREFIX}}` / `{{MAIN_CLASS}}` | 已定位的配置前缀与示例/应用入口 |

### Rust

| 占位 | 含义 |
|---|---|
| `{{CRATE_NAME}}` | 主要发布 crate 名 |
| `{{RUST_VERSION}}` | MSRV，有 manifest/工具链依据 |
| `{{RUST_EDITION}}` / `{{WORKSPACE_RESOLVER}}` | Cargo manifest 中的 edition/resolver |
| `{{DEFAULT_FEATURES}}` | 实际 default features |

### 插件与技能目录

| 占位 | 含义 |
|---|---|
| `{{PLUGIN_ID}}` | manifest 中的稳定插件 ID |
| `{{HOST_NAME}}` / `{{HOST_VERSION}}` | 宿主名称与有证据的兼容/测试版本，区别二者 |
| `{{MANIFEST_PATH}}` / `{{CONFIG_PATH}}` | 相对仓库或宿主的文件路径 |
| `{{SKILL_COUNT}}` | 按真实可安装包核对的数量，不直接照搬目录项数 |
| `{{INSTALL_SCOPE}}` | 目标生态、范围或读者 |

## 架构命名

新建且采用本包约定时，用 `{{PROJECT_NAME}}-Architecture.md` 或 `{{PROJECT_NAME}}-Architecture.zh_CN.md`。组件、平台或版本写在固定后缀之前，例如 `{{PROJECT_NAME}}-{{VERSION}}-Architecture.zh_CN.md`。双语 stem 大小写一致；不要生成 `_CN`、`.zh-CN`、小写 `architecture` 或空 stem。已有项目约定无迁移任务时保留。

## 完成检查

文件名与正文同步替换。不适用的可选占位随章节删除；仍未知的事实保留明确的“待确认、影响、所需资料”，不随意填值。交付时核对残留 `{{...}}`、教学块与实际事实边界。包内模板不得写入个人机器绝对路径或真实 token/密码；实际项目名称和生产信息只按任务需要及信息范围使用。命令示例不会扩大当前执行授权。