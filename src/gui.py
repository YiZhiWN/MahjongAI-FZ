# -*- coding: utf-8 -*-  # 需要安装 tkinter
"""用户界面模块 - 悬浮窗提示"""
import sys

# 尝试导入tkinter，如果失败则使用控制台模式
try:
    import tkinter as tk
    from tkinter import font as tkfont
    TKINTER_AVAILABLE = True
except ImportError:
    TKINTER_AVAILABLE = False
    print("[警告] tkinter 不可用，将使用控制台模式")

from typing import List, Optional


class MahjongOverlay:  # 悬浮窗界面
    """悬浮窗显示建议"""

    def __init__(self, width: int = 280, height: int = 200):
        self.width = width
        self.height = height
        self.root = None
        self.labels = {}

        if TKINTER_AVAILABLE:
            self._setup_window()

    def _setup_window(self):
        """设置窗口"""
        self.root = tk.Tk()
        self.root.title("福州麻将助手")
        self.root.attributes('-topmost', True)  # 置顶
        self.root.attributes('-alpha', 0.85)    # 半透明
        self.root.configure(bg='#1a1a2e')

        # 窗口大小和位置
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = screen_width - self.width - 20
        y = screen_height // 2 - self.height // 2

        self.root.geometry(f'{self.width}x{self.height}+{x}+{y}')

        # 标签样式
        label_font = tkfont.Font(family='微软雅黑', size=11)
        title_font = tkfont.Font(family='微软雅黑', size=14, weight='bold')

        # 标题
        title = tk.Label(
            self.root,
            text='🎲 MahjongAI-FZ',
            font=title_font,
            fg='#ffffff',
            bg='#1a1a2e'
        )
        title.pack(pady=10)

        # 显示区域
        self.labels['hand'] = self._create_label(label_font, "手牌: -")
        self.labels['advice'] = self._create_label(label_font, "建议: 计算中...")
        self.labels['win_prob'] = self._create_label(label_font, "胡牌率: -")
        self.labels['risk'] = self._create_label(label_font, "风险: -")
        self.labels['dangerous'] = self._create_label(label_font, "危险牌: -")

    def _create_label(self, font, text: str):
        """创建标签"""
        label = tk.Label(
            self.root,
            text=text,
            font=font,
            fg='#4ecca3',
            bg='#1a1a2e',
            anchor='w'
        )
        label.pack(fill='x', padx=20, pady=3)
        return label

    def update(self, hand_tiles: str, advice: str, win_prob: float,
               risk: str, dangerous: List[str] = None):
        """更新显示内容"""
        if not TKINTER_AVAILABLE or not self.root:
            # 控制台输出
            print(f"\n{'='*30}")
            print(f"手牌: {hand_tiles}")
            print(f"建议: {advice}")
            print(f"胡牌率: {win_prob*100:.1f}%" if win_prob else "胡牌率: -")
            print(f"风险: {risk}")
            if dangerous:
                print(f"危险牌: {', '.join(dangerous[:3])}")
            return

        try:
            # 更新标签文本
            self.labels['hand'].config(text=f"手牌: {hand_tiles[:20]}...")
            self.labels['advice'].config(text=f"建议: {advice}")

            if win_prob > 0:
                self.labels['win_prob'].config(
                    text=f"胡牌率: {win_prob*100:.1f}%",
                    fg='#f9ed69' if win_prob > 0.3 else '#4ecca3'
                )

            self.labels['risk'].config(text=f"风险: {risk}")

            if dangerous:
                danger_text = " ".join(dangerous[:4])
                self.labels['dangerous'].config(text=f"危险: {danger_text}")

            # 刷新窗口
            self.root.update()

        except Exception as e:
            print(f"[错误] 更新UI失败: {e}")

    def show_message(self, message: str):
        """显示消息"""
        if not TKINTER_AVAILABLE:
            print(f"[消息] {message}")
            return

        if self.root:
            self.root.title(message)

    def run(self):
        """运行主循环"""
        if TKINTER_AVAILABLE and self.root:
            self.root.mainloop()

    def close(self):
        """关闭窗口"""
        if self.root:
            self.root.destroy()


class ConsoleUI:  # 控制台界面
    """控制台界面（无tkinter时使用）"""

    def __init__(self):
        self.last_hand = ""

    def update(self, hand_tiles: str, advice: str, win_prob: float,
               risk: str, dangerous: List[str] = None):
        """更新显示"""
        # 清屏
        sys.stdout.write('\r' + ' ' * 100 + '\r')

        output = f"建议: {advice} | 胡牌: {win_prob*100:.1f}%" if win_prob else f"建议: {advice}"
        sys.stdout.write(output)
        sys.stdout.flush()

        self.last_hand = hand_tiles

    def show_message(self, message: str):
        """显示消息"""
        print(f"\n[助手] {message}")

    def run(self):
        """运行（空实现）"""
        pass

    def close(self):
        """关闭"""
        print()  # 换行


def create_ui():  # 创建UI实例
    """创建UI实例"""
    if TKINTER_AVAILABLE:
        return MahjongOverlay()
    else:
        return ConsoleUI()


# ============== 测试 ==============
if __name__ == "__main__":
    print("=" * 50)
    print("测试用户界面模块")
    print("=" * 50)

    ui = create_ui()

    # 测试更新
    print("\n[1] 测试界面更新...")
    ui.update(
        "1m 2m 3m 5p 6p 7p 8s 8s 1z 1z 3m 4m 5m 2p",
        "建议打 2p",
        0.25,
        "中等风险",
        ["3p", "6p", "1s"]
    )

    if TKINTER_AVAILABLE:
        # 窗口模式，等待用户关闭
        print("\n[2] 打开窗口，按关闭按钮退出...")
        print("    (窗口将在 5 秒后自动关闭)")
        import time
        ui.show_message("测试中...")
        time.sleep(5)
        ui.close()
    else:
        # 控制台模式
        time.sleep(2)

    print("\n[3] 用户界面模块测试完成!")