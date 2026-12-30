# Monta a ROM em portugues (textos, letras e telas) a partir de original/usa.sfc. uso: monta.py SAIDA.sfc
import os, sys, hashlib
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = bytearray(open(B + '/original/usa.sfc', 'rb').read()); assert hashlib.md5(D).hexdigest() == '8ffc8d34bc75bc049122894b4292eb85', 'outra versao do jogo'
f2 = lambda b, a: b * 0x8000 + (a & 0x7fff)
def troca(b, a, velho, novo):
    p = f2(b, a); assert D[p:p + len(velho)] == velho and len(novo) == len(velho), (hex(b), hex(a), D[p:p + len(velho)].hex()); D[p:p + len(novo)] = novo
# ---- letras com acento: posicoes livres b8-ff da fonte, no codigo Latin-1
FONTE = 0x20114
def letra(c): return [D[FONTE + ord(c) * 16 + i * 2] for i in range(8)]
AC = {'´': (0x0c, 0x18), '^': (0x18, 0x24), '~': (0x32, 0x4c), '`': (0x30, 0x18)}
def poe(c, L):
    p = FONTE + ord(c) * 16; assert ord(c) >= 0xb8 and not any(D[p + i * 2] for i in range(8)), c
    for i, v in enumerate(L): D[p + i * 2] = v
for base, ac, sai in (('a', '´', 'á'), ('a', '`', 'à'), ('a', '^', 'â'), ('a', '~', 'ã'), ('e', '´', 'é'), ('e', '^', 'ê'), ('i', '´', 'í'), ('o', '´', 'ó'), ('o', '^', 'ô'), ('o', '~', 'õ'), ('u', '´', 'ú')):
    L = letra(base)
    if base == 'i': L[0] = L[1] = 0
    assert not (L[0] or L[1]), (base, L); L[0], L[1] = AC[ac]; poe(sai, L)
L = letra('c'); assert L[7] == 0; L[7] = 0x18; poe('ç', L)
# maiusculas: a letra perde uma linha repetida e o acento entra em cima
for base, ac, sai in (('A', '´', 'Á'), ('A', '~', 'Ã'), ('E', '´', 'É'), ('E', '^', 'Ê'), ('O', '´', 'Ó'), ('O', '~', 'Õ'), ('I', '´', 'Í')):
    L = [v for v in letra(base) if v]; k = next(i for i in range(len(L) - 1, 0, -1) if L[i] == L[i - 1]); del L[k]; L = L[-6:]; poe(sai, ([AC[ac][1] if ac != '~' else 0x7e, 0] + L)[-8:] if len(L) == 6 else [AC[ac][0], AC[ac][1]] + L + [0] * (6 - len(L)))
L = [v for v in letra('C') if v]; k = next(i for i in range(len(L) - 1, 0, -1) if L[i] == L[i - 1]); del L[k]; poe('Ç', (L[:6] + [0x18, 0x30] + [0] * 8)[:8])
poe('\xb8', [0x3c, 0x66, 0x6e, 0x6e, 0x60, 0x62, 0x3c, 0])                # arroba
# "PUSH START BUTTON" e um desenho de 16 quadros (a0-af): vira "APERTE START", centralizado
X = []
for c in 'APERTE START': X += [0] * 5 if c == ' ' else [x for x in ([sum(((v >> (7 - k)) & 1) << r for r, v in enumerate(letra(c))) for k in range(8)]) if x] + [0]
X = [0] * ((128 - len(X)) // 2) + X; X += [0] * (128 - len(X)); assert len(X) == 128
for q in range(16):
    for r in range(8): D[FONTE + (0xa0 + q) * 16 + r * 2] = sum(((X[q * 8 + k] >> r) & 1) << (7 - k) for k in range(8))
# ---- codigo e textos novos no espaco livre do banco 3
P = f2(3, 0xc600); INI = P; assert not any(D[f2(3, 0xc5c0):f2(3, 0xffff)])
class Asm:
    def __init__(s, org): s.b = bytearray(); s.org = org; s.r = {}; s.fix = []
    def L(s, n): s.r[n] = s.org + len(s.b)
    def __call__(s, *v):
        for x in v:
            if isinstance(x, str): s.fix.append((len(s.b), x)); s.b += b'\0' if x[0] == '>' else b'\0\0'
            else: s.b.append(x)
    def fim(s):
        for p, n in s.fix:
            if n[0] == '>': d = s.r[n[1:]] - (s.org + p + 1); assert -128 <= d < 128; s.b[p] = d & 255
            else: s.b[p:p + 2] = s.r[n].to_bytes(2, 'little')
        return bytes(s.b)
a = Asm(0xc600)
# creditos: a fonte la e outra (com relevo): manda para o video c-cedilha, a-til, u-agudo, arroba (c1-c4) e o desenho FIM no lugar de THE
def relevo(g): return b''.join(bytes([((v >> 1) & ~v & 255) | (v if r < 4 else 0), v]) for r, v in enumerate(g))
N_ = ['#############', '#############', '#############', '###          ', '###          ', '###          ', '###########  ', '###########  ', '###########  '] + ['###          '] * 6
I_ = [' ########### '] * 3 + ['     ###     '] * 9 + [' ########### '] * 3
M_ = ['###       ###', '####     ####', '#####   #####', '###### ######', '#############', '### ##### ###', '###  ###  ###', '###   #   ###'] + ['###       ###'] * 7
FIM = [' ' + '   '.join(q) + '  ' for q in zip(N_, I_, M_)] + [' ' * 48]; assert {len(q) for q in FIM} == {48}
def quadro(cx, cy):
    s_ = b''
    for y in range(8):
        q = FIM[cy * 8 + y]; g = sum((q[cx * 8 + x] == '#') << (7 - x) for x in range(8)); z = sum((q[cx * 8 + x] != '#' and cx * 8 + x > 0 and q[cx * 8 + x - 1] == '#') << (7 - x) for x in range(8)); s_ += bytes([g | z, g])
    return s_
a.L('letras'); a(0x08, 0xe2, 0x20, 0xa9, 0x80, 0x8d, 0x15, 0x21, 0xc2, 0x30, 0xa2, 0, 0)
for q, (e_, z) in enumerate(((0x4800 + 0xc1 * 8, 64), (0x4800 + 0xda * 8, 160), (0x4800 + 0xea * 8, 256))):
    a(0xa9, e_ & 255, e_ >> 8, 0x8d, 0x16, 0x21); a.L('k%d' % q); a(0xbf, 'desenho', 3, 0x8d, 0x18, 0x21, 0xe8, 0xe8, 0xe0, z & 255, z >> 8, 0xd0, '>k%d' % q)
a(0x28, 0x4c, 0x1a, 0xb7); a.L('desenho'); a(*(b''.join(relevo(letra(x)) for x in 'çãú\xb8') + b''.join(quadro(x, y) for y in (0, 1) for x in range(6))))
c = a.fim(); D[INI:INI + len(c)] = c; R = a.r; w = lambda n: R[n].to_bytes(2, 'little')
troca(3, 0xb454, b'\x20\x1a\xb7', b'\x20' + w('letras'))
T = 0xc900; assert 0xc600 + len(c) <= T
def texto(linha, L):                # devolve o endereco; linha = altura na tela
    global T
    assert all(len(x) <= 31 for x in L), [len(x) for x in L]; b = bytes([linha]) + b'\r\r'.join(x.encode('latin-1') for x in L) + b'\r\0'; p = T; D[f2(3, p):f2(3, p) + len(b)] = b; T += len(b); return p.to_bytes(2, 'little')
troca(3, 0x80dd, b'\xa2\x57\x82', b'\xa2' + texto(D[f2(3, 0x8257)], [' Na ausência do Sultão, o', ' Grão-Vizir Jaffar governa', ' com mão de ferro.']))
troca(3, 0x80e5, b'\xa2\xb5\x82', b'\xa2' + texto(D[f2(3, 0x82b5)], [' Só há um obstáculo entre ele', ' e o trono: a bela e jovem', ' filha do Sultão...']))
# ---- resto da abertura
for a_, y, L in ((0x863d, 0x8658, [' Um aventureiro de terras', ' distantes conquistou o', ' coração da Princesa.']), (0x89ad, 0x89c8, ['  Por ordem de Jaffar, ele é', '  preso e jogado nas masmorras', '  do Sultão.']),
                 (0x9420, 0x94ab, [' Jaffar dá a ela uma escolha', ' e duas horas para decidir:', ' casar com ele... ou morrer.']), (0x9428, 0x9510, [' Trancada no alto da torre, a', ' Princesa só tem uma esperança:', ' o jovem corajoso que ela ama.']),
                 (0x9430, 0x958d, ['  O que ela não sabe é que ele', '  já está preso nas masmorras', '  de Jaffar...'])):
    troca(3, a_, b'\xa2' + y.to_bytes(2, 'little'), b'\xa2' + texto(D[f2(3, y)], L))
def guarda(b):                      # poe bytes no espaco livre do banco 3 e devolve o endereco
    global T
    p = T; assert p + len(b) < 0xffb0 and not any(D[f2(3, p):f2(3, p) + len(b)]); D[f2(3, p):f2(3, p) + len(b)] = b; T += len(b); return p
# ---- final: linha\0 espaco\0 ...
F0 = f2(3, 0xbd36); cauda = bytes(D[F0:F0 + 0x200]); cauda = cauda[cauda.index(b'PERSIA.') + 7:]; cauda = cauda[:cauda.index(b'\0\0') + 3]
FL = [' O tirano Jaffar foi derrotado.', ' Seu poder chegou ao fim.', ' Por todo o reino, o povo da', ' Pérsia aclama a Princesa...', ' e o jovem corajoso que a', ' salvou das trevas.', ' Ele já não é um estranho.', ' De hoje em diante, será', ' conhecido como...', ' PRÍNCIPE DA PÉRSIA.']; assert max(map(len, FL)) <= 31
n = guarda(b'\0 \0'.join(x.encode('latin-1') for x in FL) + cauda).to_bytes(2, 'little')
for a_ in (0xacaf, 0xad13, 0xad23): troca(3, a_, b'\xbf\x36\xbd\x03', b'\xbf' + n + b'\x03')
troca(3, 0xad1d, b'\x69\x36\xbd', b'\x69' + n)
# ---- creditos: cargos traduzidos, nomes iguais, e a autoria no fim
C0 = f2(3, 0xb862); cr = bytes(D[C0:C0 + 0x500]); cr = cr[:cr.index(b'\0') + 1]
for v, nv in (('           Producer', '           Produção'), ('           Director', '            Direção'), ('          Programming', '          Programação'), ('      Art and Animations', '        Arte e Animação'), ('             Music', '            Música'), ('         Thanks to ....', '         Agradecimentos'),
              ('   and all staffs of ', '   e toda a equipe da '), ('       Exective Producer', '       Produção Executiva'), ('         Original Game', '         Jogo Original'), ('        Jordan Mechner\r\x02\r\x02', '        Jordan Mechner\r\x02\r\x02\r\x02\r\x01          Tradução por\r\x01\r\x01          \xb8GuhClemente\r\x02\r\x02')):
    v = v.encode('latin-1'); assert cr.count(v) == 1, v; cr = cr.replace(v, nv.encode('latin-1'))
cr = cr.translate(bytes.maketrans(b'\xe7\xe3\xfa\xb8', b'\xc1\xc2\xc3\xc4')); assert cr.count(b'         \x84 \x1e\x1f') == 1; cr = cr.replace(b'         \x84 \x1e\x1f', b'             \x84')
n = guarda(cr).to_bytes(2, 'little')
for a_ in (0xb561, 0xb56a): troca(3, a_, b'\xbf\x62\xb8\x03', b'\xbf' + n + b'\x03')
# ---- menus e janelas: 01 coluna linha texto ... 00
def janela(b, a_, velho, L, caixa=None):   # troca o endereco do texto depois de JSL $008c87; caixa = (endereco, velha, nova)
    b_ = b''.join((bytes([1, x, y]) if x is not None else b'') + s_.encode('latin-1') for x, y, s_ in L) + b'\0'; troca(b, a_, b'\x22\x87\x8c\x00' + velho.to_bytes(2, 'little') + bytes([b]), b'\x22\x87\x8c\x00' + guarda(b_).to_bytes(2, 'little') + b'\x03')
    if caixa: troca(b, caixa[0], b'\x22\x76\x8a\x00' + bytes.fromhex(caixa[1]), b'\x22\x76\x8a\x00' + bytes.fromhex(caixa[2]))
janela(0, 0x9254, 0x925c, [(0, 0, '   MENU'), (0, 1, ' NOVO JOGO'), (0, 2, ' CONTINUAR'), (0, 3, ' TREINO'), (0, 4, ' RECORDES'), (0, 5, ' OPÇÕES')])
janela(0, 0x8f40, 0x9106, [(0, 0, '   MENU'), (0, 1, ' RECORDES'), (0, 2, ' SENHA'), (0, 3, ' SAIR'), (0, 4, ' OPÇÕES')])
janela(0, 0x8f28, 0x90a2, [(0, 0, '  STATUS'), (0, 1, 'FASE TEMPO'), (0, 2, '00 ---:--')], (0x8f20, '0a130b05', '0a130c05'))
janela(0, 0x90de, 0x90f2, [(0, 0, ' MODO DE TREINO')]); janela(2, 0xcb8a, 0xcb9a, [(0, 0, 'FIM DE JOGO')], (0xcb82, '0b0c0b03', '0a0c0d03'))
for a_, y, s_ in ((0xe02d, 0xe262, 'ABAIXAR'), (0xe03c, 0xe26f, 'ESPECIAL'), (0xe04b, 0xe27c, 'PULO FRONTAL'), (0xe05a, 0xe289, 'AGARRAR'), (0xe069, 0xe296, 'VER TEMPO'), (0xe080, 0xe2a3, 'MATAR')): assert len(s_) <= 12; janela(2, a_, y, [(None, 0, s_.ljust(12))])
for a_, y, l_, s_ in ((0xdfe5, 0xe2c5, 9, 'ESTÉREO'), (0xdfee, 0xe2cf, 9, 'MONO'), (0xe003, 0xe2d9, 10, 'LIGADO'), (0xdffa, 0xe2e0, 10, 'DESLIGADO')): janela(2, a_, y, [(13, l_, s_.ljust(9))])
def igual(b, v, nv):                # troca no lugar, mesmo tamanho
    v, nv = v.encode('latin-1'), nv.encode('latin-1'); k = D[b * 0x8000:(b + 1) * 0x8000]; assert len(v) == len(nv) and k.count(v) == 1, (v, len(v), len(nv), k.count(v)); p = b * 0x8000 + k.index(v); D[p:p + len(v)] = nv
for v, nv in (('   ENTER PASSWORD', '   DIGITE A SENHA'), ('  PASSWORD:', '     SENHA:'), ('CANCEL  OK', 'VOLTAR  OK'), ('     BEST TIME     ', '      RECORDES     '), ('LV  TIME  LV  TIME ', 'FASE      FASE     '), ('CLEAR TIME  ', 'SEU TEMPO   '), ('PASSWORD   1', 'SENHA      1'), ('PASSWORD  1', 'SENHA     1'),
              ('        OPTION', '        OPÇÕES'), ('      SOUND ', '        SOM '), ('     REPEAT ', '    REPETIR '), (' OK  CANCEL  INITIALIZE', ' OK  CANCELAR RESTAURAR'), ('STRIKE', 'ATAQUE'), ('BLOCK ', 'DEFESA'), (' LEVEL SELECT', ' ESCOLHE FASE'), (' SOUND SELECT', ' ESCOLHE SOM '), (' BOOST METER', ' MAIS VIDA  '), ('` LEVEL ??', '` FASE  ??'), ('` SOUND ??', '` SOM   ??')): igual(2, v, nv)
k = f2(2, 0xe2e7 + 0x0e); assert D[k] == 0x0c, hex(D[k]); D[k] = 0x0d     # seta do RESTAURAR
# ---- avisos durante o jogo (textos no fim do banco 1)
U = 0xfa80; assert not any(D[f2(1, U):0x10000])
for a_, y, s_ in ((0xc958, 0xca2f, 'TREINO !!'), (0xc996, 0xca27, 'O TEMPO ACABOU'), (0xca4a, 0xcae8, 'FASE '), (0xca9b, 0xcaef, 'TREINO '), (0xcb0e, 0xcb1d, 'Aperte um botão'), (0xc9e5, 0xca0e, ' MINUTOS RESTANTES'), (0xc9ea, 0xca1a, ' SEGUNDOS RESTANTES')):
    troca(1, a_, b'\xf4' + y.to_bytes(2, 'little'), b'\xf4' + U.to_bytes(2, 'little')); b_ = s_.encode('latin-1') + b'\0'; D[f2(1, U):f2(1, U) + len(b_)] = b_; U += len(b_)
def recua(a_, z, n_, V):            # os numeros vem logo depois da palavra, que ficou mais curta
    q = 0
    for i in range(f2(1, a_), f2(1, z)):
        if D[i] in (0x8d, 0xad, 0xbd, 0x9d) and D[i + 1] in V and D[i + 2] == 8: D[i + 1] -= n_; q += 1
    assert q == 6, q
recua(0xca5a, 0xca93, 1, (0x5c, 0x5d, 0x5e)); recua(0xcaab, 0xcae6, 2, (0x5f, 0x60, 0x61))
# ---- tela de titulo (imagem 07): depois de o jogo descomprimir e antes de mandar para o video, troca os desenhos e o mapa na memoria (7e:2800 e 7e:2000)
import titulo
DS, MP = titulo.dados(); g = bytearray(b'\x22\x19\xb5\x00\x08\xc2\x30')
for destino, b_ in [(0x7e2800 + n * 32, d) for n, d in DS] + [(0x7e2000 + p, d) for p, d in MP]:
    g += b'\xa2\0\0' + b'\xbf' + guarda(b_).to_bytes(2, 'little') + b'\x03' + b'\x9f' + destino.to_bytes(3, 'little') + b'\xe8\xe8\xe0' + len(b_).to_bytes(2, 'little') + b'\xd0\xf1'
g += b'\x28\x6b'; troca(3, 0x960a, b'\x22\x19\xb5\x00', b'\x22' + guarda(bytes(g)).to_bytes(2, 'little') + b'\x03')
print('banco 3 usado ate', hex(T))
D[0x7fdc:0x7fe0] = b'\xff\xff\0\0'; s = sum(D) & 0xffff; D[0x7fdc:0x7fe0] = (s ^ 0xffff).to_bytes(2, 'little') + s.to_bytes(2, 'little'); open(sys.argv[1], 'wb').write(D); print('ok', len(c), 'bytes de codigo', {k: hex(v) for k, v in R.items()})
