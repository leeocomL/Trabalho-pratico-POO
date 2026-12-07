"""Loop, combate e apresentação de Balada Salada: A dança."""

import pygame
from src.arma import Arma
from src.config import (
    ALTURA, LARGURA, FPS, COR_BRANCO, COR_JOGADOR, COR_BORDA_CHAO,
    COR_MAGENTA, COR_VERMELHO, COR_ZUMBI, COR_TEXTO_SUAVE,
)
from src.entidade import UtilitarioColisao
from src.fase import Fase
from src.inimigos import Inimigo
from src.jogador import Jogador
from src.placar import Placar
from src.plataforma import Plataforma
from src.projetil import Projetil
from src.visual import (
    CenarioBalada, desenhar_personagem, fonte, marca, painel, texto, vida_icon,
)


class Jogo:
  """Compõe jogador, fase e placar; telas de apresentação pausam a simulação."""

  ITENS_MENU = ('Entrar na pista', 'Como jogar', 'Ajustes', 'Sair')
  BOTAO_INFINITO = pygame.Rect(225, 266, 510, 44)
  DIFICULDADES = (
      ('facil', 'Fácil', 'Salada Light — ritmo tranquilo'),
      ('normal', 'Normal', 'Pista Quente — equilíbrio ideal'),
      ('dificil', 'Difícil', 'Fritura Extrema — inimigos no talo!'),
  )

  def __init__(self):
    pygame.init()
    # Fontes SDL antigas deixam de ser válidas depois de pygame.quit().
    fonte.cache_clear()
    self.tela = pygame.display.set_mode((LARGURA, ALTURA))
    pygame.display.set_caption('Balada Salada: A dança')
    self.fonte_titulo = fonte(34)
    self.fonte_hud = fonte(18)
    self.fonte_pequena = fonte(14)
    self.cenario = CenarioBalada()
    self.movimento_reduzido = False
    self.selecao = 0
    self.dificuldade = 'normal'
    self.rodando = True
    self.estado = 'menu'
    self.reiniciar()

  def reiniciar(self):
    self.plataformas = [Plataforma(140, 340, 210), Plataforma(610, 340, 210),
                        Plataforma(370, 230, 220)]
    self.arma = Arma(capacidade_maxima=12, dano=1)
    self.arma.configurar_dificuldade(self.dificuldade)
    self.jogador = Jogador(x=450, y=380, arma=self.arma, plataformas=self.plataformas)
    self.placar = Placar('Snoop Brócolis')
    self.fase = Fase(1, self.jogador, self.plataformas, dificuldade=self.dificuldade)
    self.fim_de_jogo = False
    self.vitoria = False
    self.modo_infinito = False
    self.vitoria_onda_timer = 0
    self.aviso_booster_titulo = ''
    self.aviso_booster_desc = ''
    self.aviso_booster_timer = 0

  def _continuar_modo_infinito(self):
    self.vitoria = False
    self.fim_de_jogo = False
    self.modo_infinito = True
    nova_onda = self.fase.numero_onda + 1
    self.jogador.vida = self.jogador.vida_maxima
    self.arma.municao = self.arma.capacidade_maxima
    ciclo = (nova_onda - 1) // 3 + 1
    self.aviso_booster_titulo = f'MODO INFINITO — CICLO {ciclo}!'
    self.aviso_booster_desc = 'Ondas mais difíceis: inimigos mais fortes e mais rápidos!'
    self.aviso_booster_timer = 150
    self.fase = Fase(nova_onda, self.jogador, self.plataformas, dificuldade=self.dificuldade)

  def verificar_colisoes(self):
    projeteis = [e for e in self.fase.entidades if isinstance(e, Projetil) and e.ativo]
    inimigos = [e for e in self.fase.entidades if isinstance(e, Inimigo) and e.ativo]
    for proj in projeteis:
      if proj.do_jogador:
        for ini in inimigos:
          if UtilitarioColisao.verificar_colisao(proj, ini):
            ini.vida -= proj.dano
            proj.ativo = False
            if not ini.ativo:
              self.placar.pontuacao += ini.pontos
              self.placar.celulas += 1
              self.arma.municao += 2
            break
      elif UtilitarioColisao.verificar_colisao(proj, self.jogador):
        if self.jogador.invencivel_timer == 0:
          self.jogador.vida -= proj.dano
        proj.ativo = False
    for ini in inimigos:
      if UtilitarioColisao.verificar_colisao(ini, self.jogador):
        if self.jogador.invencivel_timer == 0:
          self.jogador.vida -= ini.dano
    if self.jogador.vida <= 0:
      self.fim_de_jogo = True

  def _retangulos_menu(self):
    return [pygame.Rect(64, 278 + i * 47, 318, 39) for i in range(4)]

  def _retangulos_dificuldade(self):
    return [pygame.Rect(482 + i * 139, 108, 130, 34) for i in range(3)]

  def _selecionar_menu(self):
    if self.selecao == 0:
      self.reiniciar()
      self.estado = 'jogando'
    elif self.selecao == 1:
      self.estado = 'ajuda'
    elif self.selecao == 2:
      self.estado = 'ajustes'
    else:
      self.rodando = False

  def processar_evento(self, evento):
    if evento.type == pygame.QUIT:
      self.rodando = False
      return
    if (evento.type == pygame.WINDOWFOCUSLOST and self.estado == 'jogando'
        and not self.fim_de_jogo):
      self.estado = 'pausa'
      return
    if self.estado == 'menu' and evento.type == pygame.MOUSEMOTION:
      for i, r in enumerate(self._retangulos_menu()):
        if r.collidepoint(evento.pos):
          self.selecao = i
      return
    if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
      if self.estado == 'menu':
        for i, r in enumerate(self._retangulos_menu()):
          if r.collidepoint(evento.pos):
            self.selecao = i
            self._selecionar_menu()
            break
        else:
          for (chave, _, _), r in zip(self.DIFICULDADES, self._retangulos_dificuldade()):
            if r.collidepoint(evento.pos):
              self.dificuldade = chave
              break
      elif self.estado == 'ajustes' and pygame.Rect(241, 250, 478, 58).collidepoint(evento.pos):
        self.movimento_reduzido = not self.movimento_reduzido
      elif self.estado in ('ajuda', 'ajustes') and pygame.Rect(380, 432, 200, 40).collidepoint(evento.pos):
        self.estado = 'menu'
      elif self.estado == 'jogando' and self.vitoria and self.BOTAO_INFINITO.collidepoint(evento.pos):
        self._continuar_modo_infinito()
      return
    if evento.type != pygame.KEYDOWN:
      return
    tecla = evento.key
    if self.estado == 'menu':
      if tecla in (pygame.K_DOWN, pygame.K_s):
        self.selecao = (self.selecao + 1) % 4
      elif tecla in (pygame.K_UP, pygame.K_w):
        self.selecao = (self.selecao - 1) % 4
      elif tecla in (pygame.K_LEFT, pygame.K_a):
        chaves = [d[0] for d in self.DIFICULDADES]
        self.dificuldade = chaves[(chaves.index(self.dificuldade) - 1) % len(chaves)]
      elif tecla in (pygame.K_RIGHT, pygame.K_d):
        chaves = [d[0] for d in self.DIFICULDADES]
        self.dificuldade = chaves[(chaves.index(self.dificuldade) + 1) % len(chaves)]
      elif tecla in (pygame.K_RETURN, pygame.K_SPACE):
        self._selecionar_menu()
      elif tecla == pygame.K_ESCAPE:
        self.rodando = False
      return
    if self.estado in ('ajuda', 'ajustes'):
      if tecla in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
        self.estado = 'menu'
      elif self.estado == 'ajustes' and tecla in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_LEFT, pygame.K_RIGHT):
        self.movimento_reduzido = not self.movimento_reduzido
      return
    if self.estado == 'pausa':
      if tecla in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_p):
        self.estado = 'jogando'
      elif tecla == pygame.K_m:
        self.estado = 'menu'
      return
    if self.fim_de_jogo:
      if self.vitoria and tecla in (pygame.K_RETURN, pygame.K_c):
        self._continuar_modo_infinito()
      elif tecla == pygame.K_r:
        self.reiniciar()
        self.estado = 'jogando'
      elif tecla in (pygame.K_ESCAPE, pygame.K_m):
        self.estado = 'menu'
      return
    if tecla in (pygame.K_ESCAPE, pygame.K_p):
      self.estado = 'pausa'
    elif tecla in (pygame.K_w, pygame.K_UP, pygame.K_SPACE):
      self.jogador.pular()
    elif tecla == pygame.K_j:
      tiro = self.arma.disparar(self.jogador.x + 10, self.jogador.y + 20,
                               self.jogador.direcao)
      if tiro:
        self.fase.entidades.append(tiro)
    elif tecla == pygame.K_k:
      hitbox = self.jogador.ataque_espada()
      for e in self.fase.entidades:
        if isinstance(e, Inimigo) and e.ativo and hitbox.colliderect(e.rect):
          e.vida -= 1
          self.arma.municao += 1
          if not e.ativo:
            self.placar.pontuacao += e.pontos
            self.placar.celulas += 1
    elif tecla == pygame.K_l:
      self.jogador.esquivar()

  def atualizar(self):
    if self.estado != 'jogando' or self.fim_de_jogo:
      return
    if self.aviso_booster_timer > 0:
      self.aviso_booster_timer -= 1
    # Contrato de POO: despacho polimórfico, sem testar tipos neste laço.
    for e in self.fase.entidades:
      e.atualizar()
    self.verificar_colisoes()
    # Inimigos guardam referência à lista para disparar e invocar aliados.
    self.fase.entidades[:] = [e for e in self.fase.entidades if e.ativo]
    inimigos_vivos = [e for e in self.fase.entidades if isinstance(e, Inimigo)]
    if len(inimigos_vivos) == 0:
      self.vitoria_onda_timer += 1
      if self.vitoria_onda_timer > 60:
        self.vitoria_onda_timer = 0
        if self.fase.numero_onda == 3 and not self.modo_infinito:
          self.vitoria = True
          self.fim_de_jogo = True
          return
        if self.fase.numero_onda % 3 == 0:
          self._continuar_modo_infinito()
          return
        nova_onda = self.fase.numero_onda + 1
        etapa = ((nova_onda - 1) % 3) + 1
        if etapa == 3:
          self.jogador.vida = self.jogador.vida_maxima
        else:
          self.jogador.vida += 1
        if nova_onda in (2, 3):
          booster = self.arma.aplicar_booster(nova_onda)
          if booster:
            self.aviso_booster_titulo, self.aviso_booster_desc = booster
            self.aviso_booster_timer = 150
        self.arma.municao = self.arma.capacidade_maxima
        self.fase = Fase(nova_onda, self.jogador, self.plataformas, dificuldade=self.dificuldade)

  def _desenhar_menu(self):
    s = self.tela
    painel(s, (42, 52, 367, 435), (66, 48, 87), (23, 17, 38), 20)
    texto(s, 'SNOOP BRÓCOLIS CONTRA A FRITURA', (64, 73), 12, COR_BORDA_CHAO)
    marca(s, (64, 111), 62)
    texto(s, 'A pista vai ferver.', (67, 234), 20, COR_TEXTO_SUAVE)
    for i, (nome, r) in enumerate(zip(self.ITENS_MENU, self._retangulos_menu())):
      ativo = i == self.selecao
      painel(s, r, COR_JOGADOR if ativo else (55, 42, 73),
             COR_JOGADOR if ativo else (30, 23, 45), 8)
      texto(s, f'{i + 1:02}', (r.x + 13, r.y + 11), 13,
            (33, 56, 23) if ativo else COR_TEXTO_SUAVE)
      texto(s, nome, (r.x + 46, r.y + 8), 20,
            (23, 28, 21) if ativo else COR_BRANCO)
      if ativo:
        texto(s, '>', (r.right - 25, r.y + 9), 18, (23, 28, 21))
    painel(s, (466, 68, 440, 108), (66, 48, 87), (23, 17, 38), 14)
    texto(s, 'DIFICULDADE   (← / → ou clique)', (686, 88), 12, COR_BORDA_CHAO, True)
    cores_dif = {'facil': COR_JOGADOR, 'normal': COR_ZUMBI, 'dificil': COR_VERMELHO}
    desc_ativa = ''
    for (chave, rotulo, desc), r in zip(self.DIFICULDADES, self._retangulos_dificuldade()):
      selecionada = chave == self.dificuldade
      cor_dif = cores_dif[chave]
      painel(s, r, cor_dif if selecionada else (55, 42, 73),
             cor_dif if selecionada else (30, 23, 45), 8)
      texto(s, rotulo, r.center, 15, (23, 28, 21) if selecionada else COR_BRANCO, True)
      if selecionada:
        desc_ativa = desc
    texto(s, desc_ativa, (686, 158), 12, COR_TEXTO_SUAVE, True)
    t = 0 if self.movimento_reduzido else pygame.time.get_ticks()
    desenhar_personagem(s, 'brocolis', pygame.Rect(543, 280, 139, 160), tempo=t)
    desenhar_personagem(s, 'coxinha', pygame.Rect(746, 324, 79, 105), -1, tempo=t)
    desenhar_personagem(s, 'batata', pygame.Rect(833, 312, 63, 110), -1, tempo=t)
    texto(s, 'COMIDA NA PISTA.', (686, 216), 21, COR_BRANCO, True)
    texto(s, 'CONFUSÃO NO CARDÁPIO.', (686, 244), 15, COR_MAGENTA, True)
    texto(s, 'A DANÇA', (686, 481), 14, COR_TEXTO_SUAVE, True)
    texto(s, 'Setas para escolher     Enter para entrar     Mouse para clicar',
          (480, 520), 12, COR_TEXTO_SUAVE, True)

  def _desenhar_pagina(self):
    s = self.tela
    painel(s, (166, 64, 628, 423), (78, 55, 101), (23, 17, 38), 20)
    texto(s, 'BALADA SALADA', (480, 99), 14, COR_JOGADOR, True)
    if self.estado == 'ajuda':
      texto(s, 'Domine a pista', (480, 143), 34, COR_BRANCO, True)
      controles = [('A / D ou setas', 'Mover'), ('W / Espaço / seta para cima', 'Pular'),
                   ('J', 'Disparar sementes'), ('K', 'Golpear e recuperar munição'),
                   ('L', 'Esquivar'), ('Esc / P', 'Pausar')]
      for i, (tecla, acao) in enumerate(controles):
        y = 190 + i * 31
        texto(s, tecla, (198, y), 14, COR_BORDA_CHAO)
        texto(s, acao, (468, y), 14, COR_BRANCO)
      texto(s, 'Derrube a Turma da Fritura. A terceira onda traz Don Frituras.',
            (480, 393), 13, COR_TEXTO_SUAVE, True)
    else:
      texto(s, 'Do seu jeito', (480, 152), 34, COR_BRANCO, True)
      texto(s, 'Movimento reduzido', (480, 216), 20, COR_BRANCO, True)
      painel(s, (241, 250, 478, 58), COR_BORDA_CHAO, (31, 32, 48), 10)
      texto(s, 'ATIVADO' if self.movimento_reduzido else 'DESATIVADO',
            (480, 279), 22, COR_JOGADOR, True)
      texto(s, 'Desliga os reflexos em movimento e a animação do menu.',
            (480, 338), 14, COR_TEXTO_SUAVE, True)
      texto(s, 'Enter, setas laterais ou clique para alternar.',
            (480, 369), 14, COR_TEXTO_SUAVE, True)
    painel(s, (380, 432, 200, 36), (80, 59, 105), (36, 27, 54), 8)
    texto(s, 'Esc   Voltar', (480, 450), 16, COR_BRANCO, True)

  def _desenhar_hud(self):
    s = self.tela
    # A faixa abaixo do chão fica fora de qualquer trajetória de salto.
    painel(s, (16, 469, 245, 47), raio=8)
    texto(s, self.placar.nome_jogador, (29, 475), 13, COR_JOGADOR)
    for i in range(self.jogador.vida_maxima):
      vida_icon(s, (30 + i * 23, 494), i < self.jogador.vida)
    texto(s, f'{self.jogador.vida}/{self.jogador.vida_maxima}', (213, 495), 14)
    painel(s, (699, 469, 245, 47), raio=8)
    texto(s, f'ONDA {self.fase.numero_onda:02}', (712, 477), 13, COR_ZUMBI)
    texto(s, f'{self.placar.pontuacao:05} PTS', (830, 477), 13, COR_BRANCO)
    texto(s, f'SEMENTES   {self.arma.municao:02}/{self.arma.capacidade_maxima}',
          (712, 497), 12, COR_BORDA_CHAO)
    texto(s, 'A/D mover    Espaço pular    J sementes    K golpe    L esquiva    Esc pausa',
          (480, 526), 12, COR_TEXTO_SUAVE, True)

  def _desenhar_overlay(self):
    s = self.tela
    overlay = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
    overlay.fill((13, 10, 24, 205))
    s.blit(overlay, (0, 0))
    if self.vitoria:
      painel(s, (170, 120, 620, 290), COR_JOGADOR, (29, 22, 45), 20)
      texto(s, 'PISTA SALVA — VOCÊ VENCEU!', (480, 152), 13, COR_JOGADOR, True)
      texto(s, 'Don Frituras derrotado!', (480, 194), 32, COR_BRANCO, True)
      texto(s, f'{self.placar.pontuacao} pontos   /   {self.placar.celulas} frituras vencidas',
            (480, 234), 15, COR_TEXTO_SUAVE, True)
      painel(s, self.BOTAO_INFINITO, COR_MAGENTA, (48, 24, 62), 10)
      texto(s, 'Enter   Recomeçar ciclo mais difícil (Modo Infinito)', (480, 288), 15, COR_BRANCO, True)
      texto(s, 'R   Jogar do zero     |     Esc   Voltar ao menu', (480, 342), 14, COR_JOGADOR, True)
      prox_ciclo = (self.fase.numero_onda // 3) + 1
      texto(s, f'Próximo desafio: Ciclo {prox_ciclo} (Onda {self.fase.numero_onda + 1})',
            (480, 378), 12, COR_TEXTO_SUAVE, True)
    elif self.fim_de_jogo:
      painel(s, (200, 155, 560, 230), (91, 61, 112), (29, 22, 45), 20)
      texto(s, 'FIM DE FESTA', (480, 193), 13, COR_VERMELHO, True)
      texto(s, 'A pista te derrubou.', (480, 237), 32, COR_BRANCO, True)
      texto(s, f'{self.placar.pontuacao} pontos   /   {self.placar.celulas} frituras vencidas',
            (480, 281), 16, COR_TEXTO_SUAVE, True)
      texto(s, 'R   Bora de novo?', (480, 324), 20, COR_JOGADOR, True)
      texto(s, 'Esc   Voltar ao menu', (480, 356), 13, COR_TEXTO_SUAVE, True)
    else:
      painel(s, (200, 155, 560, 230), (91, 61, 112), (29, 22, 45), 20)
      texto(s, 'DÁ UM RESPIRO', (480, 197), 13, COR_BORDA_CHAO, True)
      texto(s, 'A pista espera.', (480, 248), 34, COR_BRANCO, True)
      texto(s, 'Enter ou Esc   Continuar', (480, 309), 20, COR_JOGADOR, True)
      texto(s, 'M   Voltar ao menu', (480, 352), 14, COR_TEXTO_SUAVE, True)

  def desenhar(self):
    self.cenario.desenhar(self.tela, self.movimento_reduzido)
    if self.estado == 'menu':
      self._desenhar_menu()
    elif self.estado in ('ajuda', 'ajustes'):
      self._desenhar_pagina()
    else:
      # Contrato de POO: cada entidade sabe desenhar sua própria aparência.
      for e in self.fase.entidades:
        e.desenhar(self.tela)
      self._desenhar_hud()
      if self.vitoria_onda_timer > 0 and not self.fim_de_jogo:
        painel(self.tela, (330, 145, 300, 48), COR_JOGADOR)
        texto(self.tela, 'Pista liberada!', (480, 169), 23, COR_JOGADOR, True)
      if self.aviso_booster_timer > 0 and not self.fim_de_jogo:
        cor_borda = COR_MAGENTA if self.fase.numero_onda >= 3 else COR_JOGADOR
        painel(self.tela, (220, 112, 520, 68), cor_borda, (23, 17, 38), 12)
        texto(self.tela, f'BOOSTER ATIVADO: {self.aviso_booster_titulo}', (480, 134), 19, cor_borda, True)
        texto(self.tela, self.aviso_booster_desc, (480, 160), 13, COR_BRANCO, True)
      if self.fim_de_jogo or self.estado == 'pausa':
        self._desenhar_overlay()

  def executar(self):
    relogio = pygame.time.Clock()
    while self.rodando:
      for evento in pygame.event.get():
        self.processar_evento(evento)
      if not self.rodando:
        break
      self.atualizar()
      self.desenhar()
      pygame.display.flip()
      relogio.tick(FPS)
    pygame.quit()
