"""
游戏主类 - 管理游戏状态和游戏流程
"""
from typing import List, Tuple, Optional, Dict, Any
from enum import Enum
import random

from .pieces import Piece, PieceType, get_all_piece_types
from .board import Board


class GameState(Enum):
    """游戏状态枚举"""
    IDLE = 'idle'
    PLAYING = 'playing'
    PAUSED = 'paused'
    GAME_OVER = 'game_over'


class Game:
    """俄罗斯方块游戏主类"""
    
    # 分数计算
    SCORE_VALUES = {
        1: 100,   # 消除1行
        2: 300,   # 消除2行
        3: 500,   # 消除3行
        4: 800,   # 消除4行 (Tetris)
    }
    
    def __init__(self, seed: Optional[int] = None):
        """
        初始化游戏
        
        Args:
            seed: 随机种子，用于可重复的游戏
        """
        self.board = Board()
        self.state = GameState.IDLE
        self.score = 0
        self.lines_cleared = 0
        self.level = 1
        
        # 当前方块
        self.current_piece: Optional[Piece] = None
        self.piece_x: int = 0
        self.piece_y: int = 0
        
        # 下一个方块
        self.next_piece: Optional[Piece] = None
        
        # 方块袋（用于公平随机）
        self.bag: List[PieceType] = []
        
        # 随机数生成器
        self.rng = random.Random(seed)
        
        # 统计
        self.pieces_placed = 0
        self.move_count = 0
        
        # 上次消除的行（用于特效）
        self._last_clearing_lines: List[int] = []
    
    def start(self) -> None:
        """开始新游戏"""
        self.board = Board()
        self.state = GameState.PLAYING
        self.score = 0
        self.lines_cleared = 0
        self.level = 1
        self.pieces_placed = 0
        self.move_count = 0
        self.bag = []
        
        # 生成第一个和下一个方块
        self.next_piece = self._generate_piece()
        self._spawn_piece()
    
    def _generate_piece(self) -> Piece:
        """使用7-bag系统生成随机方块"""
        if not self.bag:
            self.bag = get_all_piece_types()
            self.rng.shuffle(self.bag)
        
        piece_type = self.bag.pop()
        return Piece(piece_type)
    
    def _spawn_piece(self) -> bool:
        """
        生成新方块到顶部
        
        Returns:
            是否成功生成（失败表示游戏结束）
        """
        self.current_piece = self.next_piece
        self.next_piece = self._generate_piece()
        
        if self.current_piece is None:
            return False
        
        # 计算初始位置（居中）
        blocks = self.current_piece.get_blocks()
        min_x = min(x for x, y in blocks)
        max_x = max(x for x, y in blocks)
        piece_width = max_x - min_x + 1
        
        self.piece_x = (Board.WIDTH - piece_width) // 2 - min_x
        self.piece_y = 0  # 从顶部开始
        
        # 检查是否能放置
        if not self.board.is_valid_position(blocks, self.piece_x, self.piece_y):
            self.state = GameState.GAME_OVER
            return False
        
        return True
    
    # ==================== 方块操作 ====================
    
    def move_left(self) -> bool:
        """向左移动方块"""
        if self.state != GameState.PLAYING or self.current_piece is None:
            return False
        
        blocks = self.current_piece.get_blocks()
        if self.board.is_valid_position(blocks, self.piece_x - 1, self.piece_y):
            self.piece_x -= 1
            self.move_count += 1
            return True
        return False
    
    def move_right(self) -> bool:
        """向右移动方块"""
        if self.state != GameState.PLAYING or self.current_piece is None:
            return False
        
        blocks = self.current_piece.get_blocks()
        if self.board.is_valid_position(blocks, self.piece_x + 1, self.piece_y):
            self.piece_x += 1
            self.move_count += 1
            return True
        return False
    
    def move_down(self) -> bool:
        """向下移动方块（软降）"""
        if self.state != GameState.PLAYING or self.current_piece is None:
            return False
        
        blocks = self.current_piece.get_blocks()
        if self.board.is_valid_position(blocks, self.piece_x, self.piece_y + 1):
            self.piece_y += 1
            return True
        return False
    
    def rotate_cw(self) -> bool:
        """顺时针旋转方块"""
        if self.state != GameState.PLAYING or self.current_piece is None:
            return False
        
        rotated = self.current_piece.rotate(1)
        blocks = rotated.get_blocks()
        
        if self.board.is_valid_position(blocks, self.piece_x, self.piece_y):
            self.current_piece = rotated
            self.move_count += 1
            return True
        return False
    
    def rotate_ccw(self) -> bool:
        """逆时针旋转方块"""
        if self.state != GameState.PLAYING or self.current_piece is None:
            return False
        
        rotated = self.current_piece.rotate(-1)
        blocks = rotated.get_blocks()
        
        if self.board.is_valid_position(blocks, self.piece_x, self.piece_y):
            self.current_piece = rotated
            self.move_count += 1
            return True
        return False
    
    def hard_drop(self) -> int:
        """
        硬降 - 直接落到底部
        
        Returns:
            下落的格数
        """
        if self.state != GameState.PLAYING or self.current_piece is None:
            return 0
        
        blocks = self.current_piece.get_blocks()
        drop_distance = 0
        
        while self.board.is_valid_position(blocks, self.piece_x, self.piece_y + 1):
            self.piece_y += 1
            drop_distance += 1
        
        self._lock_piece()
        return drop_distance
    
    def _lock_piece(self) -> int:
        """
        锁定当前方块
        
        Returns:
            消除的行数
        """
        if self.current_piece is None:
            return 0
        
        blocks = self.current_piece.get_blocks()
        color_value = ord(self.current_piece.piece_type.value)  # 使用字母ASCII码作为颜色值
        
        # 放置方块
        self.board.place_piece(blocks, self.piece_x, self.piece_y, color_value)
        self.pieces_placed += 1
        
        # 记录消除的行（用于特效）
        self._last_clearing_lines = self.board.get_complete_lines()
        
        # 消除行
        lines = self.board.clear_lines()
        if lines > 0:
            self.lines_cleared += lines
            self.score += self.SCORE_VALUES.get(lines, lines * 100) * self.level
            
            # 升级（每10行升一级）
            self.level = self.lines_cleared // 10 + 1
        else:
            # 没有消除行，清空记录
            self._last_clearing_lines = []
        
        # 生成新方块
        self._spawn_piece()
        
        return lines
    
    def tick(self) -> Optional[int]:
        """
        游戏时钟tick，自动下落
        
        Returns:
            如果消除行则返回消除的行数，否则返回None
        """
        if self.state != GameState.PLAYING:
            return None
        
        if not self.move_down():
            # 无法下移，锁定方块
            return self._lock_piece()
        
        return None
    
    # ==================== 状态查询 ====================
    
    def get_state(self) -> Dict[str, Any]:
        """获取游戏状态快照"""
        return {
            'board': [row[:] for row in self.board.grid],
            'current_piece': {
                'type': self.current_piece.piece_type.value if self.current_piece else None,
                'rotation': self.current_piece.rotation if self.current_piece else None,
                'x': self.piece_x,
                'y': self.piece_y,
            } if self.current_piece else None,
            'next_piece': {
                'type': self.next_piece.piece_type.value if self.next_piece else None,
            } if self.next_piece else None,
            'score': self.score,
            'lines': self.lines_cleared,
            'level': self.level,
            'state': self.state.value,
            'pieces_placed': self.pieces_placed,
            'ghost_y': self.get_ghost_position() if self.current_piece else None,
            'clearing_lines': self._last_clearing_lines,
        }
    
    def get_ghost_position(self) -> int:
        """获取幽灵方块位置（硬降后的Y坐标）"""
        if self.current_piece is None:
            return self.piece_y
        
        blocks = self.current_piece.get_blocks()
        return self.board.get_drop_position(blocks, self.piece_x)
    
    def is_game_over(self) -> bool:
        """游戏是否结束"""
        return self.state == GameState.GAME_OVER
    
    def pause(self) -> None:
        """暂停游戏"""
        if self.state == GameState.PLAYING:
            self.state = GameState.PAUSED
    
    def resume(self) -> None:
        """恢复游戏"""
        if self.state == GameState.PAUSED:
            self.state = GameState.PLAYING
    
    def simulate_move(self, x: int, rotation: int) -> Tuple[Board, int]:
        """
        模拟移动并返回结果棋盘和消除行数
        
        Args:
            x: 目标X坐标
            rotation: 目标旋转次数
            
        Returns:
            (新棋盘, 消除行数)
        """
        if self.current_piece is None:
            return self.board.copy(), 0
        
        # 创建临时棋盘
        test_board = self.board.copy()
        
        # 应用旋转
        test_piece = self.current_piece.rotate(rotation)
        blocks = test_piece.get_blocks()
        
        # 找到落地位置
        drop_y = test_board.get_drop_position(blocks, x)
        
        # 放置方块
        color_value = ord(self.current_piece.piece_type.value)
        test_board.place_piece(blocks, x, drop_y, color_value)
        
        # 消除行
        lines = test_board.clear_lines()
        
        return test_board, lines
    
    def __repr__(self):
        return f"Game(state={self.state.value}, score={self.score}, pieces={self.pieces_placed})"
