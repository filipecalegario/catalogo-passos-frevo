"""Gera assets/corpos-gnm.js: corpos do GNM Body (Google, Apache 2.0) em versão leve para o navegador.

O GNM Body tem 37 mil vértices e um arquivo de 79 MB; a página só precisa de uma pele com pesos.
Aqui a pele externa é reduzida, cada vértice que sobra é trocado pelo vértice original mais próximo
(assim os pesos e qualquer outro corpo do modelo valem sem interpolar) e saem N corpos com a mesma malha.
As contas de pose (LBS com as juntas auxiliares de torção) são refeitas em index.html.

Precisa de Python 3.12+ com o pacote do GNM (https://github.com/google/GNM, instalado com --no-deps),
numpy, scipy e fast-simplification. Os pesos do modelo baixam sozinhos em ~/.cache/gnm na primeira vez.
Uso: python ferramentas/gerar_corpos_gnm.py [triangulos]
"""
import base64, json, sys
from pathlib import Path
import fast_simplification
import numpy as np
from scipy.spatial import cKDTree
from gnm.shape import gnm_numpy, gnm_utils

RAIZ = Path(__file__).resolve().parent.parent
ALVO = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
# Semente de cada corpo (None = o corpo médio do modelo). Rosto igual em todos: só mudam ossos e volume.
CORPOS = [None, 3, 8, 5]

g = gnm_numpy.GNM.from_remote(version=gnm_numpy.GNMMajorVersion.V4, variant=gnm_numpy.GNMVariant.BODY)
ind = gnm_utils.region_to_component_indices_map(gnm_utils.BasisType.IDENTITY, g)

def alisar_peito():
    """Coeficientes de corpo que alisam o peito do corpo médio sem sair do espaço do modelo."""
    V, idx = g.template_vertex_positions, ind["body"]
    peito = (V[:, 2] > 0.06) & (V[:, 1] > 1.10) & (V[:, 1] < 1.34) & (np.abs(V[:, 0]) < 0.17)
    resto = np.flatnonzero((V[:, 1] < 1.42) & (np.abs(V[:, 0]) < 0.25) & ~peito)[::4]
    p = np.flatnonzero(peito)
    # alvo: a superfície quadrática que melhor passa pelo peito, sem o relevo local
    A = np.c_[np.ones(len(p)), V[p, 0] ** 2, V[p, 1], V[p, 1] ** 2]
    liso = A @ np.linalg.lstsq(A, V[p, 2], rcond=None)[0] - 0.008
    B = g.vertex_identity_basis[idx]
    M = np.r_[B[:, p, 2].T, 0.35 * B[:, resto, 2].T, 0.35 * B[:, resto, 0].T, 0.012 * np.sqrt(len(p) / 100) * np.eye(len(idx))]
    y = np.r_[np.minimum(liso - V[p, 2], 0), np.zeros(M.shape[0] - len(p))]
    c = np.linalg.lstsq(M, y, rcond=None)[0]
    print("ajuste do peito: maior coeficiente", round(float(np.abs(c).max()), 2), "desvios; recuo máximo", round(float(-(c @ B[:, p, 2]).min() * 1000)), "mm")
    return c.astype(np.float32)

AJUSTE = alisar_peito()

def corpo(semente):
    i = np.zeros(g.identity_dim, np.float32)
    i[ind["body"]] = AJUSTE
    if semente is not None:
        r = np.random.default_rng(semente)
        i[ind["skel"]] = r.standard_normal(len(ind["skel"])).astype(np.float32) @ g.skeletal_pca_mapping
        i[ind["body"]] += 0.8 * r.standard_normal(len(ind["body"]))
    return (g.template_vertex_positions + np.tensordot(i, g.vertex_identity_basis, 1),
            g.template_joint_positions + np.tensordot(i, g.joint_identity_basis, 1))

V0 = g.template_vertex_positions
fora = (g.vertex_group("skin_exterior") > 0.5) | (g.vertex_group("eye_exteriors") > 0.5)
T = g.triangles[fora[g.triangles].all(1)]
usados = np.unique(T)
novo = np.full(len(V0), -1); novo[usados] = np.arange(len(usados))
vs, ts = fast_simplification.simplify(V0[usados].astype(np.float32), novo[T].astype(np.int32), 1 - ALVO / len(T))
orig = usados[cKDTree(V0[usados]).query(vs)[1]]          # vértice original de cada vértice que sobrou
orig, inv = np.unique(orig, return_inverse=True)
ts = inv[ts]
ts = ts[(ts[:, 0] != ts[:, 1]) & (ts[:, 1] != ts[:, 2]) & (ts[:, 0] != ts[:, 2])]
assert len(orig) < 65536

def normais(V):
    t = V[g.triangles]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); s = np.zeros_like(V)
    for k in range(3): np.add.at(s, g.triangles[:, k], n)
    return s / (np.linalg.norm(s, axis=1, keepdims=True) + 1e-12)

rig = g.deformation_rig
W = np.asarray(rig.skinning_weights).copy()[:, orig].T
nomes = list(rig.joint_names)
for olho in ("left_eye", "right_eye"):                    # os olhos acompanham a cabeça
    W[:, nomes.index("head")] += W[:, nomes.index(olho)]; W[:, nomes.index(olho)] = 0
quatro = np.argsort(-W, 1)[:, :4]
pes = np.take_along_axis(W, quatro, 1); perdido = 1 - pes.sum(1) / W.sum(1)
pes = pes / pes.sum(1, keepdims=True)
pes8 = np.round(pes * 255).astype(int); pes8[:, 0] += 255 - pes8.sum(1)

b64 = lambda a: base64.b64encode(a.tobytes()).decode()
corpos = []
for s in CORPOS:
    V, J = corpo(s)
    v = V[orig]
    corpos.append({"altura": round(float(np.ptp(V[:, 1])), 3), "topo": np.round(V[V[:, 1].argmax()], 4).tolist(),
        "juntas": np.round(J, 4).tolist(),
        "pes": [np.round([V[m][V[m][:, 2].argmax()][0], 0.012, V[m][:, 2].max()], 4).tolist()
                for m in ((V[:, 0] > 0) & (V[:, 1] < .1), (V[:, 0] < 0) & (V[:, 1] < .1))],
        "pos": b64(np.round(v * 10000).astype("<i2")), "nor": b64(np.round(normais(V)[orig] * 127).astype(np.int8))})
dados = {
    "fonte": "GNM Body v4, Google, Apache 2.0, https://github.com/google/GNM",
    "nomes": nomes, "pais": g.joint_parent_indices.tolist(),
    "segue": rig.control_joint_indices.tolist(), "motor": rig.twist_driver_indices.tolist(),
    "fracao": np.round(rig.twist_fractions, 2).tolist(),
    "eixos": np.round(g.bone_aligned_template_joint_orientations[:, :, 2], 4).tolist(),
    "ossos": b64(quatro.astype(np.uint8)), "pesos": b64(pes8.astype(np.uint8)), "tri": b64(ts.astype("<u2")),
    "corpos": corpos,
}
saida = RAIZ / "assets" / "corpos-gnm.js"
saida.write_text("// Corpos derivados do GNM Body v4 (Google LLC), licença Apache 2.0: https://github.com/google/GNM\n"
                 "// Modificado: malha reduzida, só a pele externa. Gerado por ferramentas/gerar_corpos_gnm.py.\n"
                 "window.CORPOS_GNM = " + json.dumps(dados, separators=(",", ":")) + ";\n")
print(len(orig), "vértices,", len(ts), "triângulos,", len(corpos), "corpos,", saida.stat().st_size // 1024, "KB; peso perdido com 4 ossos: máx", round(float(perdido.max()), 3))
