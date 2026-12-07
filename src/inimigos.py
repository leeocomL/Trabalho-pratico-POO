"""Classe abstrata Inimigo e suas 4 subclasses."""

from abc import ABC
import random
import pygame
from src.visual import desenhar_personagem, painel, texto
from src.config import (
    CHAO_Y,
    COR_ARQUEIRO,
    COR_BOSS,
    COR_BRANCO,
    COR_CAVALEIRO,
    COR_FURIA,
    COR_ZUMBI,
    GRAVIDADE,
    LARGURA,
)
from src.entidade import Entidade
from src.jogador import Jogador
from src.projetil import Projetil


class Inimigo(Entidade, ABC):
  """Classe base abstrata para todos os inimigos do jogo."""

  def __init__(
      self,
      x: float,
      y: float,
      largura: int,
      altura: int,
      velocidade: float,
      vida_max: int,
      dano: int,
      pontos: int,
      cor: tuple,
      alvo: Jogador,
      lista_entidades: list[Entidade],
  ):
    super().__init__(x, y, largura, altura, velocidade)
    self.vida_maxima = vida_max
    self._vida = vida_max
    self.dano = dano
    self.pontos = pontos
    self.cor = cor
    self.alvo = alvo
    self.lista_entidades = lista_entidades
    self.vel_y = 0.0
    self.no_chao = False
    self.piscar_dano = 0

  @property
  def vida(self) -> int:
    return self._vida

  @vida.setter
  def vida(self, valor: int):
    if valor < self._vida:
      self.piscar_dano = 8
    self._vida = max(0, min(valor, self.vida_maxima))
    if self._vida == 0:
      self.ativo = False

  def aplicar_gravidade_basica(self):
    if self.piscar_dano > 0:
      self.piscar_dano -= 1
    self.vel_y += GRAVIDADE
    self.y += self.vel_y
    self.no_chao = self.y + self.altura >= CHAO_Y
    if self.no_chao:
      self.y = CHAO_Y - self.altura
      self.vel_y = 0.0

  def _vel_y_para_alvo(self, origem_x: float, origem_y: float) -> float:
    dx = (self.alvo.x + self.alvo.largura / 2) - origem_x
    dy = (self.alvo.y + self.alvo.altura / 2) - origem_y
    if abs(dy) <= 25:
      return 0.0
    return max(-7.5, min(7.5, 8.5 * (dy / max(abs(dx), 80.0))))

  def desenhar_barra_vida(self, tela: pygame.Surface):
    if self.vida == self.vida_maxima:
      return
    largura = self.largura + 4
    x, y = int(self.x - 2), int(self.y - 22)
    pygame.draw.rect(tela, (13, 10, 24), (x, y, largura, 5), border_radius=2)
    pygame.draw.rect(tela, self.cor, (x, y, round(largura * self.vida / self.vida_maxima), 5), border_radius=2)

      
  def desenhar(self, tela: pygame.Surface):
    pygame.draw.rect(tela, self.cor, self.rect, border_radius=6)
    self.desenhar_barra_vida(tela)


class ZumbiSaltador(Inimigo):
  """Inimigo ágil que persegue o jogador dando saltos periódicos."""

  def __init__(
      self, x: float, y: float, alvo: Jogador, lista_entidades: list[Entidade]
  ):
    super().__init__(
        x,
        y,
        32,
        46,
        3.1,
        vida_max=2,
        dano=1,
        pontos=50,
        cor=COR_ZUMBI,
        alvo=alvo,
        lista_entidades=lista_entidades,
    )
    
    self.timer_pulo = random.randint(30, 65)

  def atualizar(self):
    direcao = 1 if self.alvo.x > self.x else -1
    self.x += self.velocidade * direcao
    self.timer_pulo -= 1
    
    if self.timer_pulo <= 0 and self.no_chao:
      self.vel_y = -11.0
      self.no_chao = False
      self.timer_pulo = random.randint(35, 70)
    self.aplicar_gravidade_basica()

  def desenhar(self, tela: pygame.Surface):
    direcao = 1 if self.alvo.x >= self.x else -1
    desenhar_personagem(tela, 'coxinha', self.rect, direcao, self.piscar_dano > 0)
    self.desenhar_barra_vida(tela)



class ArqueiroMaldito(Inimigo):
  """Inimigo à distância que mantém afastamento e dispara flechas."""

  def __init__(
      self, x: float, y: float, alvo: Jogador, lista_entidades: list[Entidade]
  ):
    super().__init__(
        x,
        y,
        30,
        48,
        1.5,
        vida_max=2,
        dano=1,
        pontos=80,
        cor=COR_ARQUEIRO,
        alvo=alvo,
        lista_entidades=lista_entidades,
    )
    self.cooldown_tiro = random.randint(35, 75)

  def atualizar(self):
    distancia_x = self.alvo.x - self.x
    direcao = 1 if distancia_x >= 0 else -1

    if abs(distancia_x) < 220:
      self.x -= self.velocidade * direcao 

    elif abs(distancia_x) > 380:
      self.x += self.velocidade * direcao
    self.x = max(20.0, min(self.x, float(LARGURA - self.largura - 20)))
    self.aplicar_gravidade_basica()

    self.cooldown_tiro -= 1
    if self.cooldown_tiro <= 0:
      vel_y = self._vel_y_para_alvo(self.x + 10, self.y + 18)
      flecha = Projetil(
          self.x + 10, self.y + 18, direcao, dano=1, do_jogador=False, vel_y=vel_y
      )
      self.lista_entidades.append(flecha)
      self.cooldown_tiro = 75  

  def desenhar(self, tela: pygame.Surface):
    direcao = 1 if self.alvo.x >= self.x else -1
    desenhar_personagem(tela, 'batata', self.rect, direcao, self.piscar_dano > 0)
    self.desenhar_barra_vida(tela)




class CavaleiroEscudeiro(Inimigo):
  """Inimigo pesado com alta resistência e dano elevado."""

  def __init__(
      self, x: float, y: float, alvo: Jogador, lista_entidades: list[Entidade]
  ):
    super().__init__(
        x,
        y,
        44,
        56,
        1.6,
        vida_max=5,
        dano=2,
        pontos=150,
        cor=COR_CAVALEIRO,
        alvo=alvo,
        lista_entidades=lista_entidades,
    )

  def atualizar(self):
    direcao = 1 if self.alvo.x > self.x else -1
    self.x += self.velocidade * direcao
    self.aplicar_gravidade_basica()
      
  def desenhar(self, tela: pygame.Surface):
    direcao = 1 if self.alvo.x >= self.x else -1
    desenhar_personagem(tela, 'pastel', self.rect, direcao, self.piscar_dano > 0)
    self.desenhar_barra_vida(tela)


class ChefeGuardiao(Inimigo):
  """Chefe da masmorra com fase de fúria e ataques variados."""

  def __init__(
      self, x: float, y: float, alvo: Jogador, lista_entidades: list[Entidade]
  ):
    super().__init__(
        x,
        y,
        72,
        88,
        2.0,
        vida_max=20,
        dano=1,
        pontos=1000,
        cor=COR_BOSS,
        alvo=alvo,
        lista_entidades=lista_entidades,
    )
    self.fase_furia = False
    self.timer_acao = 70
    self._fonte_titulo = None

  def atualizar(self):
    if self.vida <= self.vida_maxima // 2 and not self.fase_furia:
      self.fase_furia = True
      self.cor = COR_FURIA
      self.velocidade = 3.4

    direcao = 1 if self.alvo.x > self.x else -1
    self.x += self.velocidade * direcao
    self.aplicar_gravidade_basica()

    self.timer_acao -= 1
    if self.timer_acao <= 0:
      padrao = random.choice(["SALTO_ESMAGADOR", "RAJADA", "INVOCAR"])
      if padrao == "SALTO_ESMAGADOR" and self.no_chao:
        self.vel_y = -14.5
        self.no_chao = False
      elif padrao == "RAJADA":
        self.lista_entidades.append(
            Projetil(self.x, self.y + 30, -1, 1, do_jogador=False, estilo="oleo")
        )
        self.lista_entidades.append(
            Projetil(
                self.x + self.largura, self.y + 30, 1, 1, do_jogador=False, estilo="oleo"
            )
        )
        vel_y = self._vel_y_para_alvo(self.x + self.largura / 2, self.y + 20)
        if vel_y < 0:
          self.lista_entidades.append(
              Projetil(
                  self.x + self.largura / 2,
                  self.y + 20,
                  direcao,
                  1,
                  do_jogador=False,
                  estilo="oleo",
                  vel_y=vel_y,
              )
          )
      elif padrao == "INVOCAR" and self.fase_furia:
        from src.fabrica import FabricaInimigos

        servos = [
            e for e in self.lista_entidades
            if isinstance(e, ZumbiSaltador) and e.ativo
        ]
        if len(servos) < 3:
          servo = FabricaInimigos.criar_inimigo(
              "zumbi", self.x, self.y - 20, self.alvo, self.lista_entidades
          )
          self.lista_entidades.append(servo)
      self.timer_acao = 45 if self.fase_furia else 70

  def desenhar(self, tela: pygame.Surface):
    direcao = 1 if self.alvo.x >= self.x else -1
    desenhar_personagem(tela, 'don', self.rect, direcao,
                        self.piscar_dano > 0, self.fase_furia)
    # Faixa no piso: não disputa espaço com vida, munição ou plataformas.
    titulo = ('DON FRITURAS (ÓLEO FERVENDO!)' if self.fase_furia
              else 'CHEFE: DON FRITURAS')
    painel(tela, (277, 469, 406, 43), (100, 51, 74), (23, 17, 38), 8)
    texto(tela, titulo, (480, 481), 13, COR_BRANCO, True)
    pygame.draw.rect(tela, (61, 35, 57), (296, 496, 368, 6), border_radius=3)
    pygame.draw.rect(tela, self.cor,
                     (296, 496, round(368 * self.vida / self.vida_maxima), 6),
                     border_radius=3)
