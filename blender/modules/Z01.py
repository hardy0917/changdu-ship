"""Z01 比大小 (1u = 0.3 AU)：太陽系軌道、航海家 1 號、北冥號，跟圖南號同一個比例"""
from kit_n import *
import kit_n as K
AU = 1 / .3; C = np.array((-250., 0., -92.))          # 太陽對齊船尾
for n, c, s in (('Z_sun', '#ffd27a', 9.), ('Z_in', '#9fd0ff', 3.), ('Z_out', '#7f9ad0', 2.), ('Z_nep', '#5f8cff', 4.5), ('Z_belt', '#8a94a8', .7), ('Z_helio', '#c79bff', 2.2), ('Z_voy', '#ffcf5a', 5.)): mt(n, '#000000', emissive=c, estr=s)
def orb(b, r, w, m, a=(0, 360), seg=180):
    A = np.radians(np.linspace(*a, seg + 1)); b.pipe([(C[0] + r * math.cos(t), C[1] + r * math.sin(t), C[2]) for t in A], w, 6, m)
def add(b, n, p): S.add(b, n, n, ext=True); S.anchor(n, p)
b = Builder(); ball(b, .9, tuple(C), 'Z_sun', 32); add(b, 'sun', C + (0, 0, 1))
b = Builder(); [orb(b, r * AU, .1, 'Z_in', seg=90) for r in (.39, .72, 1., 1.52)]; add(b, 'inner', C + (0, -5, 0))
b = Builder(); [orb(b, r * AU, .22, 'Z_out') for r in (5.2, 9.58, 19.2)]
for r, a, m, q in ((5.2, 210, 'copper', 1.5), (9.58, 320, 'foil_gold', 1.3), (19.2, 60, 'ice', 1.)): ball(b, q, tuple(C + (r * AU * math.cos(rad(a)), r * AU * math.sin(rad(a)), 0)), m, 24)
add(b, 'giants', C + (19.2 * AU * math.cos(rad(200)), 19.2 * AU * math.sin(rad(200)), 0))
b = Builder(); orb(b, 30.07 * AU, .5, 'Z_nep', seg=240); p = C + (30.07 * AU * math.cos(rad(-35)), 30.07 * AU * math.sin(rad(-35)), 0); ball(b, 1.6, tuple(p), 'Z_nep', 24); add(b, 'neptune', p)
b = Builder(); rng = np.random.default_rng(1)
for i in range(2600): r = rng.uniform(33, 50) * AU; a = rng.uniform(0, TAU); q = rng.uniform(.12, .34); b.box((q, q, q), C + (r * math.cos(a), r * math.sin(a), rng.normal(0, 3)), ('rock', 'ice', 'Z_belt')[i % 3])
add(b, 'kuiper', C + (42 * AU * math.cos(rad(-70)), 42 * AU * math.sin(rad(-70)), 0))
b = Builder(); [orb(b, 121 * AU, .3, 'Z_helio', (a, a + 1.6), 4) for a in np.arange(-40, 40, 3)]; add(b, 'helio', C + (121 * AU * math.cos(rad(-24)), 121 * AU * math.sin(rad(-24)), 0))
b = Builder(); vx = C[0] + 172 * AU
for x in np.arange(C[0] + 8, vx - 4, 9.): b.rod((x, 0, C[2]), (x + 5, 0, C[2]), .2, 6, 'Z_voy')
with b.at(T(vx, 0, C[2]), R('z', 90)): b.torus(5, .3, 0, seg=48, tube=6, mat='Z_voy')
ball(b, .9, (vx, 0, C[2]), 'Z_voy', 20); add(b, 'voyager', (vx, 0, C[2] + 5))
b = Builder(); c = np.array((60., -96., 40.)); ball(b, .35, tuple(c), 'N_white', 12)
with b.at(T(*c), R('z', 90)): b.torus(6, .25, 0, seg=60, tube=6, mat='K_amber'); [b.box((.35, .35, 4), (0, 0, s * 8), 'K_amber') or b.box((.35, 4, .35), (0, s * 8, 0), 'K_amber') for s in (-1, 1)]
add(b, 'beiming', c + (0, 0, 6)); S.view('hero', (30, 0, -50), 1100, -70, 24, 34); S.view('ex', (30, 0, -50), 1100, -70, 24, 34)
