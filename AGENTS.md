# AGENTS.md

本仓库是一个 **Agent Skill**（SKILL.md 规范），主题：Hantek 6022BL/6022BE 虚拟示波器与 16 通道逻辑分析仪的自动化操作。

## 内容地图

- `SKILL.md` —— 技能入口：操作流程、硬性限制与安全红线（frontmatter 的 `description` 即触发条件）
- `references/local-setup.md` —— 动手前必读：32 位 Python、DLL 版本选择、驱动绑定与排障
- `references/sdk-api.md` —— HTMarch.dll API 签名、码表、返回值
- `references/gui-reference.md` —— 上位机 GUI 自动化：控件名称对照、读数位置、20 项测量定义
- `references/logic-analyzer.md` —— 逻辑分析仪模式
- `references/specs.md` —— 完整技术指标
- `scripts/hantek_capture.py` —— SDK 采集脚本（`--check --mode scope|la` 自检，波形获取与 CSV 导出）
- `references/HT6022BL_SDK/` —— Hantek 官方 SDK 原件（版权归 Hantek，见 README License 说明）

## 接入方式

- **支持 Skills 的环境**（Claude Code、ZCode 等）：将本目录复制到对应 skills 目录（如 `~/.claude/skills/`、`~/.zcode/skills/`），会话中提到 Hantek / 示波器 / 波形测量等即自动触发。
- **Codex 等基于 AGENTS.md 的环境**：将 `SKILL.md` 的关键内容（触发条件、安全红线、操作流程）按需并入你的 `AGENTS.md`，并在使用时让 Agent 按需读取 `references/` 与 `scripts/`。

## 使用要求

- `HTMarch.dll` 为 32 位 DLL：必须用 **32 位 Python** 加载（`scripts/hantek_capture.py --check` 可自检）。
- 操作仪器前先阅读 `SKILL.md` 第 0 节「硬性限制与安全红线」。
