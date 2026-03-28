# -*- coding: utf-8 -*-
"""
屏幕截图与牌面分割模块
负责捕获微信小程序麻将游戏画面并分割出各个区��
"""

import mss
import numpy as np
from PIL import Image
import pyautogui
import time


class ScreenCapture:
    """屏幕截图捕获器"""

    def __init__(self, region=None):
        """
        初始化截图器
        Args:
            region: (x, y, width, height) 指定截图区域，None则为全屏
        """
        self.region = region
        self.sct = mss.mss()

    def capture(self, filename=None):
        """
        捕获屏幕截图
        Args:
            filename: 保存路径，None则不保存
        Returns:
            PIL.Image 对象
        """
        if self.region:
            x, y, w, h = self.region
            screenshot = self.sct.grab({
                'left': x,
                'top': y,
                'width': w,
                'height': h
            })
        else:
            screenshot = self.sct.grab(self.sct.monitors[1])

        # 转换为PIL Image
        img = Image.frombytes('RGB', screenshot.size, screenshot.rgb)

        if filename:
            img.save(filename)

        return img

    def capture_player_hand(self, region):
        """捕获玩家手牌区域"""
        x, y, w, h = region
        screenshot = self.sct.grab({
            'left': x,
            'top': y,
            'width': w,
            'height': h
        })
        return Image.frombytes('RGB', screenshot.size, screenshot.rgb)

    def capture_desktop(self, region):
        """捕获桌面牌区域"""
        x, y, w, h = region
        screenshot = self.sct.grab({
            'left': x,
            'top': y,
            'width': w,
            'height': h
        })
        return Image.frombytes('RGB', screenshot.size, screenshot.rgb)

    def capture_discard(self, region):
        """捕获弃牌区"""
        x, y, w, h = region
        screenshot = self.sct.grab({
            'left': x,
            'top': y,
            'width': w,
            'height': h
        })
        return Image.frombytes('RGB', screenshot.size, screenshot.rgb)

    def get_window_position(self, window_title):
        """
        获取窗口位置（用于微信小程序）
        Args:
            window_title: 窗口标题关键字
        Returns:
            (x, y, width, height) or None
        """
        # 尝试使用pyautogui获取窗口
        try:
            import pyautogui
            # 使用pyautogui的screenshot获取屏幕信息
            screen_width, screen_height = pyautogui.size()
            return (0, 0, screen_width, screen_height)
        except Exception as e:
            print(f"获取窗口位置失败: {e}")
            return None

    def __del__(self):
        """清理资源"""
        if hasattr(self, 'sct'):
            self.sct.close()


class TileSegmenter:
    """牌面分割器 - 将麻将区域分割成单独的牌"""

    def __init__(self):
        self.tile_width = 40  # 牌宽度（需要根据实际截图调整）
        self.tile_height = 60  # 牌高度

    def segment_hand_tiles(self, image, num_tiles=14):
        """
        分割手牌
        Args:
            image: PIL.Image 对象
            num_tiles: 预期牌数量
        Returns:
            list of PIL.Image 对象
        """
        tiles = []
        width = image.width
        tile_w = width // num_tiles

        for i in range(num_tiles):
            left = i * tile_w
            tile = image.crop((left, 0, left + tile_w, image.height))
            tiles.append(tile)

        return tiles

    def segment_desktop_tiles(self, image):
        """
        分割桌面牌
        Args:
            image: PIL.Image 对象
        Returns:
            list of PIL.Image 对象
        """
        # 简单实现：按固定宽度分割
        tiles = []
        width = image.width
        height = image.height

        if width < 20:
            return tiles

        # 计算可能的牌数量
        num_tiles = max(1, width // 50)
        tile_w = width // num_tiles

        for i in range(num_tiles):
            left = i * tile_w
            tile = image.crop((left, 0, min(left + tile_w, width), height))
            tiles.append(tile)

        return tiles

    def segment_discard_tiles(self, image):
        """
        分割弃牌区
        Args:
            image: PIL.Image 对象
        Returns:
            list of PIL.Image 对象
        """
        return self.segment_desktop_tiles(image)


def find_game_window():
    """查找微信小程序游戏窗口位置"""
    capturer = ScreenCapture()

    # 默认返回全屏
    # 实际使用时需要根据具体窗口位置调整
    pos = capturer.get_window_position("微信")
    if pos:
        return pos

    # 返回默认全屏区域
    screen_width, screen_height = pyautogui.size()
    return (0, 0, screen_width, screen_height)


if __name__ == "__main__":
    # 测试截图功能
    print("=" * 50)
    print("测试屏幕截图模块")
    print("=" * 50)

    capturer = ScreenCapture()

    # 捕获屏幕
    print("\n[1] 捕获屏幕截图...")
    screenshot = capturer.capture("data/test_screenshot.png")
    print(f"    截图尺寸: {screenshot.width} x {screenshot.height}")

    # 测试分割器
    print("\n[2] 测试牌面分割器...")
    segmenter = TileSegmenter()

    # 模拟分割手牌
    # 创建测试图像
    test_img = Image.new('RGB', (700, 100), color='white')
    tiles = segmenter.segment_hand_tiles(test_img, num_tiles=14)
    print(f"    分割出手牌: {len(tiles)} 张")

    print("\n[3] 截图模块测试完成!")
    print(f"    测试截图已保存到: data/test_screenshot.png")