"""Arte procedural da balada. Desenho não altera física nem colisões.

Fontes vêm do próprio Pygame (FreeSans Bold), com suporte a português.
Tamanhos: 64 para marca, 34 para títulos, 22 para botões, 18 para HUD,
14 para legendas. Ciclo de personagem: 480 ms, quatro poses de 120 ms.
O rastro usa os dez quadros de ataque existentes; impacto permanece imediato.
"""

from functools import lru_cache
import math
import pygame
from src.config import (
    ALTURA, CHAO_Y, LARGURA, COR_CHAO, COR_CONTORNO,
    COR_JOGADOR, COR_VERDE_ESCURO, COR_BRANCO, COR_BORDA_CHAO,
    COR_MAGENTA, COR_ZUMBI, COR_ARQUEIRO, COR_CAVALEIRO,
    COR_VERMELHO, COR_TEXTO_SUAVE,
)


@lru_cache(maxsize=24)
def fonte(tamanho):
    return pygame.font.Font(pygame.font.get_default_font(), tamanho)


def texto(tela, valor, pos, tamanho=18, cor=COR_BRANCO, centro=False):
    imagem = fonte(tamanho).render(str(valor), True, cor)
    r = imagem.get_rect(center=pos) if centro else imagem.get_rect(topleft=pos)
    tela.blit(imagem, r)
    return r


def painel(tela, rect, borda=(68, 51, 88), fundo=(29, 22, 45), raio=14):
    pygame.draw.rect(tela, fundo, rect, border_radius=raio)
    pygame.draw.rect(tela, borda, rect, 1, border_radius=raio)


def marca(tela, pos, tamanho=64):
    """Marca de duas linhas com contorno, sem arquivos externos."""
    x, y = pos
    for linha, cor in [('BALADA', COR_BRANCO), ('SALADA', COR_JOGADOR)]:
        imagem = fonte(tamanho).render(linha, True, cor)
        sombra = fonte(tamanho).render(linha, True, COR_CONTORNO)
        tela.blit(sombra, (x + 4, y + 5))
        tela.blit(imagem, (x, y))
        y += int(tamanho * .87)
    pygame.draw.polygon(tela, COR_JOGADOR,
                        [(x + 8, pos[1] - 5), (x + 3, pos[1] - 16),
                         (x + 15, pos[1] - 9), (x + 22, pos[1] - 21),
                         (x + 28, pos[1] - 7)])


def _olhos(s, y, direcao=1, espacamento=10, centro=48):
    for dx in (-espacamento, espacamento):
        pygame.draw.ellipse(s, COR_CONTORNO, (centro + dx - 7, y - 1, 14, 15))
        pygame.draw.ellipse(s, COR_BRANCO, (centro + dx - 5, y, 10, 12))
        pygame.draw.ellipse(s, COR_CONTORNO, (centro + dx - 1 + direcao * 2, y + 4, 4, 6))
    pygame.draw.line(s, COR_CONTORNO, (centro - 17, y - 4), (centro - 5, y), 4)
    pygame.draw.line(s, COR_CONTORNO, (centro + 5, y), (centro + 17, y - 4), 4)


def _tenis(s, x, y, cor=COR_BRANCO):
    pygame.draw.rect(s, COR_CONTORNO, (x - 1, y - 1, 23, 12), border_radius=5)
    pygame.draw.rect(s, cor, (x + 1, y + 1, 19, 8), border_radius=4)
    pygame.draw.line(s, COR_CONTORNO, (x + 2, y + 7), (x + 20, y + 7), 2)


@lru_cache(maxsize=256)
def sprite(tipo, direcao=1, pose=0, dano=False, furia=False):
    """Matriz local 96 × 96, compartilhada pelas subclasses sem testar tipos."""
    s = pygame.Surface((96, 96), pygame.SRCALPHA)
    linha = COR_CONTORNO
    passo = (0, 2, 0, -2)[pose % 4]
    if tipo == 'brocolis':
        # Três volumes de copa, cachecol vermelho e talo com braços verdes.
        pygame.draw.polygon(s, COR_VERMELHO, [(37, 52), (16, 49 + passo), (21, 59), (36, 60)])
        pygame.draw.line(s, linha, (35, 62), (18, 68 + passo), 12)
        pygame.draw.line(s, COR_JOGADOR, (35, 62), (18, 68 + passo), 7)
        pygame.draw.line(s, linha, (61, 61), (78, 55 - passo), 12)
        pygame.draw.line(s, COR_JOGADOR, (61, 61), (78, 55 - passo), 7)
        for x, y in [(18, 68 + passo), (78, 55 - passo)]:
            pygame.draw.circle(s, linha, (x, y), 8)
            pygame.draw.circle(s, COR_JOGADOR, (x, y), 5)
            pygame.draw.line(s, COR_BORDA_CHAO, (x - 5, y + 4), (x + 4, y + 4), 3)
        for x, desloca in [(37, passo), (57, -passo)]:
            pygame.draw.line(s, linha, (x, 71), (x + desloca, 84), 11)
            pygame.draw.line(s, COR_JOGADOR, (x, 71), (x + desloca, 84), 6)
            _tenis(s, x - 10 + desloca, 82)
        pygame.draw.polygon(s, linha, [(29, 29), (67, 29), (62, 76), (34, 76)])
        pygame.draw.polygon(s, COR_JOGADOR, [(34, 31), (62, 31), (58, 72), (38, 72)])
        pygame.draw.line(s, (185, 252, 111), (42, 56), (42, 69), 3)
        copa = [(28, 24, 19), (68, 24, 19), (48, 22, 21)]
        for x, y, raio in copa:
            pygame.draw.circle(s, linha, (x, y), raio)
        for x, y, raio in copa:
            pygame.draw.circle(s, COR_VERDE_ESCURO, (x, y), raio - 4)
        for x, y, raio in copa:
            pygame.draw.arc(s, COR_JOGADOR, (x - 10, y - 12, 17, 16), .8, 2.8, 3)
        pygame.draw.rect(s, COR_VERMELHO, (32, 59, 32, 7), border_radius=3)
        _olhos(s, 42, direcao, 9)
        pygame.draw.arc(s, linha, (42, 51, 19, 9), 3.4, 6.0, 3)
    elif tipo == 'coxinha':
        _tenis(s, 24 + passo, 82)
        _tenis(s, 53 - passo, 82)
        pygame.draw.polygon(s, linha, [(48, 5), (19, 48), (15, 65), (20, 77), (37, 84), (60, 84), (78, 74), (80, 60), (70, 42)])
        pygame.draw.polygon(s, COR_ZUMBI, [(48, 12), (24, 50), (20, 65), (25, 74), (38, 79), (59, 79), (72, 71), (75, 60), (66, 43)])
        pygame.draw.line(s, (255, 217, 126), (47, 20), (31, 46), 4)
        for x, y in [(33, 59), (61, 34), (64, 67), (42, 72)]:
            pygame.draw.circle(s, (195, 118, 38), (x, y), 2)
        for x, y in [(17, 64 + passo), (79, 58 - passo)]:
            pygame.draw.circle(s, linha, (x, y), 11)
            pygame.draw.circle(s, COR_VERMELHO, (x, y - 1), 7)
        _olhos(s, 47, direcao)
        pygame.draw.arc(s, linha, (40, 62, 21, 11), 3.4, 6.0, 3)
    elif tipo == 'batata':
        _tenis(s, 19 + passo, 82, COR_VERMELHO)
        _tenis(s, 55 - passo, 82, COR_VERMELHO)
        for i, (x, y) in enumerate([(18, 14), (30, 3), (43, 10), (56, 1), (69, 12)]):
            pygame.draw.rect(s, linha, (x, y, 12, 48), border_radius=2)
            pygame.draw.rect(s, COR_ZUMBI, (x + 3, y + 3, 6, 43))
            pygame.draw.line(s, COR_BRANCO, (x + 4, y + 5), (x + 4, y + 19), 1)
        pygame.draw.polygon(s, linha, [(13, 36), (82, 36), (73, 83), (23, 83)])
        pygame.draw.polygon(s, COR_ARQUEIRO, [(18, 40), (77, 40), (69, 78), (27, 78)])
        pygame.draw.line(s, (255, 144, 154), (22, 44), (70, 44), 3)
        _olhos(s, 51, direcao, 12)
        pygame.draw.line(s, linha, (40, 72), (58, 72), 3)
        for x in [13, 82]:
            pygame.draw.circle(s, linha, (x, 65 + passo), 7)
            pygame.draw.circle(s, COR_ARQUEIRO, (x, 65 + passo), 4)
    elif tipo == 'pastel':
        _tenis(s, 19 + passo, 82)
        _tenis(s, 57 - passo, 82)
        pygame.draw.rect(s, linha, (9, 13, 78, 72), border_radius=16)
        pygame.draw.rect(s, COR_CAVALEIRO, (14, 18, 68, 62), border_radius=13)
        pygame.draw.rect(s, COR_ZUMBI, (19, 23, 58, 48), border_radius=9)
        for x in range(23, 78, 10):
            pygame.draw.line(s, (143, 81, 38), (x, 18), (x - 3, 24), 2)
            pygame.draw.line(s, (143, 81, 38), (x, 72), (x - 3, 78), 2)
        _olhos(s, 35, direcao, 12)
        pygame.draw.rect(s, linha, (37, 57, 21, 6), border_radius=2)
        lado = 73 if direcao > 0 else 2
        pygame.draw.polygon(s, linha, [(lado, 40), (lado + 21, 40), (lado + 21, 69), (lado + 10, 83), (lado, 69)])
        pygame.draw.polygon(s, COR_CAVALEIRO, [(lado + 4, 44), (lado + 17, 44), (lado + 17, 67), (lado + 10, 76), (lado + 4, 67)])
        pygame.draw.line(s, COR_ZUMBI, (lado + 10, 47), (lado + 10, 68), 3)
    elif tipo == 'don':
        _tenis(s, 17 + passo, 82)
        _tenis(s, 57 - passo, 82)
        pygame.draw.rect(s, linha, (8, 29, 80, 58), border_radius=16)
        pygame.draw.rect(s, (255, 128, 54) if furia else COR_VERMELHO, (13, 34, 70, 48), border_radius=13)
        pygame.draw.polygon(s, COR_ZUMBI, [(28, 45), (47, 74), (68, 44), (58, 40), (38, 40)])
        pygame.draw.circle(s, COR_CONTORNO, (48, 76), 3)
        pygame.draw.ellipse(s, linha, (21, 22, 56, 43))
        pygame.draw.ellipse(s, COR_ZUMBI, (25, 26, 48, 35))
        pygame.draw.polygon(s, linha, [(21, 25), (17, 3), (36, 13), (48, 0), (60, 13), (79, 3), (75, 25)])
        pygame.draw.polygon(s, COR_ZUMBI, [(25, 21), (23, 10), (37, 18), (48, 7), (59, 18), (73, 10), (71, 21)])
        pygame.draw.circle(s, COR_MAGENTA, (48, 17), 3)
        _olhos(s, 33, direcao, 11)
        pygame.draw.polygon(s, linha, [(30, 49), (46, 45), (48, 49), (51, 45), (67, 49), (57, 55), (48, 52), (39, 55)])
        for x in [9, 87]:
            pygame.draw.circle(s, linha, (x, 66 - passo), 8)
            pygame.draw.circle(s, COR_ZUMBI, (x, 66 - passo), 5)
    if dano:
        # Tinta clara mantém a silhueta; sem flash de tela inteira.
        branco = pygame.Surface(s.get_size(), pygame.SRCALPHA)
        branco.fill((80, 70, 55, 0))
        s.blit(branco, (0, 0), special_flags=pygame.BLEND_RGBA_ADD)
    return s


def desenhar_personagem(tela, tipo, rect, direcao=1, dano=False, furia=False,
                        tempo=None, escala=1.0):
    if tempo is None:
        tempo = pygame.time.get_ticks()
    pose = (tempo // 120) % 4
    imagem = sprite(tipo, direcao, pose, dano, furia)
    largura = round((rect.width + 18) * escala)
    altura = round((rect.height + 14) * escala)
    imagem = pygame.transform.smoothscale(imagem, (largura, altura))
    destino = imagem.get_rect(midbottom=(rect.centerx, rect.bottom))
    # Sombra sob o corpo, sem deslocar o retângulo de colisão.
    pygame.draw.ellipse(tela, (13, 10, 24), (destino.x + 3, rect.bottom - 5, largura - 6, 8))
    tela.blit(imagem, destino)


class CenarioBalada:
    """Cenário estático em cache; animações decorativas opcionais e lentas."""

    def __init__(self):
        self.base = pygame.Surface((LARGURA, ALTURA))
        self._construir()

    def _construir(self):
        s = self.base
        for y in range(ALTURA):
            mistura = min(y / CHAO_Y, 1)
            pygame.draw.line(s, (23 + int(9 * mistura), 17 + int(3 * mistura),
                                38 + int(17 * mistura)), (0, y), (LARGURA, y))
        # Moldura e rigging da balada.
        texto(s, 'BALADA SALADA', (480, 36), 25, (89, 65, 111), True)
        texto(s, 'A PISTA VAI FERVER', (480, 67), 11, (105, 66, 103), True)
        for x in [17, LARGURA - 18]:
            pygame.draw.line(s, (61, 37, 80), (x, 100), (x, CHAO_Y), 3)
            pygame.draw.line(s, (83, 45, 102), (x + 5, 100), (x + 5, CHAO_Y), 1)
        pygame.draw.line(s, (64, 39, 84), (20, 108), (940, 108), 2)
        for x in range(30, 940, 60):
            pygame.draw.line(s, (48, 32, 66), (x, 109), (x + 35, 130), 1)
        # Refletores desenhados em uma camada translúcida, atrás da ação.
        luz = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
        pygame.draw.polygon(luz, (69, 220, 235, 12), [(150, 115), (275, 455), (420, 455)])
        pygame.draw.polygon(luz, (239, 76, 182, 13), [(810, 115), (550, 455), (700, 455)])
        s.blit(luz, (0, 0))
        # Globo e cabine do DJ ficam atrás das plataformas.
        pygame.draw.line(s, (104, 78, 125), (480, 108), (480, 127), 2)
        pygame.draw.circle(s, (57, 48, 82), (480, 153), 27)
        pygame.draw.circle(s, (92, 80, 117), (480, 153), 27, 1)
        for dy in [-16, -8, 0, 8, 16]:
            largura = int(math.sqrt(25 ** 2 - dy ** 2))
            pygame.draw.line(s, (86, 77, 112), (480 - largura, 153 + dy), (480 + largura, 153 + dy))
        for dx in [-16, -8, 0, 8, 16]:
            pygame.draw.arc(s, (85, 74, 111), (480 - abs(dx) - 2, 127, abs(dx) * 2 + 4, 52), -1.5, 1.5, 1)
        texto(s, 'SALADA CLUB', (480, 285), 22, (92, 66, 116), True)
        painel(s, (384, 319, 192, 94), (75, 50, 96), (30, 22, 43), 6)
        for i, altura in enumerate([12, 25, 38, 22, 48, 33, 16, 29, 42, 20]):
            pygame.draw.rect(s, (47, 80, 87), (403 + i * 15, 394 - altura, 8, altura), border_radius=2)
        for x in [34, 850]:
            painel(s, (x, 258, 76, 195), (63, 47, 79), (20, 16, 31), 8)
            for y, raio in [(302, 24), (379, 29)]:
                pygame.draw.circle(s, (55, 42, 75), (x + 38, y), raio, 3)
                pygame.draw.circle(s, (34, 29, 48), (x + 38, y), raio - 8)
                pygame.draw.circle(s, (70, 51, 88), (x + 38, y), 6)
        # Público em silhueta, sem contraste próximo dos lutadores.
        for i, x in enumerate(range(118, 850, 31)):
            y = 421 + (i % 3) * 6
            pygame.draw.circle(s, (40, 28, 55), (x, y - 12), 8)
            pygame.draw.ellipse(s, (40, 28, 55), (x - 12, y - 3, 24, 34))
        pygame.draw.rect(s, COR_CHAO, (0, CHAO_Y, LARGURA, ALTURA - CHAO_Y))
        for row in range(3):
            y = CHAO_Y + row * 27
            for col in range(17):
                x = col * 60 - (row * 10)
                cor = (41, 31, 61) if (row + col) % 2 else (30, 32, 48)
                pygame.draw.rect(s, cor, (x, y, 58, 25))
        pygame.draw.line(s, (29, 81, 87), (0, CHAO_Y + 5), (LARGURA, CHAO_Y + 5), 4)
        pygame.draw.line(s, COR_BORDA_CHAO, (0, CHAO_Y), (LARGURA, CHAO_Y), 2)

    def desenhar(self, tela, movimento_reduzido=False):
        tela.blit(self.base, (0, 0))
        if movimento_reduzido:
            return
        t = pygame.time.get_ticks() / 1800
        for i in range(5):
            x = 480 + int(math.sin(t + i * 1.5) * (55 + i * 38))
            y = 155 + i * 25
            pygame.draw.line(tela, (109, 100, 138), (x - 2, y), (x + 2, y), 1)


def vida_icon(tela, pos, cheia=True):
    x, y = pos
    cor = COR_VERMELHO if cheia else (64, 46, 66)
    pygame.draw.circle(tela, cor, (x + 4, y + 5), 5)
    pygame.draw.circle(tela, cor, (x + 11, y + 5), 5)
    pygame.draw.polygon(tela, cor, [(x - 1, y + 7), (x + 16, y + 7), (x + 7, y + 17)])
