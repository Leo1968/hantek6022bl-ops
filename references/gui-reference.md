# 上位机界面名称对照与测量定义

示波器上位机默认英文，菜单可以切成中文。截图里出现哪种文字取决于当前语言，所以两种名称都要认得。

下表取自已安装上位机的语言资源 `Program\Hantek6022BE\Language\Lan_English.lug` 与 `Lan_Chinese_S.lug`，并与说明书逐项核对过（读取命令见 `local-setup.md` §5）。逻辑分析仪上位机只有英文界面。

## 1. 菜单（示波器）

| 英文 | 中文 | 子项（英 / 中） |
|---|---|---|
| File | 文件 | Save Data / 保存数据（Ctrl+S）；Save Setup / 保存设置；Load Data / 加载数据（Ctrl+L）；Load Setup / 加载设置；Print… / 打印（Ctrl+P）；Print Preview / 打印预览（Ctrl+V）；Print Setup / 打印设置；Exit / 退出（Ctrl+E） |
| View | 视图 | Toolbar / 工具栏；Status Bar / 状态栏；Control Window / 控制窗口（Ctrl+W）；Measure Window / 测量窗口（Ctrl+M）；Output Window / 输出窗口（Ctrl+O） |
| Horizontal | 水平 | Time/DIV / 秒/格；Format / 格式 |
| Vertical | 垂直 | CH1、CH2 各三项：ON / 打开；Volt/DIV / 伏/格；Invert / 反相 |
| Trigger | 触发 | Mode / 模式 → Edge / 边沿；Sweep / 方式 → AUTO、NORMAL、SINGLE / 自动、普通、单次；Source / 信源；Slope / 边沿类型 → Rise、Fall / 上升沿、下降沿 |
| Display | 显示 | Type / 类型 → Vectors、Dots / 矢量、点；Grid / 网格（Ctrl+G）；Intensity / 亮度调整（Ctrl+I） |
| Cursor | 光标 | Source / 信源 → CH1、CH2；Type / 类型 → None、Cross、Vertical、Horizontal / 关闭、交叉、垂直、水平 |
| Utility | 辅助 | Calibrate / 自校正（Ctrl+Alt+C）；Default Setup / 默认设置（Ctrl+F）；Interpolation / 差值 → Step、Line、Sin(x)/x / 台阶、斜线、正弦；Language / 语言 |
| Help | 帮助 | Content / 内容（F1）；About… / 关于 |

只有这 9 个菜单。说明书里出现的"设置 → 垂直系统"和"获取 → 自动设置"是残留写法，软件里没有"设置"和"获取"这两个菜单。

## 2. 右侧 Control Panel（示波器）

| 分组 | 英文标签 | 中文标签 |
|---|---|---|
| Horizontal | Time/DIV、Format | 秒/格、格式 |
| Vertical（CH1、CH2 各一组） | 通道复选框、伏格下拉、探头系数下拉、Invert | 同左、反相 |
| Trigger | Trigger Mode、Trigger Sweep、Trigger Source、Trigger Slope | 触发模式、触发方式、触发信源、边沿类型 |

## 3. 读数位置（截图核对用）

| 位置 | 内容 |
|---|---|
| 波形区左上角 | 触发状态：`AUTO` / `Trig'D` / `WAIT` / `STOP` |
| 波形区右上角 | 触发源与触发电平，如 `CH1 376mV`；旁边的图标就是可以拖动的触发电平标志 |
| 波形区左边缘 | 黄色 `1`、绿色 `2`：CH1、CH2 的零电平标志 |
| 波形区底部 | `CH1 ∼ 2.00V`、`CH2 ∼ 2.00V`、`Time 50.00us`、`Sample Rate 1MHz` |
| 波形区左下角 | 光标测量读数，如 `Cursor: ΔTime=994uS, ΔFrequency=1.006KHz` |
| 主窗口底部状态栏 | 左侧运行状态（`Running`），右侧系统时间 |

说明书把左上角那个叫"触发状态"，把光标读数说成"显示在状态栏上"。按截图，它们分别在波形区内和波形区左下角，与主窗口底部的状态栏不是同一处。

## 4. 工具栏（示波器）

说明书没有逐个说明工具栏按钮，主界面截图里有 17 个。语言资源里出现的按钮提示文字如下；哪个图标对应哪条提示，以鼠标悬停为准：

| 英文提示 | 中文提示 | 作用 |
|---|---|---|
| Autosetup | 自动设置 | AUTO 按钮 |
| Run / Stop | 运行 / 停止 | 开始、停止采集 |
| MATH | 数学 | 打开数学窗口（运算与 FFT） |
| REF | 参考 | 打开参考波形窗口 |
| Load Data / Save Data | 加载数据 / 保存数据 | 波形文件 |
| Factory Setup | 出厂设置 | 恢复默认设置 |
| Cross cursor / Vertical cursor / Horizontal cursor / None cursor | 交叉 / 垂直 / 水平 / 关闭光标测量 | 切换光标类型 |
| Vectors / Dots | 矢量 / 点 | 显示类型 |
| Step / Line / SinX/x | 台阶 / 斜线 / 正弦 | 插值方式 |
| Intensity | 亮度调整 | |
| Print | 打印 | |
| Help | 帮助 | |

## 5. 自动测量（20 项）：名称与定义

在 **Measure Window / 测量窗口**（Ctrl+M）里，先在窗口顶部的下拉框选信源（CH1 / CH2），再在树里勾选项目（Type → Vertical / Horizontal）。结果出现在 **Output Window / 输出窗口**（Ctrl+O）。

定义取自说明书 §3.5.2。SDK 没有测量接口，用原始样本自己算时照此实现：

| 英文 | 中文 | 定义 |
|---|---|---|
| Maximum | 最大值 | 波形最高点对地（GND）的电压 |
| Minimum | 最小值 | 波形最低点对地的电压 |
| Peak to Peak | 峰峰值 | 最高点到最低点的电压 |
| Top | 顶端值 | 波形平顶对地的电压 |
| Base | 底端值 | 波形平底对地的电压 |
| Middle | 中间值 | 顶端值到底端值的 50% |
| RMS | 有效值 | 整个波形的均方根值 |
| Amplitude | 幅度 | 顶端值到底端值的电压 |
| Mean | 平均值 | 整个波形信号的平均幅值 |
| Cycle Mean | 周期平均值 | 1 个周期内信号的平均幅值 |
| Positive Overshoot | 过冲 | （最大值 − 顶端值）/ 幅值 |
| Negative Overshoot | 预冲 | （最小值 − 底端值）/ 幅值 |
| Period | 周期 | 采集一个周期波形所需的时间 |
| Frequency | 频率 | 周期的倒数 |
| Rise Time | 上升时间 | 幅度从 10% 上升到 90% 所经历的时间 |
| Fall Time | 下降时间 | 从 90% 下降到 10% 所经历的时间 |
| + Duty Cycle | 正占空比 | 正脉宽 / 周期 |
| − Duty Cycle | 负占空比 | 负脉宽 / 周期 |
| + Pulse Width | 正脉宽 | 正脉冲在 50% 幅度处的脉冲宽度 |
| − Pulse Width | 负脉宽 | 负脉冲在 50% 幅度处的脉冲宽度 |

幅度是顶端到底端、不含过冲；峰峰值是最高到最低、含过冲。方波上两者不相等。
顶端值、底端值的统计算法说明书没有给，英文版只写了 "Measured over the entire waveform"。

**清除测量**（Clear Measure）清除界面上所有测量项目。两版说明书都没写按钮在哪；截图中与它对应的图标（绿勾加星芒）也出现在测量窗口树的 Vertical / Horizontal 分组标题旁。以实机为准。

## 6. 光标、数学运算与 FFT

光标（Cursor → Type）：

- **Vertical**：两条竖线，读 ΔTime 与 ΔFrequency
- **Horizontal**：两条横线，读 ΔVoltage
- **Cross**：十字线，同时读两者

操作是在波形区按下、拖动、释放。说明书 §3.5.1 的文字把垂直、水平两种光标的作用写反了，§4.5 测电压的步骤又写成"垂直光标出现"。以截图和读数为准。

数学窗口的标题是 **Math / 数学**（工具栏 `x÷` 图标）：

| 英文 | 中文 | 取值 |
|---|---|---|
| ON / OFF | 开/关 | 打开或关闭 MATH 通道 |
| Operate | 操作 | A+B、A−B、A×B、A/B、FFT |
| Source A / Source B | 信源A / 信源B | CH1、CH2 |
| VOLT / DIV | 伏/格 | MATH 通道的垂直刻度 |

选 FFT 后多出 **Window / 加窗** 和 **Scale / 刻度** 两项，另有垂直刻度、水平刻度。中文版截图展示的取值是 Rectangle 和 Vrms；英文版附录列出的窗函数有 Rectangular、Hanning、Hamming、Blackman 四种。刻度的其他取值两版都没写。

参考波形窗口的标题是 **REF / 参考**，有开/关、Load / 加载、伏格、秒格、Ref Data Length / 数据长度。

## 7. 对话框与提示文字

| 场景 | 英文原文 | 中文原文 |
|---|---|---|
| 自校正弹窗（标题 Calibration / 自校正） | It is strongly recommanded that zero calibration performed after several minutes by power up, and you should short CH1/CH2 input signal by connecting CH1/CH2 terminal to the GND terminal during the calibration process. | 请务必保证自校正期间通道的输入端不要输入任何信号.这个过程将花费几秒种时间,请耐心等待! |
| 保存数据超出 CSV 上限 | The length of acquisition data is bigger than the maximum length-65535 of CSV file, so it must be filtered to save. Be sure to save? | 采集数据长度大于CSV文件的最大长度65535，必须筛选数据才能保存，确定保存吗? |
| 方波输出 | Square Output (100Hz - 50KHz) | 方波输出 (100Hz - 50KHz) |
| 恢复默认设置的确认 | Do you want to load default setup? | 确定加载默认设置吗? |
| 打印预览生成的报告 | Test Report；NOTE :；Date；Time | 测试报告；附 :；日期；时间 |

英文原文里的 "recommanded" 是软件原有的拼写，照录。

## 8. 两个容易误判的地方

**语言资源里有、但本机型没有的功能。** 资源里存在 DC / AC / GND 耦合、Pulse / Video 触发、ALT 等字符串，那是多型号共用的资源。本机型只有 DC 耦合和边沿触发（说明书明确），界面上没有这些选项。

**语言菜单到底有几种语言。** 中文版说明书说 3 种，英文版说 4 种，安装目录有 5 个语言文件（英、简中、繁中、法、德），语言资源里语言菜单只列了 "Default(English)" 一项。实际能选几种以实机菜单为准。
