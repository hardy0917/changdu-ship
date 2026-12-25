"""M10 翼面平面幾何 (模型與溫度貼圖共用)。x = 弦向，r = 展向，單位 100 m。"""
import numpy as np
R0, R1, NB = 13.4, 79.4, 8                 # 面板區起訖半徑、展向節數
BH = (R1 - R0) / NB; GAP = .54             # 一節高度、節間縫 (橫肋走這裡)
TU, TV, X0 = 54., 116., -33.               # 貼圖涵蓋寬、高、左緣
NP = 14                                    # 每塊面板的熱管排數
def _t(r): return (np.asarray(r, float) - 12.) / 68.
def LE(r): t = _t(r); return 19.5 - 5.0 * t - 9.0 * t * t       # 前緣：越往梢越後掠
def TE(r): t = np.maximum(_t(r), 0); return -18.8 - 12.2 * t * t  # 後緣：根部垂直，外段往後甩
def SP(r): return -2.3 - 11.6 * _t(r)                             # 主樑中心線 (直樑)
def SW(r): return 1.62 - .72 * _t(r)                              # 主樑半寬
def SD(r): return 1.35 - .75 * _t(r)                              # 主樑半深 (法向)
def CO(r): return LE(r) - 1.45, LE(r) - 4.75                         # 低溫面板 前/後緣
def FB(r): return LE(r) - 5.45                                     # 前副樑中心
def HA(r): return LE(r) - 6.15, SP(r) + SW(r) + .6                # 高溫面板 A (前) 的前/後緣
def HB(r): return SP(r) - SW(r) - .6, TE(r) + 1.55                 # 高溫面板 B (後)
def bays(): return [(R0 + i * BH + GAP / 2, R0 + (i + 1) * BH - GAP / 2) for i in range(NB)]
def pipes_r(): return [a + (b - a) * (k + .5) / NP for a, b in bays() for k in range(NP)]
def area():
    r = np.linspace(R0, R1, 2000); w = (R1 - R0)
    hot = np.mean((HA(r)[0] - HA(r)[1]) + (HB(r)[0] - HB(r)[1])) * w * (1 - GAP / BH); cold = np.mean(CO(r)[0] - CO(r)[1]) * w * (1 - GAP / BH)
    return 4 * hot * .01, 4 * cold * .01, 4 * np.mean(LE(r) - TE(r)) * w * .01      # km2
if __name__ == '__main__':
    print('高溫 %.1f km2、低溫 %.1f km2、外形投影 %.1f km2' % area()); r = np.linspace(12, 80, 9)
    for q in r: print(f'{q:.0f} LE {LE(q):.1f} FB {FB(q):.1f} A {HA(q)[0]:.1f}..{HA(q)[1]:.1f} SP {SP(q):.1f} B {HB(q)[0]:.1f}..{HB(q)[1]:.1f} TE {TE(q):.1f}')
