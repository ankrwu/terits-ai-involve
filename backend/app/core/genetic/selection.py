"""
选择操作 - 锦标赛选择
"""
from typing import List
import random

from .chromosome import Chromosome


def tournament_selection(
    population: List[Chromosome],
    tournament_size: int = 3,
) -> Chromosome:
    """
    锦标赛选择

    从种群中随机选择 tournament_size 个个体，返回其中适应度最高的

    Args:
        population: 种群列表
        tournament_size: 锦标赛大小

    Returns:
        选中的染色体
    """
    # 随机选择 tournament_size 个个体
    candidates = random.sample(population, min(tournament_size, len(population)))

    # 返回适应度最高的
    return max(candidates, key=lambda c: c.fitness)


def roulette_wheel_selection(population: List[Chromosome]) -> Chromosome:
    """
    轮盘赌选择

    按适应度比例选择个体，适应度越高被选中的概率越大

    Args:
        population: 种群列表

    Returns:
        选中的染色体
    """
    # 计算总适应度（确保非负）
    min_fitness = min(c.fitness for c in population)
    adjusted_fitnesses = [c.fitness - min_fitness + 1 for c in population]
    total_fitness = sum(adjusted_fitnesses)

    if total_fitness == 0:
        return random.choice(population)

    # 轮盘选择
    r = random.uniform(0, total_fitness)
    cumulative = 0

    for chromosome, fitness in zip(population, adjusted_fitnesses):
        cumulative += fitness
        if cumulative >= r:
            return chromosome

    return population[-1]


def rank_selection(population: List[Chromosome]) -> Chromosome:
    """
    排名选择

    按适应度排名选择，排名越高被选中的概率越大

    Args:
        population: 种群列表

    Returns:
        选中的染色体
    """
    # 按适应度排序
    sorted_pop = sorted(population, key=lambda c: c.fitness)

    # 计算排名权重（线性）
    n = len(sorted_pop)
    weights = [(i + 1) for i in range(n)]  # 1, 2, 3, ..., n
    total_weight = sum(weights)

    # 按权重选择
    r = random.uniform(0, total_weight)
    cumulative = 0

    for chromosome, weight in zip(sorted_pop, weights):
        cumulative += weight
        if cumulative >= r:
            return chromosome

    return sorted_pop[-1]
