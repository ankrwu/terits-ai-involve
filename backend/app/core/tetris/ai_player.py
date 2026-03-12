"""
AI玩家 - 使用染色体权重评估最佳放置位置
"""
from typing import List, Tuple, Dict, Optional
from dataclasses import dataclass
import copy

from .pieces import Piece, PieceType
from .board import Board
from .game import Game


@dataclass
class Chromosome:
    """
    遗传算法染色体
    包含7个特征的权重
    """
    lines_cleared: float = 1.0    # 消除行数权重
    holes: float = -1.0           # 空洞数权重（负值表示惩罚）
    bumpiness: float = -1.0       # 平整度权重（负值表示惩罚）
    aggregate_height: float = -0.5  # 聚合高度权重
    complete_lines: float = 1.0   # 完成行数权重
    max_height: float = -1.0      # 最大高度权重（负值表示惩罚）
    wells: float = -0.5           # 井数量权重
    
    def to_list(self) -> List[float]:
        """转换为列表"""
        return [
            self.lines_cleared,
            self.holes,
            self.bumpiness,
            self.aggregate_height,
            self.complete_lines,
            self.max_height,
            self.wells,
        ]
    
    @classmethod
    def from_list(cls, values: List[float]) -> 'Chromosome':
        """从列表创建"""
        return cls(
            lines_cleared=values[0],
            holes=values[1],
            bumpiness=values[2],
            aggregate_height=values[3],
            complete_lines=values[4],
            max_height=values[5],
            wells=values[6],
        )
    
    def __iter__(self):
        """支持迭代"""
        return iter(self.to_list())


@dataclass
class Move:
    """表示一个移动操作"""
    x: int              # 目标X坐标
    rotation: int       # 旋转次数 (0-3)
    score: float        # 评估分数
    
    def __repr__(self):
        return f"Move(x={self.x}, rot={self.rotation}, score={self.score:.2f})"


class AIPlayer:
    """
    AI玩家
    使用染色体权重评估所有可能的放置位置，选择最优解
    """
    
    def __init__(self, chromosome: Optional[Chromosome] = None):
        """
        初始化AI玩家
        
        Args:
            chromosome: 染色体权重，None则使用默认值
        """
        self.chromosome = chromosome or Chromosome()
        self.last_move: Optional[Move] = None
    
    def evaluate_board(self, board: Board, lines_cleared: int) -> float:
        """
        评估棋盘状态
        
        Args:
            board: 要评估的棋盘
            lines_cleared: 这次移动消除的行数
            
        Returns:
            评估分数（越高越好）
        """
        features = board.calculate_features()
        features['lines_cleared'] = lines_cleared
        
        # 加权求和
        score = 0.0
        score += self.chromosome.lines_cleared * features['lines_cleared']
        score += self.chromosome.holes * features['holes']
        score += self.chromosome.bumpiness * features['bumpiness']
        score += self.chromosome.aggregate_height * features['aggregate_height']
        score += self.chromosome.complete_lines * features['complete_lines']
        score += self.chromosome.max_height * features['max_height']
        score += self.chromosome.wells * features['wells']
        
        return score
    
    def get_best_move(self, game: Game) -> Optional[Move]:
        """
        获取最佳移动
        
        Args:
            game: 当前游戏实例
            
        Returns:
            最佳移动，如果没有可用移动则返回None
        """
        if game.current_piece is None:
            return None
        
        current_piece = game.current_piece
        all_moves = []
        
        # 尝试所有可能的旋转
        for rotation in range(4):
            rotated_piece = current_piece.rotate(rotation)
            blocks = rotated_piece.get_blocks()
            
            # 计算方块的最小和最大X坐标
            min_x = min(x for x, y in blocks)
            max_x = max(x for x, y in blocks)
            piece_width = max_x - min_x + 1
            
            # 尝试所有可能的X位置
            for x in range(-min_x, Board.WIDTH - max_x):
                # 检查是否可以放置在这个X位置
                if not game.board.is_valid_position(blocks, x, 0):
                    continue
                
                # 模拟硬降
                test_board, lines = game.simulate_move(x, rotation)
                
                # 评估结果
                score = self.evaluate_board(test_board, lines)
                
                all_moves.append(Move(x=x, rotation=rotation, score=score))
        
        if not all_moves:
            return None
        
        # 选择得分最高的移动
        best_move = max(all_moves, key=lambda m: m.score)
        self.last_move = best_move
        
        return best_move
    
    def get_move_sequence(self, game: Game) -> List[str]:
        """
        获取执行最佳移动所需的操作序列
        
        Args:
            game: 当前游戏实例
            
        Returns:
            操作列表，如 ['rotate', 'left', 'left', 'drop']
        """
        best_move = self.get_best_move(game)
        if best_move is None:
            return []
        
        moves = []
        current_piece = game.current_piece
        current_x = game.piece_x
        current_rotation = game.current_piece.rotation
        
        # 旋转操作
        rotation_needed = (best_move.rotation - current_rotation) % 4
        if rotation_needed == 3:
            moves.append('rotate_ccw')  # 逆时针旋转1次比顺时针3次更快
        else:
            for _ in range(rotation_needed):
                moves.append('rotate_cw')
        
        # 水平移动
        x_diff = best_move.x - current_x
        if x_diff < 0:
            for _ in range(abs(x_diff)):
                moves.append('left')
        elif x_diff > 0:
            for _ in range(x_diff):
                moves.append('right')
        
        # 硬降
        moves.append('hard_drop')
        
        return moves
    
    def play_step(self, game: Game) -> Tuple[bool, int]:
        """
        执行一步AI操作
        
        Args:
            game: 游戏实例
            
        Returns:
            (是否继续游戏, 消除的行数)
        """
        if game.is_game_over():
            return False, 0
        
        moves = self.get_move_sequence(game)
        
        for move in moves:
            if move == 'left':
                game.move_left()
            elif move == 'right':
                game.move_right()
            elif move == 'rotate_cw':
                game.rotate_cw()
            elif move == 'rotate_ccw':
                game.rotate_ccw()
            elif move == 'hard_drop':
                lines = game.hard_drop()
                return not game.is_game_over(), lines
        
        # 如果没有硬降（不应该发生），手动硬降
        lines = game.hard_drop()
        return not game.is_game_over(), lines
    
    def play_game(self, game: Game, max_moves: int = 10000) -> Dict:
        """
        玩完整局游戏
        
        Args:
            game: 游戏实例
            max_moves: 最大移动次数（防止无限循环）
            
        Returns:
            游戏统计信息
        """
        game.start()
        
        moves_made = 0
        total_lines = 0
        
        while not game.is_game_over() and moves_made < max_moves:
            _, lines = self.play_step(game)
            total_lines += lines
            moves_made += 1
        
        return {
            'score': game.score,
            'lines': total_lines,
            'pieces': game.pieces_placed,
            'moves': moves_made,
            'game_over': game.is_game_over(),
        }


# 默认染色体权重（经过调优的基础值）
DEFAULT_CHROMOSOME = Chromosome(
    lines_cleared=0.760666,
    holes=-0.35663,
    bumpiness=-0.184483,
    aggregate_height=-0.510066,
    complete_lines=0.0,  # 与lines_cleared重复
    max_height=-0.184483,
    wells=-0.1,
)
