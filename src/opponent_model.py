# -*- coding: utf-8 -*-
"""对手建模模块"""

from typing import Dict, List, Optional, Tuple
from collections import Counter
import json
import os


class PlayerInfo:
    """玩家信息"""

    def __init__(self, player_id: int, position: str = "未知"):
        self.player_id = player_id
        self.position = position  # 上家/对家/下家

        # 出牌历史
        self.discard_history: List[str] = []

        # 碰杠记录
        self.pong_history: List[str] = []
        self.kong_history: List[str] = []

        # 听牌状态
        self.is_ting = False
        self.ting_tiles: List[str] = []  # 推断的听牌范围

        # 打牌风格分析
        self.style = "未知"  # 保守/激进/平衡

    def add_discard(self, tile: str):
        """记录打牌"""
        self.discard_history.append(tile)

    def add_pong(self, tile: str):
        """记录碰牌"""
        self.pong_history.append(tile)

    def add_kong(self, tile: str):
        """记录杠牌"""
        self.kong_history.append(tile)

    def analyze_style(self) -> str:
        """分析打牌风格"""
        if not self.discard_history:
            return "未知"

        # 分析最近打牌
        recent = self.discard_history[-5:] if len(self.discard_history) >= 5 else self.discard_history

        # 简单规则：经常打孤张可能保守，经常放炮可能激进
        # 这里只是简化示例
        return "平衡"

    def to_dict(self) -> Dict:
        """导出为字典"""
        return {
            'player_id': self.player_id,
            'position': self.position,
            'discard_history': self.discard_history,
            'is_ting': self.is_ting,
            'ting_tiles': self.ting_tiles,
            'style': self.analyze_style()
        }


class OpponentModel:
    """对手建模器"""

    def __init__(self, data_dir: str = "data"):
        self.players: Dict[int, PlayerInfo] = {}
        self.data_dir = data_dir

        # 初始化4个玩家
        positions = ["下家", "对家", "上家", "自己"]
        for i in range(4):
            self.players[i] = PlayerInfo(i, positions[i])

    def update_player_discard(self, player_id: int, tile: str):
        """更新玩家打牌记录"""
        if player_id in self.players:
            self.players[player_id].add_discard(tile)

    def update_player_ting(self, player_id: int, tiles: List[str]):
        """更新玩家听牌状态"""
        if player_id in self.players:
            self.players[player_id].is_ting = True
            self.players[player_id].ting_tiles = tiles

    def predict_ting_probability(self, player_id: int) -> float:
        """
        预测某玩家是否听牌
        Returns: 听牌概率 (0-1)
        """
        if player_id not in self.players:
            return 0.0

        player = self.players[player_id]
        discards = player.discard_history

        if player.is_ting:
            return 0.95

        # 简化判断：打了10张牌后，可能听牌
        if len(discards) >= 10:
            # 观察牌池情况判断
            return 0.3

        return 0.0

    def predict_ting_tiles(self, player_id: int) -> List[str]:
        """推测听牌范围"""
        if player_id not in self.players:
            return []

        player = self.players[player_id]
        return player.ting_tiles

    def get_dangerous_tiles(self) -> List[Tuple[str, float]]:
        """
        获取危险牌（可能被其他玩家胡的牌）
        Returns: [(牌面, 危险度), ...]
        """
        dangerous = []

        for player_id, player in self.players.items():
            if player_id == 0:  # 跳过自己
                continue

            if player.is_ting:
                # 已是听牌状态，所有听牌都是危险牌
                for tile in player.ting_tiles:
                    dangerous.append((tile, 0.85))
            else:
                # 未听牌，根据打牌推测
                probability = self.predict_ting_probability(player_id)
                if probability > 0.2:
                    # 推测听牌范围（简化）
                    for tile in player.discard_history[-3:]:
                        dangerous.append((tile, 0.2))

        # 按危险度排序
        dangerous.sort(key=lambda x: x[1], reverse=True)
        return dangerous[:5]  # 返回前5个最危险的

    def save_history(self, filename: str = "opponent_history.json"):
        """保存历史记录"""
        filepath = os.path.join(self.data_dir, filename)
        os.makedirs(self.data_dir, exist_ok=True)

        history = {pid: player.to_dict() for pid, player in self.players.items()}

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(history, f, ensure_ascii=False, indent=2)

        print(f"[信息] 对手数据已保存到: {filepath}")

    def load_history(self, filename: str = "opponent_history.json"):
        """加载历史记录"""
        filepath = os.path.join(self.data_dir, filename)

        if not os.path.exists(filepath):
            print(f"[信息] 没有找到历史记录文件: {filepath}")
            return False

        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                history = json.load(f)

            for pid, data in history.items():
                if int(pid) in self.players:
                    player = self.players[int(pid)]
                    player.discard_history = data.get('discard_history', [])
                    player.is_ting = data.get('is_ting', False)
                    player.ting_tiles = data.get('ting_tiles', [])

            print(f"[信息] 对手数据已加载")
            return True
        except Exception as e:
            print(f"[错误] 加载历史记录失败: {e}")
            return False


if __name__ == "__main__":
    print("=" * 50)
    print("测试对手建模模块")
    print("=" * 50)

    # 创建模型
    model = OpponentModel()

    # 模拟一些打牌记录
    print("\n[1] 更新玩家数据...")
    model.update_player_discard(1, '3m')
    model.update_player_discard(1, '5p')
    model.update_player_discard(2, '8s')
    model.update_player_discard(2, '2z')

    # 推测听牌概率
    print("\n[2] 推测听牌概率...")
    for pid in [1, 2, 3]:
        prob = model.predict_ting_probability(pid)
        player = model.players[pid]
        print(f"    玩家{pid}({player.position}): 听牌概率 {prob*100:.1f}%")

    # 危险牌
    print("\n[3] 危险牌评估...")
    dangerous = model.get_dangerous_tiles()
    for tile, risk in dangerous:
        print(f"    {tile}: 危险度 {risk*100:.1f}%")

    # 保存/加载
    print("\n[4] 测试保存...")
    model.save_history()
    model.load_history()

    print("\n[5] 对手建模模块测试完成!")