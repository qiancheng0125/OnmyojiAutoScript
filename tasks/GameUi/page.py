# This Python file uses the following encoding: utf-8
"""
Game UI Page Definitions
游戏 UI 页面定义 - 需适配具体游戏

使用说明:
1. 从 GameUiAssets 继承定义游戏资源类
2. 创建 Page 实例并定义跳转关系
3. 使用 link() 方法建立页面间的跳转

示例:
    from tasks.GameUi.page import Page, PageRegistry
    from tasks.MyGame.assets import MyGameAssets as G
    
    # 定义页面
    page_main = Page(G.I_CHECK_MAIN)
    page_shop = Page(G.I_CHECK_SHOP)
    
    # 建立跳转关系
    page_main.link(button=G.I_MAIN_GOTO_SHOP, destination=page_shop)
    page_shop.link(button=G.I_BACK_Y, destination=page_main)
"""
from itertools import compress

import random

import traceback

from module.atom.click import RuleClick


class PageRegistry:
    """页面注册器"""
    _registry = []

    @classmethod
    def register(cls, page):
        cls._registry.append(page)

    @classmethod
    def all(cls) -> list:
        return list(cls._registry)
    
    @classmethod
    def clear(cls):
        """清空注册表"""
        cls._registry = []


class Page:
    """
    页面定义
    
    Args:
        check_button: 页面识别按钮，可以是 RuleImage 或 list[RuleImage]
        links: 页面跳转关系 dict[Page, RuleImage]
    """
    def __init__(self, check_button, links=None):
        self.check_button = check_button
        self.links = links if links is not None else {}
        self.additional: list = None  # 附加按钮 (弹窗关闭等)
        
        # 从调用栈获取页面名称
        (filename, line_number, function_name, text) = traceback.extract_stack()[-2]
        self.name = text[:text.find('=')].strip()
        PageRegistry.register(self)

    def __eq__(self, other):
        return self.name == other.name

    def __hash__(self):
        return hash(self.name)

    def __str__(self):
        return self.name

    def link(self, button, destination):
        """
        建立页面跳转关系
        
        Args:
            button: 点击此按钮跳转到目标页面
            destination: 目标页面
        """
        self.links[destination] = button


# ========================================================================
# 默认模板页面 (需替换为具体游戏的页面)
# ========================================================================

# 登录页面
# page_login = Page(GameAssets.I_CHECK_LOGIN)

# 主页面
# page_main = Page(GameAssets.I_CHECK_MAIN)
# page_main.additional = [GameAssets.I_AD_CLOSE_RED, ...]

# 其他页面定义...


# ========================================================================
# 辅助函数
# ========================================================================

def random_click(low: int = None, high: int = None) -> RuleClick | list[RuleClick]:
    """
    生成随机点击区域，用于处理未知弹窗
    
    Args:
        low: 最少点击次数
        high: 最多点击次数
    
    Returns:
        RuleClick 或 RuleClick 列表
    """
    # 默认点击区域 (屏幕中央附近的安全区域)
    safe_areas = [
        RuleClick(x=640, y=360, width=100, height=100, name="SAFE_RANDOM_CLICK_1"),
        RuleClick(x=500, y=500, width=100, height=100, name="SAFE_RANDOM_CLICK_2"),
        RuleClick(x=800, y=500, width=100, height=100, name="SAFE_RANDOM_CLICK_3"),
    ]
    click = random.choice(safe_areas)
    
    if low is None or high is None:
        return click
    return [click for _ in range(random.randint(low, high))]