"""Transforma a pose bruta do MediaPipe em movimento pronto para o boneco.

Uso: .venv/bin/python ferramentas/processar.py <slug> <video> <inicio_s> <fim_s>

Passos: corta o trecho dançado, preenche falhas, suaviza, impõe comprimento fixo
aos ossos, recupera o deslocamento do corpo pela imagem (o MediaPipe dá a pose
centrada no quadril), apoia o pé mais baixo no chão, descobre em que mão está a
sombrinha pela cor saturada perto de cada punho e grava passos/<slug>.json.
Eixos de saída (three.js): x para a direita de quem assiste, y para cima, z para a câmera.
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy.ndimage import median_filter
from scipy.signal import savgol_filter

RAIZ = Path(__file__).resolve().parent.parent
FPS_SAIDA = 30

# Pontos do MediaPipe que o boneco usa.
NOMES = {
    0: "nariz", 7: "orelha_e", 8: "orelha_d",
    11: "ombro_e", 12: "ombro_d", 13: "cotovelo_e", 14: "cotovelo_d",
    15: "punho_e", 16: "punho_d", 17: "mindinho_e", 18: "mindinho_d",
    19: "indicador_e", 20: "indicador_d", 21: "polegar_e", 22: "polegar_d",
    23: "quadril_e", 24: "quadril_d", 25: "joelho_e", 26: "joelho_d",
    27: "tornozelo_e", 28: "tornozelo_d", 29: "calcanhar_e", 30: "calcanhar_d",
    31: "pe_e", 32: "pe_d",
}
IDS = list(NOMES)

# Árvore de ossos, da raiz para as pontas (pai, filho). Raiz: meio do quadril (-1)
# e meio dos ombros (-2), calculados.
OSSOS = [
    (-1, 23), (-1, 24), (23, 25), (25, 27), (27, 29), (27, 31),
    (24, 26), (26, 28), (28, 30), (28, 32),
    (-1, -2), (-2, 11), (-2, 12), (11, 13), (13, 15), (15, 17), (15, 19), (15, 21),
    (12, 14), (14, 16), (16, 18), (16, 20), (16, 22),
    (-2, 0), (-2, 7), (-2, 8),
]
PES = [27, 28, 29, 30, 31, 32]


def preencher(a: np.ndarray) -> np.ndarray:
    """Interpola NaN ao longo do tempo, coluna a coluna."""
    a = a.copy()
    t = np.arange(len(a))
    plano = a.reshape(len(a), -1)
    for j in range(plano.shape[1]):
        col = plano[:, j]
        ok = ~np.isnan(col)
        if ok.sum() >= 2:
            col[~ok] = np.interp(t[~ok], t[ok], col[ok])
    return plano.reshape(a.shape)


def ponto(p: np.ndarray, i: int) -> np.ndarray:
    if i == -1:
        return (p[:, 23] + p[:, 24]) / 2
    if i == -2:
        return (p[:, 11] + p[:, 12]) / 2
    return p[:, i]


def ossos_fixos(p: np.ndarray) -> np.ndarray:
    """Refaz a pose do quadril para fora com o comprimento mediano de cada osso."""
    q = p.copy()
    extra = {-1: ponto(p, -1), -2: ponto(p, -2)}
    novo = {-1: extra[-1].copy()}
    for pai, filho in OSSOS:
        bruto_pai = extra.get(pai, p[:, pai] if pai >= 0 else None)
        bruto_filho = extra[filho] if filho < 0 else p[:, filho]
        v = bruto_filho - bruto_pai
        comp = np.linalg.norm(v, axis=1, keepdims=True)
        L = np.median(comp)
        dirn = v / np.maximum(comp, 1e-6)
        novo[filho] = novo[pai] + dirn * L
    for i in IDS:
        q[:, i] = novo[i]
    return q


def mao_da_sombrinha(video: str, quadros: np.ndarray, img: np.ndarray, larg: int, alt: int):
    """Para cada quadro, compara a quantidade de pixels muito saturados perto de cada punho.

    Devolve: lado (0 = esquerda do dançarino, 1 = direita) e o vetor 2D (em pixels)
    do punho ao centro da mancha colorida, para orientar a sombrinha.
    """
    cap = cv2.VideoCapture(video)
    lado, vetor = [], []
    raio = int(alt * 0.16)
    for k, fi in enumerate(quadros):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(fi))
        ok, fr = cap.read()
        if not ok:
            lado.append(np.nan)
            vetor.append([np.nan, np.nan])
            continue
        hsv = cv2.cvtColor(fr, cv2.COLOR_BGR2HSV)
        # Sombrinha: gomos amarelos e vermelhos muito saturados. Azul e verde ficam de
        # fora porque a camisa (azul ou rosa) e o chão (verde) confundiriam.
        h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
        amarelo = (h >= 18) & (h <= 34) & (s > 140) & (v > 120)
        vermelho = ((h <= 6) | (h >= 172)) & (s > 190) & (v > 90)
        mascara = amarelo | vermelho
        # A faixa verde do chão é saturada: ignora a parte de baixo da imagem.
        contagens, centros = [], []
        for idx in (15, 16):
            x, y = img[k, idx, 0] * larg, img[k, idx, 1] * alt
            if np.isnan(x):
                contagens.append(0)
                centros.append([np.nan, np.nan])
                continue
            x0, x1 = int(max(0, x - raio)), int(min(larg, x + raio))
            y0, y1 = int(max(0, y - raio)), int(min(alt * 0.80, y + raio))
            if y1 <= y0 or x1 <= x0:
                contagens.append(0)
                centros.append([np.nan, np.nan])
                continue
            m = mascara[y0:y1, x0:x1]
            contagens.append(int(m.sum()))
            ys, xs = np.nonzero(m)
            if len(xs) > 20:
                centros.append([xs.mean() + x0 - x, ys.mean() + y0 - y])
            else:
                centros.append([np.nan, np.nan])
        # MediaPipe: 15 = punho esquerdo do dançarino, 16 = direito.
        escolha = int(np.argmax(contagens)) if max(contagens) > 60 else -1
        lado.append(escolha if escolha >= 0 else np.nan)
        vetor.append(centros[escolha] if escolha >= 0 else [np.nan, np.nan])
    return np.array(lado, dtype=float), np.array(vetor, dtype=float)


def main(slug: str, video: str, ini: float, fim: float) -> None:
    d = np.load(RAIZ / "dados" / "brutos" / f"{slug}.npz")
    fps = float(d["fps"])
    t = d["t"]
    sel = np.nonzero((t >= ini) & (t <= fim))[0]
    mundo = preencher(d["mundo"][sel].astype(np.float64))
    img = preencher(d["imagem"][sel].astype(np.float64))

    cap = cv2.VideoCapture(video)
    larg, alt = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    cap.release()

    # Tira os picos (troca de perna de um quadro) e suaviza.
    mundo = median_filter(mundo, size=(5, 1, 1))
    img = median_filter(img, size=(5, 1, 1))
    janela = int(round(fps * 0.15)) | 1
    mundo = savgol_filter(mundo, janela, 3, axis=0)
    img = savgol_filter(img, janela, 3, axis=0)

    # Eixos do MediaPipe (x direita da imagem, y para baixo, z para longe da câmera
    # quando positivo) para three.js (y para cima, z para a câmera).
    p = np.stack([mundo[..., 0], -mundo[..., 1], -mundo[..., 2]], axis=-1)
    p = ossos_fixos(p)

    # Escala metros por pixel: tronco + perna no mundo contra o mesmo na imagem.
    px = np.stack([img[..., 0] * larg, img[..., 1] * alt], axis=-1)
    def comp(a, i, j):
        return np.linalg.norm(a[:, i] - a[:, j], axis=1)
    mundo_len = comp(p, 11, 23) + comp(p, 23, 25) + comp(p, 25, 27)
    img_len = comp(px, 11, 23) + comp(px, 23, 25) + comp(px, 25, 27)
    m_por_px = np.median(mundo_len) / np.median(img_len)

    # Deslocamento horizontal e vertical do quadril, pela imagem (câmera parada).
    quadril_px = (px[:, 23] + px[:, 24]) / 2
    x_raiz = (quadril_px[:, 0] - np.median(quadril_px[:, 0])) * m_por_px
    # Linha do chão: o pé mais baixo na imagem, percentil alto numa janela de 2 s.
    pe_px_y = px[:, PES, 1].max(axis=1)
    jan = int(fps * 2)
    chao = np.array([np.percentile(pe_px_y[max(0, i - jan):i + jan], 90) for i in range(len(pe_px_y))])
    chao = savgol_filter(chao, int(fps) | 1, 2)
    y_raiz_img = (chao - quadril_px[:, 1]) * m_por_px
    # Altura do quadril pela pose (pé mais baixo encostado no chão).
    y_raiz_pose = -p[:, PES, 1].min(axis=1)
    # Base: o pé mais baixo encostado no chão. A imagem só acrescenta o salto: a
    # diferença entre as duas alturas, menos a sua mediana móvel (que absorve o erro
    # de escala), e só o que passa de 4 cm.
    resto = y_raiz_img - y_raiz_pose
    base = median_filter(resto, size=int(fps * 3) | 1, mode="nearest")
    salto = np.clip(resto - base - 0.04, 0, None)
    salto = savgol_filter(salto, janela, 2).clip(0)
    y_raiz = y_raiz_pose + salto

    p[..., 0] += x_raiz[:, None]
    p[..., 1] += y_raiz[:, None]

    # Sombrinha.
    lado, vetor = mao_da_sombrinha(video, sel, img, larg, alt)
    lado_s = preencher(lado[:, None])[:, 0]
    lado_s = np.round(median_filter(lado_s, size=int(fps * 0.6) | 1))
    vetor = preencher(vetor)
    vetor = savgol_filter(median_filter(vetor, size=(9, 1)), janela, 2, axis=0)
    # Vetor da imagem (x direita, y baixo) para o plano do boneco (x direita, y cima).
    sombrinha_dir = np.stack([vetor[:, 0], -vetor[:, 1], np.zeros(len(vetor))], axis=-1)
    sombrinha_dir /= np.maximum(np.linalg.norm(sombrinha_dir, axis=1, keepdims=True), 1e-6)

    # Reamostra para 30 quadros por segundo.
    passo = fps / FPS_SAIDA
    idx = np.arange(0, len(p) - 1, passo)
    i0 = np.floor(idx).astype(int)
    f = (idx - i0)[:, None, None]
    pr = p[i0] * (1 - f) + p[np.minimum(i0 + 1, len(p) - 1)] * f
    sd = sombrinha_dir[i0]
    ls = lado_s[i0]

    # Ciclo do passo: o trecho que melhor se repete, emendado sem pulo.
    a, b, erro = achar_ciclo(pr[:, IDS], ls)
    ciclo, ciclo_dir, ciclo_mao = fechar_ciclo(pr[:, IDS], sd, ls, a, b)

    # Grava em milímetros inteiros, só os pontos usados.
    quadros = np.round(pr[:, IDS] * 1000).astype(int)
    saida = {
        "slug": slug,
        "fps": FPS_SAIDA,
        "pontos": [NOMES[i] for i in IDS],
        "quadros": quadros.reshape(len(quadros), -1).tolist(),
        "sombrinha_mao": ["e" if v == 0 else "d" for v in ls],
        "sombrinha_dir": np.round(sd[:, :2], 2).tolist(),
        "fonte": {"video": Path(video).stem, "inicio_s": ini, "fim_s": fim},
        # O ciclo: quadros a..b do trecho, já emendados (o último leva de volta ao primeiro).
        "ciclo": {
            "inicio": int(a), "fim": int(b), "erro_mm": round(erro * 1000, 1),
            "quadros": np.round(ciclo * 1000).astype(int).reshape(len(ciclo), -1).tolist(),
            "sombrinha_mao": ["e" if v == 0 else "d" for v in ciclo_mao],
            "sombrinha_dir": np.round(ciclo_dir[:, :2], 2).tolist(),
        },
    }
    destino = RAIZ / "passos" / f"{slug}.json"
    destino.parent.mkdir(exist_ok=True)
    texto = json.dumps(saida, separators=(",", ":"))
    destino.write_text(texto)
    # Cópia em script comum, para a página funcionar aberta direto do disco (file://).
    (destino.with_suffix(".js")).write_text(
        f"window.PASSOS = window.PASSOS || {{}};\nwindow.PASSOS[{json.dumps(slug)}] = {texto};\n"
    )
    altura = (pr[:, IDS, 1].max(1) - pr[:, IDS, 1].min(1)).max()
    print(f"{slug}: {len(quadros)} quadros, {destino.stat().st_size/1024:.0f} KB, "
          f"m/px {m_por_px:.4f}, x {x_raiz.min():.2f}..{x_raiz.max():.2f} m, "
          f"quadril {y_raiz.min():.2f}..{y_raiz.max():.2f} m, maior extensão vertical {altura:.2f} m, "
          f"sombrinha na direita {np.mean(ls == 1):.0%}; "
          f"ciclo {a / FPS_SAIDA:.2f}..{b / FPS_SAIDA:.2f} s ({(b - a) / FPS_SAIDA:.2f} s), erro {erro * 1000:.0f} mm")


def achar_ciclo(q: np.ndarray, mao: np.ndarray, min_s: float = 0.7, max_s: float = 4.0):
    """Acha o par de quadros (a, b) em que a pose e a velocidade mais se repetem.

    A pose é comparada relativa ao quadril no plano do chão (o passista pode andar),
    mantendo a altura (saltos contam). Exige que o trecho tenha movimento (descarta
    pausas, onde qualquer par parece igual), a mesma mão na sombrinha nas duas pontas
    e penaliza de leve ciclos longos, para preferir um ciclo a dois.
    """
    n = len(q)
    raiz = q[:, [IDS.index(23), IDS.index(24)]].mean(1)
    rel = q.copy()
    rel[..., 0] -= raiz[:, None, 0]
    rel[..., 2] -= raiz[:, None, 2]
    vel = np.gradient(rel, axis=0) * FPS_SAIDA
    rapidez = np.linalg.norm(vel, axis=-1).mean(1)
    rapidez_tipica = np.percentile(rapidez, 75)
    margem = FPS_SAIDA  # evita o primeiro e o último segundo (entrada e saída)
    melhor = (np.inf, 0, 0)
    for lag in range(int(min_s * FPS_SAIDA), int(max_s * FPS_SAIDA) + 1):
        ia = np.arange(margem, n - lag - margem)
        ib = ia + lag
        d_pose = np.linalg.norm(rel[ia] - rel[ib], axis=-1).mean(1)
        d_vel = np.linalg.norm(vel[ia] - vel[ib], axis=-1).mean(1)
        custo = d_pose + 0.08 * d_vel + 0.004 * (lag / FPS_SAIDA)
        acum = np.cumsum(np.r_[0, rapidez])
        movimento = (acum[ib] - acum[ia]) / lag
        custo[movimento < 0.6 * rapidez_tipica] = np.inf
        custo[mao[ia] != mao[ib]] = np.inf
        k = int(np.argmin(custo))
        if custo[k] < melhor[0]:
            melhor = (custo[k], ia[k], ib[k])
    _, a, b = melhor
    erro = float(np.linalg.norm(rel[a] - rel[b], axis=-1).mean())
    return a, b, erro


def fechar_ciclo(q, sd, mao, a, b, emenda: int = 8):
    """Recorta a..b, tira o deslocamento líquido (o passista volta ao mesmo lugar) e
    funde os últimos quadros com os que antecedem a, para o laço não pular."""
    L = b - a
    c = q[a:b].copy()
    deriva = (q[b] - q[a])[[IDS.index(23), IDS.index(24)]].mean(0)
    deriva[1] = 0
    c -= deriva[None, None, :] * (np.arange(L) / L)[:, None, None]
    d = sd[a:b].copy()
    m = mao[a:b].copy()
    emenda = min(emenda, a, L // 3)
    for j in range(emenda):
        w = (j + 1) / (emenda + 1)
        w = w * w * (3 - 2 * w)
        alvo = q[a - emenda + j]
        c[L - emenda + j] = c[L - emenda + j] * (1 - w) + alvo * w
        d[L - emenda + j] = d[L - emenda + j] * (1 - w) + sd[a - emenda + j] * w
    return c, d, m


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]))
