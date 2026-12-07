# Hantek6022BL 逻辑分析仪模式操作详解

从启动器 "Multi function virtual signal analyzer" 点击 **Hantek6022BL** 图标进入逻辑分析仪模式（标题栏 "Logic-Multi function virtual signal analyzer"），或直接运行 `Program\Hantek6022BL\LA6022.exe`（路径见 `local-setup.md` §2）。界面只有英文。

## 硬件规格与限制

- 通道数：16（Channel0 – Channel15）
- 输入电压：**0V ~ 5.5V**（严禁超出；仅接数字逻辑电平）
- 兼容电平：TTL / LVTTL / CMOS
- 最大输入阻抗：1MΩ（C=7.5pF）
- 最大采样率：48M；带宽 10MHz
- 存储深度：1M/通道
- 连接：面板**端子排（Pins）**接外围设备；附件含排线和 18 个测试夹

## 排针引脚定义：说明书没有给

两版说明书都只有一句 "Pins: connect peripheral equipment"，没有引脚图。**接线前必须对照实物**，不要凭猜测接。

说明书照片里排针是 2×10，上下各有一行丝印。照片分辨率很低，我读到的是（把握不大，没有在实物上核实）：每行两端各一个 GND，中间 8 个通道；上排从 CH0 起顺序排列，下排接续到 CH15。哪个角是第 1 针、排线朝哪个方向，从说明书无从判断。

核实之后把引脚表补在这里：

> 引脚表：待补（核实日期 ______）

## 软件界面

1. 系统主菜单（File / View / Display / Cursor / Help）
2. 工具栏
3. 控制窗口（右侧 Properties 面板）
4. 系统时间（右下角）
5. 状态栏（左下角）：显示 Running… 与当前时间
6. 波形显示区：左侧通道名称列（Channel0–15）+ 时间刻度 + 各通道波形

## 菜单系统

### File（文件）
- **Export As CSV File**：导出 CSV 格式
- **Export As TXT File**：导出 TXT 格式
- **Export As BMP File**：导出 BMP 图像
- Print…（Ctrl+P）：打印当前波形
- Print Preview：打印预览
- Print Setup：打印设置
- Exit：退出

说明书 5.2 的正文说 File 菜单可以"载入数据、保存数据"，但菜单截图里只有导出、打印和退出，没有载入项。以截图为准。

### View（视图）
- Docking Windows：显示窗口
- Status Bar：显示/隐藏状态栏
- Application Look：界面配色（蓝色/黑色/银色/浅绿色）

### Display（显示）
- Zoom In / Zoom Out / Zoom All：放大/缩小/适配显示整个波形（也可用鼠标滚轮缩放）

### Cursor（光标）
- **Source**：测量信源，从 CH0 到 CH15
- **Type**：None 取消测量 / Vertical 显示测量光标

### Help（帮助）
- About / Content

## 工具栏（左→右）

Export CSV → Export TXT → Export BMP → Print → Print Preview → Print Setup → Zoom In → Zoom Out → Zoom All → Cursor → None(取消测量) → About → **Capture（捕获波形）**

## 控制面板（Properties）

| 属性 | 含义 |
|---|---|
| Hantek6022BL(1.0.1) | 软件名称与版本 |
| Sample Length | 采样点长度（最大 1M） |
| Sample Rate | 采样率（最大 48M） |

下拉框里具体有哪些档位，说明书没有列；界面截图显示的是 1M / 1M。SDK 的逻辑分析仪码表是 48M、16M、8M、4M、1M、500K、200K、100K 八档，可以参考。

采集前先按目标信号设置这两项。总捕获时长 = 采样长度 / 采样率。采样率取信号最高频率的 4~10 倍以上为宜（经验值，说明书没有写）；采样率提上去之后，要覆盖同样长的时间就得加大采样长度。

## 状态栏：联机还是模拟

说明书说状态栏表示联机运行或模拟运行。采集前按 `local-setup.md` §4 确认硬件在线，并核对上位机显示为联机。使用 SDK 时可用 32 位 Python 运行 `scripts/hantek_capture.py --check --mode la` 确认逻辑分析仪模式可选择。

## 测量流程

1. 点击 **Cursor** 菜单（或工具栏光标图标），选择信源通道与 Vertical 类型。
2. 在波形区**点击**测量的起始位置。
3. **移动鼠标**到测量终点位置。
4. 读数形如 `Cursor: ΔTime=+976.00uS, ΔFrequency=1.025KHz, ΔTransition=2, ΔCycles=1`
   - **Time**：光标间时间差
   - **Frequency**：测量频率（1/ΔTime）
   - **Transition**：两测量线之间的跳变次数
   - **Cycles**：完整周期数

## 用 SDK 采集逻辑分析仪数据

逻辑分析仪同样可以走 SDK，不依赖界面：

```
python scripts/hantek_capture.py --mode la --timediv 1 --out la.csv
```

16MSa/s，CSV 每行是 16 个通道的 0/1 电平加一个 `raw_word`。须 32 位 Python，见 `local-setup.md` §1；码表见 `sdk-api.md`。

## 典型任务配方

### 配方 LA-1：捕获并导出数字信号
1. 对照实物确认排针引脚定义，接好待测数字电路（地线先接）。
2. 确认设备在线。
3. 控制面板设 Sample Length 与 Sample Rate。
4. 点工具栏 **Capture** 捕获波形，状态栏 Running… → 完成后波形显示。
5. 滚轮/Zoom 调整观察区间。
6. File → Export As CSV/TXT/BMP 导出。

### 配方 LA-2：测信号频率与跳变
1. Cursor → Source 选目标通道，Type=Vertical。
2. 点击波形一个上升沿为起点，移动到下一个同向上升沿为终点。
3. 读 ΔTime 与 ΔFrequency；ΔTransition 为偶数次跳变、ΔCycles≥1 表示跨过完整周期。
