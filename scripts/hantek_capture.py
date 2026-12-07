#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Hantek6022BL/6022BE 采集脚本（基于官方 HTMarch.dll SDK）。

用法示例：
  # 自检先检查解释器与 DLL，环境就绪后打开设备并选择所需模式
  python hantek_capture.py --check
  python hantek_capture.py --check --mode la

  # 示波器：CH1/CH2 各 1V/div、1MSa/s，AUTO 触发，采 10240 点存 CSV
  python hantek_capture.py --mode scope --v1 5 --v2 5 --timediv 14 --len 10240 --out wave.csv

  # 逻辑分析仪：16MSa/s 采 10240 点，解码为 ch0..ch15 的 0/1 电平 CSV
  python hantek_capture.py --mode la --timediv 1 --len 10240 --out la.csv

  # 指定 DLL 位置（默认依次找：本 skill 内置 SDK → 逻辑分析仪安装目录 → 示波器安装目录）
  python hantek_capture.py --mode scope --dll "C:\\path\\to\\HTMarch.dll"

退出码：0 成功；2 参数用法错误；3 环境未就绪（Python 位数或 DLL）；
        4 打开设备失败；5 模式选择、配置或读取失败；6 CSV 输出失败。

注意：
  - HTMarch.dll 是 32 位 DLL，必须用 32 位 Python 运行（64 位会加载失败）。
  - 示波器输出为原始 ADC 计数(0-255)；SDK 未提供 counts→V 换算公式，
    如需电压请用 CAL 端已知方波标定（见 references/sdk-api.md）。
  - 码表遵循 SDK 手册：BE 与 BL 的 nTimeDIV 采样率映射不同（脚本内已区分）。
  - dsoGetCalLevel 的返回值不作成败判定：SDK 中英文手册对成功值的说法相反
    （见 references/sdk-api.md）。首次实机运行时记录返回值。
  - CSV 须使用尚未存在的文件名。
"""
import argparse
import csv
import os
import struct
import sys
import tempfile
import time
from ctypes import POINTER, WinDLL, byref, c_int, c_short, c_ulong, c_ushort
from pathlib import Path

# ---------- SDK 码表（SDK 手册原文） ----------
VOLTDIV = {0: 0.02, 1: 0.05, 2: 0.10, 3: 0.20, 4: 0.50, 5: 1.0, 6: 2.0, 7: 5.0}  # V/div
TIMEDIV_BE = {}  # 示波器
for c in range(0, 11):
    TIMEDIV_BE[c] = 48e6
TIMEDIV_BE.update({11: 16e6, 12: 8e6, 13: 4e6})
for c in range(14, 25):
    TIMEDIV_BE[c] = 1e6
TIMEDIV_BE.update({25: 500e3, 26: 200e3, 27: 100e3})
TIMEDIV_LA = {0: 48e6, 1: 16e6, 2: 8e6, 3: 4e6,
              4: 1e6, 5: 500e3, 6: 200e3, 7: 100e3}  # 逻辑分析仪
MAX_DEPTH = 1024 * 1024   # 存储深度 1M/通道（说明书附录 A）

EXIT_ENV, EXIT_NODEV, EXIT_READ, EXIT_OUTPUT = 3, 4, 5, 6

# 输出到管道时 Python 默认用系统代码页（中文 Windows 为 GBK），自动化工具按 UTF-8 读会得到
# 乱码，排障信息就白写了。stdout 与 stderr 都统一成 UTF-8（合并读取时两路编码一致）；
# 控制台窗口下本就是 UTF-8，不受影响。
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except AttributeError:   # Python < 3.7
        pass

# ---------- DLL 位置与所需导出 ----------
# 本 skill 内置的官方 SDK。SDK_6022BE 与 SDK_6022BL 的 VB/VC 示例目录附带的 DLL 是同一个
# 文件，同时导出示波器与逻辑分析仪函数。
BUNDLED_DLL = os.path.normpath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), os.pardir,
    "references", "HT6022BL_SDK", "SDK_6022BL", "VB", "HTMarch.dll"))
INSTALLED_DIR = r"C:\Program Files (x86)\Hantek6022BL\Program"
DLL_LA_APP = os.path.join(INSTALLED_DIR, "Hantek6022BL", "HTMarch.dll")
DLL_SCOPE_APP = os.path.join(INSTALLED_DIR, "Hantek6022BE", "HTMarch.dll")


def pe_info(path):
    """读 PE 头，返回 (位数, 架构, 导出函数名列表)。只解析字节、不加载 DLL，
    所以 64 位 Python 也能检查 32 位 DLL 的导出。"""
    try:
        with open(path, "rb") as f:
            d = f.read()
        e = struct.unpack_from("<I", d, 0x3C)[0]
        if d[e:e + 4] != b"PE\0\0":
            raise ValueError
        machine, nsec = struct.unpack_from("<HH", d, e + 4)
        optsz = struct.unpack_from("<H", d, e + 20)[0]
        opt = e + 24
        bits = {0x10B: 32, 0x20B: 64}[struct.unpack_from("<H", d, opt)[0]]
        exp_rva = struct.unpack_from("<I", d, opt + (96 if bits == 32 else 112))[0]  # 数据目录第 0 项
        secs = []
        for i in range(nsec):
            _, vsize, va, rawsize, rawptr = struct.unpack_from("<8sIIII", d, opt + optsz + 40 * i)
            secs.append((va, max(vsize, rawsize), rawptr))

        def off(rva):
            for va, size, rawptr in secs:
                if va <= rva < va + size:
                    return rva - va + rawptr
            raise ValueError

        names = []
        if exp_rva:
            o = off(exp_rva)
            nnames = struct.unpack_from("<I", d, o + 24)[0]
            no = off(struct.unpack_from("<I", d, o + 32)[0])
            for i in range(nnames):
                n = off(struct.unpack_from("<I", d, no + 4 * i)[0])
                names.append(d[n:d.index(b"\0", n)].decode("latin1"))
        arch = {0x14C: "x86", 0x8664: "x64", 0x200: "ia64"}.get(machine, "0x%x" % machine)
        return bits, arch, names
    except (OSError, struct.error, ValueError, IndexError, KeyError) as exc:
        raise ValueError("无法读取或解析 DLL %s" % path) from exc


def required_exports(args):
    need = ["dsoOpenDevice", "dsoChooseDevice", "dsoSetTimeDIV"]
    if args.mode == "la":
        need.append("dsoReadHardData_LA")
    else:
        need += ["dsoSetVoltDIV", "dsoGetCalLevel", "dsoReadHardData"]
        if args.calfreq is not None:
            need.append("dsoSetSquareFreq")
    return need


def resolve_dll(args, need):
    """返回第一个架构与导出均匹配的 DLL 路径。

    顺序：内置 SDK → 逻辑分析仪安装目录 → 示波器安装目录。示波器目录的 DLL（2016 版）
    没有 dsoReadHardData_LA，所以排最后。显式 --dll 时只检查指定文件。
    """
    if args.dll:
        candidates = [args.dll]
    else:
        candidates = [BUNDLED_DLL, DLL_LA_APP, DLL_SCOPE_APP]
        if args.sdk_dir:
            candidates.insert(0, os.path.join(args.sdk_dir, "HTMarch.dll"))
    for candidate in candidates:
        path = os.path.abspath(candidate)
        if not os.path.isfile(path):
            print("DLL    : 未找到 %s" % path)
            continue
        try:
            bits, arch, names = pe_info(path)
        except ValueError as exc:
            print("DLL    : %s" % exc)
            continue
        if (bits, arch) != (32, "x86"):
            print("DLL    : %s 为 %d 位 %s，要求 32 位 x86" % (path, bits, arch))
            continue
        missing = [name for name in need if name not in names]
        if missing:
            print("DLL    : %s 缺少导出 %s" % (path, ", ".join(missing)))
            continue
        print("DLL    : %s（32 位 x86，导出 %d 个函数）" % (path, len(names)))
        return path
    return None


def check_environment(args):
    """检查解释器位数与 DLL，打印结论。返回 (退出码, DLL 路径)：0=就绪，EXIT_ENV=未就绪。"""
    bits = struct.calcsize("P") * 8
    print("Python : %d 位 %s" % (bits, sys.executable))
    path = resolve_dll(args, required_exports(args))
    if path is None:
        print("环境未就绪：请用 --dll 指定导出函数齐全的 32 位 x86 HTMarch.dll。")
    if bits != 32:
        print("环境未就绪：请用 32 位 x86 Python 的 python.exe 完整路径运行。")
        print("  若 py 启动器已识别该解释器，也可使用 py -3.X-32。")
    return (0 if bits == 32 and path else EXIT_ENV), path


def load_dll(path, args):
    """加载 DLL 并声明函数原型。LA 函数只在 la 模式下绑定：示波器安装目录的 DLL 没有
    dsoReadHardData_LA，无条件访问会让 scope 模式也在加载阶段失败。"""
    dll = WinDLL(path)  # __stdcall

    def proto(name, argtypes, restype):
        fn = getattr(dll, name)
        fn.argtypes = argtypes
        fn.restype = restype

    proto("dsoOpenDevice", [c_ushort], c_short)
    proto("dsoChooseDevice", [c_ushort, c_short], c_short)
    proto("dsoSetTimeDIV", [c_ushort, c_int], c_short)
    if args.mode == "scope":
        proto("dsoSetVoltDIV", [c_ushort, c_int, c_int], c_short)
        proto("dsoGetCalLevel", [c_ushort, POINTER(c_short), c_short], c_ushort)
        proto("dsoReadHardData", [c_ushort, POINTER(c_short), POINTER(c_short),
                                  c_ulong, POINTER(c_short), c_int, c_int,
                                  c_short, c_short, c_short, c_short, c_int,
                                  c_short, c_ulong, POINTER(c_ulong), c_short], c_short)
        if args.calfreq is not None:
            proto("dsoSetSquareFreq", [c_ushort, c_int], c_short)
    else:
        proto("dsoReadHardData_LA", [c_ushort, POINTER(c_short), POINTER(c_short),
                                     c_ulong, c_int], c_short)
    return dll


def parse_args():
    ap = argparse.ArgumentParser(description="Hantek6022BL/6022BE SDK 采集")
    ap.add_argument("--mode", choices=["scope", "la"], default="scope",
                    help="scope=示波器(6022BE) la=逻辑分析仪(6022BL)")
    ap.add_argument("--check", action="store_true",
                    help="检查解释器与 DLL，打开设备并选择所需模式后退出")
    ap.add_argument("--dev", type=int, default=0, help="设备索引，默认 0")
    ap.add_argument("--dll", help="HTMarch.dll 完整路径（显式指定后不再搜索其他候选）")
    ap.add_argument("--sdk-dir", help="含 HTMarch.dll 的目录（排在内置 SDK 之前查找）")
    ap.add_argument("--timediv", type=int, default=None,
                    help="采样率档位：scope 用 BE 表(默认 14=1MSa/s)，la 用 BL 表(默认 1=16MSa/s)")
    ap.add_argument("--len", type=int, default=10240, help="采样点数（上限 1M/通道）")
    ap.add_argument("--attempts", "--retries", type=int, default=5,
                    help="读取总尝试次数，含首次读取（默认 5；--retries 为兼容别名）")
    ap.add_argument("--out", default="capture.csv", help="输出 CSV 路径")
    scope = ap.add_argument_group("示波器专用参数", argument_default=argparse.SUPPRESS)
    scope.add_argument("--v1", type=int, choices=sorted(VOLTDIV), metavar="{0-7}",
                       help="CH1 电压档 0-7（5=1V/div）")
    scope.add_argument("--v2", type=int, choices=sorted(VOLTDIV), metavar="{0-7}",
                       help="CH2 电压档 0-7")
    scope.add_argument("--dislen", type=int,
                       help="nDisLen 显示长度，默认等于 --len（官方示例是读 10240、显示 10000）")
    scope.add_argument("--sweep", type=int, choices=[0, 1, 2], help="触发方式 0=AUTO 1=Normal 2=Single")
    scope.add_argument("--src", type=int, choices=[0, 1], help="触发源 0=CH1 1=CH2")
    scope.add_argument("--level", type=int, help="触发电平 ADC 计数 0-255")
    scope.add_argument("--slope", type=int, choices=[0, 1], help="0=上升沿 1=下降沿")
    scope.add_argument("--hpos", type=int, help="水平触发位置 0-100")
    scope.add_argument("--insert", type=int, choices=[0, 1, 2], help="插值 0=Step 1=Line 2=SinX/X")
    scope.add_argument("--calfreq", type=int, help="向 SDK 请求 CAL 频率（单位推定为 Hz）")
    args = ap.parse_args()
    if not 0 <= args.dev <= 0xFFFF:
        ap.error("--dev 须在 0-65535 之间")
    scope_defaults = {"v1": 5, "v2": 5, "dislen": None, "sweep": 0, "src": 0,
                      "level": 128, "slope": 0, "hpos": 50, "insert": 2, "calfreq": None}
    if args.mode == "la":
        supplied = ["--" + name for name in scope_defaults if name in vars(args)]
        if supplied:
            ap.error("逻辑分析仪模式不支持示波器专用参数：%s" % ", ".join(supplied))
    for name, default in scope_defaults.items():
        vars(args).setdefault(name, default)
    if args.calfreq is not None and not 1 <= args.calfreq <= 2**31 - 1:
        ap.error("--calfreq 须为正的 32 位有符号整数")
    if args.timediv is None:
        args.timediv = 1 if args.mode == "la" else 14
    if args.dislen is None:
        args.dislen = args.len
    table = TIMEDIV_LA if args.mode == "la" else TIMEDIV_BE
    if args.timediv not in table:
        ap.error("--timediv=%d 不在 %s 模式码表：%s" % (args.timediv, args.mode, sorted(table)))
    if not 1 <= args.len <= MAX_DEPTH:
        ap.error("--len 须在 1..%d 之间（存储深度 1M/通道）" % MAX_DEPTH)
    if not 1 <= args.dislen <= args.len:
        ap.error("--dislen 须在 1..--len 之间")
    if not 0 <= args.level <= 255:
        ap.error("--level 须在 0-255 之间（ADC 计数，不是伏特）")
    if not 0 <= args.hpos <= 100:
        ap.error("--hpos 须在 0-100 之间")
    if args.attempts < 1:
        ap.error("--attempts（兼容别名 --retries）至少为 1")
    return args


def buf(n):
    return (c_short * n)()


def capture_scope(dll, args):
    idx, n = args.dev, args.len
    rate = TIMEDIV_BE[args.timediv]
    for ch, code in ((0, args.v1), (1, args.v2)):
        if dll.dsoSetVoltDIV(idx, ch, code) != 1:
            print("[错误] dsoSetVoltDIV(CH%d, %d) 失败" % (ch + 1, code))
            return EXIT_READ
    if dll.dsoSetTimeDIV(idx, args.timediv) != 1:
        print("[错误] dsoSetTimeDIV(%d) 失败" % args.timediv)
        return EXIT_READ
    cal = buf(32)
    ret = dll.dsoGetCalLevel(idx, cal, 32)
    print("dsoGetCalLevel 返回 %d（成功值有文档歧义，见 references/sdk-api.md）" % ret)
    d1, d2 = buf(n), buf(n)
    tp = c_ulong(0)
    re = -1
    for attempt in range(args.attempts):
        re = dll.dsoReadHardData(idx, d1, d2, n, cal, args.v1, args.v2,
                                 args.sweep, args.src, args.level,
                                 args.slope, args.timediv, args.hpos,
                                 args.dislen, byref(tp), args.insert)
        if re > 0:
            break
        if attempt + 1 < args.attempts:
            time.sleep(0.2)
    if re <= 0:
        print("[错误] dsoReadHardData 未确认采集有效，最后一次返回 %d" % re)
        return EXIT_READ
    rows = []
    for index, (ch1, ch2) in enumerate(zip(d1, d2)):
        if not (0 <= ch1 <= 255 and 0 <= ch2 <= 255):
            print("[错误] ADC 样本越界（索引 %d，从 0 开始）：CH1=%d，CH2=%d，允许范围 0–255。"
                  % (index, ch1, ch2))
            return EXIT_READ
        rows.append((ch1, ch2))
    head = ("mode=scope,sample_rate=%g,timediv=%d,v1=%d(%.2gV/div),v2=%d"
            "(%.2gV/div),sweep=%d,src=CH%d,level=%d,slope=%s,hpos=%d,"
            "dislen=%d,insert=%d,trigpoint=%d,readret=%d,format=raw_counts_8bit"
            % (rate, args.timediv, args.v1, VOLTDIV[args.v1], args.v2,
               VOLTDIV[args.v2], args.sweep, args.src + 1, args.level,
               "RISE" if args.slope == 0 else "FALL", args.hpos,
               args.dislen, args.insert, tp.value, re))
    return rows, head, ["ch1_counts", "ch2_counts"], rate


def capture_la(dll, args):
    idx, n = args.dev, args.len
    rate = TIMEDIV_LA[args.timediv]
    if dll.dsoSetTimeDIV(idx, args.timediv) != 1:
        print("[错误] dsoSetTimeDIV(%d) 失败" % args.timediv)
        return EXIT_READ
    d1, d2 = buf(n), buf(n)
    re = -1
    for attempt in range(args.attempts):
        re = dll.dsoReadHardData_LA(idx, d1, d2, n, args.timediv)
        if re > 0:
            break
        if attempt + 1 < args.attempts:
            time.sleep(0.2)
    if re <= 0:
        print("[错误] dsoReadHardData_LA 未确认采集有效，最后一次返回 %d" % re)
        return EXIT_READ
    rows = []
    for i in range(n):
        b1 = d1[i] & 0xFF   # CH0(bit0)..CH7(bit7)
        b2 = d2[i] & 0xFF   # CH8(bit0)..CH15(bit7)
        bits = [(b1 >> k) & 1 for k in range(8)] + \
               [(b2 >> k) & 1 for k in range(8)]
        rows.append(tuple(bits) + (b1 | (b2 << 8),))
    head = ("mode=la,sample_rate=%g,timediv=%d,readret=%d,format=logic_levels_0_1"
            % (rate, args.timediv, re))
    return rows, head, ["ch%d" % k for k in range(16)] + ["raw_word"], rate


def write_capture(out, head, header, rows):
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", dir=out.parent, prefix=".hantek-",
                                         suffix=".tmp", delete=False, newline="",
                                         encoding="utf-8") as f:
            temporary = f.name
            writer = csv.writer(f)
            writer.writerow(["# " + head])
            writer.writerow(header)
            writer.writerows(rows)
        # On Windows, rename rejects an existing destination, including a racing writer.
        os.rename(temporary, out)
        temporary = None
    finally:
        if temporary is not None:
            os.unlink(temporary)


def main():
    args = parse_args()
    out = Path(args.out)
    if not args.check and (os.path.lexists(out) or not out.parent.is_dir()):
        print("[错误] CSV 需要一个已存在的输出目录和一个尚未使用的文件名：%s" % out)
        return EXIT_OUTPUT
    rc, path = check_environment(args)
    if rc:
        return rc
    try:
        dll = load_dll(path, args)
    except (OSError, AttributeError) as exc:
        print("[错误] 无法加载 SDK 或绑定函数：%s" % exc)
        return EXIT_ENV
    idx = args.dev

    opened = dll.dsoOpenDevice(idx)
    if opened != 1:
        print("无法打开设备（dsoOpenDevice 返回 %d）。检查 USB 线与驱动"
              "（排障见 references/local-setup.md），或换 --dev 索引。" % opened)
        return EXIT_NODEV
    mode = 1 if args.mode == "scope" else 0
    selected = dll.dsoChooseDevice(idx, mode)
    if selected != 1:
        print("[错误] 设备已打开，但未能选择 %s 模式（dsoChooseDevice 返回 %d）"
              % (args.mode, selected))
        return EXIT_READ
    if args.check:
        print("设备   : 已打开（索引 %d），已选择 %s 模式。" % (idx, args.mode))
        return 0

    if args.calfreq is not None:
        result = dll.dsoSetSquareFreq(idx, args.calfreq)
        if result != 1:
            print("[错误] CAL 频率请求未确认（dsoSetSquareFreq 返回 %d）" % result)
            return EXIT_READ
        print("CAL 频率请求 %d（推定单位 Hz），SDK 返回 1，实际频率需测量确认。"
              % args.calfreq)

    res = capture_la(dll, args) if args.mode == "la" else capture_scope(dll, args)
    if isinstance(res, int):
        return res
    rows, head, header, rate = res

    try:
        write_capture(out, head, header, rows)
    except FileExistsError:
        print("[错误] CSV 已存在，请使用新的文件名：%s" % out)
        return EXIT_OUTPUT
    except OSError as exc:
        print("[错误] 无法写入 CSV：%s" % exc)
        return EXIT_OUTPUT

    print("OK: %d 点 @ %gSa/s -> %s" % (args.len, rate, args.out))
    if args.mode == "scope":
        print("提示：输出为 8bit 原始计数(0-255, 零电平≈128)。"
              "换算电压请先用 CAL 端 2Vpp 方波标定 counts/V。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
