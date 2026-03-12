"""
种群管理 - 管理染色体种群
"""
from typing import List, Optional, Tuple
import random

from .chromosome import Chromosome


class Population:
    """
    遗传算法种群
    管理一组染色体，提供选择、进化等操作
    """

    def __init__(
        self,
        size: int = 50,
        generation: int = 0,
        chromosomes: Optional[List[Chromosome]] = None
    ):
        """
        初始化种群

        Args:
            size: 种群大小
            generation: 当前代数
            chromosomes: 已有的染色体列表（如果提供，则忽略size参数）
        """
        self.generation = generation
        self.best_fitness_history: List[float] = []
        self.avg_fitness_history: List[float] = []

        if chromosomes is not None:
            self.chromosomes = chromosomes
            self.size = len(chromosomes)
        else:
            self.size = size
            self.chromosomes = [
                Chromosome.random(generation=generation)
                for _ in range(size)
            ]

    def get_best(self) -> Chromosome:
        """获取适应度最高的染色体"""
        return max(self.chromosomes, key=lambda c: c.fitness)

    def get_worst(self) -> Chromosome:
        """获取适应度最低的染色体"""
        return min(self.chromosomes, key=lambda c: c.fitness)

    def get_average_fitness(self) -> float:
        """获取平均适应度"""
        if not self.chromosomes:
            return 0.0
        return sum(c.fitness for c in self.chromosomes) / len(self.chromosomes)

    def sort_by_fitness(self, reverse: bool = True) -> List[Chromosome]:
        """
        按适应度排序

        Args:
            reverse: True为降序，False为升序

        Returns:
            排序后的染色体列表
        """
        return sorted(self.chromosomes, key=lambda c: c.fitness, reverse=reverse)

    def record_stats(self):
        """记录当前代的统计数据"""
        self.best_fitness_history.append(self.get_best().fitness)
        self.avg_fitness_history.append(self.get_average_fitness())

    def evolve(
        self,
        elite_count: int = 2,
        mutation_rate: float = 0.1,
        mutation_strength: float = 0.2,
        crossover_rate: float = 0.8,
        tournament_size: int = 3,
    ) -> 'Population':
        """
        进化到下一代

        Args:
            elite_count: 精英保留数量
            mutation_rate: 变异概率
            mutation_strength: 变异强度
            crossover_rate: 交叉概率
            tournament_size: 锦标赛选择的大小

        Returns:
            新一代种群
        """
        from .selection import tournament_selection
        from .crossover import arithmetic_crossover
        from .mutation import gaussian_mutation

        # 记录统计
        self.record_stats()

        # 排序
        sorted_chromosomes = self.sort_by_fitness()

        # 精英保留
        new_chromosomes = [c.copy() for c in sorted_chromosomes[:elite_count]]

        # 生成新个体
        while len(new_chromosomes) < self.size:
            # 选择父代
            parent1 = tournament_selection(self.chromosomes, tournament_size)
            parent2 = tournament_selection(self.chromosomes, tournament_size)

            # 交叉
            if random.random() < crossover_rate:
                child = arithmetic_crossover(parent1, parent2)
            else:
                child = parent1.copy()

            # 变异
            if random.random() < mutation_rate:
                child = gaussian_mutation(child, mutation_strength)

            # 设置代数
            child.generation = self.generation + 1
            child.fitness = 0.0  # 重置适应度

            new_chromosomes.append(child)

        return Population(
            size=self.size,
            generation=self.generation + 1,
            chromosomes=new_chromosomes
        )

    def __len__(self):
        return len(self.chromosomes)

    def __iter__(self):
        return iter(self.chromosomes)

    def __getitem__(self, index):
        return self.chromosomes[index]

    def __repr__(self):
        best = self.get_best()
        avg = self.get_average_fitness()
        return f"Population(gen={self.generation}, size={self.size}, best={best.fitness:.2f}, avg={avg:.2f})"
