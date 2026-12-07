# Balada Salada: A dança

Jogo 2D em Python com **Pygame** desenvolvido para a disciplina de Programação Orientada a Objetos (UFJ - Profª Emília Alves Nogueira).

Snoop Brócolis enfrenta a Turma da Fritura numa pista de neon. Coxinha Saltitante, Batata Frita Atiradora e Pastelão Blindado aparecem nas primeiras ondas; Don Frituras entra na terceira e fica em fúria ao perder metade da vida.

O visual é desenhado pelo Pygame: personagens com contorno, pista, plataformas de neon e projéteis de sementes e batatas. A fonte acompanha o Pygame e funciona sem instalar fontes no computador. A prancha em `output/balada-salada/identidade-visual.png` é referência conceitual; os desenhos implementados ficam em `src/visual.py`.

Para executar, use Python 3.10 ou superior. No Windows, na raiz do projeto:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

No menu, escolha com as setas e confirme com Enter, ou clique com o mouse. A opção Ajustes desliga os reflexos em movimento e a animação decorativa do menu. A janela tem 960 × 540 pixels; a simulação roda a 60 FPS.

Durante a partida: A/D ou setas movem, W/Espaço/seta para cima pulam, J dispara sementes, K golpeia e recupera munição, L esquiva. Esc ou P pausa; Enter ou Esc retoma. Na pausa, M volta ao menu. Na derrota, R inicia outra partida e Esc volta ao menu. Trocar de janela pausa a partida.

As classes e as chaves da fábrica foram preservadas conforme `Guia_Identidade_Visual_Balada_Salada.md`. Cores ficam em `src/config.py`; desenhos e fontes, em `src/visual.py`; cada entidade mantém seu método `desenhar(tela)`. Física, colisões, dano, cooldowns e progressão de ondas continuam nos módulos originais.

Para verificar os fluxos e contratos sem abrir uma janela:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m tools.capturar_visual
```

O segundo comando gera capturas do render do jogo em `output/balada-salada/capturas/` e executa 360 quadros de simulação e desenho. As capturas incluem menu, ajuda, ajustes, arena, pausa, derrota, chefe e fúria.
