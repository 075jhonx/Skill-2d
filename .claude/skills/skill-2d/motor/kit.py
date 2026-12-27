"""Motor: 3D pintado como desenho. Tudo é função do tempo t, então o mesmo t dá o mesmo quadro.
Unidades: personagem tem ~2,2 de altura. x = direita, y = fundo, z = cima. A frente do personagem é -y."""
import math
import hashlib
import bpy
import numpy as np

# ---------------------------------------------------------------- estilos
# linha: cor do contorno; peso: espessura (fração da altura do quadro); cen: peso no cenário
# sombra: quanto a sombra multiplica a cor; olho: tipo de olho desenhado
# corpo: proporção padrão (ver CORPOS em personagem.py); tom: ângulo em que a luz vira sombra (maior = sombra em meia-lua fina)
# segura: a pose troca de estalo e fica parada, só a boca mexe (54% dos quadros da referência são assim)
ESTILOS = {
    "ameixa":  dict(linha="#2b1230", peso=.0075, cen=.28, sombra=(.60, .45, .74), olho="branco", brilho=.0, corpo="cartum", tom=1.12),
    "roxo":    dict(linha="#4a3cc0", peso=.0070, cen=0,   sombra=(.80, .80, .93), olho="cheio", brilho=.0, corpo="cartum", tom=1.12),
    "pintado": dict(linha="#4a2430", peso=.0030, cen=.35, sombra=(.60, .57, .90), olho="iris", brilho=.22, corpo="jovem", tom=1.40, segura=True),
}
VERTICAL, FPS, VOZ, FALAS = True, 30, None, []
EST, SOL, _mats, _pecas, _cam = {}, np.zeros(3), {}, [], {}  # mudam por dentro: os outros arquivos importam com *

lim = lambda x, a=0., b=1.: min(b, max(a, x))
def suave(t, a, b): x = lim((t - a) / (b - a)); return x * x * (3 - 2 * x)
def estala(t, a, d=.3): x = lim((t - a) / d) - 1; return 1 + 2.7 * x**3 + 1.7 * x * x  # passa do ponto e volta
def sorte(n): x = math.sin(n * 127.1 + 311.7) * 43758.5453; return x - math.floor(x)
def cor(h, k=1):
    if not isinstance(h, str): return tuple(h)[:3]
    v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(k * (c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in v)
def V(*a): return np.array(a, float)
def Rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def Ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def Rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def unit(v): return v / (np.linalg.norm(v) + 1e-9)

# ---------------------------------------------------------------- começo da cena
CONTRALUZ = (.20, .40, .90)  # sol atrás do personagem: topo da cabeça creme, rosto lilás. novo(..., sol=CONTRALUZ)
def novo(estilo, sol=(-.55, -.85, .55), cor_sol="#fff1d6"):
    """Zera o Blender e escolhe o estilo. sol: direção de onde a luz vem."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear(); _pecas.clear(); ESTADO.clear()
    EST.clear(); EST.update(ESTILOS[estilo]); SOL[:] = unit(V(*sol)); NEVOA["max"] = 0.
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    c = s.cycles
    c.light_sampling_threshold = 0; c.samples, c.use_adaptive_sampling, c.use_denoising = 16, True, False
    c.adaptive_threshold, c.adaptive_min_samples, c.use_light_tree = .1, 2, False; s.render.use_persistent_data = True
    c.max_bounces = c.glossy_bounces = 1; c.diffuse_bounces = c.transmission_bounces = 0; c.transparent_max_bounces = 40; c.caustics_reflective = c.caustics_refractive = False
    s.view_settings.view_transform = "Standard"
    s.render.resolution_x, s.render.resolution_y = (1080, 1920) if VERTICAL else (1920, 1080)
    s.render.film_transparent = False
    luz = bpy.data.lights.new("sol", "SUN"); luz.angle = 0; luz.cycles.use_multiple_importance_sampling = False; luz.color = cor(cor_sol)
    TOM[0] = EST["tom"]; luz.energy = 2 * math.pi * (1 - math.cos(TOM[0] + TOM[1]))  # faz a parte iluminada sair na cor exata
    o = bpy.data.objects.new("sol", luz); s.collection.objects.link(o)
    from mathutils import Vector
    o.rotation_euler = Vector(SOL).to_track_quat("Z", "Y").to_euler()
    cam = bpy.data.cameras.new("cam"); cam.sensor_fit = "VERTICAL"; cam.sensor_height = 24; cam.clip_end = 2000
    s.camera = bpy.data.objects.new("cam", cam); s.collection.objects.link(s.camera)
    ceu("#7ec3f0", "#dff1fb")
TOM = [1.12, .05]  # ângulo em que a luz vira sombra, e a maciez da borda

class Nos:
    """Atalho para montar material sem repetir 'nodes.new' cem vezes."""
    def __init__(s, arvore): s.a = arvore; arvore.nodes.clear()
    def __call__(s, tipo, saida=0, **k):
        n = s.a.nodes.new("ShaderNode" + tipo)
        ent = k.pop("ent", {})
        for a, v in k.items(): setattr(n, a, v)
        for e, v in ent.items():
            if isinstance(v, bpy.types.NodeSocket): s.a.links.new(v, n.inputs[e])
            else: n.inputs[e].default_value = (*v, 1) if isinstance(v, tuple) and n.inputs[e].type == "RGBA" else v
        s.n = n
        return n.outputs[saida] if n.outputs else None
    def conta(s, op, a, b=0.): return s("Math", operation=op, ent={0: a, 1: b})
    def rampa(s, fac, pontos, modo="LINEAR"):
        r = s("ValToRGB", ent={0: fac}); e = s.n.color_ramp; e.interpolation = modo
        while len(e.elements) < len(pontos): e.elements.new(.5)
        for q, (p, c) in zip(e.elements, pontos): q.position = p; q.color = (*cor(c), 1)
        return r
    def mistura(s, fac, a, b, modo="MIX"):
        s("Mix", data_type="RGBA", blend_type=modo)
        n = s.n; s.a.links.new(fac, n.inputs[0]) if isinstance(fac, bpy.types.NodeSocket) else setattr(n.inputs[0], "default_value", fac)
        for i, v in ((6, a), (7, b)):
            if isinstance(v, bpy.types.NodeSocket): s.a.links.new(v, n.inputs[i])
            else: n.inputs[i].default_value = (*cor(v), 1)
        return n.outputs[2]

NEVOA = dict(cor="#ffffff", de=1e4, ate=2e4, max=0.)
def nevoa(c, de, ate, maximo=.8): NEVOA.update(cor=c, de=de, ate=ate, max=maximo)  # chame antes de criar o cenário

def tinta(c, padrao="lisa", c2=None, esc=1., brilho=None, unico=False, eixo="xz", tons=False):
    """Material de desenho: 2 tons, com sombra colorida.
    padrao: lisa | pincel | piso | tijolo | telha | madeira | marmore | listra | pano (só com uv: borda da sombra irregular).
    tons: três tons e borda clara, para personagem. eixo: plano do desenho (xy, xz, yz ou uv)."""
    chave = (c, padrao, c2, esc, brilho, eixo, tons, tuple(NEVOA.values()))
    if not unico and chave in _mats: return _mats[chave]
    m = bpy.data.materials.new("tinta"); m.use_nodes = True; m.cycles.emission_sampling = "NONE"; N = Nos(m.node_tree)
    base = N("RGB"); rgb = N.n; rgb.outputs[0].default_value = (*cor(c), 1)
    if padrao not in ("lisa", "pano"):
        pos = N("TexCoord", "UV") if eixo == "uv" else N("NewGeometry", "Position")
        N("SeparateXYZ", ent={0: pos}); se = N.n.outputs
        i = {"xy": (0, 1, 2), "xz": (0, 2, 1), "yz": (1, 2, 0), "uv": (0, 1, 2)}[eixo]
        p = N("CombineXYZ", ent={0: se[i[0]], 1: se[i[1]], 2: 0. if padrao in ("piso", "tijolo", "telha") else se[i[2]]})
        ruido = N("TexNoise", ent={"Vector": p, "Scale": 1.6 / esc, "Detail": 4., "Roughness": .6})
        manchas = N.rampa(ruido, [(.30, "#a8a0b8"), (.44, "#e2dcea"), (.56, "#ffffff"), (.72, "#ffffff")])
        if padrao in ("piso", "tijolo", "telha"):
            w, h, junta = {"piso": (1., 1., .012), "tijolo": (.62, .3, .03), "telha": (.3, .22, .014)}[padrao]
            escuro = N.mistura(1., base, "#d2b4b8", "MULTIPLY")
            base = N("TexBrick", offset=.0 if padrao == "piso" else .5, squash=1.,
                     ent={"Vector": p, "Color1": base, "Color2": cor(c2) if c2 else escuro, "Mortar": tuple(x * .3 for x in cor(c)),
                          "Scale": 1 / esc, "Mortar Size": junta / max(1, esc * .7), "Mortar Smooth": .1, "Brick Width": w, "Row Height": h})
        elif padrao in ("madeira", "marmore", "listra"):
            onda = N("TexWave", 1, wave_type="BANDS", bands_direction="X" if padrao != "marmore" else "DIAGONAL",
                     ent={"Vector": p, "Scale": {"madeira": 1.6, "marmore": .35, "listra": 1.}[padrao] / esc,
                          "Distortion": {"madeira": 2., "marmore": 14., "listra": 0.}[padrao], "Detail": 3.})
            forte = c2 or {"madeira": "#8a4a22", "marmore": "#c8b4a4", "listra": "#ffffff"}[padrao]
            passo = {"madeira": (.12, .2), "marmore": (.0, .025), "listra": (.49, .51)}[padrao]
            base = N.mistura(N("MapRange", ent={0: onda, 1: passo[0], 2: passo[1]}), forte, base)
        base = N.mistura(.55, base, manchas, "MULTIPLY")
    if tons:
        lado = N("VectorMath", "Value", operation="DOT_PRODUCT", ent={0: N("NewGeometry", "Normal"), 1: tuple(SOL)})
        base = N.mistura(N("MapRange", ent={0: lado, 1: .56, 2: .50}), base, N.mistura(1., base, "#f6e6ea", "MULTIPLY"))
    escura = N.mistura(1., base, EST["sombra"], "MULTIPLY")
    if tons:  # o chão claro rebate no queixo e por baixo da roupa
        reb = N("VectorMath", "Value", operation="DOT_PRODUCT", ent={0: N("NewGeometry", "Normal"), 1: (0., -.62, -.78)})
        escura = N.mistura(N.conta("MULTIPLY", N("MapRange", interpolation_type="SMOOTHSTEP", ent={0: reb, 1: .58, 2: .80}), .62), escura, N.mistura(1., base, "#ebe2e0", "MULTIPLY"))
    clara = N.mistura(1., base, escura, "SUBTRACT")
    rugas = {"Normal": N("Bump", ent={"Height": N("TexNoise", ent={"Vector": N("TexCoord", "UV"), "Scale": 16. / esc, "Detail": 3.}), "Strength": .55, "Distance": .02})} if padrao == "pano" else {}
    s = N("AddShader", ent={0: N("Emission", ent={0: escura}),
                            1: N("BsdfToon", ent={"Color": clara, "Size": TOM[0] / (math.pi / 2), "Smooth": TOM[1] / (math.pi / 2), **rugas})})
    if tons:  # faixa rosada na virada da sombra
        faixa = N.mistura(1., base, tuple(.26 * k * (1 - math.cos(TOM[0] + .13)) / (1 - math.cos(TOM[0] + TOM[1])) for k in (1., .10, .22)), "MULTIPLY")
        s = N("AddShader", ent={0: s, 1: N("BsdfToon", ent={"Color": faixa, "Size": (TOM[0] + .06) / (math.pi / 2), "Smooth": .07 / (math.pi / 2), **rugas})})
    b = EST["brilho"] if brilho is None else brilho
    if b: s = N("AddShader", ent={0: s, 1: N("BsdfToon", component="GLOSSY", ent={"Color": (b * .12,) * 3, "Size": .16, "Smooth": .06})})
    if tons:
        borda = N.conta("MULTIPLY", N("MapRange", ent={0: N("LayerWeight", 1, ent={0: .5}), 1: .80, 2: .86}), N("MapRange", ent={0: lado, 1: .05, 2: .30}))
        s = N("AddShader", ent={0: s, 1: N("Emission", ent={0: (1., .93, .84), 1: N.conta("MULTIPLY", borda, .30)})})
    if NEVOA["max"]:
        N("CameraData"); f = N("MapRange", ent={0: N.n.outputs["View Distance"], 1: NEVOA["de"], 2: NEVOA["ate"], 3: 0., 4: NEVOA["max"]})
        s = N("MixShader", ent={0: f, 1: s, 2: N("Emission", ent={0: cor(NEVOA["cor"])})})
    N("OutputMaterial", ent={0: s})
    m["rgb"] = rgb.name
    if not unico: _mats[chave] = m
    return m

def chapado(c, forca=1.):
    """Cor pura, sem luz: rosto desenhado, linhas, lascas."""
    k = ("chapado", c, forca)
    if k not in _mats:
        m = bpy.data.materials.new("chapado"); m.use_nodes = True; m.cycles.emission_sampling = "NONE"; N = Nos(m.node_tree)
        N("OutputMaterial", ent={0: N("Emission", ent={0: cor(c), 1: float(forca)})}); _mats[k] = m
    return _mats[k]

def macio(c):
    """Cor que se desfaz: a opacidade vem do atributo 'fac' de cada vértice."""
    k = ("macio", c)
    if k not in _mats:
        m = bpy.data.materials.new("macio"); m.use_nodes = True; m.cycles.emission_sampling = "NONE"; N = Nos(m.node_tree)
        N("OutputMaterial", ent={0: N("MixShader", ent={0: N("Attribute", "Fac", attribute_name="fac"), 1: N("BsdfTransparent"), 2: N("Emission", ent={0: cor(c)})})}); _mats[k] = m
    return _mats[k]

def iris(alto, baixo):
    """Íris pintada: escura em cima, clara embaixo, com raios, aro e pupila. Os atributos ix e iy vão de -1 a 1."""
    k = ("iris", alto, baixo)
    if k not in _mats:
        m = bpy.data.materials.new("iris"); m.use_nodes = True; m.cycles.emission_sampling = "NONE"; N = Nos(m.node_tree); x, y = N("Attribute", "Fac", attribute_name="ix"), N("Attribute", "Fac", attribute_name="iy")
        r = N.conta("SQRT", N.conta("ADD", N.conta("MULTIPLY", x, x), N.conta("MULTIPLY", y, y))); f = lambda v, a, b: N("MapRange", interpolation_type="SMOOTHSTEP", ent={0: v, 1: a, 2: b})
        ang = N.conta("ARCTAN2", x, y); raio = f(N("TexNoise", ent={"Vector": N("CombineXYZ", ent={0: N.conta("MULTIPLY", ang, 5.), 1: N.conta("MULTIPLY", r, .6)}), "Scale": 2.2, "Detail": 2.}), .50, .62)
        c = N.mistura(f(y, .30, -.70), alto, baixo); c = N.mistura(N.conta("MULTIPLY", raio, N.conta("MULTIPLY", f(y, .35, -.5), .65)), c, tuple(min(1, q * 1.25 + .12) for q in cor(baixo)))
        c = N.mistura(N.conta("MULTIPLY", f(y, .10, .80), .75), c, tuple(q * .12 for q in cor(alto))); c = N.mistura(N.conta("MULTIPLY", f(r, .80, .95), .85), c, tuple(q * .15 for q in cor(alto)))
        c = N.mistura(f(r, .50, .40), c, N.mistura(f(y, .1, -.45), "#120a10", tuple(q * .30 for q in cor(alto)))); N("OutputMaterial", ent={0: N("Emission", ent={0: c})}); _mats[k] = m
    return _mats[k]

def fogo():
    """Fogo desenhado: miolo claro, borda laranja, em degraus."""
    if "fogo" not in _mats:
        m = bpy.data.materials.new("fogo"); m.use_nodes = True; m.cycles.emission_sampling = "NONE"; N = Nos(m.node_tree)
        f = N.conta("ADD", N("LayerWeight", 1, ent={0: .5}), N.conta("MULTIPLY", N("TexNoise", ent={"Scale": 2.6, "Detail": 3.}), .55))
        N("OutputMaterial", ent={0: N("Emission", ent={0: N.rampa(f, [(0, "#fffbe0"), (.44, "#ffe36a"), (.60, "#ffab2e"), (.80, "#ee6a1c"), (.98, "#b8361a")], "CONSTANT"), 1: 1.15})}); _mats["fogo"] = m
    return _mats["fogo"]

def luminoso(c):
    """Luz somada ao fundo; a força vem do atributo 'fac' de cada vértice."""
    k = ("luminoso", c)
    if k not in _mats:
        m = bpy.data.materials.new("luminoso"); m.use_nodes = True; m.cycles.emission_sampling = "NONE"; N = Nos(m.node_tree)
        f = N("Attribute", "Fac", attribute_name="fac")
        N("OutputMaterial", ent={0: N("AddShader", ent={0: N("Emission", ent={0: cor(c), 1: f}), 1: N("BsdfTransparent")})}); _mats[k] = m
    return _mats[k]

def _contorno():
    k = ("contorno",)
    if k not in _mats:
        m = bpy.data.materials.new("contorno"); m.use_nodes = True; m.cycles.emission_sampling = "NONE"; N = Nos(m.node_tree)
        N("OutputMaterial", ent={0: N("MixShader", ent={0: N("NewGeometry", "Backfacing"), 1: N("BsdfTransparent"), 2: N("Emission", ent={0: cor(EST["linha"])})})})
        _mats[k] = m
    return _mats[k]

# ---------------------------------------------------------------- peças (malhas)
class Peca:
    """Uma malha + o contorno dela (casca virada do avesso). muda(v) troca os vértices a cada quadro."""
    def __init__(s, malha, mat, peso=1., liso=True, uv=None, sombra=True):
        v, f = malha
        s.me = bpy.data.meshes.new("p"); s.me.from_pydata(np.asarray(v).tolist(), [], f)
        s.me.polygons.foreach_set("use_smooth", [liso] * len(f)); s.me.materials.append(mat)
        if uv is not None:
            u = s.me.uv_layers.new(name="uv"); i = np.zeros(len(s.me.loops), int); s.me.loops.foreach_get("vertex_index", i)
            u.data.foreach_set("uv", np.asarray(uv, float)[i].ravel())
        s.o = bpy.data.objects.new("p", s.me); bpy.context.scene.collection.objects.link(s.o); s.o.visible_shadow = sombra
        s.peso, s.casca, s.h = peso, None, 0
        if peso and EST["peso"]:
            s.casca = bpy.data.objects.new("casca", s.me); bpy.context.scene.collection.objects.link(s.casca)
            s.casca.material_slots[0].link = "OBJECT"; s.casca.material_slots[0].material = _contorno(); s.casca.visible_shadow = False
            s.inf = s.casca.modifiers.new("d", "DISPLACE"); s.inf.mid_level = 0
        _pecas.append(s); s._centro(np.asarray(v, float))
    def _centro(s, v): s.centro = v.mean(0); s.raio = np.linalg.norm(v - s.centro, axis=1).max() if len(v) else 0
    def muda(s, v):
        v = np.asarray(v, np.float32); s.h = hash(v.tobytes()); s.me.vertices.foreach_set("co", v.ravel()); s.me.update(); s._centro(v)
    def mostra(s, sim):
        s.o.hide_render = not sim
        if s.casca: s.casca.hide_render = not sim
    def fac(s, f, nome="fac"):
        a = s.me.attributes.get(nome) or s.me.attributes.new(nome, "FLOAT", "POINT"); f = np.asarray(f, np.float32); s.hf = hash(f.tobytes()); a.data.foreach_set("value", f)

def junta(ms):
    vs, fs, n = [], [], 0
    for v, f in ms: vs.append(np.asarray(v, float)); fs += [[i + n for i in q] for q in f]; n += len(v)
    return np.concatenate(vs), fs
def move(m, R=np.eye(3), T=(0, 0, 0), E=1.): return (np.asarray(m[0]) * E) @ R.T + V(*T), m[1]

def grade(n, m, fecha=True):
    """Faces de n anéis com m pontos."""
    k = m if fecha else m - 1
    return [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(n - 1) for j in range(k)]
def esfera(r=1., E=(1, 1, 1), n=14, m=24):
    b = np.linspace(-math.pi / 2, math.pi / 2, n)[:, None]; a = np.arange(m) * 2 * math.pi / m
    v = np.stack([np.cos(b) * np.cos(a), np.cos(b) * np.sin(a), np.sin(b) * np.ones(m)], -1).reshape(-1, 3)
    return v * r * V(*E), grade(n, m)
def torno(perfil, m=32):
    """Gira um perfil [(raio, z)] de baixo para cima."""
    a = np.arange(m) * 2 * math.pi / m
    return np.concatenate([np.stack([r * np.cos(a), r * np.sin(a), np.full(m, float(z))], -1) for r, z in perfil]), grade(len(perfil), m)
def caixa(x, y, z, w, d, h, ch=.03):
    """Caixa de canto chanfrado; x,y no centro, z na base."""
    ch = min(ch, w * .3, d * .3, h * .3)
    def anel(q, z):
        a, b = w / 2 - q, d / 2 - q; c = ch
        return [(x + i, y + j, z) for i, j in ((a, -b + c), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c), (-a + c, -b), (a - c, -b))]
    v = np.array(anel(ch, z) + anel(0, z + ch) + anel(0, z + h - ch) + anel(ch, z + h), float)
    return v, grade(4, 8) + [list(range(7, -1, -1)), list(range(24, 32))]
def tubo(P, r, m=12, pontas=4, chato=1.):
    """Tubo por uma lista de pontos, com pontas redondas. r: raio único ou um por ponto."""
    P = np.asarray(P, float); n = len(P); r = np.broadcast_to(np.asarray(r, float), n)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
    lado = np.cross(T, V(0, 1, 0)); ruim = np.linalg.norm(lado, axis=1) < .25
    lado[ruim] = np.cross(T[ruim], V(1, 0, 0)); lado /= np.linalg.norm(lado, axis=1)[:, None]
    q = np.linspace(0, math.pi / 2, pontas + 1)[1:]
    P = np.concatenate([[P[0] - T[0] * r[0] * math.sin(k) for k in q[::-1]], P, [P[-1] + T[-1] * r[-1] * math.sin(k) for k in q]])
    R = np.concatenate([[r[0] * math.cos(k) for k in q[::-1]], r, [r[-1] * math.cos(k) for k in q]])
    lado = np.concatenate([[lado[0]] * pontas, lado, [lado[-1]] * pontas]); T = np.concatenate([[T[0]] * pontas, T, [T[-1]] * pontas])
    cima = np.cross(lado, T); a = np.arange(m) * 2 * math.pi / m
    v = P[:, None] + R[:, None, None] * (np.cos(a)[None, :, None] * lado[:, None] + chato * np.sin(a)[None, :, None] * cima[:, None])
    return v.reshape(-1, 3), [q[::-1] for q in grade(len(P), m)]
def curva(a, b, c, n=9):
    t = np.linspace(0, 1, n)[:, None]; return (1 - t)**2 * a + 2 * t * (1 - t) * (2 * b - (a + c) / 2) + t * t * c  # passa por b

# ---------------------------------------------------------------- câmera
def camera(pos, alvo, lente=35, giro=0., tremor=0., t=0.):
    from mathutils import Matrix
    pos, alvo = V(*pos), V(*alvo)
    if tremor: d = tremor * V(math.sin(t * 91), math.sin(t * 57), math.cos(t * 77)); pos = pos + d; alvo = alvo + d * .5
    f = unit(alvo - pos); x = unit(np.cross(f, V(0, 0, 1))); y = np.cross(x, f)
    x, y = x * math.cos(giro) + y * math.sin(giro), y * math.cos(giro) - x * math.sin(giro)
    o = bpy.context.scene.camera; o.data.lens = lente
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, y, -f, pos
    o.matrix_world = Matrix(M.tolist())
    _cam.update(pos=pos, f=f, x=x, y=y, alt=24 / lente)

def fecha_quadro():
    """Contorno com a mesma espessura na tela, perto ou longe. Devolve a assinatura do quadro: igual = não precisa render de novo."""
    for p in _pecas:
        if p.casca and not p.casca.hide_render:
            d = max(.3, (p.centro - _cam["pos"]) @ _cam["f"])
            p.inf.strength = min(EST["peso"] * p.peso * d * _cam["alt"], p.raio * .25)
    est = [(p.h, getattr(p, "hf", 0), p.o.hide_render) for p in _pecas] + [_cam["pos"].tobytes(), _cam["f"].tobytes(), _cam["x"].tobytes(), _cam["alt"]]
    est += [sorted(ESTADO.items())] + [(o.hide_render, o.data.energy, tuple(o.location)) for o in bpy.context.scene.objects if o.type == "LIGHT"] + [tuple(m.node_tree.nodes[m["rgb"]].outputs[0].default_value) for m in bpy.data.materials if "rgb" in m]
    return hashlib.md5(repr(est).encode()).hexdigest()

# ---------------------------------------------------------------- fala
def falando(t): return next((f for f in FALAS if f["ini"] <= t < f["fim"]), None)
def boca(quem, t):
    f = falando(t)
    if not f or f["quem"] != quem: return 0.
    if VOZ is None: return .5 + .5 * math.sin(t * 26) * math.sin(t * 9)  # sem áudio a boca bate sozinha
    i = round(t * FPS); return VOZ[i] if i < len(VOZ) else 0.

# ---------------------------------------------------------------- céu
def _cor_ceu(N, alto, baixo, nuvem=None, nuvem_sombra="#b9c3e0", quanto=.5, esc=1.):
    d = N("TexCoord", "Generated"); N("SeparateXYZ", ent={0: d}); x, y, z = N.n.outputs
    c = N.rampa(N("MapRange", ent={0: z, 1: 0., 2: .32}), [(0, baixo), (1, alto)])
    if nuvem:
        p = N("CombineXYZ", ent={0: x, 1: y, 2: N.conta("MULTIPLY", z, 1.7)}); k = 2.7 * esc
        n = N("TexNoise", ent={"Vector": p, "Scale": k, "Detail": 7., "Roughness": .50, "Distortion": .1})
        n2 = N("TexNoise", ent={"Vector": N("VectorMath", operation="ADD", ent={0: p, 1: (-.02, 0., .06)}), "Scale": k, "Detail": 5., "Roughness": .5, "Distortion": .1})
        a = .66 - quanto * .3
        luz = N.mistura(N("MapRange", ent={0: N.conta("SUBTRACT", n2, n), 1: -.03, 2: .035}), nuvem, nuvem_sombra)
        c = N.mistura(N("MapRange", ent={0: n, 1: a, 2: a + .035}), c, luz)
    return c
def _mundo():
    w = bpy.context.scene.world or bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; w.cycles.sampling_method = "NONE"; return Nos(w.node_tree)
def ceu(alto, baixo, nuvem=None, nuvem_sombra="#b9c3e0", quanto=.5, esc=1.):
    """Céu em degradê, com nuvens pintadas se 'nuvem' tiver cor. quanto: 0 limpo, 1 fechado. esc maior = nuvem menor."""
    N = _mundo(); N("OutputWorld", ent={0: N("Background", ent={0: _cor_ceu(N, alto, baixo, nuvem, nuvem_sombra, quanto, esc)})})
def ceu_abre(antes, depois, borda="#fff3c8"):
    """Dois céus (dicts com os argumentos de ceu): um buraco abre no primeiro e mostra o segundo.
    Devolve f(direcao, abertura em radianos, clarao de 0 a 1), para chamar a cada quadro."""
    N = _mundo(); A, B = _cor_ceu(N, **antes), _cor_ceu(N, **depois); d = N("TexCoord", "Generated")
    dir_ = N("CombineXYZ"); nd = N.n; lado = N("VectorMath", "Value", operation="DOT_PRODUCT", ent={0: d, 1: dir_}); ang = N.conta("ARCCOSINE", N("Clamp", ent={0: lado, 1: -1., 2: 1.}))
    ang = N.conta("ADD", ang, N.conta("MULTIPLY", N.conta("SUBTRACT", N("TexNoise", ent={"Vector": d, "Scale": 6., "Detail": 4.}), .5), .35)); r = N("Value"); nr = N.n; f = N("Value"); nf = N.n
    k = N.conta("SUBTRACT", ang, r); c = N.mistura(N("MapRange", ent={0: k, 1: -.05, 2: .02}), B, A); aro = N.conta("MULTIPLY", N("MapRange", ent={0: N.conta("ABSOLUTE", k), 1: .10, 2: .0}), N("MapRange", ent={0: r, 1: .02, 2: .10}))
    c = N.mistura(aro, c, borda); c = N.mistura(N.conta("MULTIPLY", f, .75), c, "#cfe4ff"); N("OutputWorld", ent={0: N("Background", ent={0: c})})
    def muda(direcao, abre, clarao=0.):
        for i, v in enumerate(unit(V(*direcao))): nd.inputs[i].default_value = float(v)
        nr.outputs[0].default_value = float(abre) - .25; nf.outputs[0].default_value = float(clarao); ESTADO["ceu"] = (tuple(direcao), round(abre, 4), round(clarao, 4))
    return muda
ESTADO = {}  # o que muda sem ser malha, luz ou câmera entra aqui, para fecha_quadro() saber que o quadro mudou
