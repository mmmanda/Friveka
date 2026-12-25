# Lámpara colgante de campana: pantalla de chapa esmaltada (negro grafito afuera, blanco adentro) con borde
# rebordeado, cuello con aro de bronce, prensacable, cable textil y florón atornillado. Lámpara globo opal a la vista.
from kit import *
import bmesh

SEG = 22

def modelo(K):
    K.fuerza_ao = .35; K.jaula = .004
    negro = K.pintura(0x2a2c30, brillo=.3, desgaste=.45, grano=.35)
    bronce = K.metal('dorado', 0xcfa45a, brillo=.27)
    cable = K.tela(0x202124, trama=900, arrugas=0)

    def esmalte(N):
        z = N.xyz(N.pos())[2]  # kxyz trae un corrimiento al azar: para alturas, la posición real
        # blanco cálido: recibe la luz del globo, más fuerte a su altura y apagándose hacia el borde
        luz = N.rampa(z, [(.0, .3), (.05, .46), (.11, .68), (.19, .5)])
        col = N.rampa(z, [(.0, lin(0xede7d8)), (.12, lin(0xf7dfaa))])
        return dict(color=col, rug=.32, luz=luz)
    blanco = K.material('esmalte', esmalte)

    def opal(N):
        z = N.xyz(N.pos())[2]  # kxyz trae un corrimiento al azar: para alturas, la posición real
        # globo encendido; arriba de z=.160 asoma la base de la lámpara, gris y apagada
        col = N.rampa(z, [(.014, lin(0xfffcf2)), (.09, lin(0xfff5da)), (.155, lin(0xfff0cc)), (.164, lin(0x9c9a94))])
        return dict(color=col, rug=.2, luz=N.rampa(z, [(.014, 1.0), (.11, 1.0), (.155, .75), (.164, 0.0)]))
    globo = K.material('opal', opal)

    def torno(perfil, mat, seg, nombre, partes=1, **kw):
        """torneado sin tapas; 'partes' corta la tira de textura en sectores para que entre mejor"""
        o = K.torno(perfil, (0, 0, 0), mat, seg, nombre=nombre, **kw)
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 4], context='FACES_ONLY')
        bm.to_mesh(o.data); bm.free()
        if partes > 1:
            l = o.data.uv_layers['UVMap'].data
            for f in o.data.polygons:
                c = f.center; k = int((atan2(c.y, c.x) % (2 * pi)) / (2 * pi) * partes)
                for i in f.loop_indices: l[i].uv = (l[i].uv[0], l[i].uv[1] + k * .5)
        return o

    # ---------- pantalla: piel exterior + reborde enrollado, y piel interior ----------
    fuera = [(.2425, .0004), (.2500, .0042), (.2458, .0115),   # reborde
             (.2370, .060), (.2080, .123), (.1500, .173), (.0900, .199), (.0000, .209)]
    torno(fuera, negro, SEG, 'pantalla', partes=3, suave=55, uv=1.0)
    dentro = [(.0300, .1900), (.1220, .1540), (.1820, .1030), (.2190, .0500), (.2420, .0014)]
    torno(dentro, blanco, SEG, 'interior', partes=3, suave=55, uv=.8)

    # ---------- cuello: copa del portalámpara con aro de bronce en la unión ----------
    torno([(.0575, .2025), (.0580, .2100), (.0468, .2145)], bronce, 12, 'aro', suave=50, uv=1.3, detalle=1)
    torno([(.0478, .2130), (.0462, .2740), (.0390, .2865), (.0145, .2895)], negro, 12, 'copa', suave=50, uv=1.1, detalle=1)
    # prensacable de bronce
    torno([(.0150, .2890), (.0140, .3030), (.0085, .3070), (.0050, .3290)], bronce, 6, 'prensacable', suave=45, uv=1.2, detalle=1)
    # ranuras de ventilación estampadas en la copa
    ran = K.caja((.0075, .004, .036), (0, -.0462, .246), K.liso(0x08080a, rug=.85), r=.0018, n=2, nombre='ranura', detalle=0)
    K.solo_relieve(ran)
    K.copias(ran, [(Matrix.Rotation(radians(a), 3, 'Z') @ Vector((0, -.0462, 0)) - Vector((0, -.0462, 0)), a) for a in range(45, 360, 45)])

    # ---------- cable textil ----------
    K.cano([(0, 0, .2070), (0, 0, .655)], .0046, cable, seg=5, tapas=False, nombre='cable', uv=.7)

    # ---------- florón contra el techo ----------
    torno([(.0050, .6500), (.0095, .6540), (.0120, .6720)], bronce, 6, 'niple', suave=45, uv=1.2, detalle=1)
    torno([(.0100, .6710), (.0520, .6725), (.0620, .6805), (.0630, .7000)], negro, 14, 'floron', suave=50, uv=1.0)
    for x in (-.033, .033):
        t = K.cil(.0075, .0026, (x, 0, .6694), bronce, seg=10, b=.001, nombre='tornillo', detalle=0)
        s = K.caja((.0115, .0022, .0012), (x, 0, .6690), K.liso(0x241a0c, rug=.6), r=0, nombre='muesca', rot=(0, 0, 25), detalle=0)
        K.solo_relieve(t, s)

    # ---------- globo opal G140 con su casquillo de porcelana (lo tapa casi entero la pantalla) ----------
    torno([(.0000, .0140), (.0420, .0240), (.0680, .0560), (.0680, .0950), (.0490, .1350), (.0300, .1600), (.0310, .2040)], globo, 12, 'globo', suave=70, uv=.9, detalle=1)

    K.vista('abajo', (.42, -.72, -.50), (0, 0, .12), 34)
    K.vista('cuello', (.30, -.55, .42), (0, 0, .25), 30)
    K.vista('floron', (.20, -.36, .50), (0, 0, .67), 28)
    K.vista('perfil', (0, -2.1, .35), (0, 0, .35), 22)
