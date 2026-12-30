# Lista os textos em ASCII da ROM, com o endereco. uso: textos.py [ROM] [minimo de letras]
import sys, os, re
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = open(sys.argv[1] if len(sys.argv) > 1 else B + '/original/usa.sfc', 'rb').read(); N = int(sys.argv[2]) if len(sys.argv) > 2 else 6
for m in re.finditer(rb'[ -Z.a-z]{%d,}' % N, D):
    t = m[0].decode('ascii')
    if sum(c.isalpha() or c == ' ' for c in t) > .8 * len(t) and len(set(t)) > 3: p = m.start(); print(f'{p >> 15:02x}:{p & 0x7fff | 0x8000:04x}  {t}')
