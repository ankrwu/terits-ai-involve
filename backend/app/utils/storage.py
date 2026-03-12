"""
模型存储工具
"""
import json
import os
from datetime import datetime
from typing import Dict, Any, List, Optional


class ModelStorage:
    """模型存储管理器"""

    def __init__(self, storage_dir: str = 'saved_models'):
        """
        初始化存储管理器

        Args:
            storage_dir: 存储目录
        """
        self.storage_dir = storage_dir
        os.makedirs(storage_dir, exist_ok=True)

    def save(
        self,
        chromosome_data: Dict[str, Any],
        name: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        保存模型

        Args:
            chromosome_data: 染色体数据
            name: 模型名称
            metadata: 额外元数据

        Returns:
            保存的文件路径
        """
        if name is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            name = f"model_{timestamp}"

        filepath = os.path.join(self.storage_dir, f"{name}.json")

        model_data = {
            'name': name,
            'chromosome': chromosome_data,
            'saved_at': datetime.now().isoformat(),
            'metadata': metadata or {},
        }

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(model_data, f, indent=2, ensure_ascii=False)

        return filepath

    def load(self, filepath: str) -> Optional[Dict[str, Any]]:
        """
        加载模型

        Args:
            filepath: 文件路径

        Returns:
            模型数据
        """
        if not os.path.exists(filepath):
            return None

        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)

    def delete(self, filepath: str) -> bool:
        """
        删除模型

        Args:
            filepath: 文件路径

        Returns:
            是否成功
        """
        try:
            os.remove(filepath)
            return True
        except:
            return False

    def list_all(self) -> List[Dict[str, Any]]:
        """
        列出所有模型

        Returns:
            模型列表
        """
        models = []

        for filename in os.listdir(self.storage_dir):
            if filename.endswith('.json'):
                filepath = os.path.join(self.storage_dir, filename)
                try:
                    data = self.load(filepath)
                    models.append({
                        'filepath': filepath,
                        'name': data.get('name', filename),
                        'saved_at': data.get('saved_at', ''),
                        'chromosome': data.get('chromosome', {}),
                        'metadata': data.get('metadata', {}),
                    })
                except:
                    continue

        return sorted(models, key=lambda m: m['saved_at'], reverse=True)

    def get_by_name(self, name: str) -> Optional[Dict[str, Any]]:
        """
        根据名称获取模型

        Args:
            name: 模型名称

        Returns:
            模型数据
        """
        filepath = os.path.join(self.storage_dir, f"{name}.json")
        return self.load(filepath)

    def exists(self, name: str) -> bool:
        """
        检查模型是否存在

        Args:
            name: 模型名称

        Returns:
            是否存在
        """
        filepath = os.path.join(self.storage_dir, f"{name}.json")
        return os.path.exists(filepath)


# 默认存储实例
storage = ModelStorage()
