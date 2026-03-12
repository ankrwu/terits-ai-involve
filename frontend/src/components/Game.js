import React from 'react';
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

/**
 * 游戏显示组件
 */
function Game({ 
  board, 
  currentPiece, 
  nextPiece, 
  score, 
  lines, 
  level, 
  gameStatus,
  width = 10, 
  height = 20 
}) {
  // 确保board存在且是数组
  const safeBoard = board && Array.isArray(board) && board.length > 0 
    ? board 
    : Array(height).fill(null).map(() => Array(width).fill(0));

  // 获取颜色
  const getColor = (cell) => {
    if (!cell) return null;
    // 如果cell是数字(ASCII码)，转换为颜色
    if (typeof cell === 'number') {
      return PIECE_COLORS[cell] || '#ffffff';
    }
    // 如果cell已经是颜色字符串
    if (typeof cell === 'string' && cell.startsWith('#')) {
      return cell;
    }
    return null;
  };

  // 渲染单个格子
  const renderCell = (cell, rowIndex, colIndex) => {
    const color = getColor(cell);
    const pieceName = typeof cell === 'number' ? PIECE_NAMES[cell] : '';
    
    return (
      <div 
        key={`${rowIndex}-${colIndex}`} 
        className={`game-cell ${color ? 'filled' : ''} ${pieceName ? `piece-${pieceName}` : ''}`}
        style={color ? { backgroundColor: color } : {}}
      />
    );
  };

  // 渲染游戏板
  const renderBoard = () => {
    return (
      <div className="game-board">
        {safeBoard.map((row, rowIndex) => (
          <div key={rowIndex} className="game-row">
            {row && row.map((cell, colIndex) => renderCell(cell, rowIndex, colIndex))}
          </div>
        ))}
      </div>
    );
  };

  // 渲染预览方块
  const renderPreview = (piece, title) => {
    if (!piece) return null;
    
    // 创建4x4的预览网格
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
    
    if (gameStatus === 'gameover') {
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
               gameStatus === 'gameover' ? '游戏结束' : '等待开始'}
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}

export default Game;
