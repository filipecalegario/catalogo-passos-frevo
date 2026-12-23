# Referências: notação, captura de movimento e frevo

Levantamento de 20/12/2026 para três perguntas de Filipe: a Labanotation basta para reconstruir o movimento do Y Bot? Existe dataset público com os passos de frevo? Alguém já usou captura de movimento (motion capture) no frevo? Os PDFs de acesso aberto estão nas quatro pastas; o que não deu para baixar está como link. Os PDFs ficam fora do git.

## Respostas curtas

**1. A Labanotation sozinha não basta, mas pode ser metade do caminho.** Uma partitura Laban registra, para cada parte do corpo, para onde ela vai (27 direções em três níveis), quando começa e quanto dura. Isso dá poses-chave com tempo, e todos os sistemas que tocam partitura num boneco (LabanDancer, LabanEditor, DASKEL, a suíte da Microsoft) fazem o mesmo: transformam cada símbolo numa pose e interpolam entre elas. O que se perde é justamente o que faz o frevo parecer frevo: o quique, a transferência de peso, o acento no contratempo, a velocidade dentro do movimento. Choensawat e Hachimura (2012) mostram que, para o boneco dançar Nô de forma aceitável a partir da partitura, foi preciso ensinar ao sistema conhecimento próprio daquela tradição; sem isso, o movimento sai robótico. A interpolação linear de poses deixa o movimento visivelmente diferente do humano (Ikeuchi e outros, 2018). Há ainda um obstáculo prático: não existe partitura Laban completa e digital dos passos de frevo. A tese de Rocha de Oliveira (2003), que já está em `../fontes/surrey/`, tem cinetogramas de poucos passos (tesoura, ferrolho, tramela, dobradiça), como imagem; seria preciso transcrevê-los à mão para um formato legível por máquina.

**2. Não encontrei dataset público de frevo.** Os grandes datasets de dança em 3D (AIST++, com 10 gêneros de dança urbana; FineDance, com 22 gêneros; WhoLoDancE, com balé, contemporâneo, flamenco e dança folclórica grega) não têm dança brasileira. O mais perto é o trabalho de Luiz Naveda e Marc Leman com captura óptica de samba (Universidade de Ghent), mas não achei os dados publicados.

**3. Não encontrei ninguém que tenha usado captura de movimento no frevo.** O que existe sobre os passos são registros de outra natureza: a notação Laban de Rocha de Oliveira (2003), a análise anatômica dos passos a partir de vídeos (Amorim, SBPC) e, desde abril de 2026, o *Dancebook Brasil*, livro do Bradesco com curadoria de Carlinhos de Jesus que registra frevo, samba, toada e chula em notação Benesh (outra notação, usada no balé europeu), hoje no acervo da Royal Academy of Dance. O espaço de um acervo 3D do frevo está livre.

## O que isso sugere para o catálogo

O processo atual é menos caro do que parece. Medido em 20/12/2026: um vídeo de um minuto do Frevo Online (60 quadros por segundo) leva cerca de 4 minutos de processamento no Mac, sem intervenção; o resto (ciclo, mão da sombrinha) leva segundos. O custo real foi montar a ferramenta, e isso já está feito. Processar só 30 quadros por segundo cortaria o tempo pela metade.

Três caminhos que a leitura abre, do mais barato ao mais ambicioso:

- **Melhorar a estimativa em 3D com modelos mais novos.** O MediaPipe estima cada quadro isolado. WHAM (2024) e GVHMR (2024) olham a sequência inteira, devolvem o corpo no espaço do mundo (inclusive deslocamento e contato com o chão) e saem no formato SMPL, que se converte para o esqueleto do Mixamo. São de código aberto para pesquisa, mas o modelo de corpo SMPL exige cadastro no Instituto Max Planck. Serviços comerciais que fazem o mesmo a partir de vídeo (Rokoko Vision, DeepMotion, Move.ai) exigiriam mandar os vídeos do Frevo Online para fora, o que pede o ok de Júnior Viégas.
- **Gravar passistas com duas ou três câmeras.** O FreeMoCap (código aberto) triangula o corpo a partir de webcams ou celulares sincronizados; dá profundidade de verdade e resolve os giros, que hoje são o ponto fraco. Seria uma gravação própria, com autorização, e os dados poderiam virar o primeiro dataset aberto de frevo.
- **Usar a Labanotation na direção contrária.** Em vez de gerar o boneco a partir da partitura, gerar a partitura a partir do boneco (o DASKEL e o trabalho de 2023 com vídeos de dança folclórica fazem isso). O catálogo mostraria, ao lado de cada passo, a sua partitura Laban, e daria para comparar com os cinetogramas de Rocha de Oliveira. A notação também serve de vocabulário: o LaMoGen (CVPR 2026) usa símbolos Laban como ponte entre texto e movimento, o que abriria a porta para descrever uma variação de passo em palavras e gerar o movimento.

## 1. Labanotation para animação (`1-labanotation-para-animacao/`)

- `Choensawat-Hachimura-2012-danca-estilizada-a-partir-de-Labanotation.pdf`: gera dança estilizada (Nô) a partir de partitura Laban, com interpolação por curvas e conhecimento específico do estilo. Melhor leitura para entender o que falta na partitura.
- `Ikeuchi-2018-Labanotation-para-robos-Kinect.pdf`: Kinect para Labanotation para robô; descreve como poses-chave viram notação e os limites da interpolação linear. A base da suíte da Microsoft.
- `DASKEL-2023-Labanotation-BVH.pdf`: tradução nos dois sentidos entre partitura Laban e esqueleto BVH, em tempo real; usa 13 partes do corpo e 43 símbolos básicos.
- `Jiang-2026-LaMoGen-LabanLite-CVPR.pdf`: LabanLite, uma versão da Labanotation por quadro e por parte do corpo, usada para gerar movimento a partir de texto com um modelo de linguagem.
- `Bernardet-2019-confiabilidade-LMA-PLOS.pdf`: quão concordantes são anotadores de Análise de Movimento Laban (esforço, forma); útil para saber o que a notação captura bem e o que depende de quem anota.
- Links sem PDF:
  - LabanDancer (Wilke e outros, 2005), partitura do LabanWriter para animação 3D: https://www.researchgate.net/publication/220357213_From_dance_notation_to_human_animation_The_LabanDancer_project
  - LabanEditor (Kojima e Hachimura, 2002), editor de partitura com boneco 3D: https://www.researchgate.net/publication/3975307_LabanEditor_Graphical_editor_for_dance_notation
  - Microsoft LabanotationSuite, código aberto: Kinect para partitura para robô, com editor em Python: https://microsoft.github.io/LabanotationSuite
  - MoRTELaban (2025), anotação automática de movimento tradicional em Laban, com o dataset AMASS e vídeo via MediaPipe: https://doi.org/10.1145/3708319.3733657
  - Geração automática de Labanotation a partir de vídeos de dança folclórica com estimativa de pose (Neural Computing and Applications, 2023): https://aminer.org/pub/63d3860590e50fcafd1bcfa2/automatic-generation-of-labanotation-based-on-human-pose-estimation-in-folk-dance
  - Thai dance knowledge archive, acervo de dança tailandesa em Labanotation com animação 3D: https://www.researchgate.net/publication/316447855_Thai_dance_knowledge_archive_framework_based_on_Labanotation_represented_in_3D_animation

## 2. Do vídeo ao movimento 3D (`2-video-para-movimento-3d/`)

- `Shin-2024-WHAM-CVPR.pdf`: WHAM, movimento 3D no espaço do mundo a partir de vídeo de uma câmera, treinado no AMASS; limitado a movimentos parecidos com os do treino, o que vale testar com o frevo.
- `Shen-2024-GVHMR.pdf`: GVHMR, mesma ideia com coordenadas alinhadas à gravidade; mais rápido e mais preciso que o WHAM nos testes dos autores. Página: https://zju3dv.github.io/gvhmr
- `Laggis-2017-Kinect-baixo-custo-trajetorias-danca-folclorica.pdf`: Kinect de primeira geração testado em trajetórias de danças folclóricas gregas, pensando em ensino a distância.
- Links sem PDF:
  - FreeMoCap, captura sem marcadores com várias câmeras comuns, código aberto: https://github.com/freemocap/freemocap
  - Duarte e outros (UFSC, revista DAT): passo a passo para levar captura por sensores inerciais (Xsens MVN) ao MotionBuilder; mostra o fluxo de um laboratório brasileiro com roupa de sensores: https://datjournal.anhembi.br/dat/article/download/841/639/2856

## 3. Datasets de dança (`3-datasets-de-danca/`)

- `Li-2021-AIST++-AI-Choreographer.pdf`: AIST++, 1.408 sequências de dança em 3D com música, anotações em CC BY 4.0. Download: https://google.github.io/aistplusplus_dataset/download.html
- `Li-2023-FineDance.pdf`: FineDance, 14,6 horas de captura óptica com dançarinos profissionais, 22 gêneros, inclusive dança folclórica chinesa.
- WhoLoDancE (projeto europeu, 2016 a 2019): mais de 6.000 arquivos de captura de balé, contemporâneo, flamenco e dança folclórica grega, com metodologia de curadoria. https://zenodo.org/communities/wholodance_eu/about e https://zenodo.org/records/1245680
- Dança balinesa com captura sem marcadores (Mendeley Data): https://data.mendeley.com/datasets/xs2jy2jrxr

## 4. Dança brasileira e frevo (`4-danca-brasileira-e-frevo/`)

- `Amorim-SBPC-frevo-aplicado-aos-movimentos.pdf`: análise dos passos (engana povo, ferrolho, segura senão eu caio, tesoura) pelos músculos envolvidos, a partir de vídeos.
- `Sales-dissertacao-UFPB-frevo.pdf`: dissertação da UFPB sobre a dança do frevo, sua estrutura e o aprendizado dos passos.
- Rocha de Oliveira (2003), *Frevo: a Classical Brazilian Dance*, tese em Surrey com notação Laban: já em `../fontes/surrey/`.
- Links sem PDF:
  - Naveda e Leman (2010), gestos básicos do samba e do charleston com captura óptica, *Music Perception* 28(1): https://core.ac.uk/download/55683927.pdf
  - Naveda e outros (2012), representação e síntese de samba e charleston a partir de captura (EURASIP, acesso aberto): https://asmp-eurasipjournals.springeropen.com/articles/10.1186/1687-4722-2012-18
  - Figueiredo (2020), dissertação da UFBA sobre o frevo como prática de possibilidades criativas: https://repositorio.ufba.br/bitstream/ri/33555/1/Disserta%C3%A7%C3%A3o%20-%20Jefferson%20Figueiredo.pdf
  - *Dancebook Brasil* (2026), frevo, samba, toada e chula em notação Benesh: https://www.royalacademyofdance.org/news-and-facts/the-rad-helps-preserve-traditional-brazilian-dances/ e https://elle.com.br/?p=192189

## O que não encontrei

Nenhum trabalho com captura de movimento, Kinect, sensores inerciais ou visão computacional aplicada a passos de frevo; nenhum dataset de dança brasileira com dados abertos; nenhuma partitura Laban digital de frevo. As buscas foram em português e em inglês, em bases gerais, no arXiv, em repositórios de universidades brasileiras e no Zenodo. Um resultado negativo de busca não prova que não existe: vale perguntar a Rocha de Oliveira, ao Paço do Frevo e a Luiz Naveda.
