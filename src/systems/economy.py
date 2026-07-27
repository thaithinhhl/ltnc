"""[Member A] Vàng & mạng sống."""

from __future__ import annotations


# Quản lý tiền vàng, điểm số và mạng sống của người chơi
class Economy:
    def __init__(self, gold: int, lives: int) -> None:
        self.gold = gold
        self.lives = lives
        self.score = 0

    # Kiểm tra xem đủ tiền và trừ vàng khi chi tiêu
    def try_spend(self, cost: int) -> bool:
        if cost < 0 or self.gold < cost:
            return False
        self.gold -= cost
        return True

    def add_gold(self, amount: int) -> None:
        if amount > 0:
            self.gold += amount

    # Trừ mạng sống khi quái tẩu thoát thành công
    def lose_life(self, n: int = 1) -> bool:
        """Trừ mạng sống. Trả về True nếu người chơi vẫn còn sống."""
        self.lives = max(0, self.lives - n)
        return self.lives > 0

    def add_score(self, amount: int) -> None:
        self.score += max(0, amount)
