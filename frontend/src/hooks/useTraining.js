import { useState, useCallback, useEffect } from 'react';
import { useWebSocket } from './useWebSocket';
import * as api from '../services/api';

/**
 * 训练状态管理Hook
 */
export function useTraining() {
  // 训练状态
  const [status, setStatus] = useState('idle');
  const [generation, setGeneration] = useState(0);
  const [maxGenerations, setMaxGenerations] = useState(1000);
  const [bestScore, setBestScore] = useState(0);
  const [avgScore, setAvgScore] = useState(0);
  const [currentBestChromosome, setCurrentBestChromosome] = useState(null);
  
  // 训练配置
  const [config, setConfig] = useState({
    populationSize: 50,
    maxGenerations: 1000,
    mutationRate: 0.1,
    crossoverRate: 0.8,
  });

  // 错误状态
  const [error, setError] = useState(null);
  
  // 加载状态
  const [isLoading, setIsLoading] = useState(false);

  // 更新状态函数
  const updateStateFromData = useCallback((data) => {
    if (!data) return;
    
    // 更新状态
    if (data.is_running !== undefined) {
      if (data.is_running) {
        setStatus(data.is_paused ? 'paused' : 'training');
      } else {
        setStatus(data.generation >= data.max_generations - 1 ? 'completed' : 'stopped');
      }
    }
    
    // 更新代数
    if (data.generation !== undefined) {
      setGeneration(data.generation);
    }
    if (data.max_generations !== undefined) {
      setMaxGenerations(data.max_generations);
    }
    
    // 更新分数
    if (data.best_fitness !== undefined) {
      setBestScore(data.best_fitness);
    }
    if (data.stats?.avg_fitness !== undefined) {
      setAvgScore(data.stats.avg_fitness);
    }
    
    // 更新最佳染色体
    if (data.best_chromosome) {
      setCurrentBestChromosome(data.best_chromosome);
    }
  }, []);

  // 处理WebSocket消息
  const handleWebSocketMessage = useCallback((message) => {
    console.log('收到WebSocket消息:', message);
    
    if (!message || !message.type) return;
    
    const { type, data } = message;
    
    switch (type) {
      case 'initial_state':
      case 'training_update':
      case 'pong':
        updateStateFromData(data);
        break;
      
      default:
        console.log('未处理的WebSocket消息类型:', type);
    }
  }, [updateStateFromData]);

  // WebSocket连接
  const { isConnected, error: wsError } = useWebSocket(handleWebSocketMessage);

  // 定时轮询状态（作为WebSocket的备选）
  useEffect(() => {
    const pollStatus = async () => {
      try {
        const result = await api.getTrainingStatus();
        updateStateFromData(result);
      } catch (e) {
        console.error('轮询训练状态失败:', e);
      }
    };

    // 如果WebSocket未连接，使用轮询
    const interval = setInterval(pollStatus, 2000);
    
    // 初始加载一次
    pollStatus();

    return () => clearInterval(interval);
  }, [updateStateFromData]);

  // 同步WebSocket错误
  useEffect(() => {
    if (wsError) {
      setError(wsError);
    }
  }, [wsError]);

  // 开始训练
  const startTraining = useCallback(async (trainingConfig = {}) => {
    setIsLoading(true);
    setError(null);
    try {
      const mergedConfig = { ...config, ...trainingConfig };
      setConfig(mergedConfig);
      setMaxGenerations(mergedConfig.maxGenerations);
      const result = await api.startTraining(mergedConfig);
      if (result.success) {
        setStatus('training');
        // 立即更新状态
        if (result.state) {
          updateStateFromData(result.state);
        }
      }
    } catch (e) {
      setError(e.message);
    } finally {
      setIsLoading(false);
    }
  }, [config, updateStateFromData]);

  // 暂停训练
  const pauseTraining = useCallback(async () => {
    setIsLoading(true);
    try {
      await api.pauseTraining();
      setStatus('paused');
    } catch (e) {
      setError(e.message);
    } finally {
      setIsLoading(false);
    }
  }, []);

  // 恢复训练
  const resumeTraining = useCallback(async () => {
    setIsLoading(true);
    try {
      await api.resumeTraining();
      setStatus('training');
    } catch (e) {
      setError(e.message);
    } finally {
      setIsLoading(false);
    }
  }, []);

  // 停止训练
  const stopTraining = useCallback(async () => {
    setIsLoading(true);
    try {
      const result = await api.stopTraining();
      setStatus('stopped');
      if (result.state) {
        updateStateFromData(result.state);
      }
    } catch (e) {
      setError(e.message);
    } finally {
      setIsLoading(false);
    }
  }, [updateStateFromData]);

  // 获取训练状态
  const fetchStatus = useCallback(async () => {
    try {
      const result = await api.getTrainingStatus();
      updateStateFromData(result);
    } catch (e) {
      console.error('获取训练状态失败:', e);
    }
  }, [updateStateFromData]);

  // 重置状态
  const resetTraining = useCallback(() => {
    setStatus('idle');
    setGeneration(0);
    setBestScore(0);
    setAvgScore(0);
    setCurrentBestChromosome(null);
    setError(null);
  }, []);

  // 计算进度百分比
  const progress = maxGenerations > 0 
    ? Math.min(100, Math.round((generation / maxGenerations) * 100))
    : 0;

  return {
    // 状态
    status,
    generation,
    maxGenerations,
    bestScore,
    avgScore,
    progress,
    currentBestChromosome,
    config,
    isLoading,
    error,
    isConnected,
    
    // 方法
    startTraining,
    pauseTraining,
    resumeTraining,
    stopTraining,
    fetchStatus,
    resetTraining,
    setConfig,
  };
}

export default useTraining;
