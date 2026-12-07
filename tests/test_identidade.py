"""Contratos do jogo e fluxos de apresentação, sem abrir uma janela."""

import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = '1'

import unittest
import pygame
from src.jogo import Jogo
from src.arma import Arma
from src.fabrica import FabricaInimigos
from src.entidade import UtilitarioColisao
from src.placar import Placar


class IdentidadeTest(unittest.TestCase):
    def setUp(self):
        self.jogo = Jogo()

    def tearDown(self):
        pygame.quit()

    def tecla(self, key):
        self.jogo.processar_evento(pygame.event.Event(pygame.KEYDOWN, key=key))

    def test_menu_pausa_e_ajuda_nao_simulam_combate(self):
        jogo = self.jogo
        self.assertEqual(jogo.estado, 'menu')
        pos = (jogo.jogador.x, jogo.jogador.y)
        self.tecla(pygame.K_j)
        jogo.atualizar()
        self.assertEqual((jogo.jogador.x, jogo.jogador.y), pos)
        self.assertEqual(jogo.arma.municao, 12)
        self.tecla(pygame.K_RETURN)
        self.assertEqual(jogo.estado, 'jogando')
        self.tecla(pygame.K_ESCAPE)
        self.assertEqual(jogo.estado, 'pausa')
        entidades = [(e.x, e.y) for e in jogo.fase.entidades]
        jogo.atualizar()
        self.tecla(pygame.K_j)
        self.assertEqual([(e.x, e.y) for e in jogo.fase.entidades], entidades)
        self.assertEqual(jogo.arma.municao, 12)
        self.tecla(pygame.K_RETURN)
        self.assertEqual(jogo.estado, 'jogando')

    def test_ajustes_ajuda_e_reinicio(self):
        self.tecla(pygame.K_DOWN)
        self.tecla(pygame.K_RETURN)
        self.assertEqual(self.jogo.estado, 'ajuda')
        self.tecla(pygame.K_ESCAPE)
        self.assertEqual(self.jogo.estado, 'menu')
        self.tecla(pygame.K_DOWN)
        self.tecla(pygame.K_RETURN)
        self.assertEqual(self.jogo.estado, 'ajustes')
        self.tecla(pygame.K_RETURN)
        self.assertTrue(self.jogo.movimento_reduzido)
        self.tecla(pygame.K_ESCAPE)
        self.tecla(pygame.K_UP)
        self.tecla(pygame.K_UP)
        self.tecla(pygame.K_RETURN)
        self.jogo.jogador.vida = 0
        self.jogo.verificar_colisoes()
        self.assertTrue(self.jogo.fim_de_jogo)
        self.tecla(pygame.K_r)
        self.assertEqual(self.jogo.estado, 'jogando')
        self.assertEqual(self.jogo.jogador.vida, 6)
        self.assertEqual(self.jogo.fase.numero_onda, 1)
        self.assertEqual(self.jogo.placar.nome_jogador, 'Snoop Brócolis')
        self.assertTrue(self.jogo.movimento_reduzido)

    def test_desenhos_preservam_geometria_e_contratos(self):
        jogo = self.jogo
        self.assertEqual(set(FabricaInimigos.tipos_disponiveis()),
                         {'zumbi', 'arqueiro', 'cavaleiro', 'boss'})
        inimigos = [FabricaInimigos.criar_inimigo(t, 100, 200, jogo.jogador,
                     jogo.fase.entidades) for t in FabricaInimigos.tipos_disponiveis()]
        entidades = [jogo.jogador, *jogo.plataformas, *inimigos]
        for e in entidades:
            antes = e.rect.copy()
            vida = getattr(e, 'vida', None)
            e.desenhar(jogo.tela)
            self.assertEqual(e.rect, antes)
            self.assertEqual(getattr(e, 'vida', None), vida)
        self.assertEqual(jogo.jogador.rect.size, (34, 50))
        self.assertEqual(jogo.jogador.ataque_espada().size, (42, 38))
        self.assertTrue(UtilitarioColisao.verificar_colisao(inimigos[0], inimigos[1]))
        arma = Arma()
        self.assertIsNotNone(arma.disparar(10, 10, 1))
        self.assertIsNone(arma.disparar(10, 10, 1))
        arma.municao = 999
        self.assertEqual(arma.municao, 12)
        jogo.jogador.vida = 999
        self.assertEqual(jogo.jogador.vida, 6)
        p1, p2 = Placar('A'), Placar('B')
        self.assertEqual(p1, p2)
        p2.pontuacao = 1
        self.assertLess(p1, p2)

    def test_todos_os_estados_renderizam_na_resolucao_do_jogo(self):
        for estado in ('menu', 'ajuda', 'ajustes', 'jogando', 'pausa'):
            self.jogo.estado = estado
            self.jogo.desenhar()
            self.assertEqual(self.jogo.tela.get_size(), (960, 540))
        self.jogo.fim_de_jogo = True
        self.jogo.desenhar()

    def test_tiro_ainda_causa_dano_e_contabiliza_pontos(self):
        jogo = self.jogo
        inimigo = FabricaInimigos.criar_inimigo('zumbi', 100, 300,
                     jogo.jogador, jogo.fase.entidades)
        inimigo.vida = 1
        tiro = jogo.arma.disparar(100, 310, 1)
        jogo.fase.entidades.extend([inimigo, tiro])
        jogo.verificar_colisoes()
        self.assertFalse(inimigo.ativo)
        self.assertFalse(tiro.ativo)
        self.assertEqual(jogo.placar.pontuacao, 50)
        self.assertEqual(jogo.placar.celulas, 1)

    def test_inimigo_continua_atirando_depois_de_filtrar_entidades(self):
        jogo = self.jogo
        jogo.estado = 'jogando'
        arqueiro = FabricaInimigos.criar_inimigo('arqueiro', 90, 410,
                         jogo.jogador, jogo.fase.entidades)
        jogo.fase.entidades[:] = [jogo.jogador, arqueiro]
        arqueiro.cooldown_tiro = 2
        jogo.atualizar()
        jogo.atualizar()
        from src.projetil import Projetil
        tiros = [e for e in jogo.fase.entidades if isinstance(e, Projetil)]
        self.assertEqual(len(tiros), 1)
        self.assertFalse(tiros[0].do_jogador)
        self.assertIs(arqueiro.lista_entidades, jogo.fase.entidades)

    def test_pausa_nao_consume_resposta_de_dano_ao_desenhar(self):
        jogo = self.jogo
        inimigo = jogo.fase.entidades[-1]
        inimigo.vida -= 1
        jogo.estado = 'pausa'
        antes = inimigo.piscar_dano
        for _ in range(10):
            jogo.atualizar()
            jogo.desenhar()
        self.assertEqual(inimigo.piscar_dano, antes)

    def test_mouse_perda_de_foco_e_fechar(self):
        jogo = self.jogo
        jogo.processar_evento(pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                              button=1, pos=(90, 292)))
        self.assertEqual(jogo.estado, 'jogando')
        jogo.processar_evento(pygame.event.Event(pygame.WINDOWFOCUSLOST))
        self.assertEqual(jogo.estado, 'pausa')
        for estado in ('menu', 'ajuda', 'ajustes', 'jogando', 'pausa'):
            jogo.rodando = True
            jogo.estado = estado
            jogo.processar_evento(pygame.event.Event(pygame.QUIT))
            self.assertFalse(jogo.rodando)

    def test_progressao_da_onda_e_furia_preservadas(self):
        jogo = self.jogo
        jogo.estado = 'jogando'
        jogo.fase.entidades[:] = [*jogo.plataformas, jogo.jogador]
        for _ in range(61):
            jogo.atualizar()
        self.assertEqual(jogo.fase.numero_onda, 2)
        self.assertEqual(jogo.arma.municao, 12)
        boss = FabricaInimigos.criar_inimigo('boss', 730, 372,
                         jogo.jogador, jogo.fase.entidades)
        boss.vida = 10
        boss.atualizar()
        self.assertTrue(boss.fase_furia)
        self.assertEqual(boss.velocidade, 3.4)

    def test_salto_superior_nao_e_ocultado_pelo_hud(self):
        jogo = self.jogo
        jogo.estado = 'jogando'
        jogo.jogador.x, jogo.jogador.y = 450, 180
        jogo.jogador.no_chao = True
        jogo.jogador.pular()
        for _ in range(20):
            jogo.jogador.atualizar()
        self.assertLess(jogo.jogador.rect.top, 60)
        jogo.desenhar()
        verdes = 0
        for x in range(430, 510):
            for y in range(30, 102):
                r, g, b, _ = jogo.tela.get_at((x, y))
                verdes += g > r + 15 and g > b + 15
        self.assertGreater(verdes, 20, 'O salto precisa continuar visível sobre o fundo.')

    def test_perda_de_foco_na_derrota_nao_bloqueia_reinicio(self):
        jogo = self.jogo
        jogo.estado = 'jogando'
        jogo.jogador.vida = 0
        jogo.verificar_colisoes()
        jogo.processar_evento(pygame.event.Event(pygame.WINDOWFOCUSLOST))
        self.tecla(pygame.K_r)
        self.assertFalse(jogo.fim_de_jogo)
        self.assertEqual(jogo.jogador.vida, 6)


if __name__ == '__main__':
    unittest.main()
