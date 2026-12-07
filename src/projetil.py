"""Classe Projetil para disparos do jogador e de inimigos."""

import math
import pygame
from src.config import ALTURA, COR_FLECHA_INIMIGA, COR_VERDE, LARGURA
from src.entidade import Entidade


class Projetil(Entidade):
  """Projétil que se move causando dano ao atingir alvos."""

  _FRAMES_DESPRENDIMENTO = 12

  def __init__(
      self,
      x: float,
      y: float,
      direcao_x: int,
      dano: int,
      do_jogador: bool = True,
      estilo: str | None = None,
      vel_y: float = 0.0,
  ):
    velocidade = 11.0 if do_jogador else 8.5
    super().__init__(x, y, largura=18, altura=8, velocidade=velocidade)
    self.direcao_x = 1 if direcao_x >= 0 else -1
    self.dano = dano
    self.do_jogador = do_jogador
    self.vel_y = float(vel_y)
    if estilo is not None:
      self.estilo = estilo
    elif do_jogador:
      self.estilo = "brocolis"
    else:
      self.estilo = "batata"
    self._idade = 0

  def atualizar(self):
    self._idade += 1
    fator = 1.0
    # Bolha de óleo começa devagar enquanto se desprende do corpo e depois acelera
    if self.estilo == "oleo" and self._idade < self._FRAMES_DESPRENDIMENTO:
      progresso = self._idade / self._FRAMES_DESPRENDIMENTO
      fator = 0.18 + 0.42 * progresso

    self.x += self.velocidade * fator * self.direcao_x
    self.y += self.vel_y * fator
    if (
        self.x < -50
        or self.x > LARGURA + 50
        or self.y < -50
        or self.y > ALTURA + 50
    ):
      self.ativo = False

  def desenhar(self, tela: pygame.Surface):
    rect = self.rect
    if self.estilo == "brocolis":
      self._desenhar_brocolis(tela, rect)
    elif self.estilo == "oleo":
      self._desenhar_oleo(tela, rect)
    else:
      self._desenhar_batata(tela, rect)

  def _desenhar_brocolis(self, tela: pygame.Surface, rect: pygame.Rect):
    """Mini-Brócolis: contorno escuro, talo sombreado, copa cheia e rastro verde."""
    d = self.direcao_x
    cy = rect.centery
    osc = int(round(math.sin(self._idade * 0.45)))

    # Rastro translúcido atrás do mini-brócolis
    camada = pygame.Surface((46, 28), pygame.SRCALPHA)
    ox, oy = rect.centerx - 23, cy - 14
    cx, my = 23, 14
    for i, (dx_off, raio, alpha) in enumerate(
        ((12, 4, 95), (17, 3, 60), (21, 2, 35))
    ):
      py_off = int(math.sin(self._idade * 0.5 + i * 1.4) * 2)
      pygame.draw.circle(
          camada, (80, 245, 130, alpha), (cx - dx_off * d, my + py_off), raio
      )
    tela.blit(camada, (ox, oy))

    # Talo verde-claro com contorno escuro e sombra
    talo_x = rect.left - 1 if d == 1 else rect.right - 9
    talo_rect = pygame.Rect(talo_x, cy - 3 + osc, 10, 6)
    pygame.draw.rect(
        tela, (25, 65, 35), talo_rect.inflate(2, 2), border_radius=3
    )
    pygame.draw.rect(tela, (155, 230, 120), talo_rect, border_radius=2)
    pygame.draw.rect(
        tela,
        (105, 185, 85),
        (talo_rect.left + 1, talo_rect.centery, talo_rect.width - 2, 2),
        border_radius=1,
    )

    # Copa de floretes em camadas (contorno -> base -> verde vivo -> brilho)
    copa_x = rect.right - 5 if d == 1 else rect.left + 5
    floretes = (
        (copa_x - 1 * d, cy - 4 + osc, 5),
        (copa_x - 1 * d, cy + 4 + osc, 5),
        (copa_x + 3 * d, cy - 2 + osc, 5),
        (copa_x + 3 * d, cy + 2 + osc, 5),
        (copa_x + 5 * d, cy + osc, 4),
    )
    for fx, fy, r in floretes:
      pygame.draw.circle(tela, (15, 55, 28), (fx, fy), r + 1)
    for fx, fy, r in floretes:
      pygame.draw.circle(tela, (32, 165, 72), (fx, fy), r)
    pygame.draw.circle(tela, COR_VERDE, (copa_x + 1 * d, cy - 3 + osc), 3)
    pygame.draw.circle(tela, COR_VERDE, (copa_x + 4 * d, cy + osc), 3)
    pygame.draw.circle(tela, (40, 195, 90), (copa_x + 1 * d, cy + 2 + osc), 3)
    pygame.draw.circle(
        tela, (190, 255, 175), (copa_x + 4 * d, cy - 1 + osc), 2
    )

  def _desenhar_batata(self, tela: pygame.Surface, rect: pygame.Rect):
    """Palito de Batata Frita 3D crocante com pontas tostadas, sal e vapor."""
    d = self.direcao_x
    cy = rect.centery

    # Rastro suave de calor/vapor atrás
    camada = pygame.Surface((46, 26), pygame.SRCALPHA)
    ox, oy = rect.centerx - 23, cy - 13
    cx, my = 23, 13
    for i, (dx_off, alpha) in enumerate(((12, 75), (17, 45), (21, 25))):
      wy = int(math.sin(self._idade * 0.45 + i * 1.5) * 2)
      pygame.draw.circle(
          camada, (255, 220, 130, alpha), (cx - dx_off * d, my + wy), 3 - i // 2
      )
    tela.blit(camada, (ox, oy))

    # Corpo esguio estilo palito (22x7) com contorno crocante e relevo 3D
    corpo = pygame.Rect(rect.centerx - 11, cy - 3, 22, 7)
    pygame.draw.rect(tela, (115, 58, 12), corpo.inflate(2, 2), border_radius=3)
    pygame.draw.rect(tela, COR_FLECHA_INIMIGA, corpo, border_radius=2)
    pygame.draw.rect(
        tela,
        (255, 244, 145),
        (corpo.left + 2, corpo.top + 1, corpo.width - 4, 2),
        border_radius=1,
    )
    pygame.draw.rect(
        tela,
        (205, 128, 22),
        (corpo.left + 1, corpo.bottom - 2, corpo.width - 2, 2),
        border_radius=1,
    )
    # Pontas tostadas e cristais de sal
    pygame.draw.rect(
        tela,
        (180, 90, 16),
        (corpo.left, corpo.top + 1, 3, corpo.height - 2),
        border_radius=1,
    )
    pygame.draw.rect(
        tela,
        (180, 90, 16),
        (corpo.right - 3, corpo.top + 1, 3, corpo.height - 2),
        border_radius=1,
    )
    for sx, sy in (
        (corpo.left + 5, corpo.top + 1),
        (corpo.centerx, corpo.bottom - 3),
        (corpo.right - 6, corpo.top + 2),
    ):
      pygame.draw.rect(tela, (255, 255, 255), (sx, sy, 2, 2))

  def _desenhar_oleo(self, tela: pygame.Surface, rect: pygame.Rect):
    """Bolha de Óleo Quente: efeito glass translúcido com desprendimento elástico."""
    d = self.direcao_x
    cy = rect.centery
    desprendendo = self._idade < self._FRAMES_DESPRENDIMENTO
    progresso = min(1.0, self._idade / self._FRAMES_DESPRENDIMENTO)

    surf_w, surf_h = 84, 42
    camada = pygame.Surface((surf_w, surf_h), pygame.SRCALPHA)
    ox = rect.centerx - surf_w // 2
    oy = cy - surf_h // 2
    cx = surf_w // 2
    my = surf_h // 2

    if desprendendo:
      # Fase 1: esticando com filamento translúcido até se desprender do corpo
      raio_base = 5 + 4 * progresso
      esticar_x = int(raio_base * (1.0 + 0.55 * math.sin(progresso * math.pi)))
      achatar_y = int(raio_base * (1.0 - 0.18 * math.sin(progresso * math.pi)))

      comp_fio = int(6 + 16 * progresso)
      ponta_tras = cx - comp_fio * d
      espessura_fio = max(1, int(5 * (1.0 - progresso * 0.82)))

      r_base = max(2, int(5 * (1.0 - progresso * 0.65)))
      pygame.draw.circle(camada, (255, 155, 30, 110), (ponta_tras, my), r_base)
      pygame.draw.circle(
          camada, (255, 225, 130, 150), (ponta_tras, my), r_base, 1
      )

      pts = (
          (ponta_tras, my - max(1, espessura_fio)),
          (cx - int(esticar_x * 0.5) * d, my - max(1, espessura_fio // 2)),
          (cx, my - max(2, achatar_y - 2)),
          (cx, my + max(2, achatar_y - 2)),
          (cx - int(esticar_x * 0.5) * d, my + max(1, espessura_fio // 2)),
          (ponta_tras, my + max(1, espessura_fio)),
      )
      alpha_fio = int(145 * (1.0 - progresso * 0.35))
      pygame.draw.polygon(camada, (255, 175, 45, alpha_fio), pts)
      pygame.draw.line(
          camada,
          (255, 240, 180, int(130 * (1.0 - progresso * 0.5))),
          (ponta_tras, my - 1),
          (cx - 2 * d, my - 1),
          1,
      )
      rx, ry = esticar_x, achatar_y
    else:
      # Fase 2: livre no ar com vibração gelatinosa e bolhinhas glass de rastro
      wobble = math.sin((self._idade - self._FRAMES_DESPRENDIMENTO) * 0.55)
      rx = int(round(10 + wobble * 1.4))
      ry = int(round(9 - wobble * 1.2))

      for i, (dist, r_mini, alpha_m) in enumerate(
          ((15, 4, 130), (23, 3, 95), (30, 2, 65))
      ):
        by = my + int(math.sin(self._idade * 0.4 + i * 2.1) * 3)
        bx = cx - dist * d
        pygame.draw.circle(
            camada, (255, 165, 35, alpha_m // 2), (bx, by), r_mini
        )
        pygame.draw.circle(
            camada, (255, 220, 120, alpha_m), (bx, by), r_mini, 1
        )
        if r_mini >= 3:
          pygame.draw.circle(
              camada, (255, 255, 245, alpha_m), (bx - 1, by - 1), 1
          )

    # Halo quente + corpo glass translúcido + refração interna
    halo_rect = pygame.Rect(
        cx - rx - 3, my - ry - 3, (rx + 3) * 2, (ry + 3) * 2
    )
    pygame.draw.ellipse(camada, (255, 115, 10, 62), halo_rect)

    bolha_rect = pygame.Rect(cx - rx, my - ry, rx * 2, ry * 2)
    pygame.draw.ellipse(camada, (255, 145, 20, 115), bolha_rect)

    inner_rect = pygame.Rect(
        cx - max(2, rx - 3) + d,
        my - max(2, ry - 3) + 1,
        max(4, (rx - 3) * 2),
        max(4, (ry - 3) * 2),
    )
    pygame.draw.ellipse(camada, (255, 215, 70, 95), inner_rect)

    # Borda luminosa glass e reflexo especular branco
    pygame.draw.ellipse(camada, (255, 145, 20, 230), bolha_rect, 2)
    pygame.draw.ellipse(
        camada, (255, 245, 185, 215), bolha_rect.inflate(-2, -2), 1
    )

    arco_rect = pygame.Rect(
        bolha_rect.left + 3,
        bolha_rect.top + 2,
        max(4, bolha_rect.width - 7),
        max(4, bolha_rect.height - 6),
    )
    pygame.draw.arc(
        camada,
        (255, 255, 255, 235),
        arco_rect,
        math.radians(100),
        math.radians(175),
        2,
    )
    pygame.draw.circle(
        camada,
        (255, 255, 255, 230),
        (
            bolha_rect.left + int(bolha_rect.width * 0.32),
            bolha_rect.top + int(bolha_rect.height * 0.28),
        ),
        2 if rx >= 8 else 1,
    )
    pygame.draw.arc(
        camada,
        (255, 230, 120, 180),
        arco_rect.move(1, 2),
        math.radians(290),
        math.radians(350),
        1,
    )

    tela.blit(camada, (ox, oy))
