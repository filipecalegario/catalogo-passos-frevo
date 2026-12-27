"""Gera passos/catalogo.js: a lista unificada dos passos de frevo, sem repetição,
a partir de três fontes:

- fo: série Frevo Online de Júnior Viégas (2019), 55 passos numerados com vídeo;
- mnp: os 40 passos básicos do Método Nascimento do Passo, na lista publicada por
  Rocha de Oliveira (2003, p. 231), com a parte da aula;
- lex: o léxico de 84 passos de Rocha de Oliveira (2003, apêndice II, p. 449 a 452),
  mais os 12 manejos de sombrinha de Ângelo Madureira listados no mesmo apêndice.

A tese foi digitalizada com OCR; os nomes estragados foram corrigidos à mão, e os
incertos levam "duvida". Uso: python3 ferramentas/gerar_catalogo.py
"""
import json, pathlib, re, unicodedata

RAIZ = pathlib.Path(__file__).resolve().parent.parent

# (número no Frevo Online, nome, código do vídeo)
FO = [
    (1, "Ponta de pé e calcanhar", "loWi2K0K_Zc"), (2, "Pontinha de pé", "feYlExiqX44"),
    (3, "Trocadilho", "7ZRry0Ogsh4"), (4, "Cruzeta", "6YLzata8I_Q"),
    (5, "Chutando de frente", "okfG8f-j5bc"), (6, "Chutando de lado", "okfG8f-j5bc"),
    ("6b", "Passa-passa em cima", "XI4JKgAxihU"), (7, "Na onda do passo", "7Egcf38GIRs"),
    (8, "Banho de mar para frente", "fKWX8SJEA80"), (9, "Banho de mar para trás", "och6Ple9X0o"),
    (10, "Guerreiro", "yq59LaLFfo4"), (11, "Chapa-quente", "R7sYtKu2xOs"),
    (12, "Ferrolho", "jqDlbb4TQ3w"), (13, "Faz que vai mas não vai", "DeSmjNLnBL8"),
    (14, "Saci-pererê", "yDdGAwuWZaI"), (15, "Pontilhando", "W3Nj5EcJXkc"),
    (16, "Alegria no salão", "Ns09BHEJUn4"), (17, "Passo do bêbado ou bico de papagaio", "Y3ssZ2HygQ4"),
    (18, "Gaveta", "Fc7xZuJ0Pts"), (19, "Pernada", "tnv_eO2_3V4"),
    (20, "Pernada passando", "NAG2feaZ-O8"), (21, "Tesoura", "Sdb-w825YJA"),
    (22, "Tesoura com ponta de pé e calcanhar", "PuWqsTM47yE"), (23, "Tesoura passando", "1qt_jkxqNgo"),
    (24, "Tesoura dupla", "Di9Wq3Lvs6c"), (25, "Tesoura dupla passando", "C8WezrgCUuk"),
    (26, "Picadinho", "dDWBlKplQ9o"), (27, "Passeando na pracinha", "t2SOivwsjik"),
    (28, "Parafuso", "HZ1jy2z28Bs"), (29, "Espantalho", "-P1Jw9KnkhQ"),
    (30, "Girassol", "gEzzI2XKWMY"), (31, "Dobradiça", "5Dh8JoEPt3U"),
    (32, "Chã de barriguinha", "_QOK_QUXBzI"), (33, "Massapê", "AKFNtO0V2-M"),
    (34, "Sapateando no gelo", "RHjwhoZ9wgo"), (35, "Pisando em brasa", "KaPYzC-ETS8"),
    (36, "Abre-alas", "lBbXxmXV178"), (37, "Rojão", "qTqKQxsxO6w"),
    (38, "Metrô de superfície", "6NkD4Endpj8"), (39, "Tubarão", "KHus9_YsHoE"),
    (40, "Metrô com tubarão", "xb3HlV-96cA"), (41, "Pulinho de sapo", "AF3WOX35x4c"),
    (42, "Carrossel", "YB6K4ZFJVSk"), (43, "Pulinho de rã", "zW_apE8D8ps"),
    (44, "Rã eletrizada embaixo", "DnVNMzgBc2g"), (45, "Plantando mandioca", "AsYLydRjHx4"),
    (46, "Saca-rolha", "CCXE0FM8Lnc"), (47, "Passa-passa embaixo", "f_qd9fIEPGc"),
    (48, "Passo do Zé", "wL5oYezBTgs"), (49, "Cortando mandioca", "RNl6CB7Zf3U"),
    (50, "Corrupio", "-QaD3puVLY8"), (51, "Tramela de lado", "UKB762NRgu0"),
    (52, "Tramela de lado passando", "1aWoy96DUxI"), (53, "Tramela de frente", "32y4c7XLMDU"),
    (54, "Tramela de frente passando", "U5R1IouRs8k"), (55, "Tramela cruzada", "VVlyYgkMwgI"),
]

# (número no método, nome, parte da aula)
MNP = [
    (1, "Balança", 1), (2, "Remador", 1), (3, "Boneco de Olinda", 1), (4, "Manivela", 1),
    (5, "Catavento", 1), (6, "Abanador", 1), (7, "Bico de papagaio", 1), (8, "Lavanca", 1),
    (9, "Chutando com o pé", 1), (10, "Metrô de superfície", 1),
    (11, "Maçaneta", 2), (12, "Base", 2), (13, "Sobe em ritmo", 2), (14, "Swing nos ombros", 2),
    (15, "Onda do passo", 2), (16, "Saci-pererê", 2), (17, "Ponta de pé e calcanhar", 2),
    (18, "Trocadilho", 2), (19, "Pontinha de pé", 2), (20, "Pontilhando", 2),
    (21, "Chapa-quente", 3), (22, "Chutando de frente", 3), (23, "Chutando de lado", 3),
    (24, "Muganga", 3), (25, "Abrindo o leque", 3), (26, "Folha seca", 3),
    (27, "Passa-passa em cima", 3), (28, "Passa-passa embaixo", 3), (29, "Rã eletrizada", 3),
    (30, "Carrossel", 3), (31, "Tesourão", 4), (32, "Gaveta", 4),
    (33, "Faz que vai mas não vai", 4), (34, "Serrote", 4), (35, "Banho de mar para frente", 4),
    (36, "Banho de mar para trás", 4), (37, "Guerreiro", 4), (38, "Rojão", 4),
    (39, "Abre-alas", 4), (40, "Pernada", 4),
]

# (número no léxico, nome corrigido, tradução da tese, dúvida de leitura)
LEX = [
    (1, "Abanador", "", 0), (2, "Abre-alas", "Gangway", 0), (3, "Abrindo o leque", "Opening the fan", 0),
    (4, "Alegria de salão", "Ballroom joy", 0), (5, "Banho de mar pra frente", "Swimming in the sea forwards", 0),
    (6, "Banho de mar pra trás", "Swimming in the sea backwards", 0), (7, "Bico de papagaio", "Parrot's beak", 0),
    (8, "Boneco de Olinda", "Giant doll of Olinda", 0), (9, "Britadeira parada", "Stationary pneumatic drill", 0),
    (10, "Britadeira andando", "Walking pneumatic drill", 0), (11, "Britadeira passando", "Passing pneumatic drill", 0),
    (12, "Cadeira de praia", "Deckchair", 0), (13, "Caindo nas molas", "Falling on springs", 0),
    (14, "Caindo em escala", "Falling in split", 0), (15, "Canguru", "Kangaroo", 0),
    (16, "Caracolado", "Spiralled (modalidade)", 1), (17, "Carrossel", "Carousel", 0),
    (18, "Catavento", "Windmill", 0), (19, "Chapa-quente", "Hot plate", 1),
    (20, "Chutando de frente", "Kicking forward", 0), (21, "Chutando de lado", "Kicking sideways", 0),
    (22, "Chã de barriguinha", "Little belly ground", 0), (23, "Coice de burro", "Donkey kick", 0),
    (24, "Cobra", "Snake", 0), (25, "Cruzeta", "Little cross", 0), (26, "Cumprimentando", "Greeting", 0),
    (27, "Dobradiça", "Hinge", 0), (28, "Faz que vai mas não vai", "Pretend to go but don't", 0),
    (29, "Ferrolho", "Bolt", 0), (30, "Ferrolhando", "Bolting", 0), (31, "Folha seca", "Dry leaves", 0),
    (32, "Gaveta", "Drawer", 0), (33, "Guerreiro", "Warrior", 0), (34, "Ginasta no passo", "Gymnast in passo", 0),
    (35, "Garota pernambucana", "Pernambucan girl (modalidade)", 0), (36, "Lavanca", "Lever", 0),
    (37, "Ligando", "Linking", 1), (38, "Locomotiva", "Locomotive", 0), (39, "Maçaneta", "Handle", 0),
    (40, "Manivela", "Crank", 0), (41, "Metrô de superfície", "Train (surface)", 0),
    (42, "Metrô subterrâneo", "Underground train", 0), (43, "Muganga", "Grimace", 0),
    (44, "Nadando no seco", "Dry swimming", 0), (45, "Na onda do passo", "On the passo wave", 0),
    (46, "O passo do gringo", "The foreigner's step", 0), (47, "O pulo do grilo", "Cricket jump", 0),
    (48, "O pulo do sapo", "Toad jump", 0), (49, "O sapo abraça", "The toad hugs", 0),
    (50, "O sapo dá adeus", "The toad says goodbye", 0), (51, "Parafuso", "Screw", 0),
    (52, "Passa-passa em cima", "Pass-passing upper level", 0), (53, "Passa-passa embaixo", "Pass-passing lower level", 0),
    (54, "Passa-passa transverso", "Transversal pass-passing", 0), (55, "Passeando na pracinha", "Walking in the little plaza", 0),
    (56, "Passo do bêbado", "The drunkard's step", 0), (57, "Passo do cinquentão", "The fifty-year-old's step (modalidade)", 0),
    (58, "Passo do mamulengo", "The mamulengo's step (modalidade)", 0), (59, "Patinho", "Little duck", 0),
    (60, "Pernada", "Spinning kick", 0), (61, "Pisando em brasa", "Treading on embers", 0),
    (62, "Plantando mandioca", "Planting cassava", 0), (63, "Ponta de pé e calcanhar", "Tip of toe and heel", 0),
    (64, "Pontilhando", "Dotting", 0), (65, "Pontinha de pé", "Tiptoeing", 0),
    (66, "Pulando corda com a sombrinha", "Skipping with the umbrella", 0), (67, "Rã eletrizada", "Electrified frog", 1),
    (68, "Remador", "", 0), (69, "Rojão", "Forced march", 0), (70, "Saca-rolha", "Corkscrew", 0),
    (71, "Saci-pererê", "", 0), (72, "Serrote", "Handsaw", 0), (73, "Show de bailarina", "Ballerina show (modalidade)", 0),
    (74, "Tesoura", "Scissors", 0), (75, "Tesoura com bailarina", "Ballerina scissors", 1),
    (76, "Tesoura com passa-passa", "Pass-passing scissors", 0), (77, "Tesoura no ar", "Scissors in the air", 0),
    (78, "Tesoura em retrospecto", "Scissors looking back", 0), (79, "Tesourão", "Big scissors", 0),
    (80, "Tramela", "Latch", 0), (81, "Tramelando", "Latching", 1), (82, "Tramela de dois lados", "Two sides latch", 1),
    (83, "Trocadilho", "Exchanging", 0), (84, "Voo da andorinha", "Swallow's flight", 0),
]
MANEJOS = [
    (85, "Girando com uma mão só", "Spinning with one hand", 0),
    (86, "Girando com uma mão só bizonho", "Dizzy spinning with one hand", 0),
    (87, "Ventilador", "Fan", 1), (88, "Helicóptero", "Helicopter", 0),
    (89, "O gato correndo atrás da onça", "The cat chasing the jaguar", 0),
    (90, "Frontal", "Frontal", 0), (91, "Frontal bizonho", "Dizzy frontal spinning", 0),
    (92, "Frontal com giro", "Frontal with turn", 0), (93, "Lateral", "Lateral", 0),
    (94, "Diadema", "Tiara", 0), (95, "Grand-jeté com passa-passa", "Grand-jeté with pass-passing", 0),
    (96, "Grand-jeté en tournant com passa-passa", "Grand-jeté en tournant with pass-passing", 1),
]

# Nomes que são o mesmo passo com grafias diferentes entre as fontes.
SINONIMOS = {
    "bico de papagaio": "passo do bebado ou bico de papagaio",
    "passo do bebado": "passo do bebado ou bico de papagaio",
    "onda do passo": "na onda do passo",
    "alegria de salao": "alegria no salao",
    "banho de mar pra frente": "banho de mar para frente",
    "banho de mar pra tras": "banho de mar para tras",
    "o pulo do sapo": "pulinho de sapo",
}

# Passos já animados no catálogo 3D (nome normalizado -> slug em passos/).
PRONTOS = {
    "tesoura": "tesoura", "tesoura com ponta de pe e calcanhar": "tesoura-ponta-calcanhar",
    "tesoura passando": "tesoura-passando", "tesoura dupla": "tesoura-dupla",
    "tesoura dupla passando": "tesoura-dupla-passando", "dobradica": "dobradica",
    "ponta de pe e calcanhar": "ponta-de-pe-e-calcanhar", "ferrolho": "ferrolho",
    "faz que vai mas nao vai": "faz-que-vai-mas-nao-vai", "saci perere": "saci-perere",
    "parafuso": "parafuso", "girassol": "girassol",
    "cha de barriguinha": "cha-de-barriguinha", "pernada": "pernada", "abre alas": "abre-alas",
    "tramela de lado": "tramela-de-lado", "tramela de frente": "tramela-de-frente",
    "pontinha de pe": "pontinha-de-pe",
    "trocadilho": "trocadilho",
    "cruzeta": "cruzeta",
    "chutando de frente": "chutando-de-frente",
    "chutando de lado": "chutando-de-lado",
    "passa passa em cima": "passa-passa-em-cima",
    "na onda do passo": "na-onda-do-passo",
    "banho de mar para frente": "banho-de-mar-para-frente",
    "banho de mar para tras": "banho-de-mar-para-tras",
    "guerreiro": "guerreiro",
    "chapa quente": "chapa-quente",
    "pontilhando": "pontilhando",
    "alegria no salao": "alegria-no-salao",
    "passo do bebado ou bico de papagaio": "passo-do-bebado-ou-bico-de-papagaio",
    "gaveta": "gaveta",
    "pernada passando": "pernada-passando",
    "picadinho": "picadinho",
    "passeando na pracinha": "passeando-na-pracinha",
    "espantalho": "espantalho",
    "massape": "massape",
    "sapateando no gelo": "sapateando-no-gelo",
    "pisando em brasa": "pisando-em-brasa",
    "rojao": "rojao",
    "metro de superficie": "metro-de-superficie",
    "tubarao": "tubarao",
    "metro com tubarao": "metro-com-tubarao",
    "tramela de lado passando": "tramela-de-lado-passando",
    "tramela de frente passando": "tramela-de-frente-passando",
    "tramela cruzada": "tramela-cruzada",
}


def chave(nome):
    s = unicodedata.normalize("NFD", nome.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"[^a-z0-9]+", " ", s).strip()
    return SINONIMOS.get(s, s)


def slug(nome):
    return chave(nome).replace(" ", "-")


passos = {}
ordem = []


def pegar(nome):
    k = chave(nome)
    if k not in passos:
        passos[k] = {"id": slug(nome), "nome": nome, "fontes": {}}
        ordem.append(k)
    return passos[k]


for n, nome, video in FO:
    p = pegar(nome)
    p["fontes"]["fo"] = str(n).replace("b", "")
    p["video"] = video
for n, nome, parte in MNP:
    p = pegar(nome)
    p["fontes"]["mnp"] = n
    p["parte"] = parte
for n, nome, trad, duvida in LEX:
    p = pegar(nome)
    if "lex" in p["fontes"]:  # dois verbetes do léxico para o mesmo passo
        p["fontes"]["lex"] = f'{p["fontes"]["lex"]} e {n}'
    else:
        p["fontes"]["lex"] = n
    if trad:
        p["ingles"] = trad
    if duvida:
        p["duvida"] = True
for n, nome, trad, duvida in MANEJOS:
    p = pegar(nome)
    p["fontes"]["manejo"] = n
    p["ingles"] = trad
    if duvida:
        p["duvida"] = True
for k, s in PRONTOS.items():
    passos[k]["animacao"] = s

lista = [passos[k] for k in ordem]
saida = RAIZ / "passos" / "catalogo.js"
saida.write_text(
    "// Gerado por ferramentas/gerar_catalogo.py: lista unificada dos passos (Frevo Online,\n"
    "// Método Nascimento do Passo e léxico de Rocha de Oliveira, 2003). Não editar à mão.\n"
    "window.CATALOGO = " + json.dumps(lista, ensure_ascii=False, indent=0).replace("\n", "") + ";\n"
)
contagem = {f: sum(1 for p in lista if f in p["fontes"]) for f in ("fo", "mnp", "lex", "manejo")}
print(len(lista), "passos;", contagem, "; animados:", sum(1 for p in lista if "animacao" in p))
print([p["nome"] for p in lista if len(p["fontes"]) == 1 and "mnp" in p["fontes"]])
