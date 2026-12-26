# Lámpara colgante de campana: pantalla de chapa esmaltada (negro grafito afuera, blanco adentro) con borde
# rebordeado, cuello con aro de bronce, prensacable, cable textil y florón atornillado. Lámpara globo opal a la vista.
from kit import *
import bmesh

SEG = 21
NEGRO, BRONCE = 0x2a2c30, 0xd2a85c

def modelo(K):
    K.fuerza_ao = .3; K.jaula = .002
    cable = K.tela(0x202124, trama=900, arrugas=0)

    def laca(N):
        m = N.ruido(5, 3, .6)
        return dict(color=N.rampa(m, [(.3, lin(NEGRO)), (.75, lin(0x303237))]), rug=.3)
    negro = K.material('negro', laca)

    def por_altura(nombre, bajo, alto=9):
        """negro esmaltado y bronce en una sola pieza: bronce por debajo de z=bajo y por encima de z=alto"""
        def f(N):
            z = N.xyz(N.pos())[2]
            es = N.mat('ADD', N.mat('LESS_THAN', z, bajo), N.mat('GREATER_THAN', z, alto), lim=True)
            return dict(color=N.mezcla(es, lin(NEGRO), lin(BRONCE)), rug=N.rango(es, 0, 1, .3, .27), metal=es)
        return K.material(nombre, f)
    m_cuello = por_altura('cuello', .2168, .2888)
    m_floron = por_altura('floron', .67154)

    def esmalte(N):
        z = N.xyz(N.pos())[2]  # kxyz trae un corrimiento al azar: para alturas, la posición real
        # blanco cálido: recibe la luz del globo, más fuerte a su altura y apagándose hacia el borde
        luz = N.rampa(z, [(.0, .28), (.05, .46), (.11, .68), (.19, .5)])
        col = N.rampa(z, [(.0, lin(0xede7d8)), (.12, lin(0xf7dfaa))])
        return dict(color=col, rug=.32, luz=luz)
    blanco = K.material('esmalte', esmalte)

    def opal(N):
        z = N.xyz(N.pos())[2]
        # globo encendido; arriba de z=.160 va el casquillo de bronce, apagado
        es = N.rampa(z, [(0, 0.0), (.1605, 1.0)], tipo='CONSTANT')
        col = N.rampa(z, [(.014, lin(0xfffcf2)), (.09, lin(0xfff3d4)), (.16, lin(0xffe2a0))])
        return dict(color=N.mezcla(es, col, lin(BRONCE)), rug=N.rango(es, 0, 1, .2, .3), metal=es,
                    luz=N.rampa(z, [(.014, 1.0), (.11, .95), (.1598, .7), (.1605, 0.0)]))
    globo = K.material('opal', opal)

    def torno(perfil, mat, seg, nombre, **kw):
        """torneado sin tapas"""
        o = K.torno(perfil, (0, 0, 0), mat, seg, nombre=nombre, **kw)
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 4], context='FACES_ONLY')
        bm.to_mesh(o.data); bm.free()
        return o

    # ---------- pantalla: una sola chapa (adentro, reborde enrollado, afuera), sin juntas ----------
    dentro = [(.0300, .1900), (.1250, .1530), (.1950, .0880), (.2420, .0010)]
    fuera = [(.2500, .0046), (.2458, .0125), (.2370, .060), (.2080, .123), (.1500, .173), (.0900, .1990), (.0580, .2062), (0, .2072)]
    pf = dentro + fuera; ni = len(dentro) - 1  # las primeras ni bandas son el interior blanco
    o = torno(pf, negro, SEG, 'pantalla', suave=55, uv=.85)
    o.data.materials.append(K.M[blanco]['m'])
    # textura en dos discos (vista de planta desarrollada): continua, sin cortes por sectores
    def radios(tramo, r0):
        L = [r0]
        for a, b in zip(tramo, tramo[1:]): L.append(L[-1] + hypot(b[0] - a[0], b[1] - a[1]))
        return L
    Ri = radios(dentro, .045)
    Ra = radios(fuera[::-1], .065)[::-1]
    R = Ri + Ra; uv = o.data.uv_layers['UVMap'].data
    for f in o.data.polygons:
        q, i = divmod(f.index, SEG)
        f.material_index = 1 if q < ni else 0
        cx = 0.0 if q < ni else 1.0
        for li in f.loop_indices:
            v = o.data.vertices[o.data.loops[li].vertex_index].co
            k = q if abs(v.z - pf[q][1]) < 1e-5 else q + 1
            a = atan2(v.y, v.x)
            s = R[k]  # el vértice central (cierre de arriba) queda en el medio del disco
            if q == ni:  # la banda del canto une los dos radios: va con el disco de afuera
                s = Ra[0] if k == q + 1 else Ra[0] + .006
            uv[li].uv = (cx + s * cos(a), s * sin(a))

    # ---------- cuello: aro de bronce, copa del portalámpara y prensacable, de una pieza ----------
    torno([(.0605, .2040), (.0600, .2130), (.0470, .2170), (.0455, .2780), (.0360, .2885), (.0140, .2890), (.0128, .3040), (.0052, .3240)],
          m_cuello, 12, 'cuello', suave=42, uv=2.0, detalle=1)

    # ---------- cable textil ----------
    K.cano([(0, 0, .2000), (0, 0, .655)], .0050, cable, seg=4, tapas=False, nombre='cable', uv=.6)

    # ---------- florón contra el techo, con su niple ----------
    torno([(.0052, .6500), (.0100, .6545), (.0125, .6720)], m_floron, 6, 'niple', suave=42, uv=1.7, detalle=1)
    # disco cerrado abajo y abierto contra el techo: pocos anillos, para que de lejos no se retuerza
    torno([(0, .6716), (.0520, .6722), (.0624, .6808), (.0630, .7000)], m_floron, 10, 'floron', suave=42, uv=1.5)
    t = K.cil(.0080, .0036, (-.034, 0, .6692), m_floron, seg=6, b=0, nombre='tornillo', detalle=0, uv=2.5)
    K.copias(t, [((.068, 0, 0), 0)])

    # ---------- globo opal G140 con su casquillo (lo tapa casi entero la pantalla) ----------
    torno([(.0000, .0140), (.0420, .0240), (.0680, .0560), (.0680, .0950), (.0490, .1350), (.0300, .1600), (.0310, .2000)],
          globo, 12, 'globo', suave=70, uv=.8, detalle=1)

    K.vista('abajo', (.42, -.72, -.50), (0, 0, .12), 34)
    K.vista('cuello', (.30, -.55, .42), (0, 0, .25), 30)
    K.vista('floron', (.20, -.36, .50), (0, 0, .67), 28)
    K.vista('perfil', (0, -2.1, .35), (0, 0, .35), 22)
