"""
游戏板类 - 管理棋盘状态和游戏特征计算
"""
from typing import List, Tuple, Optional
import copy


class Board:
    """俄罗斯方块游戏板 - 10x20 标准尺寸"""
    
    WIDTH = 10
    HEIGHT = 20
    EMPTY = 0
    
    def __init__(self, grid: Optional[List[List[int]]] = None):
        """
        初始化游戏板
        
        Args:
            grid: 可选的初始棋盘状态，None则创建空棋盘
        """
        if grid is None:
            self.grid = [[self.EMPTY] * self.WIDTH for _ in range(self.HEIGHT)]
        else:
            self.grid = [row[:] for row in grid]  # 深拷贝
    
    def copy(self) -> 'Board':
        """创建棋盘副本"""
        return Board(self.grid)
    
    def is_valid_position(self, blocks: List[Tuple[int, int]], offset_x: int = 0, offset_y: int = 0) -> bool:
        """
        检查方块位置是否有效（在边界内且不与现有方块重叠）
        
        Args:
            blocks: 方块各单元的相对坐标
            offset_x: X轴偏移
            offset_y: Y轴偏移
            
        Returns:
            位置是否有效
        """
        for x, y in blocks:
            new_x = x + offset_x
            new_y = y + offset_y
            
            # 检查边界
            if new_x < 0 or new_x >= self.WIDTH:
                return False
            if new_y < 0 or new_y >= self.HEIGHT:
                return False
            
            # 检查碰撞
            if self.grid[new_y][new_x] != self.EMPTY:
                return False
        
        return True
    
    def place_piece(self, blocks: List[Tuple[int, int]], offset_x: int, offset_y: int, color_value: int) -> bool:
        """
        放置方块到棋盘上
        
        Args:
            blocks: 方块各单元的相对坐标
            offset_x: X轴偏移
            offset_y: Y轴偏移
            color_value: 方块的颜色值（非0表示已填充）
            
        Returns:
            是否成功放置
        """
        if not self.is_valid_position(blocks, offset_x, offset_y):
            return False
        
        for x, y in blocks:
            self.grid[y + offset_y][x + offset_x] = color_value
        
        return True
    
    def clear_lines(self) -> int:
        """
        消除已填满的行
        
        Returns:
            消除的行数
        """
        lines_cleared = 0
        new_grid = []
        
        for row in self.grid:
            if self.EMPTY in row:
                new_grid.append(row)
            else:
                lines_cleared += 1
        
        # 在顶部添加空行
        while len(new_grid) < self.HEIGHT:
            new_grid.insert(0, [self.EMPTY] * self.WIDTH)
        
        self.grid = new_grid
        return lines_cleared
    
    def get_complete_lines(self) -> List[int]:
        """
        返回所有完整行的行号列表（从顶部开始计数，0为第一行）
        
        Returns:
            完整行的行号列表
        """
        complete_lines = []
        for i, row in enumerate(self.grid):
            if self.EMPTY not in row:
                complete_lines.append(i)
        return complete_lines
    
    def get_drop_position(self, blocks: List[Tuple[int, int]], start_x: int) -> int:
        """
        获取方块硬降后的Y坐标
        
        Args:
            blocks: 方块各单元的相对坐标
            start_x: 方块的X坐标
            
        Returns:
            方块落地的Y坐标
        """
        for y in range(self.HEIGHT + 1):
            if not self.is_valid_position(blocks, start_x, y):
                return y - 1
        return self.HEIGHT - 1
    
    # ==================== 游戏特征计算 ====================
    
    def calculate_features(self) -> dict:
        """
        计算所有游戏特征，用于AI评估
        
        Returns:
            包含各项特征的字典
        """
        return {
            'lines_cleared': 0,  # 需要在游戏上下文中计算
            'holes': self.count_holes(),
            'bumpiness': self.calculate_bumpiness(),
            'aggregate_height': self.calculate_aggregate_height(),
            'complete_lines': self.count_complete_lines(),
            'max_height': self.get_max_height(),
            'wells': self.count_wells(),
        }
    
    def get_column_heights(self) -> List[int]:
        """获取每列的高度（从底部算起的填充高度）"""
        heights = []
        for x in range(self.WIDTH):
            height = 0
            for y in range(self.HEIGHT):
                if self.grid[y][x] != self.EMPTY:
                    height = self.HEIGHT - y
                    break
            heights.append(height)
        return heights
    
    def count_holes(self) -> int:
        """
        计算空洞数量
        空洞：被已填充格子覆盖的空格
        """
        holes = 0
        for x in range(self.WIDTH):
            found_block = False
            for y in range(self.HEIGHT):
                if self.grid[y][x] != self.EMPTY:
                    found_block = True
                elif found_block:
                    holes += 1
        return holes
    
    def calculate_bumpiness(self) -> int:
        """
        计算平整度（相邻列高度差的绝对值之和）
        值越小表示越平整
        """
        heights = self.get_column_heights()
        bumpiness = 0
        for i in range(len(heights) - 1):
            bumpiness += abs(heights[i] - heights[i + 1])
        return bumpiness
    
    def calculate_aggregate_height(self) -> int:
        """计算聚合高度（所有列高度之和）"""
        return sum(self.get_column_heights())
    
    def count_complete_lines(self) -> int:
        """计算已完成的行数"""
        count = 0
        for row in self.grid:
            if self.EMPTY not in row:
                count += 1
        return count
    
    def get_max_height(self) -> int:
        """获取最高列的高度"""
        return max(self.get_column_heights())
    
    def count_wells(self) -> int:
        """
        计算井的数量
        井：两侧都高于自己的列
        """
        heights = self.get_column_heights()
        wells = 0
        
        for i in range(self.WIDTH):
            left_height = heights[i - 1] if i > 0 else 0
            right_height = heights[i + 1] if i < self.WIDTH - 1 else 0
            current_height = heights[i]
            
            # 如果两侧都比当前列高，则形成井
            if left_height > current_height and right_height > current_height:
                well_depth = min(left_height, right_height) - current_height
                wells += well_depth
        
        return wells
    
    def is_game_over(self) -> bool:
        """检查游戏是否结束（顶部是否有方块）"""
        # 检查第0行和第1行是否有方块
        for y in range(2):
            for x in range(self.WIDTH):
                if self.grid[y][x] != self.EMPTY:
                    return True
        return False
    
    def get_filled_cells(self) -> List[Tuple[int, int]]:
        """获取所有已填充的格子坐标"""
        cells = []
        for y in range(self.HEIGHT):
            for x in range(self.WIDTH):
                if self.grid[y][x] != self.EMPTY:
                    cells.append((x, y))
        return cells
    
    def __repr__(self):
        return f"Board(lines={self.count_complete_lines()}, holes={self.count_holes()})"
    
    def __str__(self):
        """可视化棋盘"""
        result = []
        for row in self.grid:
            line = ''.join(['#' if cell else '.' for cell in row])
            result.append(line)
        return '\n'.join(result)
