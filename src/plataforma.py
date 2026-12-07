"""Classe Plataforma para o cenário do jogo."""

from src.entidade import Entidade

from src.config import COR_BORDA_CHAO, COR_CHAO, COR_CONTORNO, COR_MAGENTA

import pygame as py

class Plataforma(Entidade):
  """Entidade estática que serve de apoio para o jogador."""

  def __init__(self, x: float, y: float, largura: int, altura: int = 18):
    """Cria uma plataforma parada, com altura padrão de 18 pixels."""
    super().__init__(x = x ,y = y , largura = largura, altura = altura ,velocidade = 0)


  def atualizar(self):
    pass


  def desenhar(self, tela: py.Surface):
    r = self.rect
    py.draw.rect(tela, COR_CONTORNO, r.move(0, 4), border_radius=5)
    py.draw.rect(tela, COR_CHAO, r, border_radius=5)
    py.draw.rect(tela, (68, 46, 89), r, 1, border_radius=5)
    py.draw.line(tela, COR_BORDA_CHAO, (r.left + 3, r.top), (r.right - 3, r.top), 3)
    for x in range(r.left + 14, r.right - 8, 23):
      py.draw.rect(tela, COR_MAGENTA, (x, r.bottom - 6, 8, 2), border_radius=1)
