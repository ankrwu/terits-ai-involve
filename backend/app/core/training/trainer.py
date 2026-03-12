"""
训练器 - 单进程训练逻辑
"""
from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass
import time
import random

from ..tetris.game import Game
from ..tetris.ai_player import AIPlayer, Chromosome as AIChromosome
from ..genetic.chromosome import Chromosome
from ..genetic.population import Population


@dataclass
class TrainingConfig:
    """训练配置"""
    population_size: int = 50          # 种群大小
    max_generations: int = 1000        # 最大代数
    games_per_individual: int = 3      # 每个个体玩的游戏数
    max_moves_per_game: int = 10000   # 每局游戏最大移动数

    elite_count: int = 2               # 精英保留数量
    tournament_size: int = 3           # 锦标赛大小
    crossover_rate: float = 0.8        # 交叉概率
    mutation_rate: float = 0.1         # 变异概率
    mutation_strength: float = 0.2     # 变异强度

    seed: Optional[int] = None         # 随机种子


class Trainer:
    """
    遗传算法训练器
    负责训练AI玩俄罗斯方块
    """

    def __init__(self, config: Optional[TrainingConfig] = None):
        """
        初始化训练器

        Args:
            config: 训练配置
        """
        self.config = config or TrainingConfig()
        self.population: Optional[Population] = None
        self.generation = 0
        self.is_running = False
        self.is_paused = False

        # 回调函数
        self.on_generation_complete: Optional[Callable] = None
        self.on_progress: Optional[Callable] = None

        # 统计数据
        self.stats = {
            'best_fitness': 0,
            'best_lines': 0,
            'best_score': 0,
            'total_games': 0,
            'start_time': None,
        }

    def evaluate_chromosome(self, chromosome: Chromosome) -> float:
        """
        评估单个染色体的适应度

        Args:
            chromosome: 要评估的染色体

        Returns:
            平均适应度（消除行数）
        """
        # 转换为AIPlayer使用的染色体格式
        ai_chromosome = AIChromosome(
            lines_cleared=chromosome.lines_cleared,
            holes=chromosome.holes,
            bumpiness=chromosome.bumpiness,
            aggregate_height=chromosome.aggregate_height,
            complete_lines=chromosome.complete_lines,
            max_height=chromosome.max_height,
            wells=chromosome.wells,
        )

        ai_player = AIPlayer(chromosome=ai_chromosome)
        total_lines = 0
        total_score = 0

        for game_num in range(self.config.games_per_individual):
            # 为每局游戏创建不同的随机种子
            seed = None
            if self.config.seed is not None:
                seed = self.config.seed + game_num

            game = Game(seed=seed)
            result = ai_player.play_game(game, max_moves=self.config.max_moves_per_game)

            total_lines += result['lines']
            total_score += result['score']
            self.stats['total_games'] += 1

        # 平均消除行数作为适应度
        avg_lines = total_lines / self.config.games_per_individual
        avg_score = total_score / self.config.games_per_individual

        # 更新最佳记录
        if avg_lines > self.stats['best_lines']:
            self.stats['best_lines'] = avg_lines
        if avg_score > self.stats['best_score']:
            self.stats['best_score'] = avg_score

        return avg_lines

    def evaluate_population(self) -> None:
        """评估整个种群的适应度"""
        for i, chromosome in enumerate(self.population.chromosomes):
            if self.is_paused:
                return

            fitness = self.evaluate_chromosome(chromosome)
            chromosome.fitness = fitness

            # 更新最佳适应度
            if fitness > self.stats['best_fitness']:
                self.stats['best_fitness'] = fitness

            # 进度回调
            if self.on_progress:
                self.on_progress({
                    'generation': self.generation,
                    'individual': i,
                    'total': self.population.size,
                    'fitness': fitness,
                })

    def initialize_population(self) -> None:
        """初始化种群"""
        self.population = Population(
            size=self.config.population_size,
            generation=0,
        )
        self.generation = 0
        self.stats['start_time'] = time.time()

    def run_generation(self) -> Dict[str, Any]:
        """
        运行一代

        Returns:
            代数统计信息
        """
        if self.population is None:
            self.initialize_population()

        # 评估适应度
        self.evaluate_population()

        if self.is_paused:
            return {}

        # 记录统计
        self.population.record_stats()
        best = self.population.get_best()
        avg = self.population.get_average_fitness()

        generation_stats = {
            'generation': self.generation,
            'best_fitness': best.fitness,
            'avg_fitness': avg,
            'best_chromosome': best.to_dict(),
            'stats': dict(self.stats),
        }

        # 回调
        if self.on_generation_complete:
            self.on_generation_complete(generation_stats)

        # 进化到下一代
        if self.generation < self.config.max_generations - 1:
            self.population = self.population.evolve(
                elite_count=self.config.elite_count,
                mutation_rate=self.config.mutation_rate,
                mutation_strength=self.config.mutation_strength,
                crossover_rate=self.config.crossover_rate,
                tournament_size=self.config.tournament_size,
            )
            self.generation += 1

        return generation_stats

    def train(self) -> Dict[str, Any]:
        """
        执行完整训练

        Returns:
            最终统计信息
        """
        self.is_running = True
        self.is_paused = False
        self.initialize_population()

        while self.is_running and self.generation < self.config.max_generations:
            if self.is_paused:
                time.sleep(0.1)
                continue

            self.run_generation()

        return {
            'generations': self.generation,
            'best_fitness': self.stats['best_fitness'],
            'best_chromosome': self.population.get_best().to_dict() if self.population else None,
            'stats': dict(self.stats),
        }

    def pause(self) -> None:
        """暂停训练"""
        self.is_paused = True

    def resume(self) -> None:
        """恢复训练"""
        self.is_paused = False

    def stop(self) -> None:
        """停止训练"""
        self.is_running = False
        self.is_paused = False

    def get_state(self) -> Dict[str, Any]:
        """获取当前状态"""
        best = self.population.get_best() if self.population else None
        return {
            'generation': self.generation,
            'max_generations': self.config.max_generations,
            'is_running': self.is_running,
            'is_paused': self.is_paused,
            'population_size': self.config.population_size,
            'best_fitness': best.fitness if best else 0,
            'best_chromosome': best.to_dict() if best else None,
            'stats': dict(self.stats),
        }
