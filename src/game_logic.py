# -*- coding: utf-8 -*-
"""
游戏规则与逻辑模块
实现福州麻将规则、胡牌判定、听牌判断
"""

from collections import Counter
from typing import List, Tuple, Optional, Dict
import random


# ============== 福州麻将牌型定义 ==============
# 万：1-9万 (1m-9m)
# 筒：1-9筒 (1p-9p)
# 索：1-9索 (1s-9s)
# 字牌：东南西北中发白 (1-7z)
# 花牌：春夏秋冬梅兰竹菊 (1-8h)

class MahjongTile:
    """麻将牌类"""

    # 牌型常量
    TILE_TYPES = ['m', 'p', 's', 'z', 'h']  # 万、筒、索、字、花

    # 牌面名称映射
    TILE_NAMES = {
        '1m': '一万', '2m': '二万', '3m': '三万', '4m': '四万', '5m': '五万',
        '6m': '六万', '7m': '七万', '8m': '八万', '9m': '九万',
        '1p': '一筒', '2p': '二筒', '3p': '三筒', '4p': '四筒', '5p': '五筒',
        '6p': '六筒', '7p': '七筒', '8p': '八筒', '9p': '九筒',
        '1s': '一索', '2s': '二索', '3s': '三索', '4s': '四索', '5s': '五索',
        '6s': '六索', '7s': '七索', '8s': '八索', '9s': '九索',
        '1z': '东', '2z': '南', '3z': '西', '4z': '北', '5z': '中',
        '6z': '发', '7z': '白',
        '1h': '春', '2h': '夏', '3h': '秋', '4h': '冬',
        '5h': '梅', '6h': '兰', '7h': '竹', '8h': '菊',
    }

    def __init__(self, tile_str: str):
        """
        初始化麻将牌
        Args:
            tile_str: 牌面字符串，如 '1m', '5p', '3s', '1z', '1h'
        """
        self.tile = tile_str
        self.suit = tile_str[-1]  # m, p, s, z, h
        self.number = int(tile_str[:-1]) if tile_str[:-1].isdigit() else 0

    def __str__(self):
        return self.TILE_NAMES.get(self.tile, self.tile)

    def __repr__(self):
        return f"MahjongTile('{self.tile}')"

    def __eq__(self, other):
        if isinstance(other, MahjongTile):
            return self.tile == other.tile
        return False

    def __hash__(self):
        return hash(self.tile)

    def is_honor(self) -> bool:
        """是否为字牌"""
        return self.suit == 'z'

    def is_flowers(self) -> bool:
        """是否为花牌"""
        return self.suit == 'h'

    def is_terminal(self) -> bool:
        """是否为序数牌（1,9）"""
        return self.suit in ['m', 'p', 's'] and self.number in [1, 9]

    def get_score_value(self) -> int:
        """获取牌的分值"""
        if self.suit == 'h':  # 花牌
            return 1
        elif self.is_terminal() or self.is_honor():  # 字牌或1,9
            return 2
        else:
            return 1


class HandTiles:
    """手牌管理类"""

    def __init__(self, tiles: List[str] = None):
        """
        初始化手牌
        Args:
            tiles: 牌面字符串列表
        """
        self.tiles = [MahjongTile(t) for t in (tiles or [])]
        self.ting_tiles = []  # 听牌列表
        self.is_ting = False  # 是否听牌
        self.is_win = False   # 是否胡牌

    def add_tile(self, tile_str: str):
        """摸牌"""
        self.tiles.append(MahjongTile(tile_str))
        self._sort_tiles()

    def remove_tile(self, tile_str: str):
        """打牌"""
        tile = MahjongTile(tile_str)
        for i, t in enumerate(self.tiles):
            if t == tile:
                self.tiles.pop(i)
                return True
        return False

    def _sort_tiles(self):
        """整理手牌（排序）"""
        self.tiles.sort(key=lambda t: (t.suit, t.number))

    def get_tile_counts(self) -> Counter:
        """获取牌的数量统计"""
        return Counter([t.tile for t in self.tiles])

    def to_list(self) -> List[str]:
        """转换为字符串列表"""
        return [t.tile for t in self.tiles]

    def __len__(self):
        return len(self.tiles)

    def __str__(self):
        return ' '.join([str(t) for t in self.tiles])


# ============== 胡牌判定算法 ==============

def check_win(tiles: List[MahjongTile]) -> bool:
    """
    检查是否胡牌
    福州麻将：3N+2 模式（N个顺子/刻子 + 1对子）
    """
    if len(tiles) % 3 != 2:
        return False

    # 统计牌
    counter = Counter([t.tile for t in tiles])

    # 分离字牌和数牌
    honor_tiles = [t for t in tiles if t.is_honor()]
    number_tiles = [t for t in tiles if not t.is_honor() and not t.is_flowers()]

    # 检查七对子（特殊胡牌型）
    if _check_seven_pairs(counter):
        return True

    # 检查普通胡牌
    return _check_normal_win(number_tiles, honor_tiles)


def _check_seven_pairs(counter: Counter) -> bool:
    """检查七对子"""
    if len(counter) != 7:
        return False

    for count in counter.values():
        if count != 2:
            return False
    return True


def _check_normal_win(number_tiles: List[MahjongTile], honor_tiles: List[MahjongTile]) -> bool:
    """检查普通胡牌（3N+2）"""
    # 简化实现：检查是否能组成 3N+2 形式
    # 这里需要更复杂的递归算法

    # 转为可用格式
    all_tiles = number_tiles + honor_tiles
    if not all_tiles:
        return False

    # 尝试匹配（简化版）
    counter = Counter([t.tile for t in all_tiles])

    def can_form(tiles_dict: Dict[str, int], target_len: int) -> bool:
        if target_len == 0:
            return True
        if not tiles_dict:
            return False

        # 找一个最少的牌
        first_tile = min(tiles_dict.keys(), key=lambda x: tiles_dict[x])
        count = tiles_dict[first_tile]

        if count >= 3:
            # 尝试刻子
            new_dict = tiles_dict.copy()
            new_dict[first_tile] -= 3
            if new_dict[first_tile] == 0:
                del new_dict[first_tile]
            if can_form(new_dict, target_len - 3):
                return True

        # 尝试顺子
        # 需要根据牌的类型判断
        tile = MahjongTile(first_tile)
        if tile.suit in ['m', 'p', 's']:
            next1 = f"{tile.number + 1}{tile.suit}"
            next2 = f"{tile.number + 2}{tile.suit}"

            if (next1 in tiles_dict and tiles_dict[next1] > 0 and
                next2 in tiles_dict and tiles_dict[next2] > 0):
                new_dict = tiles_dict.copy()
                new_dict[first_tile] -= 1
                new_dict[next1] -= 1
                new_dict[next2] -= 1

                if new_dict[first_tile] == 0:
                    del new_dict[first_tile]
                if new_dict[next1] == 0:
                    del new_dict[next1]
                if new_dict[next2] == 0:
                    del new_dict[next2]

                if can_form(new_dict, target_len - 3):
                    return True

        return False

    # 检查是否有对子
    has_pair = any(count >= 2 for count in counter.values())

    # 检查是否能拆成 3N 组合
    total = sum(counter.values())

    if has_pair:
        # 去除一个对子后检查
        for tile in counter:
            if counter[tile] >= 2:
                test_dict = counter.copy()
                test_dict[tile] -= 2
                if test_dict[tile] == 0:
                    del test_dict[tile]
                if can_form(test_dict, total - 2):
                    return True

    return False


def check_ting(tiles: List[MahjongTile]) -> Tuple[bool, List[str]]:
    """
    检查是否听牌
    Returns:
        (是否听牌, 听牌列表)
    """
    # 所有可能的牌型（去掉花牌后的34种基本牌）
    all_tiles = [
        f"{i}{s}" for s in ['m', 'p', 's', 'z']
        for i in range(1, 10) if not (s == 'z' and i > 7)
    ]

    possible_tiles = []

    for test_tile in all_tiles:
        # 添加测试牌
        test_hand = tiles + [MahjongTile(test_tile)]

        if check_win(test_hand):
            possible_tiles.append(test_tile)

    is_ting = len(possible_tiles) > 0
    return is_ting, possible_tiles


def calculate_win_probability(hand_tiles: HandTiles, remaining_tiles: Dict[str, int]) -> float:
    """
    计算胡牌概率
    Args:
        hand_tiles: 手牌对象
        remaining_tiles: 剩余牌堆统计
    Returns:
        胡牌概率 (0-1)
    """
    tiles = hand_tiles.tiles

    # 检查是否已经听牌
    is_ting, ting_tiles = check_ting(tiles)
    if is_ting:
        # 计算进张概率
        total_remaining = sum(remaining_tiles.values())
        if total_remaining == 0:
            return 0.0

        win_cards = sum(remaining_tiles.get(t, 0) for t in ting_tiles)
        return win_cards / total_remaining

    # 未听牌，估算听牌概率（简化版）
    # 实际需要更复杂的计算
    return 0.0


# ============== 出牌风险评估 ==============

def evaluate_discard_risk(tile: str, opponent_info: List[Dict]) -> float:
    """
    评估打牌风险（放炮概率）
    Args:
        tile: 要打的牌
        opponent_info: 对手信息列表
    Returns:
        风险等级 (0-1，1为最高风险)
    """
    risk = 0.0

    for info in opponent_info:
        # 已听牌
        if info.get('is_ting', False):
            # 检查是否在对手听牌范围内
            if tile in info.get('ting_tiles', []):
                risk = max(risk, 0.9)

        # 根据对手出牌历史评估
        discard_history = info.get('discard_history', [])
        recent_discards = discard_history[-5:] if len(discard_history) > 5 else discard_history

        # 刚打过相近的牌，说明不需要
        # 打的少说明在收集

    return risk


# ============== 测试 ==============

if __name__ == "__main__":
    print("=" * 50)
    print("测试游戏规则模块")
    print("=" * 50)

    # 测试1：手牌添加和排序
    print("\n[1] 测试手牌管理...")
    hand = HandTiles(['3m', '1p', '5s', '3m', '7z', '2m', '8s', '3m'])
    hand.add_tile('5p')
    print(f"    手牌: {hand}")
    print(f"    牌数: {len(hand)}")

    # 测试2：胡牌判断
    print("\n[2] 测试胡牌判断...")

    # 测试普通胡牌 (123m 456p 789s 111z 22z)
    win_hand = [
        MahjongTile('1m'), MahjongTile('2m'), MahjongTile('3m'),
        MahjongTile('4p'), MahjongTile('5p'), MahjongTile('6p'),
        MahjongTile('7s'), MahjongTile('8s'), MahjongTile('9s'),
        MahjongTile('1z'), MahjongTile('1z'), MahjongTile('1z'),
        MahjongTile('2z'), MahjongTile('2z'),
    ]
    result = check_win(win_hand)
    print(f"    123m 456p 789s 111z 22z: {'胡牌' if result else '未胡'}")

    # 测试七对子
    seven_pair = [
        MahjongTile('1m'), MahjongTile('1m'),
        MahjongTile('2m'), MahjongTile('2m'),
        MahjongTile('3m'), MahjongTile('3m'),
        MahjongTile('4m'), MahjongTile('4m'),
        MahjongTile('5m'), MahjongTile('5m'),
        MahjongTile('6m'), MahjongTile('6m'),
        MahjongTile('7m'), MahjongTile('7m'),
    ]
    result = check_win(seven_pair)
    print(f"    七对子: {'胡牌' if result else '未胡'}")

    # 测试3：听牌判断
    print("\n[3] 测试听牌判断...")
    # 听牌示例：123456789m + 1p1p (听1p)
    ting_hand = [MahjongTile(f'{i}m') for i in range(1, 10)] + \
                [MahjongTile('1p'), MahjongTile('1p')]
    is_ting, ting_tiles = check_ting(ting_hand)
    print(f"    123456789m 11p: 听牌={is_ting}, 听: {ting_tiles}")

    print("\n[4] 游戏规则模块测试完成!")