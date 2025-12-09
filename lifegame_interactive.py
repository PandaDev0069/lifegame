"""
Conway's Game of Life - Interactive Simulator
インタラクティブなライフゲームシミュレーター

Controls (コントロール):
- Left Click: Toggle cell alive/dead (セルの生死を切り替え)
- SPACE: Start/Pause simulation (シミュレーション開始/停止)
- R: Reset grid (グリッドをリセット)
- C: Clear grid (グリッドをクリア)
- +/-: Increase/Decrease speed (速度を上げる/下げる)
- 1-7: Load preset patterns (プリセットパターンを読み込む)
- S: Step one generation (1世代進める)
"""

import numpy as np
import pygame
import sys

# 色の定義
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (128, 128, 128)
GREEN = (0, 200, 0)
RED = (200, 0, 0)
BLUE = (0, 0, 200)
LIGHT_GRAY = (200, 200, 200)


class GameOfLife:
    """Conway's Game of Life シミュレータークラス"""

    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.grid = np.zeros((height, width), dtype=int)
        self.generation = 0

    def randomize(self, density=0.3):
        """ランダムな初期状態を生成"""
        self.grid = np.random.choice([0, 1], size=(self.height, self.width),
                                     p=[1-density, density])
        self.generation = 0

    def clear(self):
        """グリッドをクリア"""
        self.grid = np.zeros((self.height, self.width), dtype=int)
        self.generation = 0

    def toggle_cell(self, x, y):
        """セルの生死を切り替え"""
        if 0 <= x < self.width and 0 <= y < self.height:
            self.grid[y, x] = 1 - self.grid[y, x]

    def set_cell(self, x, y, value):
        """セルの値を設定"""
        if 0 <= x < self.width and 0 <= y < self.height:
            self.grid[y, x] = value

    def count_neighbors(self, x, y):
        """周囲の生きているセルの数をカウント"""
        count = 0
        for i in range(-1, 2):
            for j in range(-1, 2):
                if i == 0 and j == 0:
                    continue
                nx = (x + i) % self.width
                ny = (y + j) % self.height
                count += self.grid[ny, nx]
        return count

    def update(self):
        """Conway's Game of Lifeのルールに基づいてグリッドを更新"""
        new_grid = np.zeros_like(self.grid)

        for y in range(self.height):
            for x in range(self.width):
                neighbors = self.count_neighbors(x, y)

                if self.grid[y, x] == 1:
                    if neighbors in [2, 3]:
                        new_grid[y, x] = 1
                else:
                    if neighbors == 3:
                        new_grid[y, x] = 1

        self.grid = new_grid
        self.generation += 1

    def add_pattern(self, pattern, start_x, start_y):
        """パターンをグリッドに追加"""
        h, w = pattern.shape
        for y in range(h):
            for x in range(w):
                if 0 <= start_y + y < self.height and 0 <= start_x + x < self.width:
                    self.grid[start_y + y, start_x + x] = pattern[y, x]


class GameUI:
    """ゲームのUIクラス"""

    def __init__(self, grid_width=80, grid_height=60, cell_size=10):
        pygame.init()

        self.grid_width = grid_width
        self.grid_height = grid_height
        self.cell_size = cell_size

        # ウィンドウサイズの計算
        self.info_panel_height = 100
        self.width = grid_width * cell_size
        self.height = grid_height * cell_size + self.info_panel_height

        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Conway's Game of Life - Interactive")

        self.game = GameOfLife(grid_width, grid_height)
        self.clock = pygame.time.Clock()

        # ゲーム状態
        self.running = True
        self.paused = True
        self.fps = 10
        self.drawing = False
        self.erasing = False

        # フォント
        self.font = pygame.font.Font(None, 24)
        self.small_font = pygame.font.Font(None, 18)

        # プリセットパターン
        self.patterns = self.load_patterns()

    def load_patterns(self):
        """プリセットパターンを読み込み"""
        return {
            '1': ('Glider', np.array([[0, 1, 0], [0, 0, 1], [1, 1, 1]])),
            '2': ('Blinker', np.array([[1, 1, 1]])),
            '3': ('Toad', np.array([[0, 1, 1, 1], [1, 1, 1, 0]])),
            '4': ('Pulsar', np.array([
                [0,0,1,1,1,0,0,0,1,1,1,0,0],
                [0,0,0,0,0,0,0,0,0,0,0,0,0],
                [1,0,0,0,0,1,0,1,0,0,0,0,1],
                [1,0,0,0,0,1,0,1,0,0,0,0,1],
                [1,0,0,0,0,1,0,1,0,0,0,0,1],
                [0,0,1,1,1,0,0,0,1,1,1,0,0],
                [0,0,0,0,0,0,0,0,0,0,0,0,0],
                [0,0,1,1,1,0,0,0,1,1,1,0,0],
                [1,0,0,0,0,1,0,1,0,0,0,0,1],
                [1,0,0,0,0,1,0,1,0,0,0,0,1],
                [1,0,0,0,0,1,0,1,0,0,0,0,1],
                [0,0,0,0,0,0,0,0,0,0,0,0,0],
                [0,0,1,1,1,0,0,0,1,1,1,0,0]
            ])),
            '5': ('LWSS', np.array([[0, 1, 1, 1, 1], [1, 0, 0, 0, 1],
                                    [0, 0, 0, 0, 1], [1, 0, 0, 1, 0]])),
            '6': ('Block', np.array([[1, 1], [1, 1]])),
            '7': ('Beehive', np.array([[0, 1, 1, 0], [1, 0, 0, 1], [0, 1, 1, 0]])),
        }

    def draw_grid(self):
        """グリッドを描画"""
        for y in range(self.grid_height):
            for x in range(self.grid_width):
                rect = pygame.Rect(x * self.cell_size, y * self.cell_size,
                                  self.cell_size - 1, self.cell_size - 1)

                if self.game.grid[y, x] == 1:
                    pygame.draw.rect(self.screen, BLACK, rect)
                else:
                    pygame.draw.rect(self.screen, WHITE, rect)

        # グリッド線を描画
        for x in range(0, self.width, self.cell_size):
            pygame.draw.line(self.screen, LIGHT_GRAY, (x, 0),
                           (x, self.grid_height * self.cell_size))
        for y in range(0, self.grid_height * self.cell_size, self.cell_size):
            pygame.draw.line(self.screen, LIGHT_GRAY, (0, y), (self.width, y))

    def draw_info_panel(self):
        """情報パネルを描画"""
        panel_y = self.grid_height * self.cell_size
        pygame.draw.rect(self.screen, GRAY, (0, panel_y, self.width, self.info_panel_height))

        # 世代数
        gen_text = self.font.render(f"Generation: {self.game.generation}", True, WHITE)
        self.screen.blit(gen_text, (10, panel_y + 10))

        # 生存セル数
        alive_cells = np.sum(self.game.grid)
        alive_text = self.font.render(f"Alive: {alive_cells}", True, GREEN)
        self.screen.blit(alive_text, (200, panel_y + 10))

        # 状態
        status = "RUNNING" if not self.paused else "PAUSED"
        status_color = GREEN if not self.paused else RED
        status_text = self.font.render(status, True, status_color)
        self.screen.blit(status_text, (350, panel_y + 10))

        # FPS
        fps_text = self.font.render(f"Speed: {self.fps}", True, WHITE)
        self.screen.blit(fps_text, (500, panel_y + 10))

        # コントロール説明
        controls = [
            "SPACE: Start/Pause | R: Random | C: Clear | S: Step",
            "+/-: Speed | 1-7: Patterns | Click: Draw/Erase"
        ]

        for i, control in enumerate(controls):
            control_text = self.small_font.render(control, True, WHITE)
            self.screen.blit(control_text, (10, panel_y + 40 + i * 20))

    def handle_mouse_draw(self):
        """マウスでセルを描画"""
        if pygame.mouse.get_pressed()[0]:  # Left click
            x, y = pygame.mouse.get_pos()
            if y < self.grid_height * self.cell_size:
                grid_x = x // self.cell_size
                grid_y = y // self.cell_size
                self.game.set_cell(grid_x, grid_y, 1)
        elif pygame.mouse.get_pressed()[2]:  # Right click
            x, y = pygame.mouse.get_pos()
            if y < self.grid_height * self.cell_size:
                grid_x = x // self.cell_size
                grid_y = y // self.cell_size
                self.game.set_cell(grid_x, grid_y, 0)

    def handle_events(self):
        """イベント処理"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    self.paused = not self.paused

                elif event.key == pygame.K_r:
                    self.game.randomize(density=0.3)

                elif event.key == pygame.K_c:
                    self.game.clear()

                elif event.key == pygame.K_s:
                    self.game.update()

                elif event.key == pygame.K_PLUS or event.key == pygame.K_SEMICOLON:
                    self.fps = min(120, self.fps + 10)

                elif event.key == pygame.K_MINUS or event.key == pygame.K_EQUALS:
                    self.fps = max(1, self.fps - 5)

                elif event.unicode in self.patterns:
                    pattern_name, pattern = self.patterns[event.unicode]
                    # パターンを中央に配置
                    start_x = (self.grid_width - pattern.shape[1]) // 2
                    start_y = (self.grid_height - pattern.shape[0]) // 2
                    self.game.add_pattern(pattern, start_x, start_y)
                    print(f"Loaded pattern: {pattern_name}")

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left click
                    x, y = event.pos
                    if y < self.grid_height * self.cell_size:
                        grid_x = x // self.cell_size
                        grid_y = y // self.cell_size
                        self.game.toggle_cell(grid_x, grid_y)

    def run(self):
        """メインループ"""
        print("=" * 60)
        print("Conway's Game of Life - Interactive Simulator")
        print("=" * 60)
        print("\nControls:")
        print("  SPACE     : Start/Pause simulation")
        print("  Left Click: Toggle cell (alive/dead)")
        print("  Right Click: Erase cell")
        print("  R         : Random initialization")
        print("  C         : Clear grid")
        print("  S         : Step one generation")
        print("  +/-       : Increase/Decrease speed")
        print("  1-7       : Load preset patterns")
        print("  ESC       : Quit")
        print("=" * 60)
        print("\nPreset Patterns:")
        for key, (name, _) in self.patterns.items():
            print(f"  {key}: {name}")
        print("=" * 60)

        while self.running:
            self.handle_events()
            self.handle_mouse_draw()

            if not self.paused:
                self.game.update()

            self.screen.fill(WHITE)
            self.draw_grid()
            self.draw_info_panel()

            pygame.display.flip()
            self.clock.tick(self.fps)

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    # ゲームの設定
    GRID_WIDTH = 100    # グリッドの幅
    GRID_HEIGHT = 80   # グリッドの高さ
    CELL_SIZE = 10     # 各セルのサイズ（ピクセル）

    # ゲームを開始
    game_ui = GameUI(GRID_WIDTH, GRID_HEIGHT, CELL_SIZE)
    game_ui.run()
