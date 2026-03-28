# -*- coding: utf-8 -*-
"""MahjongAI-实时屏幕识别版"""
import time
from src.capture import ScreenCapture
from src.decision import DecisionEngine
from src.opponent_model import OpponentModel
from src.game_logic import HandTiles
from src.gui import create_ui

def smart_recognize(screenshot):
    """智能识别手牌"""
    import numpy as np
    
    arr = np.array(screenshot)
    h, w = arr.shape[:2]
    
    # 手牌在底部1/3区域
    tile_w = max(50, w // 20)
    start_x = max(0, w//2 - tile_w*7)
    start_y = h * 2 // 3
    
    results = []
    
    for i in range(14):
        x = start_x + i * (tile_w - 5)
        if x + tile_w > w:
            break
            
        # 取区域
        region = arr[start_y:h, x:x+tile_w]
        if region.size < 100:
            continue
            
        # 颜色检测
        avg = np.mean(region, axis=(0,2))
        r, g, b = avg[0], avg[1], avg[2]
        
        # 根据颜色判断类型
        if g > r and g > b:
            suit = 's'  # 绿 - 索
        elif b > r and b > g:
            suit = 'p'  # 蓝 - 筒
        elif r > 150 and g < 150:
            suit = 'z'  # 红 - 字
        else:
            suit = 'm'  # 默认 - 万
            
        # 边缘检测判断数字
        import cv2
        gray = np.mean(region, axis=2).astype(np.uint8)
        edges = cv2.Canny(gray, 50, 150)
        count = np.count_nonzero(edges)
        
        num = max(1, min(9, count // 400))
        
        results.append(f"{num}{suit}")
    
    return results if results else None


def main():
    print("="*50)
    print("MahjongAI-实时识别版")
    print("="*50)
    
    capturer = ScreenCapture()
    decision = DecisionEngine()
    opponent = OpponentModel()
    ui = create_ui()
    
    # 保存上一次成功识别的手牌
    last_hand = ['1m','2m','3m','5p','6p','7p','8s','8s','1z','1z','3m','4m','5m','2p']
    hand = HandTiles(last_hand)
    
    remaining = {f'{i}{s}':4 for s in 'mps' for i in range(1,10)}
    remaining.update({f'{i}z':4 for i in range(1,8)})
    
    print("开始实时监控...")
    print("请确保微信麻将小程序打开\n")
    
    try:
        while True:
            # 截屏
            screen = capturer.capture()
            
            # 识别
            tiles = smart_recognize(screen)
            
            if tiles and len(tiles) >= 10:
                last_hand = tiles
                print(f"识别成功: {tiles[:5]}...")
            else:
                print(f"使用上次手牌: {last_hand[:5]}...")
                
            hand = HandTiles(last_hand)
            
            # 决策
            result = decision.get_discard_advice(hand, opponent, remaining)
            adv, win, risk = result[0], result[1], result[2]
            
            print(f"建议打: {adv}, 胡牌率: {win*100:.0f}%")
            
            # 更新UI
            ui.update(str(hand)[:30], str(adv), win, str(risk), [])
            
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n退出")
    finally:
        ui.close()

if __name__ == "__main__":
    main()
