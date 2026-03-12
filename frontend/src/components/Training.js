import React, { useState, useEffect, useCallback } from 'react';
import './Training.css';
import * as api from '../services/api';

/**
 * 训练控制面板组件
 */
function Training({
  status,
  generation,
  maxGenerations,
  bestScore,
  avgScore,
  progress,
  isLoading,
  error,
  isConnected,
  config,
  models: propModels,
  demoState,
  onStart,
  onPause,
  onResume,
  onStop,
  onConfigChange,
  onRefreshModels,
}) {
  const [showConfig, setShowConfig] = useState(false);
  const [localConfig, setLocalConfig] = useState(config);
  const [models, setModels] = useState(propModels || []);
  const [selectedModel, setSelectedModel] = useState(null);
  const [demoSpeed, setDemoSpeed] = useState(5);

  // 加载模型列表
  useEffect(() => {
    const loadModels = async () => {
      try {
        const modelList = await api.getModels();
        setModels(modelList);
      } catch (e) {
        console.error('加载模型列表失败:', e);
      }
    };
    loadModels();
    const interval = setInterval(loadModels, 5000);
    return () => clearInterval(interval);
  }, []);

  // 同步props中的models
  useEffect(() => {
    if (propModels) {
      setModels(propModels);
    }
  }, [propModels]);

  // 处理配置变更
  const handleConfigChange = (key, value) => {
    let parsedValue;
    if (key === 'mutationRate' || key === 'crossoverRate' || key === 'mutationStrength') {
      parsedValue = parseFloat(value) || 0;
    } else {
      parsedValue = parseInt(value) || 0;
    }
    const newConfig = {
      ...localConfig,
      [key]: parsedValue,
    };
    setLocalConfig(newConfig);
    if (onConfigChange) {
      onConfigChange(newConfig);
    }
  };

  // 开始训练 - 转换配置格式
  const handleStart = () => {
    if (onStart) {
      // 将前端配置转换为后端期望的格式
      const backendConfig = {
        population_size: localConfig.populationSize || 50,
        max_generations: localConfig.maxGenerations || 1000,
        games_per_individual: localConfig.gamesPerIndividual || 3,
        max_moves_per_game: localConfig.maxMovesPerGame || 10000,
        elite_count: localConfig.eliteCount || 2,
        tournament_size: localConfig.tournamentSize || 3,
        crossover_rate: localConfig.crossoverRate || 0.8,
        mutation_rate: localConfig.mutationRate || 0.1,
        mutation_strength: localConfig.mutationStrength || 0.2,
        num_workers: localConfig.numWorkers || 4,
      };
      onStart(backendConfig);
    }
  };

  // 开始演示
  const handleStartDemo = async () => {
    const modelIndex = selectedModel !== null ? selectedModel : (models.length > 0 ? 0 : null);
    if (modelIndex !== null) {
      try {
        await api.startDemo(modelIndex, demoSpeed);
      } catch (e) {
        console.error('启动演示失败:', e);
      }
    }
  };

  // 停止演示
  const handleStopDemo = async () => {
    try {
      await api.stopDemo();
    } catch (e) {
      console.error('停止演示失败:', e);
    }
  };

  // 暂停演示
  const handlePauseDemo = async () => {
    try {
      await api.pauseDemo();
    } catch (e) {
      console.error('暂停演示失败:', e);
    }
  };

  // 恢复演示
  const handleResumeDemo = async () => {
    try {
      await api.resumeDemo();
    } catch (e) {
      console.error('恢复演示失败:', e);
    }
  };

  // 调整演示速度
  const handleSpeedChange = async (speed) => {
    setDemoSpeed(speed);
    if (demoState?.is_running) {
      try {
        await api.setDemoSpeed(speed);
      } catch (e) {
        console.error('设置速度失败:', e);
      }
    }
  };

  // 保存模型
  const handleSaveModel = async () => {
    try {
      const result = await api.saveModel();
      if (result.success) {
        const modelList = await api.getModels();
        setModels(modelList);
        alert('模型保存成功!');
      }
    } catch (e) {
      console.error('保存模型失败:', e);
    }
  };

  // 获取按钮状态
  const canStart = status === 'idle' || status === 'stopped' || status === 'completed';
  const canPause = status === 'training';
  const canResume = status === 'paused';
  const canStop = status === 'training' || status === 'paused';
  const canStartDemo = !demoState?.is_running && models.length > 0;
  const canStopDemo = demoState?.is_running;
  const canPauseDemo = demoState?.is_running && !demoState?.is_paused;
  const canResumeDemo = demoState?.is_running && demoState?.is_paused;

  return (
    <div className="training-container">
      <div className="training-header">
        <h3>训练控制</h3>
        <div className="connection-status">
          <span className={`connection-dot ${isConnected ? 'connected' : 'disconnected'}`} />
          <span>{isConnected ? '已连接' : '未连接'}</span>
        </div>
      </div>

      {/* 错误提示 */}
      {error && (
        <div className="error-message">
          <span className="error-icon">⚠</span>
          {error}
        </div>
      )}

      {/* 训练进度 */}
      <div className="training-progress">
        <div className="progress-header">
          <span>代数进度</span>
          <span className="progress-value">
            {generation} / {maxGenerations}
          </span>
        </div>
        <div className="progress-bar">
          <div 
            className="progress-fill" 
            style={{ width: `${progress}%` }}
          />
        </div>
        <div className="progress-percent">{progress}%</div>
      </div>

      {/* 统计信息 */}
      <div className="training-stats">
        <div className="stat-item">
          <span className="stat-label">最佳分数</span>
          <span className="stat-value best">{typeof bestScore === 'number' ? bestScore.toFixed(1) : '0'}</span>
        </div>
        <div className="stat-item">
          <span className="stat-label">平均分数</span>
          <span className="stat-value">{typeof avgScore === 'number' ? avgScore.toFixed(1) : '0'}</span>
        </div>
      </div>

      {/* 状态显示 */}
      <div className="training-status">
        <span className={`status-badge ${status}`}>
          {status === 'training' ? '训练中' :
           status === 'paused' ? '已暂停' :
           status === 'stopped' ? '已停止' :
           status === 'completed' ? '已完成' : '空闲'}
        </span>
      </div>

      {/* 训练控制按钮 */}
      <div className="training-controls">
        {canStart && (
          <button 
            className="control-btn start" 
            onClick={handleStart}
            disabled={isLoading || !isConnected}
          >
            {isLoading ? '启动中...' : '开始训练'}
          </button>
        )}
        
        {canPause && (
          <button 
            className="control-btn pause" 
            onClick={onPause}
            disabled={isLoading}
          >
            暂停
          </button>
        )}
        
        {canResume && (
          <button 
            className="control-btn resume" 
            onClick={onResume}
            disabled={isLoading}
          >
            继续
          </button>
        )}
        
        {canStop && (
          <button 
            className="control-btn stop" 
            onClick={onStop}
            disabled={isLoading}
          >
            停止
          </button>
        )}
      </div>

      {/* 保存模型按钮 */}
      {(status === 'stopped' || status === 'completed') && (
        <div className="model-actions">
          <button 
            className="control-btn save" 
            onClick={handleSaveModel}
          >
            保存模型
          </button>
        </div>
      )}

      {/* 演示区域 */}
      <div className="demo-section">
        <h4>模型演示</h4>
        
        {/* 模型选择 */}
        <div className="model-select">
          <select 
            value={selectedModel !== null ? selectedModel : ''} 
            onChange={(e) => setSelectedModel(e.target.value ? parseInt(e.target.value) : null)}
            disabled={demoState?.is_running}
          >
            <option value="">选择模型...</option>
            {models.map((model, index) => (
              <option key={index} value={index}>
                {model.name} (适应度: {typeof model.fitness === 'number' ? model.fitness.toFixed(0) : '0'})
              </option>
            ))}
          </select>
        </div>

        {/* 演示控制按钮 */}
        <div className="demo-controls">
          {canStartDemo && (
            <button 
              className="control-btn start" 
              onClick={handleStartDemo}
              disabled={models.length === 0}
            >
              开始演示
            </button>
          )}
          
          {canPauseDemo && (
            <button 
              className="control-btn pause" 
              onClick={handlePauseDemo}
            >
              暂停演示
            </button>
          )}
          
          {canResumeDemo && (
            <button 
              className="control-btn resume" 
              onClick={handleResumeDemo}
            >
              继续演示
            </button>
          )}
          
          {canStopDemo && (
            <button 
              className="control-btn stop" 
              onClick={handleStopDemo}
            >
              停止演示
            </button>
          )}
        </div>

        {/* 演示状态 */}
        {demoState?.is_running && (
          <div className="demo-status">
            <span className={`status-badge ${demoState.is_paused ? 'paused' : 'training'}`}>
              {demoState.is_paused ? '演示暂停' : '演示中'}
            </span>
          </div>
        )}

        {/* 速度调节 */}
        <div className="speed-control">
          <label>演示速度: {demoSpeed}x</label>
          <input
            type="range"
            min="1"
            max="20"
            step="1"
            value={demoSpeed}
            onChange={(e) => handleSpeedChange(parseInt(e.target.value))}
          />
          <div className="speed-labels">
            <span>慢</span>
            <span>快</span>
          </div>
        </div>
      </div>

      {/* 高级配置 */}
      <div className="training-config">
        <button 
          className="config-toggle"
          onClick={() => setShowConfig(!showConfig)}
        >
          {showConfig ? '隐藏' : '显示'}高级配置
        </button>
        
        {showConfig && (
          <div className="config-form">
            <div className="config-item">
              <label>种群规模</label>
              <input
                type="number"
                value={localConfig.populationSize || 50}
                onChange={(e) => handleConfigChange('populationSize', e.target.value)}
                min="10"
                max="200"
                disabled={status === 'training'}
              />
            </div>
            
            <div className="config-item">
              <label>最大代数</label>
              <input
                type="number"
                value={localConfig.maxGenerations || 1000}
                onChange={(e) => handleConfigChange('maxGenerations', e.target.value)}
                min="10"
                max="10000"
                disabled={status === 'training'}
              />
            </div>
            
            <div className="config-item">
              <label>每局游戏数</label>
              <input
                type="number"
                value={localConfig.gamesPerIndividual || 3}
                onChange={(e) => handleConfigChange('gamesPerIndividual', e.target.value)}
                min="1"
                max="10"
                disabled={status === 'training'}
              />
            </div>
            
            <div className="config-item">
              <label>每局最大步数</label>
              <input
                type="number"
                value={localConfig.maxMovesPerGame || 10000}
                onChange={(e) => handleConfigChange('maxMovesPerGame', e.target.value)}
                min="100"
                max="50000"
                disabled={status === 'training'}
              />
            </div>
            
            <div className="config-item">
              <label>变异率 (%)</label>
              <input
                type="number"
                value={Math.round((localConfig.mutationRate || 0.1) * 100)}
                onChange={(e) => handleConfigChange('mutationRate', parseFloat(e.target.value) / 100)}
                min="1"
                max="50"
                disabled={status === 'training'}
              />
            </div>
            
            <div className="config-item">
              <label>交叉率 (%)</label>
              <input
                type="number"
                value={Math.round((localConfig.crossoverRate || 0.8) * 100)}
                onChange={(e) => handleConfigChange('crossoverRate', parseFloat(e.target.value) / 100)}
                min="50"
                max="100"
                disabled={status === 'training'}
              />
            </div>
            
            <div className="config-item">
              <label>精英数量</label>
              <input
                type="number"
                value={localConfig.eliteCount || 2}
                onChange={(e) => handleConfigChange('eliteCount', e.target.value)}
                min="1"
                max="10"
                disabled={status === 'training'}
              />
            </div>
            
            <div className="config-item">
              <label>工作进程数</label>
              <input
                type="number"
                value={localConfig.numWorkers || 4}
                onChange={(e) => handleConfigChange('numWorkers', e.target.value)}
                min="1"
                max="8"
                disabled={status === 'training'}
              />
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default Training;
