"""Classe Arma com encapsulamento de munição e recarga."""

from src.projetil import Projetil


class Arma:
  """Gerencia munição, recarga automática e disparo de projéteis."""

  def __init__(self, capacidade_maxima: int = 12, dano: int = 1):
    if capacidade_maxima <= 0 or dano <= 0:
      raise ValueError("Capacidade máxima e dano devem ser positivos.")
    self.capacidade_maxima = capacidade_maxima
    self._municao = capacidade_maxima
    self.dano = dano
    self.cooldown_max = 15
    self.cooldown_atual = 0
    self.recarga_auto_intervalo = 68  # ~1,1s a 60 FPS para recuperar 1 munição
    self._recarga_auto_timer = 0

  def configurar_dificuldade(self, dificuldade: str):
    """Ajusta cadência e recarga iniciais da Onda 1 conforme a dificuldade."""
    if dificuldade == "facil":
      self.cooldown_max = 12
      self.recarga_auto_intervalo = 50
    elif dificuldade == "dificil":
      self.cooldown_max = 18
      self.recarga_auto_intervalo = 80
    else:
      self.cooldown_max = 15
      self.recarga_auto_intervalo = 68

  @property
  def municao(self) -> int:
    return self._municao

  @municao.setter
  def municao(self, valor: int):
    self._municao = max(0, min(valor, self.capacidade_maxima))

  def atualizar_recarga(self):
    if self.cooldown_atual > 0:
      self.cooldown_atual -= 1

    if self._municao < self.capacidade_maxima:
      self._recarga_auto_timer += 1
      if self._recarga_auto_timer >= self.recarga_auto_intervalo:
        self.municao += 1
        self._recarga_auto_timer = 0
    else:
      self._recarga_auto_timer = 0

  def disparar(self, x: float, y: float, direcao: int) -> Projetil | None:
    if self.pode_disparar():
      self.municao -= 1
      self.cooldown_atual = self.cooldown_max
      return Projetil(x, y, direcao, self.dano, do_jogador=True)
    return None

  def aplicar_booster(self, onda: int) -> tuple[str, str] | None:
    """Evolui dano, cadência e recarga conforme a onda avança."""
    if onda == 2:
      self.dano = 1
      self.cooldown_max = 11
      self.recarga_auto_intervalo = 48
      self.municao = self.capacidade_maxima
      return ("SHOT DE CLOROFILA!", "Booster Onda 2: Tiro rápido e recarga turbo!")
    if onda >= 3:
      self.dano = 2
      self.cooldown_max = 10
      self.recarga_auto_intervalo = 40
      self.municao = self.capacidade_maxima
      return (
          "ERVA PROIBIDA!",
          "Booster final: Dano x2 + Vida cheia contra Don Frituras!",
      )
    return None

  def pode_disparar(self):
    if self.municao > 0 and self.cooldown_atual == 0:
      return True
    else:
      return False


  def recarregar(self, quantidade: int):
    if quantidade <= 0:
      raise ValueError("Quantidade de munição deve ser positiva.")
    self.municao += quantidade
    