"""Limites do corpo humano aplicados ao ciclo já extraído de cada passo.

A pose vem de um vídeo de uma câmera só: a profundidade é o que mais erra, e com ela
aparecem pés dobrados para o lado, joelhos virados para trás, pernas que se atravessam
e mãos quebradas no punho. Este passo corrige o que um corpo não faz, sem inventar
movimento: joelho (giro do quadril), tornozelo (flexão e giro do pé, pé rígido, sola
acima do chão), pernas como cápsulas que não se atravessam e punho.

Uso: limites.py <slug>... | --todos   (o ciclo original fica em dados/sem-limites/)
"""
import json
import sys
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parent.parent
GRAUS = np.pi / 180
JOELHO = (-40 * GRAUS, 75 * GRAUS)      # giro do joelho em torno da perna: para dentro, para fora
FLEXAO_PE = (-25 * GRAUS, 50 * GRAUS)   # tornozelo: ponta para cima (dorsiflexão), ponta para baixo
GIRO_PE = (-20 * GRAUS, 45 * GRAUS)     # pé em relação ao joelho: para dentro, para fora
PUNHO = 45 * GRAUS                      # mão em relação ao antebraço
RAIOS = {"coxa": 0.065, "canela": 0.045, "pe": 0.035}


def un(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def ponto(a, b):
    return (a * b).sum(-1, keepdims=True)


def suave(x, sigma):
    """Gaussiana no tempo, em laço (o ciclo se repete)."""
    k = int(3 * sigma) + 1
    w = np.exp(-0.5 * (np.arange(-k, k + 1) / sigma) ** 2)
    w /= w.sum()
    return sum(wi * np.roll(x, -j, axis=0) for wi, j in zip(w, range(-k, k + 1)))


def mediana(x, k=2):
    return np.median(np.stack([np.roll(x, j, axis=0) for j in range(-k, k + 1)]), axis=0)


def dilatar(x, k=3):
    return np.max(np.stack([np.roll(x, j, axis=0) for j in range(-k, k + 1)]), axis=0)


def levar(de, para, x):
    """Aplica a x a menor rotação que leva o vetor unitário `de` a `para`."""
    v = np.cross(de, para)
    c = np.maximum(ponto(de, para), -0.98)
    return x + np.cross(v, x) + np.cross(v, np.cross(v, x)) / (1 + c)


def bacia(P):
    esq = un(P["quadril_e"] - P["quadril_d"])
    cima = (P["ombro_e"] + P["ombro_d"]) / 2 - (P["quadril_e"] + P["quadril_d"]) / 2
    cima = un(cima - ponto(cima, esq) * esq)
    return esq, cima, np.cross(esq, cima)


def referencia_joelho(P, s):
    """Para onde o joelho aponta com o quadril sem girar: a frente da bacia, levada junto com a perna."""
    _, cima, frente = bacia(P)
    d = un(P["tornozelo_" + s] - P["quadril_" + s])
    r = un(levar(-cima, d, frente))
    return d, r, np.cross(d, r)   # eixo da perna, frente do joelho, direita do passista


def joelhos(P, conta):
    for s, fora in (("e", -1.0), ("d", 1.0)):
        q, j = P["quadril_" + s], P["joelho_" + s]
        d, r, lado = referencia_joelho(P, s)
        ao_longo = ponto(j - q, d)
        o = (j - q) - ao_longo * d
        dobra = np.linalg.norm(o, axis=-1, keepdims=True)
        c = np.concatenate([ponto(o, r), ponto(o, lado) * fora], -1) / np.maximum(dobra, 1e-9)
        peso = np.clip((dobra - 0.015) / 0.04, 0, 1)
        # Perna quase reta: a direção do joelho é ruído; vale a dos quadros vizinhos e, na falta, a frente.
        viz = suave(c * peso, 2.5) + np.array([0.05, 0.0])
        c = un(peso * c + (1 - peso) * un(viz))
        ang = np.arctan2(c[:, 1], c[:, 0])
        novo = np.clip(ang, *JOELHO)
        conta["joelho_" + s] = int((np.abs(novo - ang) > 5 * GRAUS).sum())
        novo = novo[:, None]
        P["joelho_" + s] = q + ao_longo * d + dobra * (np.cos(novo) * r + np.sin(novo) * fora * lado)


def eixos_pe(P, s):
    q, j, t = P["quadril_" + s], P["joelho_" + s], P["tornozelo_" + s]
    d, r, _ = referencia_joelho(P, s)
    o = (j - q) - ponto(j - q, d) * d
    u = un(t - j)
    g = o + 0.03 * r
    g = g - ponto(g, u) * u
    fraco = np.linalg.norm(g, axis=-1, keepdims=True) < 1e-3
    g = un(np.where(fraco, r - ponto(r, u) * u, g))
    return u, g, np.cross(u, g)   # canela (para baixo), frente do pé, direita do passista


def pes(P, medidas, conta, chao):
    for s, fora in (("e", -1.0), ("d", 1.0)):
        t = P["tornozelo_" + s]
        u, g, lado = eixos_pe(P, s)
        lh, lt, lf = medidas[s]
        xh = (lf ** 2 + lh ** 2 - lt ** 2) / (2 * lf)
        alt = np.sqrt(max(lh ** 2 - xh ** 2, 1e-6))
        xt = lf - xh
        f = un(suave(mediana(P["pe_" + s] - P["calcanhar_" + s]), 1.5))
        flex = np.arcsin(np.clip(ponto(f, u), -1, 1))[:, 0]
        giro = np.arctan2(ponto(f, lado)[:, 0] * fora, ponto(f, g)[:, 0])
        flex2, giro2 = np.clip(flex, *FLEXAO_PE), np.clip(giro, *GIRO_PE)
        conta["pe_" + s] = int(((np.abs(flex2 - flex) > 5 * GRAUS) | (np.abs(giro2 - giro) > 5 * GRAUS)).sum())
        # Suaviza depois de limitar, para o pé não tremer na borda do limite.
        v = suave(np.stack([np.cos(giro2), np.sin(giro2)], -1), 1.0)
        giro2 = np.arctan2(v[:, 1], v[:, 0])
        flex2 = suave(flex2, 1.0)
        # Pé apoiado (tornozelo na altura de quem pisa): a sola inteira fica no chão.
        gi = giro2[:, None]
        frente_pe = np.cos(gi) * g + np.sin(gi) * fora * lado
        chapado = np.clip(np.arctan(-frente_pe[:, 1] / np.minimum(u[:, 1], -0.2)), *FLEXAO_PE)
        # O vídeo não separa o pé chapado de uma inclinação pequena da sola (até uns 15 graus é
        # ruído); meia ponta e calcanhar de verdade inclinam bem mais e ficam como estão.
        fr = np.cos(flex2[:, None]) * frente_pe + np.sin(flex2[:, None]) * u
        inclin = np.abs(np.arcsin(np.clip(fr[:, 1], -1, 1)))
        baixo = np.clip((alt + 0.16 - (t[:, 1] - chao)) / 0.05, 0, 1) * (u[:, 1] < -0.5)
        apoio = suave(baixo * np.clip((30 * GRAUS - inclin) / (15 * GRAUS), 0, 1), 1.5)
        conta["apoio_" + s] = int((apoio > 0.5).sum())
        flex2 = apoio * chapado + (1 - apoio) * flex2

        def montar(flex):
            fl, gi = flex[:, None], giro2[:, None]
            f = np.cos(fl) * (np.cos(gi) * g + np.sin(gi) * fora * lado) + np.sin(fl) * u
            n = un(u - ponto(u, f) * f)
            return t - xh * f + alt * n, t + xt * f + alt * n

        em_pe = u[:, 1] < -0.3   # canela apontando para baixo: dá para acertar a sola pelo chão
        for _ in range(6):
            calc, pe = montar(flex2)
            fundo_pe, fundo_calc = np.clip(chao - pe[:, 1], 0, None), np.clip(chao - calc[:, 1], 0, None)
            flex2 = flex2 - em_pe * np.minimum(fundo_pe / xt, 0.25) + em_pe * (fundo_pe == 0) * np.minimum(fundo_calc / xh, 0.25)
            flex2 = np.clip(flex2, FLEXAO_PE[0] - 15 * GRAUS, FLEXAO_PE[1] + 10 * GRAUS)
        P["calcanhar_" + s], P["pe_" + s] = montar(flex2)


def mais_perto(a0, a1, b0, b1):
    """Pontos mais próximos entre dois segmentos, quadro a quadro."""
    d1, d2, r = a1 - a0, b1 - b0, a0 - b0
    a, e, f = ponto(d1, d1), ponto(d2, d2), ponto(d2, r)
    b, c = ponto(d1, d2), ponto(d1, r)
    den = np.maximum(a * e - b * b, 1e-9)
    s = np.clip((b * f - c * e) / den, 0, 1)
    t = np.clip((b * s + f) / np.maximum(e, 1e-9), 0, 1)
    s = np.clip((b * t - c) / np.maximum(a, 1e-9), 0, 1)
    return a0 + s * d1, b0 + t * d2


def segmentos(P, s):
    return {"coxa": ("quadril_" + s, "joelho_" + s), "canela": ("joelho_" + s, "tornozelo_" + s), "pe": ("calcanhar_" + s, "pe_" + s)}


def pernas(P, conta):
    """Pernas como cápsulas: onde se atravessam, afasta em profundidade (o eixo que o vídeo não mede)."""
    pares = [(a, b) for a in ("coxa", "canela", "pe") for b in ("coxa", "canela", "pe")]

    def pontas(s, seg):
        a, b = segmentos(P, s)[seg]
        # Junto ao quadril as coxas se encostam de verdade: vale só a parte de baixo.
        return (P[a] + 0.4 * (P[b] - P[a]) if seg == "coxa" else P[a]), P[b]

    comp = {s: (np.linalg.norm(P["joelho_" + s] - P["quadril_" + s], axis=-1, keepdims=True),
                np.linalg.norm(P["tornozelo_" + s] - P["joelho_" + s], axis=-1, keepdims=True)) for s in "ed"}
    n = len(P["quadril_e"])
    sinal = None
    for volta in range(4):
        falta = {k: np.zeros(n) for k in ("joelho", "tornozelo")}
        voto = np.zeros(n)
        for a, b in pares:
            c1, c2 = mais_perto(*pontas("e", a), *pontas("d", b))
            dif = c1 - c2
            R = RAIOS[a] + RAIOS[b]
            plano = np.hypot(dif[:, 0], dif[:, 1])
            precisa = np.where((np.linalg.norm(dif, axis=-1) < R) & (plano < R), np.sqrt(np.clip(R ** 2 - plano ** 2, 0, None)) - np.abs(dif[:, 2]), 0)
            precisa = np.clip(precisa, 0, None)
            voto += dif[:, 2] * (precisa > 0)
            for seg in (a, b):
                for junta in {"coxa": ("joelho",), "canela": ("joelho", "tornozelo"), "pe": ("tornozelo",)}[seg]:
                    falta[junta] = np.maximum(falta[junta], precisa)
        if volta == 0:
            conta["pernas"] = int((falta["tornozelo"] + falta["joelho"] > 0.01).sum())
            # Quem está na frente continua na frente enquanto as pernas se cruzam.
            v = suave(voto, 3.0)
            sinal = np.where(np.abs(v) > 1e-5, np.sign(v), np.sign(suave(P["tornozelo_e"][:, 2] - P["tornozelo_d"][:, 2], 3.0)))
            sinal[sinal == 0] = 1
        if max(f.max() for f in falta.values()) < 0.004:
            break
        for s, lado in (("e", 1.0), ("d", -1.0)):
            for junta in ("joelho", "tornozelo"):
                dz = suave(dilatar(falta[junta], 2), 1.2) * 0.55 * lado * sinal
                nomes = [junta + "_" + s] + (["calcanhar_" + s, "pe_" + s] if junta == "tornozelo" else [])
                for nome in nomes:
                    P[nome] = P[nome] + np.stack([0 * dz, 0 * dz, dz], -1)
            q, j, t = P["quadril_" + s], P["joelho_" + s], P["tornozelo_" + s]
            j2 = q + comp[s][0] * un(j - q)
            t2 = j2 + comp[s][1] * un(t - j2)
            for nome in ("calcanhar_" + s, "pe_" + s):
                P[nome] = P[nome] + (t2 - t)
            P["joelho_" + s], P["tornozelo_" + s] = j2, t2


def maos(P, conta):
    for s in "ed":
        punho, cot = P["punho_" + s], P["cotovelo_" + s]
        ind, mind = P["indicador_" + s] - punho, P["mindinho_" + s] - punho
        a = float(np.median(np.linalg.norm((ind + mind) / 2, axis=-1)))
        b = float(np.median(np.linalg.norm(ind - mind, axis=-1))) / 2
        v = un(punho - cot)
        m = un(suave(mediana(un(ind + mind)), 1.5))
        ang = np.arccos(np.clip(ponto(m, v), -1, 1))
        conta["mao_" + s] = int((ang > PUNHO + 5 * GRAUS).sum())
        fora = un(m - ponto(m, v) * v)
        lim = np.minimum(ang, PUNHO)
        m = np.where(ang > PUNHO, np.cos(lim) * v + np.sin(lim) * fora, m)
        m = un(suave(m, 1.0))
        w = suave(mediana(un(ind - mind)), 1.5)
        w = un(w - ponto(w, m) * m)
        P["indicador_" + s], P["mindinho_" + s] = punho + a * m + b * w, punho + a * m - b * w
        P["polegar_" + s] = punho + 0.6 * a * m + 1.4 * b * w


def corrigir(d):
    nomes = d["pontos"]
    q = np.array(d["ciclo"]["quadros"], float).reshape(len(d["ciclo"]["quadros"]), -1, 3) / 1000
    P = {n: q[:, i].copy() for i, n in enumerate(nomes)}
    conta = {"quadros": len(q)}
    chao = float(min(P[k + s][:, 1].min() for k in ("tornozelo_", "calcanhar_", "pe_") for s in "ed"))
    medidas = {}
    for s in "ed":
        t = P["tornozelo_" + s]
        lh = float(np.median(np.linalg.norm(P["calcanhar_" + s] - t, axis=-1)))
        lt = float(np.median(np.linalg.norm(P["pe_" + s] - t, axis=-1)))
        lf = float(np.percentile(np.linalg.norm(P["pe_" + s] - P["calcanhar_" + s], axis=-1), 75))
        medidas[s] = (lh, lt, float(np.clip(lf, 0.75 * (lh + lt), 0.97 * (lh + lt))))
    joelhos(P, conta)
    pes(P, medidas, conta, chao)
    pernas(P, conta)
    pes(P, medidas, {}, chao)
    maos(P, conta)
    saida = np.stack([P[n] for n in nomes], 1)
    d["ciclo"]["quadros"] = [[int(round(v * 1000)) for v in quadro.ravel()] for quadro in saida]
    d["ciclo"]["limites"] = 1
    return conta


def main(slugs):
    guarda = RAIZ / "dados" / "sem-limites"
    guarda.mkdir(parents=True, exist_ok=True)
    for slug in slugs:
        arq = RAIZ / "passos" / f"{slug}.json"
        d = json.loads(arq.read_text())
        orig = guarda / f"{slug}.json"
        if d["ciclo"].get("limites") and orig.exists():
            d["ciclo"]["quadros"] = json.loads(orig.read_text())
        else:
            orig.write_text(json.dumps(d["ciclo"]["quadros"], separators=(",", ":")))
        conta = corrigir(d)
        texto = json.dumps(d, separators=(",", ":"))
        arq.write_text(texto)
        arq.with_suffix(".js").write_text(f"window.PASSOS = window.PASSOS || {{}};\nwindow.PASSOS[{json.dumps(slug)}] = {texto};\n")
        print(slug, " ".join(f"{k}={v}" for k, v in conta.items()))


if __name__ == "__main__":
    args = sys.argv[1:]
    main(sorted(p.stem for p in (RAIZ / "passos").glob("*.json")) if args == ["--todos"] else args)
