"""blender -b --factory-startup --python blender/build.py -- M04 [--preview [v1,v2]] [--export] [--samples 16] [--res 1280x760]"""
import sys, os, time, runpy
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
A = sys.argv[sys.argv.index('--') + 1:]
import shiplib as S
code = A[0]; t = time.time(); S.reset(code)
f = os.path.join(H, 'details' if code[0] in 'DEFRP' else 'modules', code + '.py'); runpy.run_path(f)
print(f'BUILD {code} {time.time()-t:.1f}s, objects {len(S.ST.objs)}')
def opt(k, d=None):
    if k not in A: return None
    i = A.index(k); return A[i+1] if i+1 < len(A) and not A[i+1].startswith('--') else d
v = opt('--preview', '')
if v is not None: S.preview(v.split(',') if v else None, tuple(int(x) for x in (opt('--res') or '1280x760').split('x')), int(opt('--samples') or 16))
if '--export' in A: S.export()
