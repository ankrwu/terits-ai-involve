import { useState, useCallback, useRef, useEffect } from 'react';

// 方块类型定义
export const TETROMINOES = {
  I: {
    shape: [[1, 1, 1, 1]],
    color: '#00f0f0',
  },
  O: {
    shape: [[1, 1], [1, 1]],
    color: '#f0f000',
  },
  T: {
    shape: [[0, 1, 0], [1, 1, 1]],
    color: '#a000f0',
  },
  S: {
    shape: [[0, 1, 1], [1, 1, 0]],
    color: '#00f000',
  },
  Z: {
    shape: [[1, 1, 0], [0, 1, 1]],
    color: '#f00000',
  },
  J: {
    shape: [[1, 0, 0], [1, 1, 1]],
    color: '#0000f0',
  },
  L: {
    shape: [[0, 0, 1], [1, 1, 1]],
    color: '#f0a000',
  },
};

const BOARD_WIDTH = 10;
const BOARD_HEIGHT = 20;

// 创建空游戏板
function createEmptyBoard() {
  return Array(BOARD_HEIGHT).fill(null).map(() => Array(BOARD_WIDTH).fill(0));
}

// 随机生成方块
function randomTetromino() {
  const types = Object.keys(TETROMINOES);
  const type = types[Math.floor(Math.random() * types.length)];
  return {
    type,
    shape: TETROMINOES[type].shape,
    color: TETROMINOES[type].color,
    position: { x: Math.floor(BOARD_WIDTH / 2) - 1, y: 0 },
  };
}

// 旋转方块
function rotateMatrix(matrix) {
  const rows = matrix.length;
  const cols = matrix[0].length;
  const rotated = Array(cols).fill(null).map(() => Array(rows).fill(0));
  
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      rotated[c][rows - 1 - r] = matrix[r][c];
    }
  }
  
  return rotated;
}

/**
 * 俄罗斯方块游戏逻辑Hook
 */
export function useTetris() {
  const [board, setBoard] = useState(createEmptyBoard);
  const [currentPiece, setCurrentPiece] = useState(null);
  const [nextPiece, setNextPiece] = useState(null);
  const [score, setScore] = useState(0);
  const [lines, setLines] = useState(0);
  const [gameStatus, setGameStatus] = useState('idle'); // idle, playing, paused, gameover
  const [level, setLevel] = useState(1);
  
  const dropIntervalRef = useRef(null);

  // 检查碰撞
  const checkCollision = useCallback((piece, position, boardState) => {
    const { shape } = piece;
    for (let r = 0; r < shape.length; r++) {
      for (let c = 0; c < shape[r].length; c++) {
        if (shape[r][c]) {
          const newX = position.x + c;
          const newY = position.y + r;
          
          // 边界检查
          if (newX < 0 || newX >= BOARD_WIDTH || newY >= BOARD_HEIGHT) {
            return true;
          }
          
          // 已放置方块检查
          if (newY >= 0 && boardState[newY][newX]) {
            return true;
          }
        }
      }
    }
    return false;
  }, []);

  // 合并方块到游戏板
  const mergePiece = useCallback((piece, boardState) => {
    const newBoard = boardState.map(row => [...row]);
    const { shape, color, position } = piece;
    
    for (let r = 0; r < shape.length; r++) {
      for (let c = 0; c < shape[r].length; c++) {
        if (shape[r][c]) {
          const y = position.y + r;
          const x = position.x + c;
          if (y >= 0 && y < BOARD_HEIGHT && x >= 0 && x < BOARD_WIDTH) {
            newBoard[y][x] = color;
          }
        }
      }
    }
    
    return newBoard;
  }, []);

  // 清除完整行
  const clearLines = useCallback((boardState) => {
    let linesCleared = 0;
    const newBoard = boardState.filter(row => {
      const isFull = row.every(cell => cell !== 0);
      if (isFull) {
        linesCleared++;
        return false;
      }
      return true;
    });
    
    // 顶部添加空行
    while (newBoard.length < BOARD_HEIGHT) {
      newBoard.unshift(Array(BOARD_WIDTH).fill(0));
    }
    
    return { newBoard, linesCleared };
  }, []);

  // 生成新方块
  const spawnPiece = useCallback(() => {
    const newPiece = nextPiece || randomTetromino();
    const newNextPiece = randomTetromino();
    
    // 检查游戏结束
    if (checkCollision(newPiece, newPiece.position, board)) {
      setGameStatus('gameover');
      return;
    }
    
    setCurrentPiece(newPiece);
    setNextPiece(newNextPiece);
  }, [board, checkCollision, nextPiece]);

  // 锁定方块
  const lockPiece = useCallback(() => {
    const newBoard = mergePiece(currentPiece, board);
    const { newBoard: clearedBoard, linesCleared } = clearLines(newBoard);
    
    setBoard(clearedBoard);
    setLines(prev => {
      const newLines = prev + linesCleared;
      // 每10行升一级
      setLevel(Math.floor(newLines / 10) + 1);
      return newLines;
    });
    
    // 计分: 1行=100, 2行=300, 3行=500, 4行=800
    const scoreMap = { 1: 100, 2: 300, 3: 500, 4: 800 };
    setScore(prev => prev + (scoreMap[linesCleared] || 0) * level);
    
    spawnPiece();
  }, [board, currentPiece, clearLines, level, mergePiece, spawnPiece]);

  // 移动方块
  const movePiece = useCallback((dx, dy) => {
    if (!currentPiece || gameStatus !== 'playing') return false;
    
    const newPosition = {
      x: currentPiece.position.x + dx,
      y: currentPiece.position.y + dy,
    };
    
    if (!checkCollision(currentPiece, newPosition, board)) {
      setCurrentPiece(prev => ({
        ...prev,
        position: newPosition,
      }));
      return true;
    }
    
    return false;
  }, [currentPiece, board, checkCollision, gameStatus]);

  // 下落
  const drop = useCallback(() => {
    if (!movePiece(0, 1)) {
      lockPiece();
    }
  }, [movePiece, lockPiece]);

  // 硬降落
  const hardDrop = useCallback(() => {
    while (movePiece(0, 1)) {
      // 继续下落
    }
    lockPiece();
  }, [movePiece, lockPiece]);

  // 旋转
  const rotate = useCallback(() => {
    if (!currentPiece || gameStatus !== 'playing') return;
    
    const rotatedShape = rotateMatrix(currentPiece.shape);
    const newPiece = {
      ...currentPiece,
      shape: rotatedShape,
    };
    
    // 尝试基本旋转
    if (!checkCollision(newPiece, currentPiece.position, board)) {
      setCurrentPiece(newPiece);
      return;
    }
    
    // 墙踢尝试
    const kicks = [-1, 1, -2, 2];
    for (const kick of kicks) {
      const kickPosition = {
        x: currentPiece.position.x + kick,
        y: currentPiece.position.y,
      };
      if (!checkCollision(newPiece, kickPosition, board)) {
        setCurrentPiece({
          ...newPiece,
          position: kickPosition,
        });
        return;
      }
    }
  }, [currentPiece, board, checkCollision, gameStatus]);

  // 开始游戏
  const startGame = useCallback(() => {
    setBoard(createEmptyBoard());
    setScore(0);
    setLines(0);
    setLevel(1);
    setGameStatus('playing');
    setCurrentPiece(null);
    setNextPiece(randomTetromino());
  }, []);

  // 暂停游戏
  const pauseGame = useCallback(() => {
    setGameStatus('paused');
  }, []);

  // 恢复游戏
  const resumeGame = useCallback(() => {
    setGameStatus('playing');
  }, []);

  // 结束游戏
  const endGame = useCallback(() => {
    setGameStatus('gameover');
  }, []);

  // 自动下落
  useEffect(() => {
    if (gameStatus === 'playing') {
      const dropSpeed = Math.max(100, 1000 - (level - 1) * 100);
      dropIntervalRef.current = setInterval(drop, dropSpeed);
      
      return () => {
        if (dropIntervalRef.current) {
          clearInterval(dropIntervalRef.current);
        }
      };
    }
  }, [gameStatus, drop, level]);

  // 生成第一个方块
  useEffect(() => {
    if (gameStatus === 'playing' && !currentPiece) {
      spawnPiece();
    }
  }, [gameStatus, currentPiece, spawnPiece]);

  // 获取显示用的游戏板（包含当前方块）
  const getDisplayBoard = useCallback(() => {
    if (!currentPiece) return board;
    return mergePiece(currentPiece, board);
  }, [board, currentPiece, mergePiece]);

  return {
    // 状态
    board: getDisplayBoard(),
    currentPiece,
    nextPiece,
    score,
    lines,
    level,
    gameStatus,
    
    // 控制方法
    startGame,
    pauseGame,
    resumeGame,
    endGame,
    movePiece,
    drop,
    hardDrop,
    rotate,
    
    // 直接设置（用于AI控制）
    setBoard,
    setCurrentPiece,
    setNextPiece,
    setScore,
    setLines,
    setGameStatus,
  };
}

export default useTetris;
