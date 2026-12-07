# 本机环境实况（Windows 11 家庭版 x64，2026-11-25 核实）

这是一份**会过期的快照**。与实机不符时以实机为准，并更新本文件。

每条事实标注来源：

- **[说明书]** 用户说明书
- **[安装包]** 本机已安装文件、驱动、注册表的只读核查
- **[推断]** 我的判断，未经实机验证
- **[实测]** 当前解释器检测或实机自检记录

## 1. 运行 SDK 脚本的前置条件

`scripts/hantek_capture.py` 需要 32 位 x86 Python，因为 `HTMarch.dll` 是 32 位 DLL。

[实测 2026-12-07] IAP0626 已有 Python 3.14.10（32 位 x86），位于 `D:\IAP0626\tmp\hantek-python\python-3.14.10-embed-win32\python.exe`。IAP0626 的项目技能入口会直接调用此解释器。直接使用本技能时也可用该 `python.exe` 的完整路径。若路径改变，用 `struct.calcsize("P") == 4` 核实所选解释器的位数。

用 `--check --mode scope` 或 `--check --mode la` 核对对应模式，脚本会依次核对解释器和 DLL、打开设备并选择模式。Codex 沙箱内曾发生 Windows 已识别仪器、SDK 却返回 0 的情况；经授权在沙箱外复测，两种模式均通过。

## 2. 安装位置与启动方式

[安装包] 2026-11-04 09:50 由 `%USERPROFILE%\Downloads\HT6022BL_Software\Setup.exe` 安装到 `C:\Program Files (x86)\Hantek6022BL\`，安装器登记的版本是 1.0.1。说明书截图里的安装目录是 `E:\Program Files\Hantek6022B`，不要照抄。

| 用途 | 路径（相对安装根目录） | 说明 |
|---|---|---|
| 启动器 | `StartDlg.exe` | 即 "Multi function virtual signal analyzer" 对话框，按 `ProductInfo.ini` 列出下面两个程序 |
| 示波器上位机 | `Program\Hantek6022BE\Haers.exe` | 文件描述 Scope；语言文件在 `Language\*.lug` |
| 逻辑分析仪上位机 | `Program\Hantek6022BL\LA6022.exe` | 文件描述 LA6022 |
| 驱动 | `Driver\`、`Bin\dpinst.exe`、`Bin\dpinst64.exe`、`Bin\DriverSelfInstall.exe` | |
| 桌面快捷方式 | `%USERPROFILE%\OneDrive\Desktop\Hantek6022BL.lnk` | |

[安装包] 两个上位机和它们目录下的 DLL 全部是 32 位（x86）。
[安装包] `Program\Hantek6022BL\SaveFile\` 下有两个 2026-11-24 写入的 `*.set`（各 14 字节）。
[推断] 这是逻辑分析仪"保存设置"的落盘位置；文件格式没有解析。

驱动上位机时直接启动对应的 exe，不必先点桌面图标再在启动器里选。

## 3. HTMarch.dll 有多个版本，选错会失败

[安装包] 本机有三种构建，全部 32 位：

| 位置 | 大小 / 日期 | 导出函数 | 适用 |
|---|---|---|---|
| 本 skill 内置 SDK：`references/HT6022BL_SDK/SDK_6022BL/VB/HTMarch.dll` | 16896 B / 2014-02-14 | 14 个，含 `dsoReadHardData` 和 `dsoReadHardData_LA` | 示波器 + 逻辑分析仪；SDK 手册描述的就是它 |
| `Program\Hantek6022BL\HTMarch.dll`（逻辑分析仪上位机目录） | 16896 B / 2014-02-13 | 14 个，同上 | 示波器 + 逻辑分析仪 |
| `Program\Hantek6022BE\HTMarch.dll`（示波器上位机目录） | 18944 B / 2016-03-15 | 19 个，**没有 `dsoReadHardData_LA`** | 仅示波器 |

[安装包] 内置 SDK 里 `SDK_6022BE\Labview\` 和 `SDK_6022BL\LabView\` 的拷贝与 VB/VC 目录的拷贝不是同一个文件，但只差 31 字节（链接时间戳、校验和、一段 17 字节数据）。
[推断] 功能上可以视为等同；脚本默认用的是 VB 目录那份。

脚本按内置 SDK、逻辑分析仪上位机目录、示波器上位机目录的顺序，选择第一个架构为 32 位 x86 且导出齐全的 DLL。`--sdk-dir` 可指定优先检查的目录。显式传 `--dll` 时仅检查指定文件。

## 4. 驱动：两个驱动包并存

[安装包] 本机是 Windows 11 家庭版 64 位（10.0.26300）。[说明书] 只列到 Win8，截图里也只装了一个 X86 驱动（`Hantek6022USBX86.SYS`），与现状差别很大。

设备用两个硬件 ID 枚举，各对应一个驱动：

| 硬件 ID | 软件自带 INF 里的名称 | 软件自带 INF 的服务名 | Win11 驱动包的服务名 |
|---|---|---|---|
| `USB\VID_04B4&PID_602A` | Hantek6022BL DRIVER 1 | `Hantek6022BL1` | `DSO6CDE1` |
| `USB\VID_04B5&PID_602A` | Hantek6022BL DRIVER 2 | `Hantek6022BL2` | `DSO6CDE2` |

驱动存储里有两个包：

| 包 | 来源 | DriverVer | 设备管理器显示名 |
|---|---|---|---|
| `oem61.inf` | `%USERPROFILE%\Downloads\Hantek6022BL驱动程序-Win11\`（Cypress 2017 年生成的 INF） | 2017-09-11, 3.4.7.000 | Hantek6022BL |
| `oem96.inf` | 软件安装器的 `Driver\Hantek6022BL.inf` | 没有 DriverVer | Hantek6022BL DRIVER 1 / DRIVER 2 |

2026-11-25 的绑定情况（设备当时未连接，四个实例都是 phantom）。实例 ID 末尾的 `&4`、`&6` 是缩写，完整形式类似 `USB\VID_04B5&PID_602A\5&C99FFEC&0&6`：

| 实例 | 绑定的 INF | 服务 |
|---|---|---|
| `USB\VID_04B5&PID_602A\…&4` | oem61.inf | DSO6CDE2 |
| `USB\VID_04B5&PID_602A\…&6` | oem96.inf | Hantek6022BL2 |
| `USB\VID_04B4&PID_602A\…&4` | oem61.inf | DSO6CDE1 |
| `USB\VID_04B4&PID_602A\…&6` | oem61.inf | DSO6CDE1 |

[安装包] 最近一次连接是 2026-11-24 17:31:57 到 17:43:21（`VID_04B5` 实例）。
[安装包] `C:\Windows\System32\Drivers\Hantek6022BLAMD641.SYS` 是 Win11 驱动包的版本（40560 字节）；`Hantek6022BLAMD642.SYS` 仍是 2016 年软件包的版本（24800 字节）。两份都带微软 WHCP 签名。
[安装包] `Setup.exe` 是 32 位进程，它写到 `System32\Drivers` 的 8 个文件实际落在 `C:\Windows\SysWOW64\drivers\`；`System32\Drivers` 里只有上面那两个。
[推断] 两个驱动二进制版本不一致有没有影响、上位机与 SDK 在 oem61 绑定下是否正常，都没有验证。插上设备后如果上位机取不到数据或 `dsoOpenDevice` 返回 0，先查这一项。

排障时**按硬件 ID 核对，不要按显示名**。显示名取决于当前绑定的是哪个驱动包，所以设备管理器里出现的可能是 "Hantek6022BL" 或 "Hantek6022BL DRIVER 2"，而不是说明书里的 "Hantek6022BE USB DRIVER 1/2"。

```powershell
# 设备是否在线、当前显示名
Get-PnpDevice | Where-Object InstanceId -match 'VID_04B4&PID_602A|VID_04B5&PID_602A' |
  Format-List Status, Present, FriendlyName, InstanceId

# 某个实例当前绑定的是哪个驱动包（InstanceId 取上一条的输出）
Get-PnpDeviceProperty -InstanceId '<InstanceId>' |
  Where-Object KeyName -in 'DEVPKEY_Device_DriverInfPath','DEVPKEY_Device_Service' |
  Format-Table KeyName, Data
```

## 5. 示波器上位机的语言文件

[安装包] `Program\Hantek6022BE\Language\` 下有 5 个 `.lug`：英、简中、繁中、法、德。文件是 UTF-16 编码的 INI（`[App]` 段，`编号=文字`）。
界面名称以这些文件为准，整理好的对照表在 `gui-reference.md`；上位机升级后重新读这两个文件核对：

```powershell
Get-Content "${env:ProgramFiles(x86)}\Hantek6022BL\Program\Hantek6022BE\Language\Lan_English.lug" -Encoding Unicode
```

## 6. 首次实机运行记录

- [x] 2026-12-07 使用项目的 32 位 Python 和内置 SDK 在沙箱外运行两种模式的 `--check`，均成功打开设备索引 0 并选择对应模式。
- [ ] `dsoGetCalLevel` 的实际返回值（填到 `sdk-api.md`）。
- [ ] `dsoReadHardData` 成功时的返回值，以及 `--dislen` 取不同值时有没有差别。
- [ ] 两个上位机在当前驱动绑定下能否正常取数。
- [ ] 设备管理器里的最终显示名与绑定情况（更新 §4）。
