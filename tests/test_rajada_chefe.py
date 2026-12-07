"""Integração da rajada do chefe com os estilos de projétil do Pacote 2."""
import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = '1'

import unittest
from unittest.mock import patch
import pygame
from src.arma import Arma
from src.jogador import Jogador
from src.inimigos import ChefeGuardiao
from src.projetil import Projetil


class RajadaChefeTest(unittest.TestCase):
    def test_rajada_usa_oleo_nas_duas_direcoes_normal_e_furia(self):
        for vida in (20, 10):
            with self.subTest(vida=vida):
                entidades = []
                alvo = Jogador(450, 410, Arma(), [])
                chefe = ChefeGuardiao(730, 372, alvo, entidades)
                chefe.vida = vida
                chefe.timer_acao = 1
                with patch('src.inimigos.random.choice', return_value='RAJADA'):
                    chefe.atualizar()
                self.assertEqual(len(entidades), 2)
                self.assertEqual({p.direcao_x for p in entidades}, {-1, 1})
                for tiro in entidades:
                    self.assertIsInstance(tiro, Projetil)
                    self.assertEqual(tiro.estilo, 'oleo')
                    self.assertFalse(tiro.do_jogador)
                    self.assertEqual(tiro.dano, 1)
                    self.assertEqual(tiro.rect.size, (18, 8))
                    inicio = tiro.x
                    tiro.atualizar()
                    self.assertGreater(abs(tiro.x - inicio), 0)
                    self.assertLess(abs(tiro.x - inicio), tiro.velocidade)
                    tela = pygame.Surface((960, 540))
                    tiro.desenhar(tela)


if __name__ == '__main__':
    unittest.main()
