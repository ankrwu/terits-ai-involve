/**
 * API服务封装
 */

const API_BASE_URL = 'http://localhost:8080/api';

/**
 * 封装fetch JSON请求
 */
async function fetchJson(url, options = {}) {
  const defaultOptions = {
    headers: {
      'Content-Type': 'application/json',
    },
  };
  
  const mergedOptions = {
    ...defaultOptions,
    ...options,
    headers: {
      ...defaultOptions.headers,
      ...options.headers,
    },
  };

  const response = await fetch(url, mergedOptions);
  
  if (!response.ok) {
    const error = await response.json().catch(() => ({ message: '请求失败' }));
    throw new Error(error.message || `HTTP错误: ${response.status}`);
  }
  
  return response.json();
}

// ==================== 训练控制API ====================

/**
 * 开始训练
 */
export async function startTraining(config = {}) {
  return fetchJson(`${API_BASE_URL}/training/start`, {
    method: 'POST',
    body: JSON.stringify(config),
  });
}

/**
 * 停止训练
 */
export async function stopTraining() {
  return fetchJson(`${API_BASE_URL}/training/stop`, {
    method: 'POST',
  });
}

/**
 * 暂停训练
 */
export async function pauseTraining() {
  return fetchJson(`${API_BASE_URL}/training/pause`, {
    method: 'POST',
  });
}

/**
 * 恢复训练
 */
export async function resumeTraining() {
  return fetchJson(`${API_BASE_URL}/training/resume`, {
    method: 'POST',
  });
}

/**
 * 获取训练状态
 */
export async function getTrainingStatus() {
  return fetchJson(`${API_BASE_URL}/training/status`);
}

// ==================== 模型管理API ====================

/**
 * 获取模型列表
 */
export async function getModels() {
  return fetchJson(`${API_BASE_URL}/models`);
}

/**
 * 保存模型
 */
export async function saveModel(name) {
  return fetchJson(`${API_BASE_URL}/models/save`, {
    method: 'POST',
    body: JSON.stringify({ name }),
  });
}

/**
 * 加载模型
 */
export async function loadModel(id) {
  return fetchJson(`${API_BASE_URL}/models/load/${id}`, {
    method: 'POST',
  });
}

/**
 * 删除模型
 */
export async function deleteModel(id) {
  return fetchJson(`${API_BASE_URL}/models/${id}`, {
    method: 'DELETE',
  });
}

// ==================== 演示API ====================

/**
 * 开始演示
 */
export async function startDemo(id, speed = 5) {
  return fetchJson(`${API_BASE_URL}/demo/start/${id}?speed=${speed}`, {
    method: 'POST',
  });
}

/**
 * 停止演示
 */
export async function stopDemo() {
  return fetchJson(`${API_BASE_URL}/demo/stop`, {
    method: 'POST',
  });
}

/**
 * 暂停演示
 */
export async function pauseDemo() {
  return fetchJson(`${API_BASE_URL}/demo/pause`, {
    method: 'POST',
  });
}

/**
 * 恢复演示
 */
export async function resumeDemo() {
  return fetchJson(`${API_BASE_URL}/demo/resume`, {
    method: 'POST',
  });
}

/**
 * 获取演示状态
 */
export async function getDemoStatus() {
  return fetchJson(`${API_BASE_URL}/demo/status`);
}

/**
 * 设置演示速度
 */
export async function setDemoSpeed(speed) {
  return fetchJson(`${API_BASE_URL}/demo/speed?speed=${speed}`, {
    method: 'POST',
  });
}

const apiExports = {
  startTraining,
  stopTraining,
  pauseTraining,
  resumeTraining,
  getTrainingStatus,
  getModels,
  saveModel,
  loadModel,
  deleteModel,
  startDemo,
  stopDemo,
  pauseDemo,
  resumeDemo,
  getDemoStatus,
  setDemoSpeed,
};

export default apiExports;
