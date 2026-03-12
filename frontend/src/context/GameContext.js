import React, { createContext, useContext, useReducer, useCallback } from 'react';

// 初始状态
const initialState = {
  // 游戏板状态 (10x20)
  board: Array(20).fill(null).map(() => Array(10).fill(0)),
  // 当前方块
  currentPiece: null,
  // 下一个方块
  nextPiece: null,
  // 分数
  score: 0,
  // 消除行数
  lines: 0,
  // 游戏状态: idle, playing, paused, gameover
  gameStatus: 'idle',
  // 游戏速度 (毫秒)
  dropSpeed: 1000,
};

// Action类型
const ActionTypes = {
  UPDATE_BOARD: 'UPDATE_BOARD',
  SET_CURRENT_PIECE: 'SET_CURRENT_PIECE',
  SET_NEXT_PIECE: 'SET_NEXT_PIECE',
  UPDATE_SCORE: 'UPDATE_SCORE',
  UPDATE_LINES: 'UPDATE_LINES',
  SET_GAME_STATUS: 'SET_GAME_STATUS',
  SET_DROP_SPEED: 'SET_DROP_SPEED',
  RESET_GAME: 'RESET_GAME',
};

// Reducer
function gameReducer(state, action) {
  switch (action.type) {
    case ActionTypes.UPDATE_BOARD:
      return { ...state, board: action.payload };
    
    case ActionTypes.SET_CURRENT_PIECE:
      return { ...state, currentPiece: action.payload };
    
    case ActionTypes.SET_NEXT_PIECE:
      return { ...state, nextPiece: action.payload };
    
    case ActionTypes.UPDATE_SCORE:
      return { ...state, score: action.payload };
    
    case ActionTypes.UPDATE_LINES:
      return { ...state, lines: action.payload };
    
    case ActionTypes.SET_GAME_STATUS:
      return { ...state, gameStatus: action.payload };
    
    case ActionTypes.SET_DROP_SPEED:
      return { ...state, dropSpeed: action.payload };
    
    case ActionTypes.RESET_GAME:
      return {
        ...initialState,
        dropSpeed: state.dropSpeed,
      };
    
    default:
      return state;
  }
}

// 创建Context
const GameContext = createContext(null);

// Provider组件
export function GameProvider({ children }) {
  const [state, dispatch] = useReducer(gameReducer, initialState);

  // Action creators
  const updateBoard = useCallback((board) => {
    dispatch({ type: ActionTypes.UPDATE_BOARD, payload: board });
  }, []);

  const setCurrentPiece = useCallback((piece) => {
    dispatch({ type: ActionTypes.SET_CURRENT_PIECE, payload: piece });
  }, []);

  const setNextPiece = useCallback((piece) => {
    dispatch({ type: ActionTypes.SET_NEXT_PIECE, payload: piece });
  }, []);

  const updateScore = useCallback((score) => {
    dispatch({ type: ActionTypes.UPDATE_SCORE, payload: score });
  }, []);

  const updateLines = useCallback((lines) => {
    dispatch({ type: ActionTypes.UPDATE_LINES, payload: lines });
  }, []);

  const setGameStatus = useCallback((status) => {
    dispatch({ type: ActionTypes.SET_GAME_STATUS, payload: status });
  }, []);

  const setDropSpeed = useCallback((speed) => {
    dispatch({ type: ActionTypes.SET_DROP_SPEED, payload: speed });
  }, []);

  const resetGame = useCallback(() => {
    dispatch({ type: ActionTypes.RESET_GAME });
  }, []);

  const value = {
    ...state,
    updateBoard,
    setCurrentPiece,
    setNextPiece,
    updateScore,
    updateLines,
    setGameStatus,
    setDropSpeed,
    resetGame,
  };

  return (
    <GameContext.Provider value={value}>
      {children}
    </GameContext.Provider>
  );
}

// Hook
export function useGameContext() {
  const context = useContext(GameContext);
  if (!context) {
    throw new Error('useGameContext必须在GameProvider内使用');
  }
  return context;
}

export default GameContext;
