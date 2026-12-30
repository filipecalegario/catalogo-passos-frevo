"""Transforma a pose bruta do MediaPipe em movimento pronto para o boneco.

Uso: .venv/bin/python ferramentas/processar.py <slug> <video> <inicio_s> <fim_s>
     [<ciclo_de_s> <ciclo_ate_s> [<ciclo_min_s> <ciclo_max_s>]] [--nivelar] [--plantar] [--passa-mao] [--plantar-parado]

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
from scipy.ndimage import gaussian_filter1d, median_filter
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


# Cores dos gomos da sombrinha (faixas de matiz do OpenCV, saturação e brilho mínimos).
GOMOS = {
    "vermelho": (((0, 6), (172, 180)), 190, 90),
    "amarelo": (((18, 34),), 140, 120),
    "verde": (((45, 88),), 110, 45),
    "azul": (((98, 124),), 130, 75),
}


def cores_uteis(cap, quadros, img, larg, alt):
    """Gomos que não se confundem com a camisa: compara com o matiz do meio do tronco."""
    matizes = []
    for k in np.linspace(0, len(quadros) - 1, 15).astype(int):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(quadros[k]))
        ok, fr = cap.read()
        if not ok:
            continue
        c = img[k, [11, 12, 23, 24], :2].mean(0)
        x, y = int(c[0] * larg), int((c[1] - 0.03) * alt)
        rec = cv2.cvtColor(fr[max(0, y - 12):y + 12, max(0, x - 12):x + 12], cv2.COLOR_BGR2HSV)
        if rec.size and np.median(rec[..., 1]) > 70:
            matizes.append(np.median(rec[..., 0]))
    camisa = np.median(matizes) if matizes else None
    uteis = [n for n, (faixas, _, _) in GOMOS.items()
             if camisa is None or not any(a - 6 <= camisa <= b + 6 for a, b in faixas)]
    return uteis, camisa


def mao_da_sombrinha(video: str, quadros: np.ndarray, img: np.ndarray, larg: int, alt: int, fps: float, troca_s: float = 0.3):
    """Para cada quadro, compara a quantidade de cor da sombrinha perto de cada punho.

    A mão é escolhida para o trecho todo de uma vez (Viterbi): só troca quando a outra
    mão tem evidência sustentada, e não porque a sombrinha passou na frente dela.
    Devolve: lado (0 = esquerda do dançarino, 1 = direita) e o vetor 2D (em pixels)
    do punho ao centro da mancha colorida, para orientar a sombrinha.
    """
    cap = cv2.VideoCapture(video)
    uteis, camisa = cores_uteis(cap, quadros, img, larg, alt)
    print(f"camisa com matiz {camisa}; gomos usados: {', '.join(uteis)}")
    raio = int(alt * 0.16)
    contagens = np.zeros((len(quadros), 2))
    centros = np.full((len(quadros), 2, 2), np.nan)
    for k, fi in enumerate(quadros):
        # Quadros vizinhos: ler em sequência é muito mais rápido do que reposicionar.
        if k == 0 or fi != quadros[k - 1] + 1:
            cap.set(cv2.CAP_PROP_POS_FRAMES, int(fi))
        ok, fr = cap.read()
        if not ok:
            continue
        # MediaPipe: 15 = punho esquerdo do dançarino, 16 = direito.
        for m, idx in enumerate((15, 16)):
            x, y = img[k, idx, 0] * larg, img[k, idx, 1] * alt
            x0, x1 = int(max(0, x - raio)), int(min(larg, x + raio))
            # A faixa verde do chão é saturada: ignora a parte de baixo da imagem.
            y0, y1 = int(max(0, y - raio)), int(min(alt * 0.80, y + raio))
            if y1 <= y0 or x1 <= x0:
                continue
            hsv = cv2.cvtColor(fr[y0:y1, x0:x1], cv2.COLOR_BGR2HSV)
            h, sat, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
            mascara = np.zeros(h.shape, bool)
            for n in uteis:
                faixas, smin, vmin = GOMOS[n]
                for a, b in faixas:
                    mascara |= (h >= a) & (h <= b) & (sat > smin) & (v > vmin)
            ys, xs = np.nonzero(mascara)
            contagens[k, m] = len(xs)
            if len(xs) > 60:
                centros[k, m] = [xs.mean() + x0 - x, ys.mean() + y0 - y]
    # Viterbi com dois estados; trocar de mão custa o equivalente a 0,3 s de evidência total.
    peso = contagens / (contagens.sum(1, keepdims=True) + 200)
    custo_troca = troca_s * fps
    n = len(quadros)
    pontos, volta = np.zeros((n, 2)), np.zeros((n, 2), int)
    pontos[0] = peso[0]
    for k in range(1, n):
        for m in (0, 1):
            fica, troca = pontos[k - 1, m], pontos[k - 1, 1 - m] - custo_troca
            volta[k, m] = m if fica >= troca else 1 - m
            pontos[k, m] = max(fica, troca) + peso[k, m]
    lado = np.zeros(n, int)
    lado[-1] = int(np.argmax(pontos[-1]))
    for k in range(n - 1, 0, -1):
        lado[k - 1] = volta[k, lado[k]]
    return lado.astype(float), centros[np.arange(n), lado]


def tirar_saltos(mundo: np.ndarray, fps: float, limite: float = 8.5) -> np.ndarray:
    """Nos quadros borrados o MediaPipe às vezes troca o punho ou o pé de lugar de um
    quadro para o outro. Onde a ponta do membro passa do limite (m/s), descarta 0,08 s
    para cada lado e refaz o membro interpolando os vizinhos confiáveis."""
    m = mundo.copy()
    folga = max(1, int(round(fps * 0.08)))
    for ponta, membro in ((15, (13, 15, 17, 19, 21)), (16, (14, 16, 18, 20, 22)),
                          (27, (25, 27, 29, 31)), (28, (26, 28, 30, 32))):
        for _ in range(4):
            vel = np.linalg.norm(np.diff(m[:, ponta], axis=0), axis=1) * fps
            ruins = np.nonzero(vel > limite)[0]
            if not len(ruins):
                break
            for i in ruins:
                a, b = max(0, i - folga), min(len(m) - 1, i + 1 + folga)
                w = np.arange(b - a + 1) / (b - a)
                w = (w * w * (3 - 2 * w))[:, None]
                for j in membro:
                    m[a:b + 1, j] = m[a, j] * (1 - w) + m[b, j] * w
    return m


def pes_parados(px: np.ndarray, m_por_px: float, alt: int, fps: float) -> np.ndarray:
    """Quanto cada pé (esquerdo, direito) está plantado no vídeo, de 0 a 1: a ponta está
    na faixa do chão e quase não se mexe. Serve aos passos que vão na direção da câmera,
    em que o pé de trás aparece mais alto na imagem só por estar mais longe."""
    pesos = []
    for ponta in (31, 32):
        vel = np.linalg.norm(np.gradient(px[:, ponta], axis=0), axis=1) * fps * m_por_px
        parado = ((vel < 0.6) & (px[:, ponta, 1] > alt * 0.86)).astype(float)
        parado = median_filter(parado, size=int(fps * 0.1) | 1)
        n = int(fps * 0.12) | 1
        pesos.append(np.convolve(parado, np.ones(n) / n, mode="same"))
    return np.stack(pesos, axis=1)


def plantar_pes(p: np.ndarray, pesos=None) -> np.ndarray:
    """Passo em que os dois pés giram no chão: baixa o pé que o MediaPipe deixou no ar
    (perna encoberta pela outra) e refaz o joelho com os ossos do mesmo comprimento."""
    p = p.copy()
    for lado, (quadril, joelho, tornozelo, calcanhar, ponta) in enumerate(((23, 25, 27, 29, 31), (24, 26, 28, 30, 32))):
        h, k, t = p[:, quadril].copy(), p[:, joelho].copy(), p[:, tornozelo].copy()
        coxa = np.linalg.norm(k - h, axis=1, keepdims=True)
        canela = np.linalg.norm(t - k, axis=1, keepdims=True)
        alvo = t.copy()
        alvo[:, 1] -= p[:, [calcanhar, ponta], 1].min(1) * (1 if pesos is None else pesos[:, lado])
        eixo = alvo - h
        dist = np.linalg.norm(eixo, axis=1, keepdims=True)
        eixo /= dist
        dist = np.minimum(dist, (coxa + canela) * 0.998)
        alvo = h + eixo * dist
        # Para onde o joelho aponta, fora da linha quadril-tornozelo.
        fora = (k - h) - ((k - h) * eixo).sum(1, keepdims=True) * eixo
        fora /= np.maximum(np.linalg.norm(fora, axis=1, keepdims=True), 1e-6)
        ao_longo = (coxa**2 - canela**2 + dist**2) / (2 * dist)
        p[:, joelho] = h + eixo * ao_longo + fora * np.sqrt(np.maximum(coxa**2 - ao_longo**2, 0))
        for i in (tornozelo, calcanhar, ponta):
            p[:, i] += alvo - t
    return p


def erguer(p: np.ndarray, img: np.ndarray, larg: int, alt: int, fps: float) -> np.ndarray:
    """Devolve a profundidade que a câmera única achata: um osso que aparece curto na imagem
    está apontando para a câmera (ou para longe dela). O tamanho na imagem é confiável; o que
    falta para o comprimento real do osso vira profundidade, com o sentido dado pela estimativa
    original. Só age onde o encurtamento é claro (osso com menos de 90% do comprimento)."""
    p = p.copy()
    px = img[..., :2] * np.array([larg, alt])
    cadeias = [[(23, 25, [27, 29, 31]), (25, 27, [29, 31])], [(24, 26, [28, 30, 32]), (26, 28, [30, 32])],
               [(11, 13, [15, 17, 19, 21]), (13, 15, [17, 19, 21])], [(12, 14, [16, 18, 20, 22]), (14, 16, [18, 20, 22])]]
    ossos = [o for c in cadeias for o in c]
    real = {(a, b): float(np.median(np.linalg.norm(p[:, b] - p[:, a], axis=-1))) for a, b, _ in ossos}
    na_img = {(a, b): np.linalg.norm(px[:, b] - px[:, a], axis=-1) for a, b, _ in ossos}
    escala = float(np.median([real[k] / np.percentile(na_img[k], 95) for k in real]))
    sigma = max(fps * 0.04, 1.0)
    for a, b, filhos in ossos:
        v = p[:, b] - p[:, a]
        L = real[(a, b)]
        plano = (px[:, b] - px[:, a]) * escala * np.array([1.0, -1.0])
        comp = np.linalg.norm(plano, axis=-1)
        f = comp / L
        peso = np.clip((0.9 - f) / 0.2, 0, 1)
        peso = gaussian_filter1d(peso * peso * (3 - 2 * peso), sigma)
        sentido = np.sign(gaussian_filter1d(v[:, 2], sigma * 2))
        sentido[sentido == 0] = 1
        fundo = sentido * np.sqrt(np.clip(L ** 2 - comp ** 2, 0, None))
        erguido = np.concatenate([plano, fundo[:, None]], -1)
        novo = (1 - peso[:, None]) * v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9) * L + peso[:, None] * erguido
        novo = gaussian_filter1d(novo, sigma * 0.75, axis=0)
        delta = novo - v
        for i in [b] + filhos:
            p[:, i] += delta
    return p


def main(slug: str, video: str, ini: float, fim: float, *busca: float, nivelar: bool = False, plantar: bool = False, passa_mao: bool = False,
         plantar_parado: bool = False, erguer_ossos: bool = False) -> None:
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
    mundo = tirar_saltos(mundo, fps)
    janela = int(round(fps * 0.15)) | 1
    mundo = savgol_filter(mundo, janela, 3, axis=0)
    img = savgol_filter(img, janela, 3, axis=0)

    # Eixos do MediaPipe (x direita da imagem, y para baixo, z para longe da câmera
    # quando positivo) para three.js (y para cima, z para a câmera).
    p = np.stack([mundo[..., 0], -mundo[..., 1], -mundo[..., 2]], axis=-1)
    if erguer_ossos:
        p = erguer(p, img, larg, alt, fps)
    p = ossos_fixos(p)
    if nivelar:
        # Passo de pés plantados: gira o corpo no plano da imagem até os dois pés
        # ficarem na mesma altura (o MediaPipe inclina o quadril alguns graus).
        pe_e, pe_d = p[:, [29, 31]].mean(1), p[:, [30, 32]].mean(1)
        ang = np.arctan2(pe_e[:, 1] - pe_d[:, 1], pe_e[:, 0] - pe_d[:, 0])
        ang = -median_filter(ang, size=int(fps * 0.5) | 1, mode="nearest")[:, None]
        x, y = p[..., 0].copy(), p[..., 1].copy()
        p[..., 0], p[..., 1] = x * np.cos(ang) - y * np.sin(ang), x * np.sin(ang) + y * np.cos(ang)
        print(f"nivelado: {np.degrees(np.median(ang)):.1f} graus")

    # Escala metros por pixel: tronco + perna no mundo contra o mesmo na imagem.
    px = np.stack([img[..., 0] * larg, img[..., 1] * alt], axis=-1)
    def comp(a, i, j):
        return np.linalg.norm(a[:, i] - a[:, j], axis=1)
    mundo_len = comp(p, 11, 23) + comp(p, 23, 25) + comp(p, 25, 27)
    img_len = comp(px, 11, 23) + comp(px, 23, 25) + comp(px, 25, 27)
    # Percentil alto na imagem: agachado, a coxa aponta para a câmera e encurta.
    m_por_px = np.median(mundo_len) / np.percentile(img_len, 85)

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
    if plantar:
        p = plantar_pes(p)
    if plantar_parado:
        p = plantar_pes(p, pes_parados(px, m_por_px, alt, fps))

    # Sombrinha.
    lado, vetor = mao_da_sombrinha(video, sel, img, larg, alt, fps, 0.05 if passa_mao else 0.3)
    lado_s = lado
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
    # Com a janela dada (em segundos do vídeo), só procura ali.
    janela_ciclo = ((busca[0] - ini) * FPS_SAIDA, (busca[1] - ini) * FPS_SAIDA) if len(busca) >= 2 else None
    a, b, erro = achar_ciclo(pr[:, IDS], ls, *busca[2:4], janela=janela_ciclo)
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


def achar_ciclo(q: np.ndarray, mao: np.ndarray, min_s: float = 0.7, max_s: float = 4.0, janela=None):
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
    de, ate = (int(janela[0]), min(int(janela[1]), n - 1)) if janela else (margem, n - margem)
    if janela:
        rapidez_tipica = np.percentile(rapidez[de:ate], 75)
    melhor = (np.inf, 0, 0)
    for lag in range(int(min_s * FPS_SAIDA), int(max_s * FPS_SAIDA) + 1):
        ia = np.arange(de, ate - lag)
        if not len(ia):
            break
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
    opcoes = {"--nivelar", "--plantar", "--passa-mao", "--plantar-parado", "--erguer"} & set(sys.argv)
    main(sys.argv[1], sys.argv[2], *(float(a) for a in sys.argv[3:] if a not in opcoes),
         nivelar="--nivelar" in opcoes, plantar="--plantar" in opcoes, passa_mao="--passa-mao" in opcoes,
         plantar_parado="--plantar-parado" in opcoes, erguer_ossos="--erguer" in opcoes)
