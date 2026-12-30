# Tela de titulo em portugues: "por Jordan Mechner" e o bloco verde. O logotipo fica como no original.
# usa original/titulo.bin (letras do proprio jogo, tiradas da memoria de video; criado sozinho na primeira vez)
import os, sys, subprocess, shutil
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAIXAS = ((8, 10), (18, 27))        # linhas de quadros da tela
LIVRES = list(range(0xcf, 0xdf)) + list(range(0x120, 0x1fb))      # desenhos usados so por esses textos
ORIG = [(64, 70, 200, 'by Jordan Mechner')] + [(145 + 9 * i, 0, 256, t) for i, t in enumerate(('Prince of Persia is a registered', 'trademark of Brøderbund Software, Inc.', '©1989,1992 Brøderbund Software, Inc.,',
        'Jordan Mechner.  All rights reserved.', '©1992 NCS Corporation.', 'Programmed by Arsys Software, Inc.', '', 'LICENSED BY NINTENDO')) if t]      # a linha da KONAMI tem um O diferente e fica de fora
NOVO = [(64, 131, 'por Jordan Mechner'), (145, 128, 'Prince of Persia é marca registrada'), (154, 128, 'da Brøderbund Software, Inc.'), (172, 128, 'Jordan Mechner. Direitos reservados.'),
        (190, 127, 'Programado por Arsys Software, Inc.'), (208, 128, 'LICENCIADO PELA NINTENDO')]      # as outras linhas nao mudam
def extrai():                       # guarda um byte por ponto das duas faixas
    T = B + '/trabalho/titulo'; os.makedirs(T, exist_ok=True); subprocess.run([sys.executable, B + '/ferramentas/roda.py', B + '/original/usa.sfc', T, 'w1260 r f'], check=True, stdout=subprocess.DEVNULL)
    v = open(T + '/estado_01260.bin', 'rb').read()[0x204ef:0x304ef]
    def px(X, Y):
        k = 0xb000 + ((Y >> 3) * 32 + (X >> 3)) * 2; m = v[k] | v[k + 1] << 8; x, y = X & 7, Y & 7; x = 7 - x if m & 0x4000 else x; y = 7 - y if m & 0x8000 else y; t = (m & 0x3ff) * 32 + y * 2
        return sum((v[t + d] >> (7 - x) & 1) << i for i, d in enumerate((0, 1, 16, 17)))
    open(B + '/original/titulo.bin', 'wb').write(bytes(px(x, y) for a, b in FAIXAS for y in range(a * 8, b * 8) for x in range(256)) + v[0xb000 + 8 * 64:0xb000 + 10 * 64]); shutil.rmtree(T)
def letras(P):                      # cada letra termina numa coluna so com a cor 14 (o brilho da borda)
    F = {}
    for y0, x0, x1, txt in ORIG:
        col = lambda x: [P.get((x, y0 + j), 0) for j in range(9)]; L = []; at = None
        for x in range(x0, x1):
            c = col(x)
            if at is None and any(c): at = x
            if at is not None and any(c) and set(c) <= {0, 14}: L.append([col(k) for k in range(at, x + 1)]); at = None
        t = txt.replace(' ', ''); assert len(L) == len(t) and at is None, (txt, len(L), len(t), [len(g) for g in L])
        for c, g in zip(t, L): assert F.setdefault(c, g) == g, (txt, c)
    return F
def dados():                        # devolve [(numero do primeiro desenho, bytes)], [(posicao no mapa, bytes)]
    if not os.path.exists(B + '/original/titulo.bin'): extrai()
    b = open(B + '/original/titulo.bin', 'rb').read(); P = {}; i = 0
    for a, z in FAIXAS:
        for y in range(a * 8, z * 8):
            for x in range(256): P[x, y] = b[i]; i += 1
    mapa = b[i:]; assert len(mapa) == 128; velho = dict(P); F = letras(P)
    e = [list(c) for c in F['e']]; assert not any(c[0] or c[1] or c[2] for c in e)
    for k, l, v in ((3, 1, 1), (4, 1, 1), (5, 1, 14), (2, 2, 1), (3, 2, 1), (4, 2, 14)): e[k][l] = v
    F['é'] = e
    for y0, meio, txt in NOVO:
        for y in range(y0 + (y0 > 64), y0 + 9):
            for x in (range(70, 198) if y0 == 64 else range(256)): P[x, y] = 0
        w = sum(3 if c == ' ' else len(F[c]) for c in txt) - 1; assert w <= 250, (txt, w); x = meio - w // 2
        for c in txt:
            if c == ' ': x += 3; continue
            for g in F[c]:
                for j, v in enumerate(g):
                    if v: P[x, y0 + j] = v
                x += 1
    T = []; M = []
    for a, z in FAIXAS:
        for r in range(a, z):
            m = b''
            for c in range(32):
                q = [(x, y) for y in range(r * 8, r * 8 + 8) for x in range(c * 8, c * 8 + 8)]; dele = r >= 18 or (r == 8 and 8 <= c < 24)      # celulas cujos desenhos sao reaproveitados
                if not dele and all(P[p] == velho[p] for p in q): m += mapa[(r - 8) * 64 + c * 2:][:2]; continue
                t = bytearray(32)
                for x, y in q:
                    for k in range(4): t[(y & 7) * 2 + (k & 1) + 16 * (k >> 1)] |= (P[x, y] >> k & 1) << (7 - (x & 7))
                t = bytes(t)
                if any(t) and t not in T: T.append(t)
                m += (0x3400 + (LIVRES[T.index(t)] if any(t) else 0)).to_bytes(2, 'little')
            M.append((r * 64, m))
    assert len(T) <= len(LIVRES), len(T); return [(0xcf, b''.join(T[:16])), (0x120, b''.join(T[16:]))], [(M[0][0], M[0][1] + M[1][1]), (M[2][0], b''.join(m for _, m in M[2:]))]
