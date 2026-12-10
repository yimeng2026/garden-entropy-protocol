"""最小熵简化估计器（SP 800-90B 思路）＋自测。

实现两条独立估计并取较小者（保守）：
  1) 频率估计：H∞ = -log2(max(p0, p1))，p = 位流中 1 的占比；
  2) 最长游程估计：H∞ ≈ -log2(p_run)，p_run 由最长 1-游程的经验概率近似。

诚实边界：完整 SP 800-90B 有 10 个预测器与冲击检验；本工具是**门禁级简化版**，
输出必须标注 `simplified=True`。对已知向量自测：平衡交替序列 H∞≈1；全 1 序列 H∞=0。
"""
import argparse
import math
import json
import sys


def min_entropy_bits(bits):
    n = len(bits)
    if n == 0:
        raise ValueError("empty bitstream")
    p1 = sum(bits) / n
    h_freq = -math.log2(max(max(p1, 1 - p1), 1e-12))
    longest = cur = 0
    for b in bits:
        cur = cur + 1 if b == 1 else 0
        longest = max(longest, cur)
    p_run = (longest + 1) / (n + 1) if longest else 1.0 / (n + 1)
    h_run = -math.log2(min(1.0, max(p_run, 1e-12)))
    return min(h_freq, h_run), {"h_freq": h_freq, "h_run": h_run, "n": n, "longest_run": longest}


def selftest():
    alt = [0, 1] * 500                       # 完全平衡交替 → 频率熵=1；最长游程=1
    ones = [1] * 500                         # 全 1 → 熵=0
    h1, d1 = min_entropy_bits(alt)
    h0, d0 = min_entropy_bits(ones)
    assert abs(h1 - 1.0) < 1e-6, h1
    assert h0 == 0.0, h0
    print("selftest OK: alternating=%.4f bit, all-ones=%.4f bit" % (h1, h0))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--selftest":
        selftest()
        sys.exit(0)
    ap = argparse.ArgumentParser()
    ap.add_argument("--bits", required=True, help="0/1 组成的位流文件（每字符一位）")
    a = ap.parse_args()
    raw = open(a.bits, encoding="utf-8").read().strip()
    bits = [int(ch) for ch in raw if ch in "01"]
    if len(bits) < 1000:
        sys.exit("样本不足（<1000 bit）：拒绝给出结论，不伪造结果")
    h, d = min_entropy_bits(bits)
    print(json.dumps({"min_entropy_bits_per_sample": round(h, 6),
                      "simplified": True, **d}, ensure_ascii=False, indent=1))
