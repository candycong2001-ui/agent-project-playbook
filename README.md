# Agent Project Playbook

> 一套面向普通用户的可安装项目协作骨架：你只描述目标，主 Agent 负责收敛、实施、验证和交付。

当前版本：`v0.4.0`

## 它解决什么

- 不要求用户先学会写完整需求、拆任务或管理多个 Agent。
- 用精简 `AGENTS.md` 和按需 Skills 约束工作方式，避免全局提示词持续膨胀。
- 用 BLUEPRINT、ARCHITECTURE、CURRENT_HANDOFF 固定项目文档节奏。
- 把 projectmem 限定为项目冷记忆；当前代码、测试和真实输出始终优先。
- 普通本地项目保持轻量，只有真实生产运行面才增加发布门禁。

## 快速开始

克隆仓库：

```bash
git clone https://github.com/candycong2001-ui/agent-project-playbook.git
cd agent-project-playbook
```

新项目先做 dry-run，不写文件：

```bash
bin/meminit /path/to/your-project your-project
```

确认没有冲突后安装：

```bash
bin/meminit /path/to/your-project your-project --apply
```

需要项目冷记忆时显式启用可选适配器；新项目和已安装 Core 的项目都可使用：

```bash
bin/meminit /path/to/your-project your-project --with-projectmem --apply
```

旧项目先生成零写入升级计划：

```bash
bin/meminit /path/to/your-project --upgrade
```

计划没有阻断项时，安全升级官方托管文件：

```bash
bin/meminit /path/to/your-project --upgrade --apply
```

常用选项：

- `--production`：增加按影响面工作的生产发布 Skill。
- `--with-projectmem`：同时安装可选的 projectmem 适配器；需要本机已有 `pjm`。
- `--upgrade`：区分官方托管文件与项目内容；增加 `--apply` 后执行无冲突升级。
- `--locale en`：生成英文项目文档；默认中文。

Playbook Core 默认零外部依赖。首次安装不覆盖任何已有文件；安全升级只更新元数据并补齐缺失的官方 Skills 和脚本，发现已有官方文件被修改时会停止。`AGENTS.md`、BLUEPRINT、ARCHITECTURE、CURRENT_HANDOFF 始终属于项目，不会被自动覆盖。显式启用 projectmem 时仍会关闭 watcher、Git hooks、历史回填、全局继承、自动捕获和 MCP 配置。

## 安装后的项目

```text
项目根目录
├── AGENTS.md                         # 当前项目薄路由
├── docs/
│   ├── BLUEPRINT.md                 # 做什么
│   ├── ARCHITECTURE.md              # 怎么组成
│   └── CURRENT_HANDOFF.md           # 现在做到哪里
├── .agents/skills/                  # 按需工作流程
├── .agent-playbook.toml             # 版本、语言和配置
└── .projectmem/                     # 可选项目冷记忆
```

`simple` 默认安装项目生命周期、多 Agent 路由和 Docs Lint。`production` 额外安装生产发布门禁；projectmem 启用时额外安装项目冷记忆 Skill。

## 工作方式

1. 模糊想法先探索，不急着创建文件或写代码。
2. 准备落地时确定本轮交付物和最小可验证闭环。
3. 主 Agent 按需调用本地 Skills 或子 Agent，并负责最终复核。
4. 交付前运行相关测试；重要工作同时更新当前交接并运行 Docs Lint。

当前证据高于历史记忆，项目之间不继承实现状态、凭据或失败经验。

## Codex 用户入口

稳定 checkout 可以激活全局 `meminit` 和 Bootstrap Skill。命令默认只显示计划：

```bash
python3 scripts/activate_user_entry.py --playbook-root "$PWD"
```

确认后增加 `--apply`；`--with-global-agents` 只在全局 `AGENTS.md` 缺失时安装，不覆盖已有个人规则。

增加 `--with-reference-scout` 可安装一次[轻量参考调研 Skill](skills/reference-first-project-scout/SKILL.md)，并只向现有全局规则补一条触发说明。它在选型未定时自动参与，不要求每次启动项目都做研究；不读取其他项目记忆，也不复制进各项目。已有规则在补充前保留备份。

### 搬迁后检查用户入口

先在新的稳定 checkout 里预览。只有原来安装了 Scout 才需要下面的 Scout 选项。检查 MCP 路径是独立的可选步骤，需要 Python 3.11 或更高版本。

```bash
python3 scripts/activate_user_entry.py --with-reference-scout --repair-broken-links
python3.11 scripts/check_mcp_paths.py "$HOME/.codex/config.toml"
```

预览列出将保留、安装或修复的链接。确认目标后给第一条命令加 `--apply`。仅修复目标已不存在且路径末尾符合 Playbook 布局的链接。已有的普通命令文件和其他有效链接会阻止操作。已有 Bootstrap 文件即使与模板不同也会保留，需手动合并。新建全局规则时仅为已安装或本次选装的 Scout 写入路由。

MCP 检查只看启用项的绝对命令路径、工作目录及本地插件市场源目录。输出列出缺失项的名称和字段，退出码 0 表示未发现缺失，1 表示路径缺失，2 表示无法检查。它不检查相对路径、PATH、插件内部命令、远端服务或认证，不改配置。缓存中的插件可能仍可使用。

## 深入阅读

- [完整协作协议](docs/PROTOCOL.zh-CN.md)
- [项目记忆模型](docs/MEMORY_MODEL.zh-CN.md)
- [主 Agent 编排模型](docs/ORCHESTRATION_MODEL.zh-CN.md)
- [Codex 适配层](docs/CODEX-ADAPTER.zh-CN.md)
- [双引擎演进蓝图](docs/EVOLUTION_BLUEPRINT.zh-CN.md)
- [平台兼容边界](docs/PORTABILITY.zh-CN.md)

仓库使用单元测试、双语 Docs Lint、Ruff 和公开文件扫描验证分发契约。贡献方式见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## License

[MIT](LICENSE)
