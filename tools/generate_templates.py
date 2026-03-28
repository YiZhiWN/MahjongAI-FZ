# -*- coding: utf-8 -*-
"""生成麻将牌模板��片"""
import os
from PIL import Image, ImageDraw, ImageFont

# 创建模板目录
TEMPLATE_DIR = "models/templates"
os.makedirs(TEMPLATE_DIR, exist_ok=True)

# 牌型定义
TILES = []
TILES += [f'{i}m' for i in range(1, 10)]  # 万 1-9
TILES += [f'{i}p' for i in range(1, 10)]  # 筒 1-9  
TILES += [f'{i}s' for i in range(1, 10)]  # 索 1-9
TILES += [f'{i}z' for i in range(1, 8)]   # 字 1-7

# 牌名映射
TILE_NAMES = {
    # 万
    '1m': '一万', '2m': '二万', '3m': '三万', '4m': '四万', '5m': '五万',
    '6m': '六万', '7m': '七万', '8m': '八万', '9m': '九万',
    # 筒
    '1p': '一筒', '2p': '二筒', '3p': '三筒', '4p': '四筒', '5p': '五筒',
    '6p': '六筒', '7p': '七筒', '8p': '八筒', '9p': '九筒',
    # 索
    '1s': '一索', '2s': '二索', '3s': '三索', '4s': '四索', '5s': '五索',
    '6s': '六索', '7s': '七索', '8s': '八索', '9s': '九索',
    # 字
    '1z': '东', '2z': '南', '3z': '西', '4z': '北', '5z': '中', '6z': '发', '7z': '白',
}

# 颜色定义
COLORS = {
    'bg': (245, 245, 245),        # 牌背景色（象牙白）
    'border': (180, 140, 100),    # 边框色
    'text': (50, 50, 50),         # 文字色
    'red': (200, 50, 50),         # 红色（用于某些牌）
    'green': (50, 150, 50),       # 绿色（发）
    'blue': (50, 50, 150),        # 蓝色（白） - 实际上白是空白
}

# 牌尺寸
WIDTH = 60
HEIGHT = 80


def create_tile_image(tile_name):
    """创建单张麻将牌图片"""
    # 创建图片
    img = Image.new('RGB', (WIDTH, HEIGHT), COLORS['bg'])
    draw = ImageDraw.Draw(img)
    
    # 绘制边框
    draw.rectangle([2, 2, WIDTH-3, HEIGHT-3], outline=COLORS['border'], width=2)
    
    # 获取牌的数字和类型
    num = int(tile_name[:-1])
    suit = tile_name[-1]
    name = TILE_NAMES.get(tile_name, tile_name)
    
    # 尝试加载字体（如果失败使用默认）
    try:
        font_large = ImageFont.truetype("msyh.ttc", 28)  # 微软雅黑
        font_small = ImageFont.truetype("msyh.ttc", 14)
    except:
        font_large = ImageFont.load_default()
        font_small = ImageFont.load_default()
    
    if suit == 'm':  # 万子 - 用"万"字
        # 绘制万字
        draw.text((WIDTH//2 - 15, HEIGHT//2 - 15), '万', fill=COLORS['text'], font=font_large)
        draw.text((5, 5), str(num), fill=COLORS['red'], font=font_small)
        
    elif suit == 'p':  # 筒子 - 用圆形
        # 绘制圆圈（简化为椭圆）
        cx, cy = WIDTH // 2, HEIGHT // 2
        r = 12
        for i in range(min(num, 5)):  # 最多画5个
            offset = (i - num//2 + 0.5) * 14 if num <= 5 else (i - 2) * 14
            draw.ellipse([cx - r + offset, cy - r, cx + r + offset, cy + r], 
                        outline=COLORS['text'], fill=COLORS['bg'], width=2)
        draw.text((5, 5), str(num), fill=COLORS['red'], font=font_small)
        
    elif suit == 's':  # 索子 - 用竖线
        # 绘制竖线（简化为矩形）
        cx = WIDTH // 2
        for i in range(min(num, 5)):
            offset = (i - num//2 + 0.5) * 12 if num <= 5 else (i - 2) * 12
            draw.rectangle([cx - 3 + offset, 15, cx + 3 + offset, HEIGHT-15], 
                         outline=COLORS['text'], fill=COLORS['bg'])
        draw.text((5, 5), str(num), fill=COLORS['red'], font=font_small)
        
    elif suit == 'z':  # 字牌 - 用汉字
        # 特殊颜色
        color = COLORS['text']
        if num == 5:  # 中 - 红色
            color = COLORS['red']
        elif num == 6:  # 发 - 绿色
            color = COLORS['green']
        elif num == 7:  # 白 - 蓝色
            color = (100, 100, 100)
        
        draw.text((WIDTH//2 - 10, HEIGHT//2 - 10), name, fill=color, font=font_large)
    
    return img


def generate_all_templates():
    """生成所有模板"""
    print("=" * 50)
    print("生成麻将牌模板")
    print("=" * 50)
    
    count = 0
    for tile in TILES:
        img = create_tile_image(tile)
        filepath = os.path.join(TEMPLATE_DIR, f"{tile}.png")
        img.save(filepath, 'PNG')
        count += 1
        print(f"生成: {tile}.png")
    
    print(f"\n完成! 共生成 {count} 张模板")
    print(f"保存位置: {os.path.abspath(TEMPLATE_DIR)}")


if __name__ == "__main__":
    generate_all_templates()
