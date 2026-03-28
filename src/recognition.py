# -*- coding: utf-8 -*-
"""
牌面识别模块
使用模板匹配识别麻将牌
"""
import cv2
import numpy as np
from PIL import Image
from typing import List, Optional, Tuple
import os


class TileRecognizer:
    """麻将牌识别器"""

    def __init__(self, template_dir: str = "models/templates"):
        """
        初始化识别器
        Args:
            template_dir: 模板图片目录
        """
        self.template_dir = template_dir
        self.templates = {}
        self.initialized = False

    def load_templates(self):
        """加载牌面模板"""
        if not os.path.exists(self.template_dir):
            print(f"[警告] 模板目录不存在: {self.template_dir}")
            print("[信息] 使用模拟识别模式（随机生成牌面）")
            return False

        # 加载所有模板
        template_files = os.listdir(self.template_dir)
        for f in template_files:
            if f.endswith('.png') or f.endswith('.jpg'):
                tile_name = os.path.splitext(f)[0]
                template = cv2.imread(os.path.join(self.template_dir, f))
                if template is not None:
                    self.templates[tile_name] = template

        if self.templates:
            self.initialized = True
            print(f"[信息] 加载了 {len(self.templates)} 个模板")
            return True
        return False

    def recognize_from_image(self, image: Image.Image) -> List[str]:
        """
        从图像中识别牌面
        Args:
            image: PIL.Image 对象
        Returns:
            识别结果列表
        """
        # 转换为OpenCV格式
        cv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
        gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)

        if self.initialized:
            return self._template_match(gray)
        else:
            return self._simulate_recognition(gray)

    def recognize_from_file(self, image_path: str) -> List[str]:
        """从文件识别"""
        if not os.path.exists(image_path):
            print(f"[错误] 文件不存在: {image_path}")
            return []

        img = Image.open(image_path)
        return self.recognize_from_image(img)

    def _template_match(self, gray_image: np.ndarray) -> List[str]:
        """模板匹配识别"""
        results = []

        # 简化的模板匹配实现
        for tile_name, template in self.templates.items():
            # 调整模板大小
            template_gray = cv2.cvtColor(template, cv2.COLOR_BGR2GRAY)
            template_h, template_w = template_gray.shape

            # 如果图像比模板小，跳过
            if gray_image.shape[0] < template_h or gray_image.shape[1] < template_w:
                continue

            # 模板匹配
            res = cv2.matchTemplate(gray_image, template_gray, cv2.TM_CCOEFF_NORMED)
            threshold = 0.8
            locations = np.where(res >= threshold)

            for pt in zip(*locations[::-1]):
                results.append(tile_name)
                break  # 只取第一个匹配

        return results

    def _simulate_recognition(self, gray_image: np.ndarray) -> List[str]:
        """模拟识别（没有模板时使用）"""
        # 根据图像特征生成模拟结果
        height, width = gray_image.shape

        if width < 50:
            return []

        # 估算可能的牌数量
        num_tiles = max(1, width // 50)

        # 随机生成一些牌面（模拟）
        tile_types = ['1m', '2m', '3m', '4m', '5m', '6m', '7m', '8m', '9m',
                      '1p', '2p', '3p', '4p', '5p', '6p', '7p', '8p', '9p',
                      '1s', '2s', '3s', '4s', '5s', '6s', '7s', '8s', '9s']

        results = []
        for _ in range(num_tiles):
            results.append(np.random.choice(tile_types))

        return results


def segment_and_recognize(image_path: str, region_type: str = "hand") -> List[str]:
    """
    分割并识别牌面
    Args:
        image_path: 图像文件路径
        region_type: 区域类型 "hand"(手牌), "desktop"(桌面), "discard"(弃牌)
    Returns: 识别结果
    """
    from src.capture import TileSegmenter

    # 加载图像
    img = Image.open(image_path)

    # 分割牌
    segmenter = TileSegmenter()

    if region_type == "hand":
        tiles = segmenter.segment_hand_tiles(img)
    elif region_type == "desktop":
        tiles = segmenter.segment_desktop_tiles(img)
    else:
        tiles = segmenter.segment_discard_tiles(img)

    # 识别每张牌
    recognizer = TileRecognizer()
    recognizer.load_templates()

    results = []
    for tile_img in tiles:
        if tile_img.width > 10 and tile_img.height > 10:  # 过滤太小的区域
            result = recognizer.recognize_from_image(tile_img)
            if result:
                results.extend(result)

    return results


if __name__ == "__main__":
    print("=" * 50)
    print("测试牌面识别模块")
    print("=" * 50)

    # 创建测试图像
    test_img = Image.new('RGB', (700, 100), color=(255, 255, 255))

    print("\n[1] 测试识别器...")
    recognizer = TileRecognizer()
    recognizer.load_templates()

    print("\n[2] 测试图像识别...")
    results = recognizer.recognize_from_image(test_img)
    print(f"    识别结果: {results}")

    print("\n[3] 牌面识别模块测试完成!")