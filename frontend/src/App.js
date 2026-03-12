import React, { useState, useCallback, useEffect } from 'react';
import Layout from './components/Layout';
import Game from './components/Game';
import Training from './components/Training';
import * as api from './services/api';
import './App.css';

function App() {
  // 游戏状态 - 用于显示
  const [gameState, setGameState] = useState({
    board: null,
    score: 0,
    lines: 0,
    level: 1,
    gameStatus: 'idle',
  });

  // 训练状态
  const [trainingState, setTrainingState] = useState({
    status: 'idle',
    generation: 0,
    maxGenerations: 1000,
    bestScore: 0,
    avgScore: 0,
    isLoading: false,
    error: null,
    isConnected: false,
    config: {
      populationSize: 50,
      maxGenerations: 1000,
      mutationRate: 0.1,
      crossoverRate: 0.8,
    },
  });

  // 演示状态
  const [demoState, setDemoState] = useState({
    is_running: false,
    is_paused: false,
  });

  // 模型列表
  const [models, setModels] = useState([]);

  // WebSocket连接
  const [ws, setWs] = useState(null);

  // 初始化WebSocket
  useEffect(() => {
    const connectWebSocket = () => {
      const websocket = new WebSocket('ws://localhost:8080/ws/training');
      
      websocket.onopen = () => {
        console.log('WebSocket已连接');
        setTrainingState(prev => ({ ...prev, isConnected: true, error: null }));
      };

      websocket.onmessage = (event) => {
        try {
          const message = JSON.parse(event.data);
          console.log('收到消息:', message);
          
          if (message.type === 'initial_state' || message.type === 'training_update') {
            const data = message.data;
            setTrainingState(prev => ({
              ...prev,
              generation: data.generation || 0,
              maxGenerations: data.max_generations || 1000,
              bestScore: data.best_fitness || 0,
              status: data.is_running 
                ? (data.is_paused ? 'paused' : 'training')
                : (data.generation > 0 ? 'stopped' : 'idle'),
            }));
          }
        } catch (e) {
          console.error('解析消息失败:', e);
        }
      };

      websocket.onerror = () => {
        console.log('WebSocket连接中...');
      };

      websocket.onclose = () => {
        console.log('WebSocket已断开，准备重连...');
        setTrainingState(prev => ({ ...prev, isConnected: false }));
        setTimeout(connectWebSocket, 3000);
      };

      setWs(websocket);
    };

    connectWebSocket();

    return () => {
      if (ws) ws.close();
    };
  }, []);

  // 定时获取训练状态
  useEffect(() => {
    const fetchStatus = async () => {
      try {
        const status = await api.getTrainingStatus();
        setTrainingState(prev => ({
          ...prev,
          generation: status.generation || 0,
          maxGenerations: status.max_generations || 1000,
          bestScore: status.best_fitness || 0,
          status: status.is_running 
            ? (status.is_paused ? 'paused' : 'training')
            : (status.generation > 0 ? 'stopped' : 'idle'),
        }));
      } catch (e) {
        console.error('获取训练状态失败:', e);
      }
    };

    const interval = setInterval(fetchStatus, 2000);
    fetchStatus();

    return () => clearInterval(interval);
  }, []);

  // 定时获取演示状态
  useEffect(() => {
    const fetchDemoStatus = async () => {
      try {
        const status = await api.getDemoStatus();
        setDemoState({
          is_running: status.is_running || false,
          is_paused: status.is_paused || false,
        });
        
        // 更新游戏显示
        if (status.is_running && status.state) {
          setGameState({
            board: status.state.board,
            score: status.state.score || 0,
            lines: status.state.lines || 0,
            level: status.state.level || 1,
            gameStatus: status.state.state || 'playing',
          });
        }
      } catch (e) {
        console.error('获取演示状态失败:', e);
      }
    };

    const interval = setInterval(fetchDemoStatus, 200);
    fetchDemoStatus();

    return () => clearInterval(interval);
  }, []);

  // 加载模型列表
  useEffect(() => {
    const loadModels = async () => {
      try {
        const modelList = await api.getModels();
        setModels(modelList);
      } catch (e) {
        console.error('加载模型失败:', e);
      }
    };
    loadModels();
  }, []);

  // 开始训练
  const handleStartTraining = useCallback(async (config) => {
    setTrainingState(prev => ({ ...prev, isLoading: true, error: null }));
    try {
      await api.startTraining(config);
      setTrainingState(prev => ({ 
        ...prev, 
        status: 'training',
        config,
        maxGenerations: config.max_generations || 1000,
      }));
    } catch (e) {
      setTrainingState(prev => ({ ...prev, error: e.message }));
    } finally {
      setTrainingState(prev => ({ ...prev, isLoading: false }));
    }
  }, []);

  // 暂停训练
  const handlePauseTraining = useCallback(async () => {
    try {
      await api.pauseTraining();
      setTrainingState(prev => ({ ...prev, status: 'paused' }));
    } catch (e) {
      setTrainingState(prev => ({ ...prev, error: e.message }));
    }
  }, []);

  // 恢复训练
  const handleResumeTraining = useCallback(async () => {
    try {
      await api.resumeTraining();
      setTrainingState(prev => ({ ...prev, status: 'training' }));
    } catch (e) {
      setTrainingState(prev => ({ ...prev, error: e.message }));
    }
  }, []);

  // 停止训练
  const handleStopTraining = useCallback(async () => {
    try {
      await api.stopTraining();
      setTrainingState(prev => ({ ...prev, status: 'stopped' }));
    } catch (e) {
      setTrainingState(prev => ({ ...prev, error: e.message }));
    }
  }, []);

  // 计算进度
  const progress = trainingState.maxGenerations > 0 
    ? Math.min(100, Math.round((trainingState.generation / trainingState.maxGenerations) * 100))
    : 0;

  return (
    <Layout 
      sidebar={
        <Training
          status={trainingState.status}
          generation={trainingState.generation}
          maxGenerations={trainingState.maxGenerations}
          bestScore={trainingState.bestScore}
          avgScore={trainingState.avgScore}
          progress={progress}
          isLoading={trainingState.isLoading}
          error={trainingState.error}
          isConnected={trainingState.isConnected}
          config={trainingState.config}
          models={models}
          demoState={demoState}
          onStart={handleStartTraining}
          onPause={handlePauseTraining}
          onResume={handleResumeTraining}
          onStop={handleStopTraining}
          onConfigChange={(config) => setTrainingState(prev => ({ ...prev, config }))}
          onRefreshModels={async () => {
            const modelList = await api.getModels();
            setModels(modelList);
          }}
        />
      }
    >
      <Game
        board={gameState.board}
        currentPiece={null}
        nextPiece={null}
        score={gameState.score}
        lines={gameState.lines}
        level={gameState.level}
        gameStatus={gameState.gameStatus}
      />
    </Layout>
  );
}

export default App;
