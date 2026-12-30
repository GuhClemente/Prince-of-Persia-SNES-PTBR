# Roda uma ROM de SNES sem janela no motor do Karamelo. uso: roda.py ROM SAIDA "acoes"
# m0579=0e = escreve na RAM
# o motor vem com o Karamelo Emulador (snes.dll); outro lugar: defina a variavel NUCLEO com o caminho
# acoes: w60 = 60 quadros | b8 / b3 = aperta botao (3 start, 8 A, 0 B) | f = foto | r = salva a RAM | F30 = foto a cada 30 quadros (F0 desliga)
import ctypes as C, os, sys, struct, wave
import numpy as np
from PIL import Image
WRAM = 0x284   # posicao da RAM dentro do ponto salvo
rom, S, acoes = sys.argv[1:4]; rom = os.path.abspath(rom); S = os.path.abspath(S); os.makedirs(S, exist_ok=True)
L = C.CDLL(os.environ.get('NUCLEO', 'C:/Karamelo/cores/snes.dll')); q = [None]; som = []; bt = set(); fmt = [0]; log = []; sd = S.encode(); n = 0; cada = 0
class GI(C.Structure): _fields_ = [('path', C.c_char_p), ('data', C.c_void_p), ('size', C.c_size_t), ('meta', C.c_char_p)]
class AV(C.Structure): _fields_ = [('g', C.c_uint * 4), ('a', C.c_float), ('_', C.c_float), ('fps', C.c_double), ('sr', C.c_double)]
class SI(C.Structure): _fields_ = [('n', C.c_char_p), ('v', C.c_char_p), ('e', C.c_char_p), ('full', C.c_bool), ('b', C.c_bool)]
@C.CFUNCTYPE(C.c_bool, C.c_uint, C.c_void_p)
def amb(c, d):
    c &= 0xffff
    if c == 15: C.cast(C.c_void_p(d + 8), C.POINTER(C.c_void_p))[0] = None; return False   # sem opcao: evita lixo na escolha de regiao
    if c in (9, 31): C.cast(d, C.POINTER(C.c_char_p))[0] = sd; return True
    if c == 10: fmt[0] = C.cast(d, C.POINTER(C.c_int))[0]; return True
    if c == 3: C.cast(d, C.POINTER(C.c_bool))[0] = True; return True
    return False
@C.CFUNCTYPE(None, C.c_void_p, C.c_uint, C.c_uint, C.c_size_t)
def video(p, w, h, passo):
    if p and p != 0xffffffffffffffff: q[0] = (C.string_at(p, h * passo), w, h, passo)
@C.CFUNCTYPE(None, C.c_int16, C.c_int16)
def a1(l, r): som.append(struct.pack('<hh', l, r))
@C.CFUNCTYPE(C.c_size_t, C.c_void_p, C.c_size_t)
def ab(p, k): som.append(C.string_at(p, k * 4)); return k
pol = C.CFUNCTYPE(None)(lambda: None); est = C.CFUNCTYPE(C.c_int16, C.c_uint, C.c_uint, C.c_uint, C.c_uint)(lambda a, b, c, d: int(a == 0 and (b & 255) == 1 and d in bt))
L.retro_set_environment(amb); L.retro_set_video_refresh(video); L.retro_set_audio_sample(a1); L.retro_set_audio_sample_batch(ab); L.retro_set_input_poll(pol); L.retro_set_input_state(est); L.retro_init(); L.retro_load_game.restype = C.c_bool
si = SI(); L.retro_get_system_info(C.byref(si)); d = open(rom, 'rb').read(); buf = C.create_string_buffer(d, len(d)); ok = L.retro_load_game(C.byref(GI(rom.encode(), C.cast(buf, C.c_void_p), len(d), None))); assert ok, 'nao abriu'
av = AV(); L.retro_get_system_av_info(C.byref(av)); L.retro_get_memory_data.restype = C.c_void_p; L.retro_get_memory_size.restype = C.c_size_t; print(si.n, si.v, 'fps', av.fps, 'taxa', av.sr)
assert av.fps > 60, 'abriu em 50 Hz: rodar de novo'
def foto():
    b, w, h, p = q[0]
    if fmt[0] == 1: a = np.frombuffer(b, np.uint8).reshape(h, p)[:, :w * 4].reshape(h, w, 4)[..., 2::-1]
    else: v = np.frombuffer(b, np.uint8).reshape(h, p)[:, :w * 2].copy().view('<u2').astype(int); a = np.stack([(v >> 11) * 8, ((v >> 5) & 63) * 4, (v & 31) * 8], -1).astype(np.uint8)
    Image.fromarray(np.ascontiguousarray(a)).resize((512, 448), 0).save(f'{S}/q{n:05d}.png')
def roda(k):
    global n
    for _ in range(k):
        L.retro_run(); n += 1
        if cada and n % cada == 0: foto()
def ram(t):
    L.retro_serialize_size.restype = C.c_size_t; L.retro_serialize.argtypes = [C.c_void_p, C.c_size_t]; z = L.retro_serialize_size(); b = C.create_string_buffer(z); L.retro_serialize(b, z); open(S + '/estado.bin', 'wb').write(b.raw); open(f'{S}/estado_{t:05d}.bin', 'wb').write(b.raw)
    for i, nm in ((2, 'wram'), (3, 'vram')):
        k = L.retro_get_memory_size(i); p = L.retro_get_memory_data(i)
        if p and k: open(f'{S}/{nm}_{t}.bin', 'wb').write(C.string_at(p, k))
for a in acoes.split():
    c, r = a[0], a[1:]
    if c == 'w': roda(int(r))
    elif c == 'b': bt.add(int(r)); roda(6); bt.discard(int(r)); roda(4)
    elif c == 's': bt.add(int(r))                  # s7 segura o botao, l7 larga
    elif c == 'l': bt.discard(int(r))
    elif c == 'f': foto()
    elif c == 'F': cada = int(r)
    elif c == 'r': ram(n)
    elif c == 'm':                      # m0579=0e: escreve na RAM (endereco=bytes em hexa)
        e, v = r.split('='); L.retro_serialize_size.restype = C.c_size_t; L.retro_serialize.argtypes = L.retro_unserialize.argtypes = [C.c_void_p, C.c_size_t]; z = L.retro_serialize_size(); b = C.create_string_buffer(z); L.retro_serialize(b, z)
        C.memmove(C.addressof(b) + WRAM + int(e, 16), bytes.fromhex(v), len(v) // 2); assert L.retro_unserialize(b, z)
w = wave.open(S + '/som.wav', 'wb'); w.setparams((2, 2, int(round(av.sr)), 0, 'NONE', '')); w.writeframes(b''.join(som)); w.close(); print('quadros', n); sys.stdout.flush(); os._exit(0)
