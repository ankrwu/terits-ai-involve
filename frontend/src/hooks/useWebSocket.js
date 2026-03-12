import { useEffect, useRef, useCallback, useState } from 'react';

const WS_URL = 'ws://localhost:8080/ws/training';

/**
 * WebSocket通信Hook
 */
export function useWebSocket(onMessage, options = {}) {
  const { autoConnect = true, reconnectInterval = 3000, maxReconnectAttempts = 0 } = options;
  // maxReconnectAttempts = 0 表示无限重连
  
  const wsRef = useRef(null);
  const reconnectAttemptsRef = useRef(0);
  const [isConnected, setIsConnected] = useState(false);
  const [error, setError] = useState(null);
  
  // 重连定时器
  const reconnectTimeoutRef = useRef(null);

  // 连接WebSocket
  const connect = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      return;
    }

    try {
      const ws = new WebSocket(WS_URL);
      wsRef.current = ws;

      ws.onopen = () => {
        console.log('WebSocket已连接');
        setIsConnected(true);
        setError(null);
        reconnectAttemptsRef.current = 0;
      };

      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          if (onMessage) {
            onMessage(data);
          }
        } catch (e) {
          console.error('解析WebSocket消息失败:', e);
        }
      };

      ws.onerror = (event) => {
        // 静默处理错误，不显示给用户
        console.log('WebSocket连接中...');
      };

      ws.onclose = () => {
        console.log('WebSocket已断开，准备重连...');
        setIsConnected(false);
        setError(null);
        
        // 无限重连（maxReconnectAttempts = 0 表示无限）
        reconnectTimeoutRef.current = setTimeout(() => {
          connect();
        }, reconnectInterval);
      };
    } catch (e) {
      console.error('创建WebSocket连接失败:', e);
      setError(e.message);
    }
  }, [onMessage, reconnectInterval, maxReconnectAttempts]);

  // 断开连接
  const disconnect = useCallback(() => {
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
    }
    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
    }
    setIsConnected(false);
  }, []);

  // 发送消息
  const sendMessage = useCallback((data) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify(data));
      return true;
    }
    console.warn('WebSocket未连接，无法发送消息');
    return false;
  }, []);

  // 自动连接
  useEffect(() => {
    if (autoConnect) {
      connect();
    }
    
    return () => {
      disconnect();
    };
  }, [autoConnect, connect, disconnect]);

  return {
    isConnected,
    error,
    connect,
    disconnect,
    sendMessage,
  };
}

export default useWebSocket;
