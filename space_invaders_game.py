"""Space Invaders: marching aliens, shields and an AI gunner."""
import random
from dataclasses import dataclass, field

WIDTH, HEIGHT = 56, 24

@dataclass
class Bullet:
    x: int; y: int; dy: int; friendly: bool

@dataclass
class Invaders:
    seed: int = 11
    wave: int = 1
    score: int = 0
    lives: int = 3
    player_x: int = WIDTH // 2
    aliens: set = field(default_factory=set)
    shields: set = field(default_factory=set)
    bullets: list = field(default_factory=list)
    direction: int = 1
    tick: int = 0
    def __post_init__(self):
        self.rng = random.Random(self.seed)
        self.setup_wave()
    def setup_wave(self):
        self.aliens = {(4 + c * 4, 2 + r * 2) for r in range(4) for c in range(10)}
        self.shields = {(x, HEIGHT - 5) for base in (8, 24, 40)
                        for x in range(base, base + 7)}
        self.bullets = []; self.direction = 1
    @property
    def invaded(self):
        return any(y >= HEIGHT - 3 for _, y in self.aliens)
    def march(self):
        xs = [x for x, _ in self.aliens]
        if xs and (min(xs) <= 1 and self.direction < 0 or
                   max(xs) >= WIDTH - 2 and self.direction > 0):
            self.direction *= -1
            self.aliens = {(x, y + 1) for x, y in self.aliens}
        else:
            self.aliens = {(x + self.direction, y) for x, y in self.aliens}
    def player_ai(self):
        if not self.aliens:
            return
        # Aim at the lowest alien, dodge incoming bullets.
        target = max(self.aliens, key=lambda a: a[1])
        danger = [b for b in self.bullets if not b.friendly
                  and abs(b.x - self.player_x) <= 1 and b.y > HEIGHT - 9]
        if danger:
            self.player_x += 2 if self.player_x < WIDTH // 2 else -2
        elif self.player_x < target[0]:
            self.player_x += 1
        elif self.player_x > target[0]:
            self.player_x -= 1
        self.player_x = max(1, min(WIDTH - 2, self.player_x))
        if self.tick % 3 == 0:
            self.bullets.append(Bullet(self.player_x, HEIGHT - 3, -1, True))
    def alien_fire(self):
        if self.aliens and self.rng.random() < 0.35:
            x, y = self.rng.choice(sorted(self.aliens))
            self.bullets.append(Bullet(x, y + 1, 1, False))
    def step(self):
        self.tick += 1
        if self.tick % max(2, 6 - self.wave) == 0:
            self.march()
        self.player_ai(); self.alien_fire()
        survivors = []
        for b in self.bullets:
            b.y += b.dy
            if not (0 <= b.y < HEIGHT):
                continue
            if (b.x, b.y) in self.shields:
                self.shields.discard((b.x, b.y)); continue
            if b.friendly and (b.x, b.y) in self.aliens:
                self.aliens.discard((b.x, b.y)); self.score += 10 * self.wave
                continue
            if not b.friendly and b.y == HEIGHT - 2 and abs(b.x - self.player_x) <= 1:
                self.lives -= 1; continue
            survivors.append(b)
        self.bullets = survivors
        if not self.aliens and self.lives > 0:
            self.wave += 1; self.setup_wave()
    def render(self):
        grid = [[" "] * WIDTH for _ in range(HEIGHT)]
        for x, y in self.aliens: grid[y][x] = "W"
        for x, y in self.shields: grid[y][x] = "#"
        for b in self.bullets: grid[b.y][b.x] = "|" if b.friendly else "!"
        grid[HEIGHT - 2][self.player_x] = "^"
        return "\n".join("".join(r) for r in grid)

def play(seed=11, max_ticks=4000):
    game = Invaders(seed=seed)
    while game.lives > 0 and not game.invaded and game.wave == 1 and game.tick < max_ticks:
        game.step()
    return game

if __name__ == "__main__":
    g = play()
    print(g.render())
    print(f"Score={g.score} lives={g.lives} wave={g.wave} "
          f"aliens_left={len(g.aliens)} ticks={g.tick}")
