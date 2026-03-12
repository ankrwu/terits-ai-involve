"""
俄罗斯方块定义 - 7种标准方块
"""
from typing import List, Tuple
from enum import Enum


class PieceType(Enum):
    """方块类型枚举"""
    I = 'I'
    O = 'O'
    T = 'T'
    S = 'S'
    Z = 'Z'
    J = 'J'
    L = 'L'


# 标准颜色 (RGB)
PIECE_COLORS = {
    PieceType.I: (0, 255, 255),    # 青色
    PieceType.O: (255, 255, 0),    # 黄色
    PieceType.T: (128, 0, 128),    # 紫色
    PieceType.S: (0, 255, 0),      # 绿色
    PieceType.Z: (255, 0, 0),      # 红色
    PieceType.J: (0, 0, 255),      # 蓝色
    PieceType.L: (255, 165, 0),    # 橙色
}

# 方块形状定义 - 每个方块的所有旋转状态
# 使用相对坐标表示，(0,0) 为旋转中心
PIECE_SHAPES = {
    PieceType.I: [
        # 水平
        [(0, 0), (1, 0), (2, 0), (3, 0)],
        # 垂直
        [(0, 0), (0, 1), (0, 2), (0, 3)],
        # 水平 (重复，I型方块只有2种状态)
        [(0, 0), (1, 0), (2, 0), (3, 0)],
        [(0, 0), (0, 1), (0, 2), (0, 3)],
    ],
    PieceType.O: [
        # O型方块只有一种旋转状态
        [(0, 0), (1, 0), (0, 1), (1, 1)],
        [(0, 0), (1, 0), (0, 1), (1, 1)],
        [(0, 0), (1, 0), (0, 1), (1, 1)],
        [(0, 0), (1, 0), (0, 1), (1, 1)],
    ],
    PieceType.T: [
        # T朝上
        [(1, 0), (0, 1), (1, 1), (2, 1)],
        # T朝右
        [(0, 0), (0, 1), (1, 1), (0, 2)],
        # T朝下
        [(0, 0), (1, 0), (2, 0), (1, 1)],
        # T朝左
        [(1, 0), (0, 1), (1, 1), (1, 2)],
    ],
    PieceType.S: [
        # S水平
        [(1, 0), (2, 0), (0, 1), (1, 1)],
        # S垂直
        [(0, 0), (0, 1), (1, 1), (1, 2)],
        # S水平
        [(1, 0), (2, 0), (0, 1), (1, 1)],
        # S垂直
        [(0, 0), (0, 1), (1, 1), (1, 2)],
    ],
    PieceType.Z: [
        # Z水平
        [(0, 0), (1, 0), (1, 1), (2, 1)],
        # Z垂直
        [(1, 0), (0, 1), (1, 1), (0, 2)],
        # Z水平
        [(0, 0), (1, 0), (1, 1), (2, 1)],
        # Z垂直
        [(1, 0), (0, 1), (1, 1), (0, 2)],
    ],
    PieceType.J: [
        # J朝上
        [(0, 0), (0, 1), (1, 1), (2, 1)],
        # J朝右
        [(1, 0), (2, 0), (1, 1), (1, 2)],
        # J朝下
        [(0, 0), (1, 0), (2, 0), (2, 1)],
        # J朝左
        [(0, 0), (0, 1), (0, 2), (1, 0)],
    ],
    PieceType.L: [
        # L朝上
        [(2, 0), (0, 1), (1, 1), (2, 1)],
        # L朝右
        [(1, 0), (1, 1), (1, 2), (2, 2)],
        # L朝下
        [(0, 0), (1, 0), (2, 0), (0, 1)],
        # L朝左
        [(0, 0), (1, 0), (0, 1), (0, 2)],
    ],
}


class Piece:
    """俄罗斯方块类"""
    
    def __init__(self, piece_type: PieceType, rotation: int = 0):
        self.piece_type = piece_type
        self.rotation = rotation % 4
        self.color = PIECE_COLORS[piece_type]
    
    def get_blocks(self) -> List[Tuple[int, int]]:
        """获取当前旋转状态下的方块坐标"""
        return PIECE_SHAPES[self.piece_type][self.rotation]
    
    def rotate(self, times: int = 1) -> 'Piece':
        """旋转方块，返回新实例"""
        new_rotation = (self.rotation + times) % 4
        return Piece(self.piece_type, new_rotation)
    
    def get_all_rotations(self) -> List['Piece']:
        """获取所有可能的旋转状态"""
        rotations = []
        seen = set()
        for r in range(4):
            piece = Piece(self.piece_type, r)
            blocks = tuple(sorted(piece.get_blocks()))
            if blocks not in seen:
                seen.add(blocks)
                rotations.append(piece)
        return rotations
    
    @property
    def width(self) -> int:
        """方块的宽度"""
        blocks = self.get_blocks()
        return max(x for x, _ in blocks) - min(x for x, _ in blocks) + 1
    
    @property
    def height(self) -> int:
        """方块的高度"""
        blocks = self.get_blocks()
        return max(y for _, y in blocks) - min(y for _, y in blocks) + 1
    
    def __repr__(self):
        return f"Piece({self.piece_type.value}, rotation={self.rotation})"


def get_all_piece_types() -> List[PieceType]:
    """获取所有方块类型"""
    return list(PieceType)


def create_random_piece(piece_type: PieceType = None) -> Piece:
    """创建随机方块或指定类型的方块"""
    import random
    if piece_type is None:
        piece_type = random.choice(get_all_piece_types())
    return Piece(piece_type)
