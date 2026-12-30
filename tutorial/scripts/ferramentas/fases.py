# Anda por todas as fases no original e na versao PT-BR com os mesmos botoes e compara as fotos. uso: fases.py
import sys, os, subprocess, glob, shutil, numpy as np; from PIL import Image, ImageDraw
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\', '/'); T = P + '/trabalho/fases'; shutil.rmtree(T, ignore_errors=True); os.makedirs(T)
R = {'o': P + '/original/usa.sfc', 'n': P + '/pronto/Prince of Persia PT-BR.sfc'}; blocos = [range(1, 8), range(8, 15), range(15, 21), range(0x16, 0x1b)]
def ac(b): return 'w1760 b3 w250 b8 w300 ' + ' '.join(f'm0544={k:02x} w260 f w160 f s7 w200 f w200 f l7 w60 s6 w200 f l6 w60 f' for k in b)
J = [(k, i) for i in range(4) for k in 'on']
for q in range(0, 8, 2):
    v = [subprocess.Popen([sys.executable, P + '/ferramentas/roda.py', R[k], f'{T}/{k}{i}', ac(blocos[i])], stdout=subprocess.DEVNULL, creationflags=0x40 if os.name == 'nt' else 0) for k, i in J[q:q + 2]]; assert not any(x.wait(200) for x in v)
W = Image.new('RGB', (12 * 256, 13 * 232)); D = ImageDraw.Draw(W); p = 0; dif = []
for i in range(4):
    for s, a in enumerate(sorted(glob.glob(f'{T}/n{i}/q*.png'))):
        n = Image.open(a); o = Image.open(a.replace('/n', '/o')); f = blocos[i][s // 6]; k = int((np.abs(np.asarray(n).astype(int) - np.asarray(o)).max(2) > 8).sum() // 4)
        if k: dif.append((f, s % 6, k))
        if s % 6 in (0, 3) or k:
            if p < 156: W.paste(n.resize((256, 224), 0), (p % 12 * 256, p // 12 * 232 + 8)); D.text((p % 12 * 256 + 2, p // 12 * 232), f'fase {f} foto {s % 6} dif {k}', fill=(255, 255, 0)); p += 1
print('fotos diferentes do original (fase, foto, pontos):', dif); W.crop((0, 0, 3072, (p + 11) // 12 * 232)).save(T + '/p.png')
