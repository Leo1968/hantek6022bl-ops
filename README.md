# hantek6022bl-ops

[ZCode](https://zcode.ai) Agent 技能：**Hantek 6022BL / 6022BE 虚拟示波器与 16 通道逻辑分析仪的自动化操作手册**。

Hantek6022BL 是 USB 供电（无外部电源）的 PC 虚拟仪器，同一硬件两种工作模式，由启动器 **"Multi function virtual signal analyzer"** 选择：

- **Hantek6022BE**：双通道示波器（带宽 20MHz，最大实时采样 48MSa/s）
- **Hantek6022BL**：16 通道逻辑分析仪（带宽 10MHz，最大采样率 48M）

## 两条自动化路径

| 路径 | 说明 |
|---|---|
| **SDK 编程采集（首选）** | 官方 `HTMarch.dll` 提供设备打开/档位/触发/读数/校准接口，直接拿数据（见 `references/sdk-api.md` 与 `scripts/hantek_capture.py`） |
| **GUI 自动化** | 自动测量、光标、FFT、REF、保存界面等仅上位机提供，截图点击驱动（见 `references/gui-reference.md`） |

## 目录结构

```
SKILL.md                 # 技能主手册（操作流程入口）
scripts/hantek_capture.py  # SDK 采集脚本（波形获取 / CSV 导出）
references/
  ├── sdk-api.md         # HTMarch.dll API 速查
  ├── gui-reference.md   # 上位机 GUI 自动化参考
  ├── local-setup.md     # 软件/驱动安装、探头补偿、自校正
  ├── logic-analyzer.md  # 逻辑分析仪模式操作
  ├── specs.md           # 技术规格
  └── HT6022BL_SDK/      # Hantek 官方 SDK（头文件/LIB/DLL/VB、VC/LabView 示例/手册）
```

## 安装

复制本目录到 Agent 技能目录：

```
Windows:  C:\Users\<you>\.zcode\skills\hantek6022bl-ops\
```

之后在会话中提到 Hantek / 6022BL / 示波器 / 波形测量 等，即自动触发；或直接调用 `/hantek6022bl-ops`。

## 说明

- `references/HT6022BL_SDK/` 为 **Hantek 官方网站公开发布的 SDK**，版权归 Hantek 所有，此处仅随技能分发以便开箱即用（已剔除编译中间产物）。最新版本请以 [hantek.com](https://www.hantek.com) 官网为准。
- 仅清理了编译垃圾（*.pch/*.obj/*.ncb 等），SDK 源码示例与二进制保持原样。

## License

本仓库技能自创内容（`SKILL.md`、`scripts/`、`references/*.md`）以 [MIT](LICENSE) 协议发布。

`references/HT6022BL_SDK/` 目录下的 Hantek 官方 SDK（DLL/LIB/手册/示例）**不属于 MIT 协议范围**，版权归 Hantek 所有，仅按官网原样分发。
