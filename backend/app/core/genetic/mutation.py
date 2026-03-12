"""
变异操作 - 高斯变异
"""
import random

from .chromosome import Chromosome


def gaussian_mutation(
    chromosome: Chromosome,
    mutation_strength: float = 0.2,
    mutation_rate: float = None,
) -> Chromosome:
    """
    高斯变异

    对每个基因添加高斯噪声

    Args:
        chromosome: 要变异的染色体
        mutation_strength: 变异强度（标准差）
        mutation_rate: 每个基因的变异概率（None表示变异所有基因）

    Returns:
        变异后的染色体
    """
    weights = chromosome.to_list()
    new_weights = []

    for w in weights:
        if mutation_rate is None or random.random() < mutation_rate:
            # 添加高斯噪声
            noise = random.gauss(0, mutation_strength)
            new_w = w + noise
            new_weights.append(new_w)
        else:
            new_weights.append(w)

    new_chromosome = Chromosome.from_list(new_weights)
    new_chromosome.generation = chromosome.generation
    new_chromosome.id = chromosome.id  # 保留ID

    return new_chromosome


def uniform_mutation(
    chromosome: Chromosome,
    mutation_rate: float = 0.1,
    value_range: tuple = (-1.0, 1.0),
) -> Chromosome:
    """
    均匀变异

    以一定概率将基因重置为随机值

    Args:
        chromosome: 要变异的染色体
        mutation_rate: 每个基因的变异概率
        value_range: 新值的范围

    Returns:
        变异后的染色体
    """
    weights = chromosome.to_list()
    new_weights = []

    for w in weights:
        if random.random() < mutation_rate:
            # 替换为随机值
            new_w = random.uniform(value_range[0], value_range[1])
            new_weights.append(new_w)
        else:
            new_weights.append(w)

    new_chromosome = Chromosome.from_list(new_weights)
    new_chromosome.generation = chromosome.generation
    new_chromosome.id = chromosome.id

    return new_chromosome


def adaptive_mutation(
    chromosome: Chromosome,
    base_strength: float = 0.1,
    fitness: float = None,
    best_fitness: float = None,
    avg_fitness: float = None,
) -> Chromosome:
    """
    自适应变异

    根据适应度自动调整变异强度
    适应度低的个体变异强度大，适应度高的个体变异强度小

    Args:
        chromosome: 要变异的染色体
        base_strength: 基础变异强度
        fitness: 当前染色体的适应度
        best_fitness: 种群最佳适应度
        avg_fitness: 种群平均适应度

    Returns:
        变异后的染色体
    """
    if fitness is None:
        fitness = chromosome.fitness

    if best_fitness is None or avg_fitness is None:
        return gaussian_mutation(chromosome, base_strength)

    # 计算自适应强度
    if fitness >= avg_fitness:
        # 适应度高于平均，减小变异强度
        strength = base_strength * (best_fitness - fitness) / (best_fitness - avg_fitness + 0.001)
    else:
        # 适应度低于平均，增大变异强度
        strength = base_strength

    return gaussian_mutation(chromosome, max(strength, 0.01))


def creep_mutation(
    chromosome: Chromosome,
    mutation_rate: float = 0.1,
    creep_range: float = 0.1,
) -> Chromosome:
    """
    微变异

    对基因进行小幅度的增减

    Args:
        chromosome: 要变异的染色体
        mutation_rate: 每个基因的变异概率
        creep_range: 变化范围 [-creep_range, creep_range]

    Returns:
        变异后的染色体
    """
    weights = chromosome.to_list()
    new_weights = []

    for w in weights:
        if random.random() < mutation_rate:
            # 小幅度变化
            delta = random.uniform(-creep_range, creep_range)
            new_w = w + delta
            new_weights.append(new_w)
        else:
            new_weights.append(w)

    new_chromosome = Chromosome.from_list(new_weights)
    new_chromosome.generation = chromosome.generation
    new_chromosome.id = chromosome.id

    return new_chromosome
