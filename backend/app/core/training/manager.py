"""
训练管理器 - 协调多进程训练
"""
from typing import Dict, Any, Optional, Callable, List
from dataclasses import dataclass
import threading
import time
import json
import os
from datetime import datetime

from .trainer import Trainer, TrainingConfig
from .worker import TrainingWorker, WorkerTask, WorkerResult
from ..genetic.chromosome import Chromosome
from ..genetic.population import Population


class TrainingManager:
    """
    训练管理器
    协调多进程训练，支持暂停/恢复/停止
    """

    def __init__(
        self,
        config: Optional[TrainingConfig] = None,
        num_workers: int = 4,
        models_dir: str = 'saved_models',
    ):
        """
        初始化训练管理器

        Args:
            config: 训练配置
            num_workers: 工作进程数
            models_dir: 模型保存目录
        """
        self.config = config or TrainingConfig()
        self.num_workers = num_workers
        self.models_dir = models_dir

        # 状态
        self.is_running = False
        self.is_paused = False
        self.generation = 0
        self.population: Optional[Population] = None

        # 线程
        self._training_thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        self._pause_event = threading.Event()

        # 统计
        self.stats = {
            'best_fitness': 0.0,
            'best_lines': 0.0,
            'best_score': 0.0,
            'total_games': 0,
            'start_time': None,
            'last_update': None,
        }

        # 回调
        self.on_generation_complete: Optional[Callable] = None
        self.on_progress: Optional[Callable] = None

        # 确保模型目录存在
        os.makedirs(models_dir, exist_ok=True)

    def _evaluate_population_parallel(self) -> None:
        """并行评估种群"""
        with TrainingWorker(num_workers=self.num_workers) as worker:
            # 提交所有任务
            for i, chromosome in enumerate(self.population.chromosomes):
                task = WorkerTask(
                    task_id=i,
                    chromosome_data=chromosome.to_dict(),
                    games_to_play=self.config.games_per_individual,
                    max_moves=self.config.max_moves_per_game,
                    seed=self.config.seed,
                )
                worker.submit_task(task)

            # 收集结果
            completed = 0
            total = len(self.population.chromosomes)

            while completed < total:
                if self._stop_event.is_set():
                    return

                while self._pause_event.is_set():
                    if self._stop_event.is_set():
                        return
                    time.sleep(0.1)

                result = worker.get_result(timeout=0.5)
                if result:
                    # 更新染色体适应度
                    chromosome = self.population.chromosomes[result.task_id]
                    chromosome.fitness = result.fitness

                    # 更新统计
                    if result.fitness > self.stats['best_fitness']:
                        self.stats['best_fitness'] = result.fitness
                    if result.lines > self.stats['best_lines']:
                        self.stats['best_lines'] = result.lines
                    if result.score > self.stats['best_score']:
                        self.stats['best_score'] = result.score

                    self.stats['total_games'] += result.games_played
                    completed += 1

                    # 进度回调
                    if self.on_progress:
                        self.on_progress({
                            'generation': self.generation,
                            'individual': result.task_id,
                            'total': total,
                            'fitness': result.fitness,
                        })

    def _run_training(self) -> None:
        """训练主循环（在独立线程中运行）"""
        self.is_running = True
        self.stats['start_time'] = time.time()

        # 初始化种群
        self.population = Population(
            size=self.config.population_size,
            generation=0,
        )

        while self.is_running and self.generation < self.config.max_generations:
            # 检查暂停
            while self._pause_event.is_set():
                if self._stop_event.is_set():
                    break
                time.sleep(0.1)

            if self._stop_event.is_set():
                break

            # 评估种群
            self._evaluate_population_parallel()

            if self._stop_event.is_set():
                break

            # 记录统计
            self.population.record_stats()
            best = self.population.get_best()
            avg = self.population.get_average_fitness()
            self.stats['last_update'] = time.time()

            # 代数完成回调
            if self.on_generation_complete:
                self.on_generation_complete({
                    'generation': self.generation,
                    'best_fitness': best.fitness,
                    'avg_fitness': avg,
                    'best_chromosome': best.to_dict(),
                    'stats': dict(self.stats),
                })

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
            else:
                break

        self.is_running = False
        self.is_paused = False

    def start(self) -> bool:
        """
        开始训练

        Returns:
            是否成功启动
        """
        if self.is_running:
            return False

        self._stop_event.clear()
        self._pause_event.clear()
        self.generation = 0
        self.stats = {
            'best_fitness': 0.0,
            'best_lines': 0.0,
            'best_score': 0.0,
            'total_games': 0,
            'start_time': None,
            'last_update': None,
        }

        self._training_thread = threading.Thread(
            target=self._run_training,
            daemon=True,
        )
        self._training_thread.start()

        return True

    def pause(self) -> bool:
        """
        暂停训练

        Returns:
            是否成功暂停
        """
        if not self.is_running or self.is_paused:
            return False

        self._pause_event.set()
        self.is_paused = True
        return True

    def resume(self) -> bool:
        """
        恢复训练

        Returns:
            是否成功恢复
        """
        if not self.is_running or not self.is_paused:
            return False

        self._pause_event.clear()
        self.is_paused = False
        return True

    def stop(self) -> Dict[str, Any]:
        """
        停止训练

        Returns:
            最终状态
        """
        if not self.is_running:
            return self.get_state()

        self._stop_event.set()
        self._pause_event.clear()

        # 等待线程结束
        if self._training_thread:
            self._training_thread.join(timeout=5)

        self.is_running = False
        self.is_paused = False

        return self.get_state()

    def save_model(self, name: Optional[str] = None) -> Optional[str]:
        """
        保存最佳模型

        Args:
            name: 模型名称，None则自动生成

        Returns:
            保存的文件路径
        """
        if not self.population:
            return None

        best = self.population.get_best()
        if name is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            name = f"model_gen{self.generation}_{timestamp}"

        filepath = os.path.join(self.models_dir, f"{name}.json")

        model_data = {
            'name': name,
            'chromosome': best.to_dict(),
            'generation': self.generation,
            'fitness': best.fitness,
            'stats': dict(self.stats),
            'saved_at': datetime.now().isoformat(),
        }

        with open(filepath, 'w') as f:
            json.dump(model_data, f, indent=2)

        return filepath

    def load_model(self, filepath: str) -> Optional[Chromosome]:
        """
        加载模型

        Args:
            filepath: 模型文件路径

        Returns:
            加载的染色体
        """
        with open(filepath, 'r') as f:
            model_data = json.load(f)

        chromosome = Chromosome.from_dict(model_data['chromosome'])
        return chromosome

    def list_models(self) -> List[Dict[str, Any]]:
        """
        列出所有保存的模型

        Returns:
            模型信息列表
        """
        models = []

        if not os.path.exists(self.models_dir):
            return models

        for filename in os.listdir(self.models_dir):
            if filename.endswith('.json'):
                filepath = os.path.join(self.models_dir, filename)
                try:
                    with open(filepath, 'r') as f:
                        model_data = json.load(f)
                    models.append({
                        'filepath': filepath,
                        'name': model_data.get('name', filename),
                        'generation': model_data.get('generation', 0),
                        'fitness': model_data.get('fitness', 0),
                        'saved_at': model_data.get('saved_at', ''),
                    })
                except:
                    continue

        return sorted(models, key=lambda m: m['saved_at'], reverse=True)

    def delete_model(self, filepath: str) -> bool:
        """
        删除模型

        Args:
            filepath: 模型文件路径

        Returns:
            是否成功删除
        """
        try:
            os.remove(filepath)
            return True
        except:
            return False

    def get_state(self) -> Dict[str, Any]:
        """获取当前状态"""
        best = self.population.get_best() if self.population else None
        return {
            'is_running': self.is_running,
            'is_paused': self.is_paused,
            'generation': self.generation,
            'max_generations': self.config.max_generations,
            'population_size': self.config.population_size,
            'best_fitness': best.fitness if best else 0,
            'best_chromosome': best.to_dict() if best else None,
            'stats': dict(self.stats),
        }


# 全局训练管理器实例
_training_manager: Optional[TrainingManager] = None


def get_training_manager() -> TrainingManager:
    """获取全局训练管理器实例"""
    global _training_manager
    if _training_manager is None:
        _training_manager = TrainingManager()
    return _training_manager
