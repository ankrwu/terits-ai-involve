import React from 'react';
import './Layout.css';

/**
 * 页面布局组件
 */
function Layout({ children, sidebar }) {
  return (
    <div className="layout-container">
      <header className="layout-header">
        <div className="header-content">
          <h1 className="header-title">
            <span className="title-icon">🎮</span>
            AI俄罗斯方块训练
          </h1>
          <p className="header-subtitle">使用遗传算法训练AI玩俄罗斯方块</p>
        </div>
      </header>
      
      <main className="layout-main">
        <div className="main-content">
          {children}
        </div>
        {sidebar && (
          <aside className="main-sidebar">
            {sidebar}
          </aside>
        )}
      </main>
      
      <footer className="layout-footer">
        <div className="footer-content">
          <span>遗传算法参数: 种群规模 50 | 变异率 10% | 交叉率 80%</span>
        </div>
      </footer>
    </div>
  );
}

/**
 * 标签页布局
 */
function TabLayout({ tabs, activeTab, onTabChange }) {
  return (
    <div className="tab-layout">
      <div className="tab-header">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            className={`tab-button ${activeTab === tab.id ? 'active' : ''}`}
            onClick={() => onTabChange(tab.id)}
          >
            {tab.icon && <span className="tab-icon">{tab.icon}</span>}
            {tab.label}
          </button>
        ))}
      </div>
      <div className="tab-content">
        {tabs.find(t => t.id === activeTab)?.content}
      </div>
    </div>
  );
}

/**
 * 卡片布局
 */
function Card({ title, children, className = '' }) {
  return (
    <div className={`card ${className}`}>
      {title && <h3 className="card-title">{title}</h3>}
      <div className="card-content">
        {children}
      </div>
    </div>
  );
}

/**
 * 网格布局
 */
function Grid({ children, columns = 2, gap = 20 }) {
  return (
    <div 
      className="grid-container" 
      style={{ 
        gridTemplateColumns: `repeat(${columns}, 1fr)`,
        gap: `${gap}px` 
      }}
    >
      {children}
    </div>
  );
}

export default Layout;
export { TabLayout, Card, Grid };
