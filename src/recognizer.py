# -*- coding: utf-8 -*-
"""Mahjong Tile Auto Recognizer - Template Matching"""
import os
import sys
import cv2
import numpy as np
from PIL import Image
from typing import List, Tuple
import glob

class MahjongRecognizer:
    """Tile recognizer using template matching"""

    def __init__(self, template_dir="models/templates"):
        self.template_dir = template_dir
        self.templates = {}
        self.load_templates()

    def load_templates(self):
        os.makedirs(self.template_dir, exist_ok=True)
        patterns = ["*.png", "*.jpg", "*.jpeg"]
        files = []
        for p in patterns:
            files.extend(glob.glob(os.path.join(self.template_dir, p)))

        print(f"[Recognizer] Loaded {len(files)} templates")
        
        for f in files:
            name = os.path.splitext(os.path.basename(f))[0]
            img = cv2.imread(f)
            if img is not None:
                gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                edges = cv2.Canny(gray, 50, 150)
                self.templates[name] = {
                    'image': img, 'gray': gray, 'edges': edges
                }

        print(f"[Recognizer] Total: {len(self.templates)} templates")

    def recognize_from_image(self, image, region_type='hand') -> List[str]:
        if not self.templates:
            return []
        
        cv_img = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        
        regions = self._split_tiles(gray, region_type)
        results = []
        for reg in regions:
            tile = self._match(reg)
            if tile: results.append(tile)
        return results

    def _split_tiles(self, gray, region_type):
        regions = []
        h, w = gray.shape
        tile_w = max(30, w // 15) if region_type == 'hand' else max(25, w // 12)
        
        for i in range(14 if region_type == 'hand' else 20):
            x1 = i * tile_w
            x2 = x1 + tile_w
            if x2 > w: break
            if x2 - x1 > 20:
                regions.append(gray[:, x1:x2])
        return regions

    def _match(self, region):
        if region.size == 0: return None
        region_edges = cv2.Canny(region, 50, 150)
        
        best, best_score = None, 0
        for name, tmpl in self.templates.items():
            try:
                h, w = tmpl['edges'].shape
                resized = cv2.resize(region_edges, (w, h))
                result = cv2.matchTemplate(resized, tmpl['edges'], cv2.TM_CCOEFF_NORMED)
                score = np.max(result)
                if score > best_score:
                    best_score = score
                    best = name
            except: continue
        
        return best if best_score > 0.4 else None


if __name__ == "__main__":
    r = MahjongRecognizer()
    print(f"Test: {len(r.templates)} templates loaded")
