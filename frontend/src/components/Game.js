import React, { useState, useEffect, useRef, useMemo } from 'react';
import './Game.css';

// 方块类型到颜色的映射 (ASCII码 -> 颜色)
// 后端使用 ord(piece_type.value) 作为颜色值
// I=73, O=79, T=84, S=83, Z=90, J=74, L=76
const PIECE_COLORS = {
  73: '#00f0f0',   // I - 青色
  79: '#f0f000',   // O - 黄色
  84: '#a000f0',   // T - 紫色
  83: '#00f000',   // S - 绿色
  90: '#f00000',   // Z - 红色
  74: '#0000f0',   // J - 蓝色
  76: '#f0a000',   // L - 橙色
};

// 方块类型名称
const PIECE_NAMES = {
  73: 'I',
  79: 'O', 
  84: 'T',
  83: 'S',
  90: 'Z',
  74: 'J',
  76: 'L',
};

// 方块形状定义（用于获取方块的所有单元格）
const PIECE_SHAPES = {
  I: [
    [[1, 1, 1, 1]],
    [[1], [1], [1], [1]],
  ],
  O: [
    [[1, 1], [1, 1]],
  ],
  T: [
    [[0, 1, 0], [1, 1, 1]],
    [[1, 0], [1, 1], [1, 0]],
    [[1, 1, 1], [0, 1, 0]],
    [[0, 1], [1, 1], [0, 1]],
  ],
  S: [
    [[0, 1, 1], [1, 1, 0]],
    [[1, 0], [1, 1], [0, 1]],
  ],
  Z: [
    [[1, 1, 0], [0, 1, 1]],
    [[0, 1], [1, 1], [1, 0]],
  ],
  J: [
    [[1, 0, 0], [1, 1, 1]],
    [[1, 1], [1, 0], [1, 0]],
    [[1, 1, 1], [0, 0, 1]],
    [[0, 1], [0, 1], [1, 1]],
  ],
  L: [
    [[0, 0, 1], [1, 1, 1]],
    [[1, 0], [1, 0], [1, 1]],
    [[1, 1, 1], [1, 0, 0]],
    [[1, 1], [0, 1], [0, 1]],
  ],
};

/**
 * 游戏显示组件 - 支持动画效果
 */
function Game({ 
  board, 
  currentPiece, 
  nextPiece, 
  score, 
  lines, 
  level, 
  gameStatus,
  ghostY,
  clearingLines = [],
  width = 10, 
  height = 20 
}) {
  // 确保board存在且是数组
  const safeBoard = board && Array.isArray(board) && board.length > 0 
    ? board 
    : Array(height).fill(null).map(() => Array(width).fill(0));

  // 追踪上一帧的状态用于动画
  const prevPieceRef = useRef(null);
  const [pieceAnimState, setPieceAnimState] = useState({
    isSpawning: false,
    isDropping: false,
    isRotating: false,
    isMoving: false,
    offsetY: 0,
    offsetX: 0,
    rotation: 0,
  });

  // 追踪新放置的方块（用于锁定动画）
  const [newlyPlacedCells, setNewlyPlacedCells] = useState(new Set());

  // 检测方块变化并触发动画
  useEffect(() => {
    const prev = prevPieceRef.current;
    
    if (!currentPiece) {
      prevPieceRef.current = null;
      return;
    }

    // 新方块产生
    if (!prev || prev.type !== currentPiece.type) {
      setPieceAnimState({
        isSpawning: true,
        isDropping: false,
        isRotating: false,
        isMoving: false,
        offsetY: 0,
        offsetX: 0,
        rotation: 0,
      });
      // 清除动画状态
      const timer = setTimeout(() => {
        setPieceAnimState(s => ({ ...s, isSpawning: false }));
      }, 200);
      prevPieceRef.current = { ...currentPiece };
      return () => clearTimeout(timer);
    }

    // 检测旋转变化
    if (prev.rotation !== currentPiece.rotation) {
      setPieceAnimState(s => ({ ...s, isRotating: true, rotation: currentPiece.rotation }));
      const timer = setTimeout(() => {
        setPieceAnimState(s => ({ ...s, isRotating: false }));
      }, 100);
      prevPieceRef.current = { ...currentPiece };
      return () => clearTimeout(timer);
    }

    // 检测移动
    if (prev.position) {
      const dx = currentPiece.position.x - prev.position.x;
      const dy = currentPiece.position.y - prev.position.y;
      
      if (dx !== 0 || dy !== 0) {
        setPieceAnimState(s => ({
          ...s,
          isMoving: dx !== 0,
          isDropping: dy > 0,
          offsetX: -dx * 28, // 格子宽度
          offsetY: -dy * 28, // 格子高度
        }));
        
        const timer = setTimeout(() => {
          setPieceAnimState(s => ({ ...s, isMoving: false, isDropping: false, offsetX: 0, offsetY: 0 }));
        }, 50);
        prevPieceRef.current = { ...currentPiece };
        return () => clearTimeout(timer);
      }
    }

    prevPieceRef.current = { ...currentPiece };
  }, [currentPiece]);

  // 检测新放置的方块（board变化但当前方块类型改变时）
  useEffect(() => {
    if (!currentPiece || !prevPieceRef.current) return;
    
    const prev = prevPieceRef.current;
    // 当方块类型改变时，说明上一个方块已锁定
    if (prev && prev.type !== currentPiece.type && prev.position) {
      // 找出刚锁定的方块位置
      const cells = new Set();
      const shape = PIECE_SHAPES[prev.type]?.[prev.rotation % (PIECE_SHAPES[prev.type]?.length || 1)] || [];
      for (let r = 0; r < shape.length; r++) {
        for (let c = 0; c < (shape[r]?.length || 0); c++) {
          if (shape[r][c]) {
            cells.add(`${prev.position.y + r}-${prev.position.x + c}`);
          }
        }
      }
      setNewlyPlacedCells(cells);
      
      const timer = setTimeout(() => {
        setNewlyPlacedCells(new Set());
      }, 300);
      return () => clearTimeout(timer);
    }
  }, [currentPiece?.type]);

  // 获取颜色
  const getColor = (cell) => {
    if (!cell) return null;
    if (typeof cell === 'number') {
      return PIECE_COLORS[cell] || '#ffffff';
    }
    if (typeof cell === 'string' && cell.startsWith('#')) {
      return cell;
    }
    return null;
  };

  // 计算当前方块的单元格位置
  const currentPieceCells = useMemo(() => {
    if (!currentPiece) return new Map();
    
    const cells = new Map();
    const { type, shape, position, color } = currentPiece;
    
    for (let r = 0; r < shape.length; r++) {
      for (let c = 0; c < shape[r].length; c++) {
        if (shape[r][c]) {
          const row = position.y + r;
          const col = position.x + c;
          cells.set(`${row}-${col}`, {
            color: color,
            type: type,
          });
        }
      }
    }
    return cells;
  }, [currentPiece]);

  // 获取幽灵方块坐标列表
  const ghostCells = useMemo(() => {
    if (!currentPiece || ghostY === null || ghostY === undefined) {
      console.log('ghostCells: no data', { currentPiece: !!currentPiece, ghostY });
      return new Set();
    }
    const { shape, position } = currentPiece;
    const cells = new Set();

    // 调试输出
    console.log('ghostCells calc:', {
      ghostY,
      positionX: position.x,
      shapeRows: shape.length,
      shapeFirstRow: shape[0],
    });

    for (let r = 0; r < shape.length; r++) {
      for (let c = 0; c < shape[r].length; c++) {
        if (shape[r][c]) {
          const ghostRow = ghostY + r;
          const ghostCol = position.x + c;
          cells.add(`${ghostRow}-${ghostCol}`);
          console.log(`  ghost cell: row=${ghostRow}, col=${ghostCol}, key=${ghostRow}-${ghostCol}`);
        }
      }
    }
    return cells;
  }, [currentPiece, ghostY]);

  // 检查是否为消除行
  const isClearingRow = (rowIndex) => clearingLines && clearingLines.includes(rowIndex);

  // 渲染单个格子
  const renderCell = (cell, rowIndex, colIndex) => {
    const boardColor = getColor(cell);
    const pieceName = typeof cell === 'number' ? PIECE_NAMES[cell] : '';
    const key = `${rowIndex}-${colIndex}`;
    
    // 检查是否是当前活动方块的格子
    const activeCell = currentPieceCells.get(key);
    const isGhost = !boardColor && !activeCell && ghostCells.has(key);
    const isNewlyPlaced = newlyPlacedCells.has(key);
    
    // 确定颜色：活动方块优先
    const cellColor = activeCell?.color || boardColor;
    
    // 计算动画类
    let animClass = '';
    if (activeCell && pieceAnimState.isSpawning) {
      animClass = 'piece-spawn';
    } else if (activeCell && pieceAnimState.isRotating) {
      animClass = 'piece-rotate';
    } else if (activeCell && (pieceAnimState.isMoving || pieceAnimState.isDropping)) {
      animClass = 'piece-move';
    } else if (isNewlyPlaced) {
      animClass = 'piece-lock';
    }
    
    // 计算动画偏移
    const style = { backgroundColor: cellColor || undefined };
    if (activeCell && (pieceAnimState.offsetX || pieceAnimState.offsetY)) {
      style.transform = `translate(${pieceAnimState.offsetX}px, ${pieceAnimState.offsetY}px)`;
      style.transition = 'transform 0.05s ease-out';
    }

    return (
      <div 
        key={key} 
        className={`game-cell ${cellColor ? 'filled' : ''} ${pieceName ? `piece-${pieceName}` : ''} ${isGhost ? 'ghost' : ''} ${animClass}`}
        style={style}
      />
    );
  };

  // 渲染游戏板
  const renderBoard = () => {
    return (
      <div className="game-board">
        {safeBoard.map((row, rowIndex) => (
          <div key={rowIndex} className={`game-row ${isClearingRow(rowIndex) ? 'clearing' : ''}`}>
            {row && row.map((cell, colIndex) => renderCell(cell, rowIndex, colIndex))}
          </div>
        ))}
      </div>
    );
  };

  // 渲染预览方块
  const renderPreview = (piece, title) => {
    if (!piece) return null;
    
    const previewGrid = Array(4).fill(null).map(() => Array(4).fill(0));
    const { shape, color } = piece;
    const offsetX = Math.floor((4 - shape[0].length) / 2);
    const offsetY = Math.floor((4 - shape.length) / 2);
    
    for (let r = 0; r < shape.length; r++) {
      for (let c = 0; c < shape[r].length; c++) {
        if (shape[r][c]) {
          previewGrid[r + offsetY][c + offsetX] = color;
        }
      }
    }
    
    return (
      <div className="preview-container">
        <h4 className="preview-title">{title}</h4>
        <div className="preview-board">
          {previewGrid.map((row, rowIndex) => (
            <div key={rowIndex} className="preview-row">
              {row.map((cell, colIndex) => {
                const color = getColor(cell);
                return (
                  <div 
                    key={`${rowIndex}-${colIndex}`} 
                    className={`preview-cell ${color ? 'filled' : ''}`}
                    style={color ? { backgroundColor: color } : {}}
                  />
                );
              })}
            </div>
          ))}
        </div>
      </div>
    );
  };

  // 渲染游戏状态覆盖层
  const renderStatusOverlay = () => {
    if (gameStatus === 'idle') {
      return (
        <div className="game-overlay">
          <div className="overlay-content">
            <h3>AI俄罗斯方块</h3>
            <p>点击"开始训练"或"开始演示"</p>
          </div>
        </div>
      );
    }
    
    if (gameStatus === 'paused') {
      return (
        <div className="game-overlay">
          <div className="overlay-content">
            <h3>暂停</h3>
            <p>点击继续游戏</p>
          </div>
        </div>
      );
    }
    
    if (gameStatus === 'gameover' || gameStatus === 'game_over') {
      return (
        <div className="game-overlay">
          <div className="overlay-content">
            <h3>游戏结束</h3>
            <p>最终得分: {score}</p>
          </div>
        </div>
      );
    }
    
    return null;
  };

  return (
    <div className="game-container">
      <div className="game-main">
        <div className="game-board-wrapper">
          {renderBoard()}
          {renderStatusOverlay()}
        </div>
        
        <div className="game-sidebar">
          <div className="score-panel">
            <div className="score-item">
              <span className="score-label">得分</span>
              <span className="score-value">{score}</span>
            </div>
            <div className="score-item">
              <span className="score-label">行数</span>
              <span className="score-value">{lines}</span>
            </div>
            <div className="score-item">
              <span className="score-label">等级</span>
              <span className="score-value">{level}</span>
            </div>
          </div>
          
          {renderPreview(nextPiece, '下一个')}
          
          <div className="game-status">
            <span className={`status-indicator ${gameStatus}`} />
            <span className="status-text">
              {gameStatus === 'playing' ? '游戏中' :
               gameStatus === 'paused' ? '已暂停' :
               (gameStatus === 'gameover' || gameStatus === 'game_over') ? '游戏结束' : '等待开始'}
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}

export default Game;
