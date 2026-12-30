# Passos do frevo

Catálogo visual dos passos de frevo do Recife: uma grade com 122 passos e manejos de sombrinha, cada um com um pictograma tirado do nome, e alguns passos dançados por um boneco 3D articulado, com esqueleto visível, sombrinha, câmera livre e as fontes de cada passo.

Página: https://filipecalegario.github.io/catalogo-passos-frevo/ (em construção, acesso com senha)

## Quem fez o quê

Este é um trabalho experimental de visualização de informação, desenvolvido por Filipe Calegario com agentes de inteligência artificial, para reunir informações sobre os passos do frevo e mostrá-las de um jeito fácil de compreender. Nasceu da paixão pelo frevo e da proximidade do Carnaval.

Os passos, os nomes, a numeração, os vídeos e as descrições vêm do trabalho destas pessoas:

- **Júnior Viégas**, criador da série [Frevo Online](https://www.youtube.com/channel/UC0D5khEg76vvEaVGpmFKbwQ) (2019), com 55 passos numerados e um vídeo de um minuto para cada. A numeração do catálogo é a dele, e o movimento das animações foi estimado por computador a partir desses vídeos.
- **Nascimento do Passo** (Francisco do Nascimento Filho, 1936 a 2009), criador do Método Nascimento do Passo, com 40 passos básicos.
- **Maria Goretti Rocha de Oliveira**, autora da tese [*Frevo: a Classical Brazilian Dance*](https://openresearch.surrey.ac.uk/esploro/outputs/doctoral/Frevo-a-Classical-Brazilian-Dance/99513358102346) (University of Surrey, 2003, CC BY-NC-SA 4.0), que publica a lista dos 40 passos do método, um léxico de 84 passos com tradução para o inglês e descrições em notação Laban.
- **Ângelo Madureira**, pelos manejos de sombrinha registrados no léxico da tese.

A plataforma de visualização e agregação é de Filipe Calegario: a página, a reunião das listas num catálogo único, os pictogramas e a ferramenta que estima o movimento do boneco a partir dos vídeos. Os vídeos ficam no YouTube, e a página aponta para eles.

## Licenças

- Código (`index.html`, `ferramentas/`): MIT, em `LICENSE`.
- Dados e textos do catálogo (`passos/`, nomes, traduções, descrições, fichas) e pictogramas (`assets/icones.js`): CC BY-NC-SA 4.0, em `LICENSE-DADOS.md`, a mesma licença da tese de onde vêm o léxico e as descrições. Uso não comercial, com crédito às pessoas acima e com a mesma licença em obras derivadas.
- Corpos 1 a 4 (`assets/corpos-gnm.js`): derivados do GNM Body, do Google, Apache 2.0 (`fontes/gnm/LICENSE`).
- Manequim (`assets/manequim.js`, `fontes/manequim/`): domínio público (CC0), de terceiros.

## Abrir

Abrir https://filipecalegario.github.io/catalogo-passos-frevo/ ou dar dois cliques em `index.html` (abre direto do disco, sem servidor; precisa de internet para o three.js e as fontes). Arrastar gira a câmera, a roda aproxima, espaço pausa, setas andam quadro a quadro. A faixa de baixo mostra quando cada pé está no chão e serve para pular no tempo. Por padrão o boneco repete um ciclo exato do passo; "Trecho inteiro" toca os cerca de 37 segundos do vídeo. No catálogo (painel da direita), "Lado a lado" põe um segundo boneco para comparar.

Passos prontos (46), na numeração do Frevo Online: 1 a 40 (o 6 aparece duas vezes na série) e 51 a 55. Faltam os passos 41 a 50, quase todos agachados, de joelhos ou com a mão no chão. O movimento de cada passo só é baixado quando o passo é aberto.

Testado e deixado de fora: corrupio (50). No salto a cabeça sai do quadro do vídeo, e na parte de joelhos o boneco não encosta no chão.

Para conferir uma animação contra o vídeo, `ferramentas/conferir.py` põe o boneco e o quadro do vídeo no mesmo instante, em oito pontos do ciclo. Os recortes usados a partir da segunda leva estão em `ferramentas/recortes.txt`.

## A grade de passos

A página abre numa grade com 122 passos e manejos, reunidos de três fontes: a série Frevo Online de Júnior Viégas (55 passos, com o 6 repetido), os 40 passos do Método Nascimento do Passo e o léxico de 84 verbetes da tese de Rocha de Oliveira (2003), mais os 12 manejos de sombrinha de Ângelo Madureira registrados nesse léxico. Passo que aparece em mais de uma fonte entra uma vez, com o número da primeira. Cada quadradinho tem um pictograma tirado do nome do passo (`assets/icones.js`, desenhados para este catálogo) e sinais no canto para as variações. Os que têm animação abrem o boneco; os outros abrem a ficha com as fontes e o aviso "Animação em construção". Endereços: `#catalogo` para a grade, `#passo-<id>` para um passo, `#creditos` para os créditos.

A lista unificada sai de `ferramentas/gerar_catalogo.py`, que grava `passos/catalogo.js`. Para corrigir um nome, juntar sinônimos ou ligar um passo novo à sua animação, edite as listas e `PRONTOS` nesse arquivo e rode `python3 ferramentas/gerar_catalogo.py`. Passo novo precisa também de uma entrada em `ICONE_DO_PASSO`. As descrições dos passos ainda sem animação ficam em `passos/descricoes.js`, com a fonte e a página de cada uma; `falta: true` marca os que nenhuma fonte consultada descreve. Os desenhos saem de `ferramentas/desenhar_icones.py`, que regrava o bloco `ICONES` de `assets/icones.js`: para mudar ou criar um pictograma, edite o desenho lá e rode `python3 ferramentas/desenhar_icones.py`.

## Como um passo vira dado

1. Baixar o vídeo de referência: `yt-dlp -f "bv*[height<=720][ext=mp4]+ba[ext=m4a]" --merge-output-format mp4 -o "videos/%(id)s.%(ext)s" <id>`
2. Estimar a pose quadro a quadro (MediaPipe Pose Landmarker heavy, em `modelos/`): `.venv/bin/python ferramentas/extrair_pose.py videos/<id>.mp4 dados/brutos/<slug>.npz`
3. Processar o trecho dançado (nos vídeos do Frevo Online, mais ou menos de 15,5 s a 52,5 s): `.venv/bin/python ferramentas/processar.py <slug> videos/<id>.mp4 15.5 52.5`. Preenche falhas, suaviza, fixa o comprimento dos ossos, apoia o pé mais baixo no chão, acrescenta o salto visto na imagem, acha a mão da sombrinha pela cor (gomos amarelos e vermelhos), acha o ciclo do passo (o par de quadros, de 0,7 a 4 s de distância, em que pose e velocidade mais se repetem, num trecho com movimento e com a sombrinha na mesma mão) e o emenda sem pulo, e grava `passos/<slug>.json` e `passos/<slug>.js`.
4. Na página: acrescentar o `<script src="passos/<slug>.js">`, a ficha em `FICHAS` e o slug em `ORDEM`.

Ambiente: `python3 -m venv .venv && .venv/bin/pip install mediapipe opencv-python-headless numpy scipy`; modelo em https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_heavy/float16/latest/pose_landmarker_heavy.task. Vídeos, modelo, venv, dados brutos e o PDF da tese ficam fora do git.

## Fontes

- `fontes/frevo-online-videos.txt`: os 55 vídeos da série Frevo Online com seus códigos.
- `referencias/LEIA.md`: índice comentado de trabalhos sobre Labanotation, captura de movimento a partir de vídeo, bases de dados de dança e pesquisas sobre frevo.
- `fontes/surrey/Rocha-de-Oliveira-2003-Frevo-a-Classical-Brazilian-Dance.pdf` (fora do git, baixar do link): tese de Maria Goretti Rocha de Oliveira (University of Surrey, 2003, acesso aberto, CC BY-NC-SA 4.0), baixada de https://openresearch.surrey.ac.uk/esploro/outputs/doctoral/Frevo-a-Classical-Brazilian-Dance/99513358102346 . Traz os 40 passos do método de Nascimento do Passo (p. 231), um léxico de 84 passos (p. 449 a 452) e cinetogramas Laban. Texto extraído em `fontes/surrey/tese.txt` (OCR com erros).

## O corpo do boneco

### Manequim

O manequim é a segunda opção em "Corpo", e entra também quando o arquivo dos corpos do GNM não carrega. É o "3D Male Base (Rigged)", manequim liso e sem rosto de orange-juice-games, mantido por BoQsc em https://github.com/BoQsc/Godot-Male-Base-Mesh, em domínio público (CC0; cópia do GLB e da licença em `fontes/manequim/`). Está embutido em `assets/manequim.js` (base64, cerca de 125 KB) para a página abrir direto do disco. O esqueleto dele segue o padrão Rigify do Blender; `adaptarRigify()` no `index.html` gira o modelo para olhar para +z, dá aos ossos os nomes do Mixamo que o resto do código usa e cria as pontas da cabeça e dos pés. Ele substituiu o Y Bot da Mixamo, cuja licença não permite redistribuir o arquivo; numa cópia local que tenha `assets/ybot.js`, `index.html?manequim=ybot` ainda usa o Y Bot. Os dados não desenham o corpo: cada osso do manequim é girado para apontar para onde aponta o osso do passista (quadril, coluna em três partes, cabeça, braços, mãos, pernas e pés), com o joelho e o cotovelo orientados pelo plano do membro. O manequim é escalado pela perna do passista e apoiado no chão pela sola. A pele é pintada pelo peso dos ossos: lado direito do passista em vermelho, esquerdo em azul.

### Corpos do GNM Body

Em "Corpo", abaixo da ficha de cada passo, dá para escolher entre o manequim e quatro corpos (o 2 é o padrão) derivados do GNM Body v4 (Google, Apache 2.0, https://github.com/google/GNM; cópia da licença em `fontes/gnm/LICENSE`). O modelo original tem 37 mil vértices e pesos de 79 MB e roda em Python; aqui ele é usado só na preparação. `ferramentas/gerar_corpos_gnm.py` tira a pele externa, reduz para cerca de 9.800 vértices e grava `assets/corpos-gnm.js` (736 KB). O corpo 1 é a média do modelo com o peito alisado; os corpos 2 a 4 são sorteios do modelo, com ossos e volumes diferentes e o mesmo rosto. `montarGnm()` monta o esqueleto com os nomes do Mixamo; `torcer()` refaz as juntas auxiliares de torção do GNM, que repartem o giro da mão pelo antebraço, e fecha os dedos no cabo da sombrinha. A malha de dança é só cor, calculada na pose de repouso. Limites: o modelo foi treinado com adultos sobretudo da América do Norte e da Europa, não corrige as dobras fundas (pode perder volume em joelho e quadril muito fechados) e ainda é uma versão preliminar.

Para gerar de novo: Python 3.12, `git clone https://github.com/google/GNM`, `pip install --no-deps -e GNM`, depois `pip install numpy scipy trimesh fast-simplification huggingface_hub etils jaxtyping typeguard==2.13.3 absl-py importlib_resources immutabledict opt-einsum tqdm` e `python ferramentas/gerar_corpos_gnm.py`.

## Limites conhecidos

A pose vem de uma câmera só: a profundidade é aproximada e os giros (parafuso, corrupio) devem sair piores. A orientação da sombrinha só é conhecida no plano da tela; a inclinação para a câmera é suposta. Nos movimentos mais rápidos de mão e de pé o vídeo borra: os saltos de leitura são refeitos por interpolação, e ainda pode sobrar um tranco curto. Quando o passo anda para o lado, no modo ciclo o boneco fica no lugar e as linhas do chão correm por baixo dele. No modo "Trecho inteiro" há um salto na emenda; no modo ciclo, a emenda ficou menor que o movimento normal entre dois quadros.
