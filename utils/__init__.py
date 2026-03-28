# -*- coding: utf-8 -*-


# Utils 工具函数模块

def tile_to_index(tile: str) -> int:
    """将牌面转换为索引 (0-33)"""
    suits = {'m': 0, 'p': 9, 's': 18, 'z': 27}
    t = tile.strip()
    if t:
        suit = t[-1]
        num = int(t[:-1]) if t[:-1].isdigit() else 0
        return suits.get(suit, 0) + num - 1
    return 0


def index_to_tile(index: int) -> str:
    """将索引转换为牌面"""
    if index < 9:
        return f"{index + 1}m"
    elif index < 18:
        return f"{index - 8}p"
    elif index < 27:
        return f"{index - 17}s"
    else:
        return f"{index - 26}z"


def print_tile_set(tiles: list) -> None:
    """打印牌组（用于调试）"""
    print("  [" + " ".join(tiles) + "]")


__all__ = ['tile_to_index', 'index_to_tile', 'print_tile_set']