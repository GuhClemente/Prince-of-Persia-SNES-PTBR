# Desmontador de 65816 (LoROM). uso: dis.py ROM BANCO:ENDERECO [linhas] [m x]  ou  dis.py ROM refs BANCO:ENDERECO
import sys
T = '''BRK b|ORA (d,x)|COP b|ORA d,s|TSB d|ORA d|ASL d|ORA [d]|PHP|ORA #m|ASL A|PHD|TSB a|ORA a|ASL a|ORA l|BPL r|ORA (d),y|ORA (d)|ORA (d,s),y|TRB d|ORA d,x|ASL d,x|ORA [d],y|CLC|ORA a,y|INC A|TCS|TRB a|ORA a,x|ASL a,x|ORA l,x|JSR a|AND (d,x)|JSL l|AND d,s|BIT d|AND d|ROL d|AND [d]|PLP|AND #m|ROL A|PLD|BIT a|AND a|ROL a|AND l|BMI r|AND (d),y|AND (d)|AND (d,s),y|BIT d,x|AND d,x|ROL d,x|AND [d],y|SEC|AND a,y|DEC A|TSC|BIT a,x|AND a,x|ROL a,x|AND l,x|RTI|EOR (d,x)|WDM b|EOR d,s|MVP mv|EOR d|LSR d|EOR [d]|PHA|EOR #m|LSR A|PHK|JMP a|EOR a|LSR a|EOR l|BVC r|EOR (d),y|EOR (d)|EOR (d,s),y|MVN mv|EOR d,x|LSR d,x|EOR [d],y|CLI|EOR a,y|PHY|TCD|JMP l|EOR a,x|LSR a,x|EOR l,x|RTS|ADC (d,x)|PER R|ADC d,s|STZ d|ADC d|ROR d|ADC [d]|PLA|ADC #m|ROR A|RTL|JMP (a)|ADC a|ROR a|ADC l|BVS r|ADC (d),y|ADC (d)|ADC (d,s),y|STZ d,x|ADC d,x|ROR d,x|ADC [d],y|SEI|ADC a,y|PLY|TDC|JMP (a,x)|ADC a,x|ROR a,x|ADC l,x|BRA r|STA (d,x)|BRL R|STA d,s|STY d|STA d|STX d|STA [d]|DEY|BIT #m|TXA|PHB|STY a|STA a|STX a|STA l|BCC r|STA (d),y|STA (d)|STA (d,s),y|STY d,x|STA d,x|STX d,y|STA [d],y|TYA|STA a,y|TXS|TXY|STZ a|STA a,x|STZ a,x|STA l,x|LDY #x|LDA (d,x)|LDX #x|LDA d,s|LDY d|LDA d|LDX d|LDA [d]|TAY|LDA #m|TAX|PLB|LDY a|LDA a|LDX a|LDA l|BCS r|LDA (d),y|LDA (d)|LDA (d,s),y|LDY d,x|LDA d,x|LDX d,y|LDA [d],y|CLV|LDA a,y|TSX|TYX|LDY a,x|LDA a,x|LDX a,y|LDA l,x|CPY #x|CMP (d,x)|REP b|CMP d,s|CPY d|CMP d|DEC d|CMP [d]|INY|CMP #m|DEX|WAI|CPY a|CMP a|DEC a|CMP l|BNE r|CMP (d),y|CMP (d)|CMP (d,s),y|PEI (d)|CMP d,x|DEC d,x|CMP [d],y|CLD|CMP a,y|PHX|STP|JML [a]|CMP a,x|DEC a,x|CMP l,x|CPX #x|SBC (d,x)|SEP b|SBC d,s|CPX d|SBC d|INC d|SBC [d]|INX|SBC #m|NOP|XBA|CPX a|SBC a|INC a|SBC l|BEQ r|SBC (d),y|SBC (d)|SBC (d,s),y|PEA a|SBC d,x|INC d,x|SBC [d],y|SED|SBC a,y|PLX|XCE|JSR (a,x)|SBC a,x|INC a,x|SBC l,x'''.split('|')
assert len(T) == 256, len(T)
def f2(b, a): return (b & 0x7f) * 0x8000 + (a & 0x7fff)
def um(D, b, a, m, x):   # devolve tamanho, texto, m, x
    p = f2(b, a); o = D[p]; n, _, k = T[o].partition(' ')
    if k in ('', 'A'): return 1, T[o], m, x
    if k == '#m': s = 1 if m else 2; v = int.from_bytes(D[p + 1:p + 1 + s], 'little'); return 1 + s, f'{n} #${v:0{s * 2}x}', m, x
    if k == '#x': s = 1 if x else 2; v = int.from_bytes(D[p + 1:p + 1 + s], 'little'); return 1 + s, f'{n} #${v:0{s * 2}x}', m, x
    if k == 'b':
        v = D[p + 1]
        if n == 'REP': m, x = (0 if v & 32 else m), (0 if v & 16 else x)
        if n == 'SEP': m, x = (1 if v & 32 else m), (1 if v & 16 else x)
        return 2, f'{n} #${v:02x}', m, x
    if k == 'r': v = D[p + 1]; v -= 256 * (v > 127); return 2, f'{n} ${(a + 2 + v) & 65535:04x}', m, x
    if k == 'R': v = D[p + 1] | D[p + 2] << 8; return 3, f'{n} ${(a + 3 + v) & 65535:04x}', m, x
    if k == 'mv': return 3, f'{n} ${D[p + 2]:02x},${D[p + 1]:02x}', m, x
    s = 3 if 'l' in k else 2 if 'a' in k else 1; v = int.from_bytes(D[p + 1:p + 1 + s], 'little'); c = 'l' if s == 3 else 'a' if s == 2 else 'd'; return 1 + s, f'{n} ' + k.replace(c, f'${v:0{s * 2}x}', 1), m, x
def lista(D, b, a, n, m=1, x=1):
    for _ in range(n):
        s, t, m2, x2 = um(D, b, a, m, x); p = f2(b, a); print(f'{b:02x}:{a:04x}  {D[p:p + s].hex(" "):12s} {"m" if m else "M"}{"x" if x else "X"}  {t}'); m, x = m2, x2; a += s
        if t.split()[0] in ('RTS', 'RTL', 'RTI', 'JMP', 'JML', 'BRA', 'BRL'): print('  ----')
if __name__ == '__main__':
    D = open(sys.argv[1], 'rb').read()
    if sys.argv[2] == 'refs':
        for e in sys.argv[3:]:
            b, a = (int(v, 16) for v in e.split(':')); L = [f'{i >> 15:02x}:{(i & 0x7fff) | 0x8000:04x} longo' for i in range(len(D) - 3) if D[i] in (0x22, 0x5c) and D[i + 1:i + 3] == a.to_bytes(2, 'little') and D[i + 3] & 0x7f == b & 0x7f]
            L += [f'{b:02x}:{(i & 0x7fff) | 0x8000:04x} {T[D[i]]}' for i in range(b * 0x8000, b * 0x8000 + 0x7ffd) if D[i] in (0x20, 0x4c, 0xf4, 0xbd, 0xb9, 0xa2, 0xa0, 0xa9) and D[i + 1:i + 3] == a.to_bytes(2, 'little')]; print(e, L)
    else:
        b, a = (int(v, 16) for v in sys.argv[2].split(':')); lista(D, b, a, int(sys.argv[3]) if len(sys.argv) > 3 else 60, *(int(v) for v in sys.argv[4:6]))
