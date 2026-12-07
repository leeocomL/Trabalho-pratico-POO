"""Gera capturas reproduzíveis do render real, sem precisar de uma janela.

Execute na raiz: python -m tools.capturar_visual
"""
import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = '1'

from pathlib import Path
import random
import time
import pygame
from src.jogo import Jogo
from src.fabrica import FabricaInimigos
from src.fase import Fase
from src.projetil import Projetil
from src.visual import desenhar_personagem, texto
from src.config import COR_BRANCO, COR_TEXTO_SUAVE


def main():
    random.seed(42)
    out = Path('output/balada-salada/capturas')
    out.mkdir(parents=True, exist_ok=True)
    jogo = Jogo()
    def capturar(nome):
        jogo.desenhar()
        pygame.image.save(jogo.tela, str(out / f'{nome}.png'))

    capturar('01-menu')
    for estado in ['ajuda', 'ajustes']:
        jogo.estado = estado
        capturar(estado)
    jogo.estado = 'jogando'
    jogo.jogador.x, jogo.jogador.y = 450, 410
    jogo.fase.entidades = [*jogo.plataformas, jogo.jogador]
    for tipo, x in [('zumbi', 220), ('arqueiro', 750), ('cavaleiro', 620)]:
        e = FabricaInimigos.criar_inimigo(tipo, x, 0, jogo.jogador, jogo.fase.entidades)
        e.y = 460 - e.altura
        jogo.fase.entidades.append(e)
    jogo.fase.entidades.extend([Projetil(540, 430, 1, 1),
                               Projetil(685, 432, -1, 1, False)])
    jogo.jogador.ataque_espada()
    capturar('02-arena')
    jogo.estado = 'pausa'
    capturar('pausa')
    jogo.estado = 'jogando'
    jogo.fim_de_jogo = True
    capturar('derrota')
    jogo.fim_de_jogo = False
    jogo.fase = Fase(3, jogo.jogador, jogo.plataformas)
    boss = jogo.fase.entidades[-1]
    boss.y = 460 - boss.altura
    capturar('03-chefe')
    boss.vida = 10
    boss.atualizar()
    capturar('04-chefe-furia')
    jogo.jogador.x, jogo.jogador.y = 450, 180
    jogo.jogador.no_chao = True
    jogo.jogador.pular()
    for _ in range(20):
        jogo.jogador.atualizar()
    capturar('salto-superior')
    jogo.jogador.y = 410
    jogo.jogador.direcao = -1
    jogo.jogador.esquivar()
    jogo.jogador.ataque_espada()
    capturar('esquiva-golpe-esquerda')
    # Folha ampliada das poses realmente usadas pelo jogo.
    tipos = [('brocolis', 'Snoop Brócolis'), ('coxinha', 'Coxinha'),
             ('batata', 'Batata'), ('pastel', 'Pastelão'), ('don', 'Don Frituras')]
    jogo.tela.fill((23, 17, 38))
    for i, (tipo, nome) in enumerate(tipos):
        x = 100 + i * 190
        texto(jogo.tela, nome, (x, 58), 18, COR_BRANCO, True)
        for linha, (tempo, direcao) in enumerate([(0, 1), (120, -1)]):
            desenhar_personagem(jogo.tela, tipo,
                pygame.Rect(x - 40, 110 + linha * 195, 80, 110), direcao, tempo=tempo)
    texto(jogo.tela, 'Formas usadas no Pygame, ampliadas para revisão.',
          (480, 495), 16, COR_TEXTO_SUAVE, True)
    pygame.image.save(jogo.tela, str(out / 'personagens.png'))
    # Executa simulação e desenho, medindo custo sem esperar pelo relógio de 60 Hz.
    jogo.reiniciar()
    inicio = time.perf_counter()
    for _ in range(360):
        jogo.atualizar()
        jogo.desenhar()
    print(f'360 quadros: {time.perf_counter() - inicio:.3f}s')
    print(f'Capturas em {out.resolve()}')
    pygame.quit()


if __name__ == '__main__':
    main()
