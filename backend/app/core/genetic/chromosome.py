"""
染色体编码 - 遗传算法的核心数据结构
"""
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
import random
import json


@dataclass
class Chromosome:
    """
    遗传算法染色体
    包含7个特征的权重，用于评估俄罗斯方块放置位置
    """
    # 7个特征权重
    lines_cleared: float = 0.0      # 消除行数权重
    holes: float = 0.0              # 空洞数权重
    bumpiness: float = 0.0          # 平整度权重
    aggregate_height: float = 0.0   # 聚合高度权重
    complete_lines: float = 0.0     # 完成行数权重
    max_height: float = 0.0         # 最大高度权重
    wells: float = 0.0              # 井数量权重

    # 元数据
    fitness: float = 0.0            # 适应度值
    generation: int = 0             # 所属代数
    id: str = field(default_factory=lambda: str(random.randint(100000, 999999)))

    FEATURE_NAMES = [
        'lines_cleared',
        'holes',
        'bumpiness',
        'aggregate_height',
        'complete_lines',
        'max_height',
        'wells',
    ]

    def __post_init__(self):
        """初始化后处理"""
        if not self.id:
            self.id = str(random.randint(100000, 999999))

    def to_list(self) -> List[float]:
        """转换为权重列表"""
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
    def from_list(cls, values: List[float], generation: int = 0, fitness: float = 0.0) -> 'Chromosome':
        """从列表创建染色体"""
        if len(values) != 7:
            raise ValueError(f"Expected 7 values, got {len(values)}")

        return cls(
            lines_cleared=values[0],
            holes=values[1],
            bumpiness=values[2],
            aggregate_height=values[3],
            complete_lines=values[4],
            max_height=values[5],
            wells=values[6],
            generation=generation,
            fitness=fitness,
        )

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'id': self.id,
            'weights': {
                name: getattr(self, name)
                for name in self.FEATURE_NAMES
            },
            'fitness': self.fitness,
            'generation': self.generation,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Chromosome':
        """从字典创建染色体"""
        weights = data.get('weights', {})
        return cls(
            id=data.get('id', ''),
            lines_cleared=weights.get('lines_cleared', 0.0),
            holes=weights.get('holes', 0.0),
            bumpiness=weights.get('bumpiness', 0.0),
            aggregate_height=weights.get('aggregate_height', 0.0),
            complete_lines=weights.get('complete_lines', 0.0),
            max_height=weights.get('max_height', 0.0),
            wells=weights.get('wells', 0.0),
            fitness=data.get('fitness', 0.0),
            generation=data.get('generation', 0),
        )

    def to_json(self) -> str:
        """转换为JSON字符串"""
        return json.dumps(self.to_dict(), indent=2)

    @classmethod
    def from_json(cls, json_str: str) -> 'Chromosome':
        """从JSON字符串创建染色体"""
        return cls.from_dict(json.loads(json_str))

    @classmethod
    def random(cls, generation: int = 0, weight_range: tuple = (-1.0, 1.0)) -> 'Chromosome':
        """
        创建随机染色体

        Args:
            generation: 所属代数
            weight_range: 权重范围 (min, max)

        Returns:
            随机初始化的染色体
        """
        min_w, max_w = weight_range
        return cls(
            lines_cleared=random.uniform(min_w, max_w),
            holes=random.uniform(min_w, max_w),
            bumpiness=random.uniform(min_w, max_w),
            aggregate_height=random.uniform(min_w, max_w),
            complete_lines=random.uniform(min_w, max_w),
            max_height=random.uniform(min_w, max_w),
            wells=random.uniform(min_w, max_w),
            generation=generation,
        )

    @classmethod
    def default(cls) -> 'Chromosome':
        """
        创建默认染色体（基于已知良好的权重）
        这些权重是经过简单调优的基准值
        """
        return cls(
            lines_cleared=0.760666,
            holes=-0.35663,
            bumpiness=-0.184483,
            aggregate_height=-0.510066,
            complete_lines=0.0,
            max_height=-0.184483,
            wells=-0.1,
        )

    def copy(self) -> 'Chromosome':
        """创建染色体副本"""
        return Chromosome.from_dict(self.to_dict())

    def __iter__(self):
        """支持迭代"""
        return iter(self.to_list())

    def __len__(self):
        """返回特征数量"""
        return 7

    def __repr__(self):
        return f"Chromosome(fitness={self.fitness:.2f}, gen={self.generation})"
