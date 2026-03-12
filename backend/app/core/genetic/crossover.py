"""
交叉操作 - 算术交叉
"""
from typing import Tuple
import random

from .chromosome import Chromosome


def arithmetic_crossover(
    parent1: Chromosome,
    parent2: Chromosome,
    alpha: float = None,
) -> Chromosome:
    """
    算术交叉

    子代基因 = α * 父代1 + (1-α) * 父代2

    Args:
        parent1: 父代1
        parent2: 父代2
        alpha: 混合系数，None则随机

    Returns:
        子代染色体
    """
    if alpha is None:
        alpha = random.uniform(0, 1)

    weights1 = parent1.to_list()
    weights2 = parent2.to_list()

    # 算术交叉
    child_weights = [
        alpha * w1 + (1 - alpha) * w2
        for w1, w2 in zip(weights1, weights2)
    ]

    return Chromosome.from_list(
        child_weights,
        generation=max(parent1.generation, parent2.generation) + 1
    )


def uniform_crossover(
    parent1: Chromosome,
    parent2: Chromosome,
    crossover_rate: float = 0.5,
) -> Chromosome:
    """
    均匀交叉

    每个基因以 crossover_rate 的概率从父代1获取，否则从父代2获取

    Args:
        parent1: 父代1
        parent2: 父代2
        crossover_rate: 选择父代1基因的概率

    Returns:
        子代染色体
    """
    weights1 = parent1.to_list()
    weights2 = parent2.to_list()

    child_weights = [
        w1 if random.random() < crossover_rate else w2
        for w1, w2 in zip(weights1, weights2)
    ]

    return Chromosome.from_list(
        child_weights,
        generation=max(parent1.generation, parent2.generation) + 1
    )


def blx_alpha_crossover(
    parent1: Chromosome,
    parent2: Chromosome,
    alpha: float = 0.5,
) -> Chromosome:
    """
    BLX-α 交叉 (Blend Crossover)

    在父代基因值扩展的范围内随机选择子代基因
    扩展范围 = [min - α*range, max + α*range]

    Args:
        parent1: 父代1
        parent2: 父代2
        alpha: 扩展系数

    Returns:
        子代染色体
    """
    weights1 = parent1.to_list()
    weights2 = parent2.to_list()

    child_weights = []
    for w1, w2 in zip(weights1, weights2):
        min_w = min(w1, w2)
        max_w = max(w1, w2)
        range_w = max_w - min_w

        # 扩展范围
        low = min_w - alpha * range_w
        high = max_w + alpha * range_w

        # 随机选择
        child_weights.append(random.uniform(low, high))

    return Chromosome.from_list(
        child_weights,
        generation=max(parent1.generation, parent2.generation) + 1
    )


def two_point_crossover(
    parent1: Chromosome,
    parent2: Chromosome,
) -> Tuple[Chromosome, Chromosome]:
    """
    双点交叉

    在两个随机点之间交换基因

    Args:
        parent1: 父代1
        parent2: 父代2

    Returns:
        两个子代染色体
    """
    weights1 = parent1.to_list()
    weights2 = parent2.to_list()

    n = len(weights1)
    point1 = random.randint(0, n - 1)
    point2 = random.randint(point1, n - 1)

    child1_weights = weights1[:point1] + weights2[point1:point2] + weights1[point2:]
    child2_weights = weights2[:point1] + weights1[point1:point2] + weights2[point2:]

    gen = max(parent1.generation, parent2.generation) + 1
    return (
        Chromosome.from_list(child1_weights, generation=gen),
        Chromosome.from_list(child2_weights, generation=gen),
    )
