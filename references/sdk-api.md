# Hantek6022BL SDK（HTMarch.dll）编程参考

来源：官方 SDK 包，已内置在本 skill 的 `references/HT6022BL_SDK/`（`SDK_6022BE` 与 `SDK_6022BL` 两套）。两套的 `Header/HTMarch.h` 完全相同，共声明 10 个函数；手册各自附带，各有英文版和中文版 PDF。BE 版手册讲 8 个函数（不含 `dsoSetSquareFreq` 和 `dsoReadHardData_LA`），BL 版手册只讲逻辑分析仪用到的 4 个。

SDK 覆盖**采集链路**：打开设备、档位设置、触发、读数、零偏校准。自动测量、光标、FFT、保存界面不在 SDK 文档里——要么按 `gui-reference.md` 的定义自己算，要么用上位机。

本页的签名和码表已与头文件、两版手册逐项核对。返回值的实际含义（尤其是三个校准函数）没有经过实机验证。

## DLL 清单与调用要求

| DLL | 用途 |
|---|---|
| **HTMarch.dll** | 设备控制核心（本参考主体） |
| HTDisplayDll.dll | 波形绘制辅助（Y-T/X-Y/LA 方波绘制），仅供自绘界面用；头文件 `Header/HTDisplayDll.h` |

- **32 位 DLL（x86）**：调用进程必须是 32 位。Python 需 32 位版（`struct.calcsize("P")==4`）；64 位进程加载会直接失败。本机有没有见 `local-setup.md` §1。
- 调用约定：`__stdcall`（头文件里是 `WINAPI`；ctypes 用 `WinDLL`）。
- 头文件中**没有**关闭设备函数；进程退出即释放。
- 本机有多份 `HTMarch.dll`，导出函数不尽相同，选错会失败，见 `local-setup.md` §3。`scripts/hantek_capture.py` 默认用内置 SDK 那份。
- 示例代码：示波器在 `SDK_6022BE/VCPrj/`、`SDK_6022BE/VBPrj/`；逻辑分析仪在 `SDK_6022BL/VC/VC6022/`、`SDK_6022BL/VB/`；LabVIEW 为 `Labview.vi` 和 `LabView6022BL.vi`。

## API 一览（均为 stdcall）

| 函数 | 签名 | 返回值 |
|---|---|---|
| dsoOpenDevice | (ushort DeviceIndex) | 1=已连接；0=未连接。第一台设备索引 0，多台递增 |
| dsoChooseDevice | (ushort DeviceIndex, short nType) | 1=成功；0=失败。**nType: 0=逻辑分析仪6022BL，1=示波器6022BE** |
| dsoSetVoltDIV | (ushort DeviceIndex, int nCH, int nVoltDIV) | 1=成功；0=失败。nCH: 0=CH1，1=CH2 |
| dsoSetTimeDIV | (ushort DeviceIndex, int nTimeDIV) | 1=成功；0=失败 |
| dsoReadHardData | （示波器读数，见下） | 手册列 `-1` 为失败。官方示例与脚本以正值确认成功 |
| dsoReadHardData_LA | （逻辑分析仪读数，见下） | 手册列 `-1` 为失败。官方示例与脚本以正值确认成功 |
| dsoGetCalLevel | (ushort DeviceIndex, short* level, short nLen) | **成功值有歧义，见下节**。nLen=32 |
| dsoSetCalLevel | (ushort DeviceIndex, short* level, short nLen) | 同上。nLen=32，把校准数据写入设备 |
| dsoCalibrate | (ushort DeviceIndex, int nTimeDIV, int nCH1VoltDIV, int nCH2VoltDIV, short* pCalLevel) | 同上。零基准偏移时才需调用 |
| dsoSetSquareFreq | (ushort DeviceIndex, int nFreq) | 设置 CAL 补偿方波频率。SDK 手册未说明单位和返回值。脚本仅在示波器模式接受 `--calfreq`，暂按返回 `1` 允许继续采集。请求单位推定为 Hz，实际频率须测量确认 |

`dsoChooseDevice` 的第二个参数，头文件写的是 `USHORT deviceType`，手册写的是 `short nType`。取值只有 0 和 1，两种声明都可以。官方示例不检查它的返回值，脚本会检查。

## 三个校准函数的返回值：中英文手册说法相反

| 函数 | 中文版手册 | 英文版手册 | 官方示例 |
|---|---|---|---|
| dsoGetCalLevel | 失败返回 0，成功返回非 0 | zero (0) for success, non-zero for failure | 不检查返回值 |
| dsoCalibrate | 同上 | 同上 | 不检查 |
| dsoSetCalLevel | 同上 | 同上 | 不检查 |

两版手册互相矛盾，示例代码又不给答案，**从文档无法确定**。脚本因此只打印返回值，不作成败判断。

拿到设备后跑一次示波器采集，把实际返回值记在这里，再决定怎么判断：

> 实测：dsoGetCalLevel 返回 ______（日期 ______，DLL ______）

英文版手册另有一处笔误：`dsoSetVoltDIV` 的返回值写成 "one (0) for setup success"。按中文版和上下文，应是 1 成功、0 失败。

## 码表（BE 与 BL 不同，切勿混用！）

### 电压档位 nVoltDIV（仅示波器模式）

| 码 | 档位 | 码 | 档位 |
|---|---|---|---|
| 0 | 20mV/DIV | 4 | 500mV/DIV |
| 1 | 50mV/DIV | 5 | 1V/DIV |
| 2 | 100mV/DIV | 6 | 2V/DIV |
| 3 | 200mV/DIV | 7 | 5V/DIV |

### 采样率档位 nTimeDIV —— 示波器（SDK_6022BE 手册）

| 码 | 采样率 |
|---|---|
| 0~10 | 48MSa/s |
| 11 | 16MSa/s |
| 12 | 8MSa/s |
| 13 | 4MSa/s |
| 14~24 | 1MSa/s |
| 25 | 500KSa/s |
| 26 | 200KSa/s |
| 27 | 100KSa/s |

### 采样率档位 nTimeDIV —— 逻辑分析仪（SDK_6022BL 手册）

| 码 | 采样率 |
|---|---|
| 0 | 48MSa/s |
| 1 | 16MSa/s |
| 2 | 8MSa/s |
| 3 | 4MSa/s |
| 4 | 1MSa/s |
| 5 | 500KSa/s |
| 6 | 200KSa/s |
| 7 | 100KSa/s |

## dsoReadHardData（示波器采集）

```c
short dsoReadHardData(
    unsigned short DeviceIndex,
    short* pCH1Data,        // CH1 缓冲区
    short* pCH2Data,        // CH2 缓冲区
    unsigned long nReadLen, // 读取长度
    short* pCalLevel,       // 校准数据（dsoGetCalLevel 取得，32 项）
    int nCH1VoltDIV, int nCH2VoltDIV,
    short nTrigSweep,   // 0=AUTO; 1=Normal; 2=Single(单次)
    short nTrigSrc,     // 0=CH1; 1=CH2
    short nTrigLevel,   // 触发电平，ADC 计数 0~255
    short nSlope,       // 0=上升沿; 1=下降沿
    int nTimeDIV,       // 采样率档位（BE 表）
    short nHTrigPos,    // 水平触发位置 0~100（%）
    unsigned long nDisLen,        // 显示长度
    unsigned long *nTrigPoint,    // [出参] 触发点索引
    short nInsertMode); // 插值 0=Step; 1=Line; 2=SinX/X
```

官方示例取 `nReadLen=10240`、`nDisLen=10000`、`nTrigLevel=64`、`nHTrigPos=50`、`nInsertMode=0`。手册将非 `-1` 列为成功，官方示例以 `nRe > 0` 确认读数。返回 `0` 的含义待实机确认。脚本在两种模式都采用示例判据，成功时将实际返回值写进 CSV 头的 `readret=`。`nDisLen` 默认等于 `nReadLen`，可用 `--dislen` 复现示例取值。

## dsoReadHardData_LA（逻辑分析仪采集）

```c
short dsoReadHardData_LA(
    unsigned short DeviceIndex,
    short* pData1,          // CH0~CH7：每样本一字节位掩码，bit0=CH0 … bit7=CH7
    short* pData2,          // CH8~CH15：bit0=CH8 … bit7=CH15
    unsigned long nReadLen,
    int nTimeDIV);          // 采样率档位（BL 表）
```

解码：`CHn(t) = (buf[n<8 ? d1 : d2][t] >> (n % 8)) & 1`。

## 标准调用序列（来自 SDK 官方示例）

### 示波器初始化 → 采集（VC/VB 示例值）

```c
short cal[32];
if (dsoOpenDevice(0) == 1) {
    dsoChooseDevice(0, 1);            // 示波器模式
    dsoGetCalLevel(0, cal, 32);       // 取校准数据（每次开机取一次即可）
    dsoSetVoltDIV(0, 0, 5);           // CH1 1V/DIV
    dsoSetVoltDIV(0, 1, 5);           // CH2 1V/DIV
    dsoSetTimeDIV(0, 14);             // 1MSa/s
}
// 采集（AUTO + CH1 上升沿示例，10k 点）
ULONG trigPoint = 0;
short re = dsoReadHardData(0, ch1, ch2, 10240, cal, 5, 5,
              0 /*AUTO*/, 0 /*CH1*/, 64 /*电平*/, 0 /*上升沿*/,
              14, 50 /*水平位置%*/, 10000 /*显示长*/, &trigPoint, 0);
```

### 零偏校准（仅当零基准偏移时）

```c
short nLevel[32];
dsoCalibrate(0, 11, 5, 5, nLevel);   // 校准，取得数据
dsoSetCalLevel(0, nLevel, 32);       // 写回设备，以后 dsoGetCalLevel 直接可用
```

### 逻辑分析仪初始化 → 采集

```c
if (dsoOpenDevice(0) == 1) {
    dsoChooseDevice(0, 0);            // 逻辑分析仪模式
    dsoSetTimeDIV(0, 1);              // 16MSa/s（BL 表）
}
short re = dsoReadHardData_LA(0, d1, d2, 10240, 1);
```

## 数据与换算要点（诚实边界）

- 示波器样本为 8bit 量化（short 缓冲存 0–255 计数），零电平中值 ≈128（经 pCalLevel 校正后仍以此量级参考）。**SDK 手册未文档化 counts→伏特换算系数**，勿凭猜测硬编码：用 CAL 端已知方波（默认 1kHz/2Vpp）实测标定 counts/V 后再换算。
- 触发电平 nTrigLevel 0–255 与样本同量纲（ADC 计数），64 ≈ 1/4 满幅。
- nReadLen 官方示例用 10240；存储深度上限 1M/通道，长采集按需加大并确认内存。
- 多台设备：DeviceIndex 按插入顺序 0、1、2…。
- 两种读取函数遇到非正值时可按配置延时重试。`--attempts` 指总尝试次数（包含首次，默认 5），`--retries` 保持相同语义。用尽尝试后报告最后一次返回值并退出。
- 示波器任一样本超出 0–255 时，脚本报告样本索引和两通道读数，返回采集失败（退出码 5），不会生成 CSV。
- 逻辑分析仪的 SDK 读数接口没有示波器触发、垂直或显示参数。`--mode la` 显式接收到此类参数时返回参数错误（退出码 2）。

## 未文档化的接口

**HTMarch.dll 里有、头文件和手册里没有的导出**（内置 SDK 那份就有）：`dsoGetPackageSize`、`dsoStartDeviceCollect`、`dsoOpenFlashLight`、`dsoCloseFlashLight`。示波器上位机目录那份另有 `dsoPen*` 系列。没有签名资料，不要调用。

**上位机自带的实现库**（`Program\Hantek6022BE\`，均为 32 位，无头文件、无文档）：

| DLL | 导出 | 对应的上位机功能 |
|---|---|---|
| MeasDll.dll | `CalMaxVolt`、`CalMinVolt`、`CalVpp`、`CalTopVolt`、`CalBaseVolt`、`CalMidVolt`、`CalRMS`、`CalAmplitude`、`CalMean`、`CalCMean`、`CalPreShoot`、`CalOverShoot`、`CalPeriod`、`CalFrequency`、`CalRiseTime`、`CalFallTime`、`CalPDutyCycle`、`CalNDutyCycle`、`CalPPulseWidth`、`CalNPulseWidth`、`CursorVoltage`、`CursorTime`、`CursorFrequency`、`CursorTraceVoltage`、`CursorFFTFrequency`、`FindPeriod`、`GetAmpData`、`GetMaxMinData`、`PreMeas` 等（共 34 个） | 20 项自动测量与光标 |
| HTFFTDll.dll | `dsoHTFFT` | FFT |
| HTSoftDll.dll | `dsoSFInsertDataStep`、`dsoSFInsertDataLine`、`dsoSFInsertDataSin`、`dsoSFMathOperate`、`dsoSFGetFFTSrcData`、`dsoSFGetSampleRate`、`dsoSFFindTrigger` 等（共 23 个） | 插值、数学运算、FFT 源数据、软件触发 |

"SDK 没有测量/光标/FFT 接口"这句话只对**官方文档覆盖的范围**成立。这些库确实实现了那些功能，但函数签名未知，猜着调用会崩溃或返回垃圾数据。要用，先从上位机反推出签名。

## 与 GUI/说明书概念对照

| GUI 概念 | SDK 对应 |
|---|---|
| 秒/格 时基 | nTimeDIV 采样率档位（两者联动，SDK 只暴露采样率） |
| 触发方式 自动/普通/单次 | nTrigSweep 0/1/2 |
| 边沿类型 ± | nSlope 0/1 |
| 触发图标拖动设电平 | nTrigLevel 0–255 计数 |
| 触发位置的水平位置 | nHTrigPos 0–100 |
| 差值 台阶/斜线/正弦 | nInsertMode 0/1/2 |
| 自校正 | dsoCalibrate + dsoSetCalLevel（[推断] 的对应关系） |
| CAL 探头补偿输出频率 | dsoSetSquareFreq |
| X-Y、光标、20 项测量、FFT、REF | 没有 SDK 接口。拿原始数据自己算，或用上位机 |
