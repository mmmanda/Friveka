# Mástil de escuela: base de hormigón, mástil blanco cónico, collares, roldana con driza, bola dorada y bandera ondeada (parte 'bandera').
from kit import *

def modelo(K):
    blanco = K.pintura(0xf2f4f7, brillo=.45, desgaste=.35)
    hor = K.piedra('hormigon')
    ace = K.metal('galvanizado')
    cromo = K.metal('cromo')
    oro = K.metal('dorado')
    soga = K.liso(0xe8e4d8, rug=.85)
    HB = .28
    K.caja((.50, .50, HB), (0, 0, 0), hor, r=.02, n=1, base=True, nombre='dado')
    K.caja((.36, .36, .03), (0, 0, HB), hor, r=.01, n=1, base=True, nombre='peldano')
    K.caja((.20, .20, .014), (0, 0, HB + .03), ace, r=.003, n=1, base=True, nombre='placa')
    bul = [K.cil(.008, .004, (x, y, HB + .044), cromo, seg=6, b=0, nombre='bulon') for x in (-.07, .07) for y in (-.07, .07)]
    K.solo_relieve(*bul)
    # mástil torneado y cónico, con collares en las uniones de tramos
    z0 = HB + .044
    K.torno([(.0, z0), (.085, z0), (.085, z0 + .03), (.058, z0 + .05), (.058, z0 + .055), (.056, z0 + .10), (.056, 3.0), (.062, 3.0), (.062, 3.05), (.046, 3.05), (.046, 6.0),
             (.052, 6.0), (.052, 6.05), (.032, 6.05), (.030, 8.85), (.036, 8.85), (.036, 8.88), (.0, 8.88)], (0, 0, 0), blanco, seg=12, nombre='mastil', uv=1)
    K.esfera(.055, (0, 0, 8.945), oro, seg=12, ani=8, nombre='bola')
    # roldana y driza
    K.caja((.03, .02, .07), (0, -.036, 8.76), ace, r=.003, n=1, nombre='soporte', detalle=1)
    K.torno([(.0, -.006), (.026, -.006), (.03, -.003), (.03, .003), (.026, .006), (.0, .006)], (0, -.05, 8.76), ace, seg=14, rot=(90, 0, 0), nombre='roldana', uv=1.5)
    for x in (-.03, .03):
        K.cano([(x, -.066, 8.76), (x, -.070, 6.0), (x, -.074, 1.62)], .0035, soga, seg=4, tapas=False, nombre='driza', uv=1)
    K.caja((.09, .02, .012), (0, -.075, 1.6), ace, r=.003, n=1, nombre='cornamusa', detalle=1)
    # bandera
    K.parte('bandera')
    def tela(c):
        def f(N):
            a = lin(c); w1 = N.onda(260, 'X', .4, 1); w2 = N.onda(260, 'Z', .4, 1); h = N.mat('MULTIPLY', N.mat('ADD', w1, w2), .5); col = N.mezcla(N.rango(h, .3, .7, 0, .10), a, mezcla(a, (0, 0, 0), .5))
            return dict(color=col, rug=.85, relieve=h, prof=.0006)
        return K.material('bt' + K._id(c), f)
    def fra(N):
        a, b = lin(0x74acdf), lin(0xf4f4f0); z = N.xyz(N.pos())[2]; t = N.mat('DIVIDE', N.mat('SUBTRACT', z, 7.35), 1.5)
        col = N.rampa(t, [(0, a), (.333, b), (.667, a)], 'CONSTANT'); w = N.mat('MULTIPLY', N.mat('ADD', N.onda(260, 'X', .4, 1), N.onda(260, 'Z', .4, 1)), .5)
        col = N.mezcla(N.rango(w, .3, .7, 0, .10), col, mezcla(a, (0, 0, 0), .5)); return dict(color=col, rug=.85, relieve=w, prof=.0006)
    fm = K.material('bandera', fra)
    L, A, Z1 = 2.17, 1.5, 8.82
    def f(u, v):
        x = .07 + L * u * (1 - .03 * sin(pi * u)); amp = .25 * u ** .8
        y = amp * sin(2 * pi * (1.25 * u) - .6) * (1 - .25 * v) + .06 * sin(5 * v + 2 * u) + .025 * sin(11 * u + 3 * v)
        return (x, y, Z1 - A * v - .06 * u * sin(pi * v) * 1.0)
    K.superficie(f, 16, 5, fm, e=.004, nombre='bandera', uv=3)
    for z in (8.76, 7.44):
        K.caja((.02, .02, .03), (.07, 0, z), ace, r=.002, n=1, nombre='broche', detalle=1)
    K.vista('punta', (1.6, -1.6, 8.6), (.5, 0, 8.4), 40)
    K.vista('base', (.9, -.9, .7), (0, 0, .6), 40)
    K.vista('roldana', (.25, -.55, 8.85), (0, -.05, 8.7), 30)
