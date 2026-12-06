"""Classe Projetil para disparos do jogador e de inimigos."""

import pygame
from src.config import COR_FLECHA_INIMIGA, COR_FLECHA_JOGADOR, LARGURA
from src.entidade import Entidade


class Projetil(Entidade):
  """Projétil que se move horizontalmente causando dano ao atingir alvos."""

  def __init__(
      self,
      x: float,
      y: float,
      direcao_x: int,
      dano: int,
      do_jogador: bool = True,
  ):
    velocidade = 11.0 if do_jogador else 8.5
    super().__init__(x, y, largura=18, altura=8, velocidade=velocidade)
    self.direcao_x = 1 if direcao_x >= 0 else -1
    self.dano = dano
    self.do_jogador = do_jogador

  def atualizar(self):
    self.x += self.velocidade * self.direcao_x
    if self.x < -50 or self.x > LARGURA + 50:
      self.ativo = False

  def desenhar(self, tela: pygame.Surface):
    rect = self.rect
    if self.do_jogador:
      # Semente/florete do Snoop Brócolis com rastro verde e ponta brilhante
      rastro_x = rect.left - 5 if self.direcao_x == 1 else rect.right - 3
      pygame.draw.ellipse(tela, (50, 210, 100), (rastro_x, rect.top + 1, 8, rect.height - 2))
      pygame.draw.ellipse(tela, COR_FLECHA_JOGADOR, rect)
      ponta_x = rect.right - 3 if self.direcao_x == 1 else rect.left + 3
      pygame.draw.circle(tela, (240, 255, 255), (ponta_x, rect.centery), 3)
    else:
      # Palito de batata frita / óleo quente dos inimigos
      pygame.draw.rect(tela, COR_FLECHA_INIMIGA, rect, border_radius=3)
      pygame.draw.rect(tela, (190, 110, 20), rect, 2, border_radius=3)
