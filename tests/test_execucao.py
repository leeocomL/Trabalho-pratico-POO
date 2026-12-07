"""Entrada contínua e encerramento do laço real."""
import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = '1'

from collections import defaultdict
import unittest
from unittest.mock import patch
import pygame
from src.jogo import Jogo


class ExecucaoTest(unittest.TestCase):
    def tearDown(self):
        pygame.quit()

    def test_mover_pular_e_esquivar_mantem_colisao(self):
        jogo = Jogo()
        jogador = jogo.jogador
        jogador.x, jogador.y = 450, 410
        jogador.no_chao = True
        # Injetar estado de tecla reproduz o botão mantido pressionado no SDL.
        teclas = defaultdict(bool, {pygame.K_d: True})
        with patch('pygame.key.get_pressed', return_value=teclas):
            jogador.atualizar()
        self.assertAlmostEqual(jogador.x, 455.2)
        jogador.esquivar()
        jogador.pular()
        with patch('pygame.key.get_pressed', return_value=teclas):
            jogador.atualizar()
        self.assertGreater(jogador.x - 455.2, 12)
        self.assertLess(jogador.y, 410)
        self.assertEqual(jogador.rect.size, (34, 50))

    def test_laco_executa_navegacao_combate_pausa_e_sai(self):
        jogo = Jogo()
        eventos = [
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_j)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)],
            [pygame.event.Event(pygame.QUIT)],
        ]
        with patch('pygame.event.get', side_effect=eventos):
            jogo.executar()
        self.assertFalse(jogo.rodando)
        self.assertFalse(pygame.get_init())
        self.assertEqual(jogo.arma.municao, 11)


if __name__ == '__main__':
    unittest.main()
