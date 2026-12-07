## Guia de Identidade Visual — Balada Salada: A Dança

Trabalho Prático de POO (UFJ) • Alinhamento de Design por Pacote (Etapa 3 — 26/11)

Tema oficial do jogo: Snoop Brócolis vs. Don Frituras — comida saudável defendendo a pista de dança contra a máfia da fritura!

## Regra de Ouro (Para não quebrar o código dos colegas)

- Mantenham os nomes das classes e métodos exatamente como estão no contrato (Jogador, ZumbiSaltador, ArqueiroMaldito, CavaleiroEscudeiro, ChefeGuardiao, FabricaInimigos, atualizar(), desenhar(tela)).

- Todo o tema entra apenas nas cores (src/config.py), no desenho simples dentro de desenhar(tela) e nos textos na tela.

## O que cada integrante deve seguir no seu pacote

## Pacote 1 — Antonio

Entidade • Plataforma • UtilitarioColisao

- Plataformas: Estilo pista de dança / palco de balada (tom escuro com borda neon colorida ou faixa brilhante no topo).

- Foco técnico: Garantir que rect e UtilitarioColisao.verificar_colisao() funcionem normalmente.

## Pacote 2 — Léo

Arma • Projetil

- Tiro do Snoop Brócolis (do_jogador=True): florete ou semente verde-clara/ciano em formato pequeno arredondado.

- Tiro dos inimigos (do_jogador=False): palito de batata frita ou gota de óleo quente (amarelo/laranja/vermelho).

- Foco técnico: Manter municao com @property e o cooldown de disparo.

## Pacote 3 — Thiago

Inimigo • ZumbiSaltador • ArqueiroMaldito

- ZumbiSaltador Coxinha Saltitante: Cor dourada de fritura; formato de gota/triângulo arredondado lembrando uma coxinha.

- ArqueiroMaldito Batata Frita Atiradora: Caixinha vermelha com palitos amarelos saindo no topo; mantém distância e atira palitos.

## Pacote 4 — André

CavaleiroEscudeiro • ChefeGuardiao • FabricaInimigos

- CavaleiroEscudeiro Pastelão Blindado: Largo, cor marrom/dourado escuro e borda grossa (aparência pesada).

- ChefeGuardiao Don Frituras: Gigante, vermelho/dourado com coroa ou chapéu de chefão.

- Barra de vida: "CHEFE: DON FRITURAS" e na fúria "DON FRITURAS (ÓLEO FERVENDO!)".

- Foco técnico: Manter as chaves da FabricaInimigos ("zumbi", "arqueiro", "cavaleiro", "boss").

## Pacote 5 — Matheus

Placar • Fase • Jogo

- Título da janela: "Balada Salada: A dança" | Placar: "Snoop Brócolis".

- Cenário: Clima de pista de dança no fundo/chão (sem poluir a visão).

- Foco técnico: Laço polimórfico sem if por tipo e Placar com __str__, __eq__, __lt__.

## Pacote 6 — Gustavo

Jogador (Snoop Brócolis)

- Visual: Corpo/talo verde com "copa" de brócolis no topo (2 ou 3 círculos verdes juntos) + cachecol vermelho estiloso.

- Ataque de espada: Rastro verde/ciano ou formato de espátula/talo no ataque_espada().

- Foco técnico: Manter vida com @property, pulo, dash e ataque corpo a corpo.


Repositório: github.com/leeocomL/Trabalho-pratico-POO • Balada Salada: A Dança — Snoop Brócolis vs. Don Frituras
