"""[Member A] Gold & lives."""

from __future__ import annotations


class Economy:
    def __init__(self, gold: int, lives: int) -> None:
        self.gold = gold
        self.lives = lives
        self.score = 0

    def try_spend(self, cost: int) -> bool:
        if cost < 0 or self.gold < cost:
            return False
        self.gold -= cost
        return True

    def add_gold(self, amount: int) -> None:
        if amount > 0:
            self.gold += amount

    def lose_life(self, n: int = 1) -> bool:
        """Subtract lives. Returns True if player is still alive."""
        self.lives = max(0, self.lives - n)
        return self.lives > 0

    def add_score(self, amount: int) -> None:
        self.score += max(0, amount)
