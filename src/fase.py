"""Classe Fase responsável pelas ondas de inimigos e entidades ativas."""

import random
from src.config import LARGURA
from src.entidade import Entidade
from src.fabrica import FabricaInimigos
from src.jogador import Jogador
from src.plataforma import Plataforma


class Fase:
  """Gerencia uma onda do jogo e a lista polimórfica de entidades."""

  def __init__(
      self,
      numero_onda: int,
      jogador: Jogador,
      plataformas: list[Plataforma],
      dificuldade: str = "normal",
  ):
    self.numero_onda = numero_onda
    self.jogador = jogador
    self.dificuldade = dificuldade
    self.entidades: list[Entidade] = list(plataformas) + [jogador]
    self.gerar_onda()

  def gerar_onda(self):
    ciclo = (self.numero_onda - 1) // 3
    etapa = ((self.numero_onda - 1) % 3) + 1
    if etapa < 3:
      tipos_disponiveis = ["zumbi", "arqueiro", "cavaleiro"]
      quantidade = (
          3 + etapa + ciclo if self.dificuldade == "dificil" else 2 + etapa + ciclo
      )
      for _ in range(quantidade):
        tipo = random.choice(tipos_disponiveis)
        pos_x = random.choice(
            [random.randint(40, 220), random.randint(700, 900)]
        )
        inimigo = FabricaInimigos.criar_inimigo(
            tipo, pos_x, 120, self.jogador, self.entidades
        )
        if self.dificuldade == "dificil":
          bonus_vida = etapa + 2 * ciclo
          inimigo.vida_maxima += bonus_vida
          inimigo._vida = inimigo.vida_maxima
          bonus_vel = (0.3 if etapa == 2 else 0.0) + 0.45 * ciclo
          if bonus_vel > 0:
            inimigo.velocidade += bonus_vel
          if ciclo >= 2 and tipo == "cavaleiro":
            inimigo.dano = 3
        elif self.dificuldade == "facil":
          if ciclo > 0:
            inimigo.vida_maxima += ciclo
            inimigo._vida = inimigo.vida_maxima
            inimigo.velocidade += 0.2 * ciclo
          inimigo.velocidade *= 0.85
          inimigo.dano = 1
        else:
          bonus_vida = (1 if etapa == 2 else 0) + 2 * ciclo
          if bonus_vida > 0:
            inimigo.vida_maxima += bonus_vida
            inimigo._vida = inimigo.vida_maxima
          if ciclo > 0:
            inimigo.velocidade += 0.3 * ciclo
        self.entidades.append(inimigo)
    else:
      boss = FabricaInimigos.criar_inimigo(
          "boss", LARGURA - 180, 100, self.jogador, self.entidades
      )
      if self.dificuldade == "facil":
        boss.vida_maxima = 16 + 10 * ciclo
        boss._vida = boss.vida_maxima
        boss.velocidade = max(1.5, boss.velocidade * 0.85 + 0.2 * ciclo)
        boss.dano = 1
      elif self.dificuldade == "dificil":
        if ciclo > 0:
          boss.vida_maxima += 14 * ciclo
          boss._vida = boss.vida_maxima
          boss.velocidade += 0.4 * ciclo
          boss.dano += 1
        boss.timer_acao = 55
      else:
        if ciclo > 0:
          boss.vida_maxima += 12 * ciclo
          boss._vida = boss.vida_maxima
          boss.velocidade += 0.3 * ciclo
          boss.dano += 1
      self.entidades.append(boss)
