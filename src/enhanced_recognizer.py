# -*- coding: utf-8 -*-
import os
import cv2
import numpy as np
from PIL import Image
from typing import List

class EnhancedRecognizer:
    """增强版识别器"""
    
    def __init__(self):
        pass
    
    def detect_tile_type_by_color(self, region):
        if region is None or region.size == 0:
            return 'm'
        
        h, w = region.shape[:2]
        if h < 10 or w < 10:
            return 'm'
        
        # 取中心颜色
        cx, cy = w//2, h//2
        center = region[max(0, cy-10):cy+10, max(0, cx-10):cx+10]
        
        if center.size == 0:
            return 'm'
        
        avg = np.mean(center, axis=(0, 2)) if len(center.shape) == 3 else np.mean(center)
        
        if len(avg) >= 3:
            b, g, r = avg[0], avg[1], avg[2]
            # 绿色->万, 蓝色->筒, 黄色->索, 红色->字
            if g > r and g > b: return 'm'
            elif b > r and b > g: return 'p'
            elif r > 150 and g > 150: return 's'
            elif r > g + 30: return 'z'
        
        return 'm'
    
    def detect_number(self, region, suit):
        if region is None or region.size == 0:
            return 1
        
        h, w = region.shape[:2]
        edges = cv2.Canny(region, 50, 150) if len(region.shape) == 2 else cv2.cvtColor(region, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(edges, 50, 150) if len(edges.shape) == 2 else edges
        
        count = np.count_nonzero(edges)
        
        if suit == 'p':
            num = max(1, min(9, count // 500))
        elif suit == 's':
            num = max(1, min(9, count // 400))
        else:
            num = max(1, min(9, count // 600))
        
        return num
    
    def recognize_from_image(self, image, region_type='hand') -> List[str]:
        if image is None:
            return []
        
        # 转换为numpy
        import numpy as np
        img_array = np.array(image)
        
        if len(img_array.shape) == 2:
            gray = img_array
        else:
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY) if img_array.shape[2] == 3 else img_array
        
        h, w = gray.shape
        tile_w = max(40, w // 15)
        
        results = []
        for i in range(14):
            x1 = i * (tile_w - 5)
            x2 = x1 + tile_w
            if x2 > w: break
            if x2 - x1 < 30: continue
            
            region = gray[:, x1:x2]
            if region.size < 100: continue
            
            # 转为BGR用于颜色检测
            if len(img_array.shape) == 3:
                region_bgr = img_array[:, x1:x2, :]
            else:
                region_bgr = cv2.cvtColor(region, cv2.COLOR_GRAY2BGR)
            
            suit = self.detect_tile_type_by_color(region_bgr)
            num = self.detect_number(region, suit)
            
            tile_name = f'{num}{suit}'
            results.append(tile_name)
        
        return results
