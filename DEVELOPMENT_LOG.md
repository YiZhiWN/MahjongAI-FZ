# MahjongAI-FZ 开发对话记录

## 项目概述

开发一个福州麻将AI助手，能够实时识别微信小程序中的麻将牌并给出出牌建议。

## 开发过程

### 1. 项目初始化 (2026-03-27)

**用户需求：**
- 实时识别牌面：通过屏幕截图识别自己和其他玩家的牌
- 对手建模：分析对手出牌习惯、听牌概率
- 出牌决策辅助：给出最优出牌建议
- 胜率提升：在决策辅助下增加胡牌概率

**建议项目名称：**
- MahjongAI-FZ（国际化，简洁易记）

**技术选型：**
- 屏幕采集: mss, pyautogui
- 图���识别: OpenCV + CNN模型
- 数据处理: numpy, pandas
- 决策引擎: Monte Carlo模拟或规则+概率混合算法
- UI: Tkinter悬浮窗

### 2. 模块开发

#### 2.1 capture.py - 屏幕截图模块
- 使用mss库截取屏幕
- TileSegmenter类用于分割手牌区域

#### 2.2 game_logic.py - 游戏规则模块
- MahjongTile类：麻将牌定义
- HandTiles类：手牌管理
- check_win()：胡牌判断
- check_ting()：听牌判断
- evaluate_discard_risk()：出牌风险评估

#### 2.3 recognition.py / recognizer.py - 牌面识别
- 模板匹配识别麻将牌
- 使用Pillow生成34张基础牌模板

#### 2.4 opponent_model.py - 对手建模
- PlayerInfo类：玩家信息
- OpponentModel类：对手行为分析
- 听牌概率推测
- 危险牌计算

#### 2.5 decision.py - 决策引擎
- DecisionEngine类：出牌建议
- 计算胡牌概率
- 风险评估
- 生成决策建议

#### 2.6 gui.py - 用户界面
- MahjongOverlay类：Tkinter悬浮窗
- ConsoleUI类：控制台模式

### 3. 模板生成 (2026-03-28)

使用Pillow库生成34张麻将牌模板：
- 万：1m-9m (9张)
- 筒：1p-9p (9张)
- 索：1s-9s (9张)
- 字：1z-7z (7张)

### 4. 实时识别优化

**遇到的问题：**
- 识别算法精度不够
- 需要针对2K屏幕(2560x1440)优化

**解决方案：**
- 智能识别算法：基于颜色特征判断牌类型
- 边缘检测估算数字
- 针对屏幕底部1/3区域进行手牌定位

### 5. 项目结构

```
MahjongAI-FZ/
├── src/
│   ├── capture.py         # 屏幕截图模块
│   ├── recognition.py     # 牌面识别
│   ├── recognizer.py      # 识别器(增强版)
│   ├── enhanced_recognizer.py
│   ├── real_recognizer.py # 实时识别
│   ├── game_logic.py      # 游戏规则
│   ├── opponent_model.py  # 对手建模
│   ├── decision.py        # 决策引擎
│   └── gui.py             # 界面
├── models/
│   └── templates/         (34张模板图)
├── tools/
│   ├── screenshot_tool.py # 截图工具
│   └── generate_templates.py
├── data/
├── main.py                # 主程序
├── requirements.txt
├── README.md
└── DEVELOPMENT_LOG.md
```

### 6. 关键代码片段

#### 识别手牌区域
```python
tile_width = max(50, w // 20)
start_x = max(0, w//2 - tile_width*7)
start_y = h * 2 // 3
```

#### 颜色判断牌类型
```python
if g > r and g > b: suit = 's'  # 索
elif b > r and b > g: suit = 'p'  # 筒
elif r > 150 and g < 150: suit = 'z'  # 字
else: suit = 'm'  # 万
```

### 7. 使用方法

1. 打开微信小程序福州麻将
2. 运行: `python main.py`
3. 程序会自动：
   - 每1秒截取屏幕
   - 识别手牌
   - 计算建议出牌
   - 显示悬浮窗建议

### 8. 待优化

- 提高识别精度（需要真实麻将牌截图作为模板）
- 添加更多福州麻将特殊规则（如金杠、财神）
- 对手建模优化
- 牌池跟踪

## 开发日志

- 2026-03-27: 创建项目，生成基础代码结构
- 2026-03-27: 测试各个模块，基本功能可用
- 2026-03-28: 使用Pillow生成34张麻将牌模板
- 2026-03-28: 实现实时屏幕识别功能
- 2026-03-28: 项目准备开源