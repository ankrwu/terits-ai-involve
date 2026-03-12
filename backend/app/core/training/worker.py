"""
训练工作进程 - 多进程训练
"""
from typing import Dict, Any, Optional
import multiprocessing as mp
from dataclasses import dataclass
import time


@dataclass
class WorkerTask:
    """工作进程任务"""
    task_id: int
    chromosome_data: Dict[str, Any]
    games_to_play: int
    max_moves: int
    seed: Optional[int] = None


@dataclass
class WorkerResult:
    """工作进程结果"""
    task_id: int
    chromosome_id: str
    fitness: float
    lines: float
    score: float
    games_played: int


def evaluate_chromosome_worker(
    chromosome_data: Dict[str, Any],
    games_to_play: int,
    max_moves: int,
    seed: Optional[int] = None,
) -> Dict[str, Any]:
    """
    评估单个染色体（在工作进程中运行）

    Args:
        chromosome_data: 染色体数据（字典格式）
        games_to_play: 要玩的游戏数
        max_moves: 每局最大移动数
        seed: 随机种子

    Returns:
        评估结果
    """
    # 延迟导入以避免循环依赖
    from ..tetris.game import Game
    from ..tetris.ai_player import AIPlayer, Chromosome as AIChromosome

    # 重建染色体
    weights = chromosome_data.get('weights', {})
    ai_chromosome = AIChromosome(
        lines_cleared=weights.get('lines_cleared', 0.0),
        holes=weights.get('holes', 0.0),
        bumpiness=weights.get('bumpiness', 0.0),
        aggregate_height=weights.get('aggregate_height', 0.0),
        complete_lines=weights.get('complete_lines', 0.0),
        max_height=weights.get('max_height', 0.0),
        wells=weights.get('wells', 0.0),
    )

    ai_player = AIPlayer(chromosome=ai_chromosome)
    total_lines = 0.0
    total_score = 0.0

    for game_num in range(games_to_play):
        game_seed = None
        if seed is not None:
            game_seed = seed + game_num

        game = Game(seed=game_seed)
        result = ai_player.play_game(game, max_moves=max_moves)

        total_lines += result['lines']
        total_score += result['score']

    return {
        'chromosome_id': chromosome_data.get('id', ''),
        'fitness': total_lines / games_to_play,
        'lines': total_lines / games_to_play,
        'score': total_score / games_to_play,
        'games_played': games_to_play,
    }


def worker_process(
    task_queue: mp.Queue,
    result_queue: mp.Queue,
    stop_event: mp.Event,
):
    """
    工作进程主函数

    Args:
        task_queue: 任务队列
        result_queue: 结果队列
        stop_event: 停止事件
    """
    while not stop_event.is_set():
        try:
            # 获取任务（带超时）
            task = task_queue.get(timeout=0.5)
            if task is None:
                break

            # 执行评估
            result = evaluate_chromosome_worker(
                task['chromosome_data'],
                task['games_to_play'],
                task['max_moves'],
                task.get('seed'),
            )
            result['task_id'] = task['task_id']

            # 返回结果
            result_queue.put(result)

        except Exception as e:
            if not stop_event.is_set():
                continue
            break


class TrainingWorker:
    """
    训练工作进程管理器
    管理多个工作进程并行评估染色体
    """

    def __init__(self, num_workers: int = 4):
        """
        初始化工作进程管理器

        Args:
            num_workers: 工作进程数量
        """
        self.num_workers = num_workers
        self.task_queue = mp.Queue()
        self.result_queue = mp.Queue()
        self.stop_event = mp.Event()
        self.workers = []

    def start(self):
        """启动所有工作进程"""
        for i in range(self.num_workers):
            worker = mp.Process(
                target=worker_process,
                args=(self.task_queue, self.result_queue, self.stop_event),
                daemon=True,
            )
            worker.start()
            self.workers.append(worker)

    def stop(self):
        """停止所有工作进程"""
        self.stop_event.set()

        # 发送停止信号
        for _ in self.workers:
            self.task_queue.put(None)

        # 等待进程结束
        for worker in self.workers:
            worker.join(timeout=2)
            if worker.is_alive():
                worker.terminate()

        self.workers = []

    def submit_task(self, task: WorkerTask):
        """提交任务"""
        self.task_queue.put({
            'task_id': task.task_id,
            'chromosome_data': task.chromosome_data,
            'games_to_play': task.games_to_play,
            'max_moves': task.max_moves,
            'seed': task.seed,
        })

    def get_result(self, timeout: float = None) -> Optional[WorkerResult]:
        """获取结果"""
        try:
            result = self.result_queue.get(timeout=timeout)
            return WorkerResult(
                task_id=result['task_id'],
                chromosome_id=result['chromosome_id'],
                fitness=result['fitness'],
                lines=result['lines'],
                score=result['score'],
                games_played=result['games_played'],
            )
        except:
            return None

    def get_pending_count(self) -> int:
        """获取待处理任务数"""
        return self.task_queue.qsize()

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.stop()
        return False
