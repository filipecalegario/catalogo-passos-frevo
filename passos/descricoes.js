// Descrições dos passos que ainda não têm animação.
// como: um parágrafo por item. fontes: de onde saiu o texto.
// falta: true quando nenhuma fonte consultada descreve o movimento; aí o texto diz só o que se sabe.
// demo (nos passos com vídeo): segundo em que começa a explicação de Júnior Viégas; fim: onde ela acaba (sem fim, 53).
(() => {
  const VIDEO = "explicação e demonstração no vídeo de Júnior Viégas";
  const T = (p) => `Rocha de Oliveira, <i>Frevo: a Classical Brazilian Dance</i> (2003), ${p}`;
  const INRC = "IPHAN, Inventário Nacional de Referências Culturais, ficha “O Passo do Frevo”, com o catálogo da Escola Municipal de Frevo";
  const NAO = "Nenhuma das fontes consultadas até agora descreve como este passo se dança.";
  const BASE = "Agachado na base: joelhos bem dobrados e abertos, calcanhares juntos e um pouco fora do chão, pontas dos pés para fora.";
  const AQUECE = "É um dos onze passos que abrem a aula do Método Nascimento do Passo e servem de aquecimento. Todos nasceram dentro do próprio frevo, e a aula costuma começar com frevo de bloco, mais lento, para dar tempo de corrigir a postura e o lugar dos pés.";
  const aquece = (texto, p = "p. 231, 233 e 234") => ({ falta: true, como: [NAO + " " + texto, AQUECE], fontes: T(p) + "." });
  const manejo = (texto) => ({ falta: true, como: [
    "Nenhuma das fontes consultadas até agora descreve este manejo. " + texto,
    "É um dos doze manejos de sombrinha do léxico. Neles, quem conduz o movimento é a sombrinha, e não as pernas. Foram criados por Antúlio Madureira e depois recriados e ampliados pelo sobrinho dele, Ângelo Madureira."], fontes: T("p. 298 e 449 a 452") + "." });

  window.DESCRICOES = {
    // ---------- Frevo Online, 41 a 50 ----------
    "pulinho-de-sapo": { demo: 20, como: [
      BASE + " Os braços ficam abertos para os lados, na altura dos ombros.",
      "Dessa posição, o passista dá saltinhos no lugar, sem levantar o corpo: sai do chão e volta para o mesmo agachamento. Júnior Viégas ensina primeiro a descer devagar e só depois a saltar. Segundo ele, a maioria dos passos em baixo passa por essa base.",
      "Rocha de Oliveira registra o mesmo passo como pulo do sapo e nota o peso dos pulinhos, arrastados como os do bicho. Na aula, serve para fortalecer abdômen, coxas e braços."],
      fontes: VIDEO + "; " + T("p. 270 e 271") + "." },
    "carrossel": { demo: 19, como: [
      BASE + " O corpo salta baixinho, como no pulinho de sapo, e gira no ar um pouco a cada salto, primeiro para um lado e depois para o outro.",
      "Os braços sobem e descem em sentidos contrários: quando um está em cima, o outro está em baixo. É esse sobe e desce que lembra os cavalinhos do carrossel.",
      "Na aula, é praticado sobretudo como exercício de força e fôlego; aparece pouco nos solos."],
      fontes: VIDEO + "; " + T("p. 270 e 271") + "." },
    "pulinho-de-ra": { demo: 20, como: [
      BASE + " Os braços ficam abertos para os lados.",
      "A cada salto, as duas pernas chutam ao mesmo tempo para os lados, o corpo sobe com elas e os pés pousam bem afastados. No salto seguinte, as pernas se recolhem e o passista volta ao agachamento.",
      "Júnior Viégas repete a sequência devagar, chutar e voltar para baixo, e depois emenda uma na outra sem parar. É a continuação do pulinho de sapo."],
      fontes: VIDEO + "." },
    "ra-eletrizada-embaixo": { demo: 20, como: [
      BASE + " Júnior Viégas apresenta o passo como uma mistura do pulinho de sapo com o pulinho de rã.",
      "A cada salto, uma perna se estica para o lado e a outra fica dobrada. Enquanto a perna está no ar, a sombrinha passa por baixo dela e troca de mão. No salto seguinte, tudo acontece do outro lado.",
      "Para treinar, ele larga a sombrinha e bate uma palma por baixo da perna a cada salto. Quando o ritmo entra, a sombrinha volta no lugar da palma."],
      fontes: VIDEO + "." },
    "plantando-mandioca": { demo: 20, como: [
      "Agachado bem em baixo, com uma perna de base, dobrada ao máximo, e a outra recolhida com o peito do pé voltado para o chão. O joelho chega perto do chão, mas não encosta: Júnior Viégas insiste nisso.",
      "Com um impulso curto, o passista troca a perna de base e cai na mesma posição do outro lado, sem parar. Os braços sobem e descem em sentidos contrários e ajudam a levantar o corpo na hora da troca.",
      "Rocha de Oliveira observa que o impulso não vem dos pés: vem da força do abdômen somada ao movimento dos braços."],
      fontes: VIDEO + "; " + T("p. 288 e 303") + "." },
    "saca-rolha": { demo: 19, como: [
      "Começa agachado na base, com os calcanhares fora do chão e os braços no alto, a sombrinha por cima da cabeça.",
      "O passista sobe até meia altura, na meia-ponta dos pés, e torce as pernas e o quadril para um lado, duas vezes seguidas, enquanto os braços abrem e descem para as laterais. Volta ao agachamento com os braços no alto e repete as duas torções para o outro lado.",
      "O sobe e desce com torção lembra o saca-rolha entrando e saindo da rolha."],
      fontes: VIDEO + "." },
    "passa-passa-embaixo": { demo: 19, como: [
      BASE + " É a versão agachada do passa-passa em cima.",
      "Uma perna chuta e volta para a base; depois a outra chuta e volta. A cada chute, a sombrinha passa por baixo da perna que está no ar e troca de mão.",
      "Júnior Viégas ensina primeiro só os chutes, depois acrescenta a sombrinha e, por fim, acelera."],
      fontes: VIDEO + "; " + T("p. 291 e 298") + "." },
    "passo-do-ze": { demo: 19, como: [
      "Agachado na base, com uma das mãos apoiada no chão, ao lado do corpo, e a sombrinha acima da cabeça.",
      "As duas pernas se esticam juntas para o lado oposto ao da mão de apoio, e o braço da sombrinha se estica na mesma direção, ao mesmo tempo. O corpo fica quase reto, em diagonal, apoiado na mão e nos pés. Em seguida tudo se recolhe, e o passista volta ao agachamento.",
      "No andamento normal, o quadril sobe um pouco a cada volta.",
      "O catálogo da Escola Municipal de Frevo traz um “passo do José” entre os passos em baixo; é provável que seja este."],
      fontes: VIDEO + "; " + INRC + "." },
    "cortando-mandioca": { demo: 19, como: [
      "Usa a mesma técnica do plantando mandioca, agora com a sombrinha. O passista fica agachado, com a perna da frente de base, bem dobrada, e a outra recolhida atrás.",
      "No salto, as pernas trocam de lugar, e a sombrinha passa por baixo da perna que está no ar, de uma mão para a outra. Ele cai agachado do outro lado, e o salto seguinte repete o caminho no sentido contrário.",
      "Júnior Viégas ensina um salto de cada vez, depois dois, e só então emenda."],
      fontes: VIDEO + "." },
    "corrupio": { demo: 20, fim: 49, como: [
      "Começa em baixo, com uma perna de base e a outra dobrada, o joelho perto do chão. Os dois braços apontam para o lado da perna de base, e é deles que vem o embalo do giro.",
      "O passista sobe girando, com os braços no alto, dá a volta e troca a perna de base no caminho. Desce agachado do outro lado, já com os braços apontando para o lado contrário, pronto para girar de novo.",
      "Júnior Viégas mostra primeiro a troca de base sem pressa e depois o giro inteiro, desce, gira e desce. O catálogo da Escola Municipal de Frevo põe o corrupio entre os saltos."],
      fontes: VIDEO + "; " + INRC + "." },

    // ---------- Só no Método Nascimento do Passo ----------
    "balanca": { como: [
      "O que caracteriza o passo é o balanço dos braços. Um aluno da escola de Nascimento do Passo conta, na tese de Rocha de Oliveira, que chegou com os braços duros e foi no “balanço” que começou a ouvir a música e a soltar o corpo.",
      "É o primeiro dos 40 passos do método: a turma inteira faz junta, para aquecer. As fontes não detalham o trabalho das pernas."],
      fontes: T("p. 210, 211, 231 e 351") + "." },
    "remador": aquece("O nome é o de quem rema. José Ramos, professor formado no método, conta que a turma inteira o faz junta, logo depois da balança, para aquecer.", "p. 231, 233, 234 e 351"),
    "boneco-de-olinda": { como: [
      "Os braços abrem e fecham, abraçando o próprio corpo, imitando os bonecos gigantes do Carnaval de Olinda.",
      "É um exercício preparatório do Método Nascimento do Passo, o terceiro da aula. As fontes não detalham o trabalho das pernas."],
      fontes: "Hayala César de Sales, <i>Entrelaçando artes: frevo, Ala Ursa e processos de criação em dança na escola</i> (UFPB, 2020), p. 99 do PDF; " + T("p. 231") + "." },
    "manivela": aquece("O nome é o da peça que se gira com a mão para fazer uma máquina andar."),
    "catavento": aquece("Rocha de Oliveira o cita entre os passos com nome de objeto e o traduz como “windmill”, moinho de vento.", "p. 231, 233, 234 e 265"),
    "abanador": aquece("O nome é o do leque de palha usado para avivar o fogo."),
    "lavanca": aquece("Lavanca é o jeito popular de dizer alavanca."),
    "chutando-com-o-pe": { falta: true, como: [
      NAO + " Ele aparece na primeira parte da aula do Método Nascimento do Passo, como o nono dos 40.",
      "A série Frevo Online tem dois parentes já animados neste catálogo: chutando de frente e chutando de lado."],
      fontes: T("p. 231") + "." },
    "macaneta": aquece("O nome é o da peça que se gira para abrir a porta."),
    "base": { como: [
      "É a posição agachada de onde saem, e para onde voltam, os passos em baixo. Os joelhos dobram até o fim, os calcanhares saem do chão e o peso fica na meia-ponta dos pés. Os passistas também a chamam de estação.",
      "Existem duas formas. Com os joelhos abertos e as pontas dos pés para fora, ela serve ao carrossel, ao pulinho de sapo, ao ligando, à rã eletrizada e ao passa-passa embaixo. Com os joelhos juntos, serve à locomotiva, ao metrô subterrâneo e ao patinho.",
      "José Ramos a chama de mãe dos passos. A lista do método traz só o nome “Base”; entendemos que é esta posição, a mesma que Júnior Viégas ensina no pulinho de sapo."],
      fontes: T("p. 231, 291, 313 e 314") + "; explicação de Júnior Viégas no vídeo do passo 41." },
    "sobe-em-ritmo": aquece("O nome fala em subir no ritmo da música, e ele vem na lista logo depois da base, a posição agachada."),
    "swing-nos-ombros": aquece("O nome indica que o movimento está nos ombros."),
    "muganga": { falta: true, como: [
      NAO + " Muganga, ou munganga, é careta, trejeito; Rocha de Oliveira traduz como “grimace”.",
      "É o passo 24 do Método Nascimento do Passo, na terceira parte da aula."],
      fontes: T("p. 231 e 449 a 452") + "." },
    "abrindo-o-leque": { como: [
      "Passo de corpo inteiro: braços, pernas e tronco trabalham juntos, e o movimento percorre os três níveis, do agachamento ao alto.",
      "Braços e pernas se mexem ao mesmo tempo em sentidos opostos, um contraste que Rocha de Oliveira aponta como marca do frevo. As fontes não detalham a ordem dos gestos."],
      fontes: T("p. 231, 287, 289 e 313") + "." },
    "folha-seca": { como: [
      "Passo de vários níveis: o corpo passa pelo baixo, pelo médio e pelo alto. O catálogo da Escola Municipal de Frevo o põe entre os passos em baixo.",
      "É o passo 26 do Método Nascimento do Passo. As fontes não detalham a ordem dos gestos."],
      fontes: T("p. 231, 289 e 313") + "; " + INRC + "." },
    "ra-eletrizada": { como: [
      "Agachado, com os joelhos abertos, o passista dá saltos leves e rápidos. A cada salto, um por tempo da música, a sombrinha passa por baixo das pernas e é apanhada pela outra mão.",
      "É dessa agilidade que vem a leveza. O sapo salta pesado; a rã, não.",
      "Pode começar em baixo e ir subindo: na escola de Nascimento do Passo, o passista salta cada vez mais alto até ficar de pé."],
      fontes: T("p. 272, 291, 314, 338 e 339") + "." },
    "tesourao": { falta: true, como: [
      NAO + " Pelo nome, é uma tesoura grande, mas o catálogo da Escola Municipal de Frevo o põe entre os passos em baixo, separado da tesoura, que fica entre os passos em cima.",
      "É o passo 31 do Método Nascimento do Passo, na última parte da aula."],
      fontes: T("p. 231") + "; " + INRC + "." },
    "serrote": { como: [
      "Uma série de saltos cruzados no lugar, uma perna de cada vez, um salto por tempo da música. A perna que vai se mover primeiro se recolhe e depois pisa cruzando pela frente, no lugar onde estava o outro pé.",
      "O tronco torce a cada salto: o quadril vira para o lado do pé que pousa, e o peito vira para o lado contrário. Os braços ficam abertos, altos e dobrados, e acompanham o peito.",
      "O vaivém das pernas, atravessado na frente do corpo, lembra a lâmina do serrote."],
      fontes: T("p. 268 e 269") + "." },

    // ---------- Só no léxico ----------
    "britadeira-parada": { como: [
      "Na ponta dos pés, com as pernas dobradas, o passista dá pulinhos rápidos e fortes, sem sair do lugar. Os saltos são curtos e puxados para baixo: a intenção é furar o chão com a ponta do pé, como a máquina que quebra asfalto.",
      "É a forma parada de uma família de três, com a britadeira andando e a britadeira passando."],
      fontes: T("p. 304 e 312") + "." },
    "britadeira-andando": { como: [
      "É a britadeira que sai do lugar: na ponta dos pés, com pulinhos rápidos e fortes contra o chão, o passista vai avançando pelo espaço.",
      "O catálogo da Escola Municipal de Frevo separa as duas: a britadeira fica entre os passos em baixo, e a “britadeira em movimento” entre os passos em cima."],
      fontes: T("p. 304 e 312") + "; " + INRC + "." },
    "britadeira-passando": { como: [
      "É a britadeira com passagem de sombrinha: enquanto os pés dão pulinhos rápidos e fortes na ponta, a sombrinha passa de uma mão para a outra.",
      "Rocha de Oliveira a cita entre os passos que só ficaram possíveis quando a sombrinha do frevo diminuiu; com um guarda-chuva de tamanho comum não daria."],
      fontes: T("p. 297, 304 e 312") + "." },
    "cadeira-de-praia": { falta: true, como: [
      NAO + " O léxico de Rocha de Oliveira traz só o nome, traduzido como “deckchair”.",
      "O catálogo da Escola Municipal de Frevo não tem uma cadeira de praia, mas tem uma “cadeira de roda” entre os passos em baixo. Não sabemos se são parentes."],
      fontes: T("p. 449 a 452") + "; " + INRC + "." },
    "caindo-nas-molas": { como: [
      "O passista cai de joelhos e volta, quicando, para o agachamento, várias vezes seguidas, como se tivesse molas no lugar dos joelhos.",
      "Depois da série, pode emendar giros no ar ainda quase ajoelhado, tão baixos que roçam o chão.",
      "É um dos passos que exigem dobrar as pernas até o fim, com muita força nas coxas."],
      fontes: T("p. 290 e 292") + "." },
    "caindo-em-escala": { falta: true, como: [
      "Nenhuma das fontes descreve este verbete diretamente. Rocha de Oliveira o traduz como “falling in split”, ou seja, cair em espacate.",
      "Ela descreve assim o espacate do frevo: as pernas deslizam depressa, uma para longe da outra, o passista chega a sentar no chão e, sem parar, salta de volta para o agachamento. É provável que seja esse o movimento."],
      fontes: T("p. 293 e 449 a 452") + "." },
    "canguru": { como: [
      "Uma série de saltos altos, emendados: assim que toca o chão, o passista já salta de novo.",
      "Em cada salto, as duas pernas fazem um gesto no ar. As fontes não fixam qual, e Rocha de Oliveira trata o canguru como modalidade, não como passo fechado: cabem nele variações diferentes."],
      fontes: T("p. 290") + "." },
    "caracolado": { como: [
      "Passo em baixo, dançado com as pernas dobradas até o fim. Rocha de Oliveira o cita entre os mais desafiadores e difíceis, ao lado da locomotiva e do caindo nas molas.",
      "O nome é lido como “em espiral”. As fontes não detalham a ordem dos gestos."],
      fontes: T("p. 290 e 449 a 452") + "; " + INRC + "." },
    "coice-de-burro": { como: [
      "Salto alto com gesto de pernas no ar. O catálogo da Escola Municipal de Frevo o põe entre os saltos, e o nome vem do coice do animal. As fontes não detalham a posição das pernas em texto.",
      "É de uma leva de passos criados depois de 1973 na escola de Nascimento do Passo."],
      fontes: T("p. 265, 290, 311 e 312") + "; " + INRC + "." },
    "cobra": { como: [
      "Mais que um passo, é uma formação: os passistas dançam em fila, um atrás do outro, com o mesmo movimento. O nome também aparece como cordão.",
      "Rocha de Oliveira a liga aos foliões que atravessam a multidão em fila, no salão ou na rua, porque assim fica mais fácil abrir caminho. A escola de Nascimento do Passo saía de cena desse jeito, dançando guerreiro ou rojão.",
      "Supomos que o verbete “Cobra” do léxico seja essa formação; a tese não faz a ligação de modo direto."],
      fontes: T("p. 256 e 449 a 452") + "." },
    "cumprimentando": { como: [
      "O passista desce quase até ajoelhar e, nessa posição, faz um gesto de saudação respeitosa ao público.",
      "É um dos poucos passos cujo sentido é mesmo o do nome: um cumprimento. As fontes não detalham os braços."],
      fontes: T("p. 292") + "." },
    "ferrolhando": { como: [
      "É o ferrolho em sequência. Os pés mudam de posição o tempo todo, com giros rápidos das pernas para um lado e para o outro e trocas de direção, como quem corre e descorre um ferrolho.",
      "Tem uma versão em baixo: o passista abre as pernas para os lados até sentar no chão, num espacate, e os pés continuam virando para a direita e para a esquerda. Depois ele salta de volta para o agachamento.",
      "Braços e pernas trabalham em sentidos opostos. Os pés quase não parecem sair do chão, mas saem."],
      fontes: T("p. 268, 286, 287, 293 e 303") + "." },
    "ginasta-no-passo": { falta: true, como: [
      NAO + " O léxico de Rocha de Oliveira traz só o nome.",
      "A tese comenta que cambalhotas e estrelas aparecem de vez em quando nas apresentações de frevo, mas não diz se é disso que o nome trata."],
      fontes: T("p. 293 e 449 a 452") + "." },
    "garota-pernambucana": { falta: true, como: [
      NAO + " O léxico de Rocha de Oliveira a marca como modalidade: em vez de um movimento fechado, um jeito de dançar em que cabem vários passos.",
      ], fontes: T("p. 449 a 452") + "." },
    "ligando": { como: [
      "Agachado, com uma perna toda dobrada, apoiada na meia-ponta, e a outra esticada para o lado. As pernas trocam de posição sem parar: a que estava dobrada estica, a que estava esticada dobra.",
      "Os braços sobem e descem em sentidos contrários e dão o impulso, junto com a força do abdômen, para o corpo se suspender na hora da troca.",
      "Na tese o movimento aparece descrito com o nome de ligadura; lemos o verbete “Ligando” como o mesmo passo."],
      fontes: T("p. 288, 291 e 303") + "." },
    "locomotiva": { como: [
      "Agachado, com os joelhos juntos e o peso na meia-ponta dos pés. As pernas chutam para a frente, uma de cada vez: uma estica enquanto a outra se recolhe.",
      "Os braços abrem e fecham junto com os chutes e ajudam a manter o equilíbrio. O impulso vem do abdômen e dos braços, mais que dos pés, e por isso os saltos quase não se percebem.",
      "O dobrar e esticar sem parar lembra as peças que movem as rodas do trem."],
      fontes: T("p. 286, 289, 291 e 303") + "." },
    "metro-subterraneo": { como: [
      "É uma variação da locomotiva com a sombrinha. Agachado, com os joelhos juntos, o passista chuta para a frente uma perna de cada vez.",
      "A diferença está na altura: os chutes passam da linha do quadril, para abrir espaço por onde a sombrinha atravessa sem parar por baixo das pernas, de uma mão para a outra.",
      "O metrô de superfície, já animado neste catálogo, é o parente feito em cima."],
      fontes: T("p. 291, 297 e 298") + "; " + INRC + "." },
    "nadando-no-seco": { falta: true, como: [
      NAO + " O catálogo da Escola Municipal de Frevo o põe entre os passos em baixo.",
      "Rocha de Oliveira o cita entre os nomes tirados de ações de gente, como os banhos de mar para frente e para trás, já animados neste catálogo. Ela lembra que o passista não imita a ação: o nome só é sugerido pelo desenho do movimento."],
      fontes: T("p. 266") + "; " + INRC + "." },
    "o-passo-do-gringo": { como: [
      "É um passo de imitação: o passista imita um estrangeiro que tenta acompanhar o ritmo do frevo.",
      "As fontes não descrevem uma sequência fixa de pernas e braços: o que define o passo é o personagem. É de uma leva criada depois de 1973 na escola de Nascimento do Passo."],
      fontes: T("p. 273, 311, 312 e 315") + "." },
    "o-pulo-do-grilo": { como: [
      "Salto alto com gesto de pernas no ar. O catálogo da Escola Municipal de Frevo o registra só como “grilo”, entre os saltos. As fontes não detalham a posição das pernas em texto.",
      "É de uma leva de passos criados depois de 1973 na escola de Nascimento do Passo."],
      fontes: T("p. 265, 290, 311 e 312") + "; " + INRC + "." },
    "o-sapo-abraca": { como: [
      "É uma variação do pulinho de sapo. Agachado, com os joelhos abertos, o passista dá pulinhos pesados no lugar.",
      "A diferença está nos braços: eles se fecham junto ao corpo, como num abraço em si mesmo, e se abrem de novo para os lados, na altura dos ombros.",
      "Na aula, serve para fortalecer abdômen, coxas e braços; quase não aparece nos solos."],
      fontes: T("p. 270 e 271") + "." },
    "o-sapo-da-adeus": { como: [
      "É uma variação do pulinho de sapo. Agachado, com os joelhos abertos, o passista dá pulinhos pesados no lugar.",
      "Os braços se fecham acima da cabeça e se abrem de novo para os lados. O braço inteiro acena, como quem se despede de longe.",
      "Na aula, serve para fortalecer abdômen, coxas e braços; quase não aparece nos solos."],
      fontes: T("p. 270 a 272") + "." },
    "passa-passa-transverso": { como: [
      "É da família dos passa-passas, em que a sombrinha cruza por baixo das pernas, de uma mão para a outra. O nome diz que aqui a passagem é atravessada; as fontes não detalham o caminho exato.",
      "Rocha de Oliveira o cita entre os passos que só ficaram possíveis quando a sombrinha do frevo diminuiu."],
      fontes: T("p. 296 a 298") + "." },
    "passo-do-cinquentao": { como: [
      "É um passo de imitação: o passista imita uma pessoa de cinquenta anos caindo no passo.",
      "As fontes não descrevem uma sequência fixa de pernas e braços. O que define o passo é o personagem, e por isso Rocha de Oliveira o classifica como modalidade, ao lado do passo do gringo e do passo do bêbado."],
      fontes: T("p. 273 e 315") + "." },
    "passo-do-mamulengo": { como: [
      "É um passo de imitação: o passista dança como um mamulengo, o boneco do teatro popular de Pernambuco.",
      "As fontes não descrevem uma sequência fixa de pernas e braços. Rocha de Oliveira o classifica como modalidade, ligada ao lado teatral do frevo."],
      fontes: T("p. 315 e 449 a 452") + "." },
    "patinho": { como: [
      "O passista anda para a frente agachado, com os joelhos juntos e os calcanhares fora do chão, um pé depois do outro, sem levantar o corpo.",
      "É um dos poucos passos em baixo que saem do lugar, e costuma emendar com o plantando mandioca. O nome vem do andar do bicho."],
      fontes: T("p. 291 e 313") + "." },
    "pulando-corda-com-a-sombrinha": { como: [
      "O passista usa a sombrinha como corda: segura, salta e faz com que ela passe por baixo dos dois pés, para a frente e para trás.",
      "Os saltos são baixos, e a sombrinha corre rente ao chão. É a passagem que comanda o passo; as pernas só abrem caminho para ela."],
      fontes: T("p. 297, 298 e 339") + "." },
    "show-de-bailarina": { como: [
      "Uma sequência de variações na ponta dos pés, quase sempre com as pernas bem dobradas. Lembra as pontas do balé, mas em baixo, perto do chão.",
      "A qualidade é outra em relação à britadeira, que também se faz na ponta: aqui os movimentos são leves e sustentados, e não fortes e secos.",
      "É uma modalidade, em que o passista escolhe e combina as variações. O catálogo da Escola Municipal de Frevo traz um “festival de bailarina” entre os passos em baixo."],
      fontes: T("p. 290, 292 e 304") + "; " + INRC + "." },
    "tesoura-com-bailarina": { falta: true, como: [
      NAO + " Pelo nome, junta a tesoura, em que as pernas se cruzam no salto e se abrem, com o trabalho de ponta dos pés do show de bailarina, mas isso é leitura nossa.",
      ], fontes: T("p. 449 a 452") + "." },
    "tesoura-com-passa-passa": { como: [
      "É a tesoura com passagem de sombrinha. As pernas saltam e se cruzam, como na tesoura comum.",
      "Nos tempos dois e quatro, em vez de as duas pernas abrirem no chão, o peso fica numa só e a outra sobe alto para o lado. A sombrinha passa por baixo dela, de uma mão para a outra. Depois o cruzamento se repete, e a perna que sobe é a outra."],
      fontes: T("p. 297 e 298") + "." },
    "tesoura-no-ar": { como: [
      "Salto alto em que o gesto das pernas, o cruzar e abrir da tesoura, acontece no ar. O catálogo da Escola Municipal de Frevo a põe entre os saltos, separada da tesoura comum.",
      "As fontes não detalham a posição dos braços."],
      fontes: T("p. 290") + "; " + INRC + "." },
    "tesoura-em-retrospecto": { falta: true, como: [
      NAO + " O catálogo da Escola Municipal de Frevo a põe entre os saltos, com o nome de “tesoura retrospecto”.",
      "Rocha de Oliveira traduz como “scissors looking back”, tesoura olhando para trás. É de uma leva de passos criados depois de 1973 na escola de Nascimento do Passo."],
      fontes: T("p. 311, 312 e 449 a 452") + "; " + INRC + "." },
    "tramela": { como: [
      "Começa agachado, com os joelhos juntos e os braços esticados para cima. No primeiro tempo, o corpo sobe e as pernas se abrem bem para os lados: um pé apoia no calcanhar, o outro na meia-ponta.",
      "Ao mesmo tempo, os braços descem para trás, um de cada lado, e as pernas e o tronco viram para o lado do pé que está no calcanhar. O passista volta a agachar e repete para o outro lado.",
      "Num tempo só, braços e pernas apontam para quatro direções: direita, esquerda, frente e trás. O nome é o da peça de madeira que gira para trancar a porta."],
      fontes: T("p. 260, 261, 302 e 303") + "." },
    "tramelando": { como: [
      "É uma variação da tramela, com o mesmo agachar e subir. Do agachamento, o corpo sobe com as pernas abertas para os lados ou uma na frente e outra atrás, um pé na meia-ponta e o outro no calcanhar.",
      "No tempo dois, em vez de voltar logo a agachar, o corpo sai um instante do chão e os pés trocam de apoio: o que estava no calcanhar vai para a meia-ponta, e o contrário. As pernas e o tronco viram junto, e o passista muda de direção."],
      fontes: T("p. 294 e 295") + "." },
    "tramela-de-dois-lados": { falta: true, como: [
      "Nenhuma das fontes descreve este verbete diretamente. O léxico de Rocha de Oliveira traz só o nome.",
      "A tramela comum já se faz uma vez para cada lado: agacha, sobe virando para um lado, agacha, sobe virando para o outro. Não sabemos o que muda aqui."],
      fontes: T("p. 260, 261 e 449 a 452") + "." },
    "voo-da-andorinha": { como: [
      "Salto alto com gesto de pernas no ar, de nome tirado do voo da ave. As fontes não detalham em texto a posição das pernas e dos braços.",
      "É de uma leva de passos criados depois de 1973 na escola de Nascimento do Passo."],
      fontes: T("p. 265, 290, 311 e 312") + "." },

    // ---------- Manejos de sombrinha ----------
    "girando-com-uma-mao-so": manejo("Pelo nome, a sombrinha gira numa mão só, sem ajuda da outra."),
    "girando-com-uma-mao-so-bizonho": manejo("É a versão “bizonho” do giro com uma mão só. Rocha de Oliveira traduz a palavra como “dizzy”, tonto."),
    "ventilador": manejo("Pelo nome, a sombrinha roda como as pás de um ventilador."),
    "helicoptero": manejo("Pelo nome, a sombrinha roda como a hélice de um helicóptero."),
    "o-gato-correndo-atras-da-onca": manejo("O nome conta uma perseguição às avessas, com o gato atrás da onça; não dá para saber por ele qual é o movimento."),
    "frontal": manejo("Pelo nome, o giro acontece na frente do corpo."),
    "frontal-bizonho": manejo("É a versão “bizonho” do giro frontal. Rocha de Oliveira traduz a palavra como “dizzy”, tonto."),
    "frontal-com-giro": manejo("Pelo nome, junta o manejo frontal com um giro."),
    "lateral": manejo("Pelo nome, o giro acontece ao lado do corpo."),
    "diadema": manejo("Diadema é a tiara que se usa na cabeça, o que sugere a sombrinha girando por ali, mas isso é leitura nossa."),
    "grand-jete-com-passa-passa": manejo("O nome junta dois movimentos conhecidos: o grand-jeté do balé, um salto grande de uma perna para a outra, com as duas abertas no ar, e o passa-passa do frevo, em que a sombrinha cruza por baixo da perna."),
    "grand-jete-en-tournant-com-passa-passa": manejo("O nome junta dois movimentos conhecidos: o grand-jeté en tournant do balé, um salto grande que gira no ar, e o passa-passa do frevo, em que a sombrinha cruza por baixo da perna."),
  };
})();
