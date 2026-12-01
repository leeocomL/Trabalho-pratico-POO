"""Classe base para os objetos do jogo."""

from abc import ABC, abstractmethod

import pygame


class Entidade(ABC):
    """Reúne os atributos e comportamentos comuns das entidades."""

    def __init__(
        self,
        x: float,
        y: float,
        largura: int,
        altura: int,
        velocidade: float = 0.0,
    ) -> None:
        if largura <= 0 or altura <= 0:
            raise ValueError("A largura e a altura devem ser positivas.")

        # Posição do canto superior esquerdo, em pixels.
        self.x = float(x)
        self.y = float(y)

        self.largura = largura
        self.altura = altura
        self.velocidade = velocidade

        # Quando False, a entidade será removida da lista da fase.
        self.ativo = True

    @property
    def rect(self) -> pygame.Rect:
        """Cria um retângulo na posição atual sem alterar x e y."""
        return pygame.Rect(
            int(self.x),
            int(self.y),
            self.largura,
            self.altura,
        )

    def colide_com(self, outra: "Entidade") -> bool:
        """Retorna True se os retângulos das entidades se sobrepõem."""
        return self.rect.colliderect(outra.rect)

    @abstractmethod
    def atualizar(self) -> None:
        """Cada subclasse define como atualizar seu estado."""
        raise NotImplementedError

    @abstractmethod
    def desenhar(self, tela: pygame.Surface) -> None:
        """Cada subclasse define como aparecer na tela."""
        raise NotImplementedError
''


class UtilitarioColisao:
    """Mantém a forma de verificar colisões usada pelo jogo."""

    @staticmethod
    def verificar_colisao(entidade_a: Entidade, entidade_b: Entidade) -> bool:
        """Usa o método da entidade para verificar a colisão."""
        return entidade_a.colide_com(entidade_b)
