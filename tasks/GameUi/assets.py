# This Python file uses the following encoding: utf-8
# Game UI Assets Template
# 游戏 UI 资源模板 - 需适配具体游戏
from module.atom.image import RuleImage
from module.atom.click import RuleClick
from module.atom.swipe import RuleSwipe
from module.atom.ocr import RuleOcr
from module.atom.list import RuleList


class GameUiAssets:
    """
    游戏 UI 资源定义
    
    使用方法:
    1. 创建具体游戏资源文件继承此类
    2. 定义页面识别图片 (page_check_xxx)
    3. 定义页面跳转按钮 (page_xxx_goto_yyy)
    4. 定义返回按钮 (back_xxx)
    5. 定义弹窗关闭按钮 (ad_close, additional_close)
    
    示例:
        class MyGameAssets(GameUiAssets):
            I_CHECK_MAIN = RuleImage(
                roi_front=(100, 100, 80, 40),
                roi_back=(50, 50, 150, 150),
                threshold=0.8,
                file="./assets/main_check.png"
            )
    """
    
    # ========================================================================
    # 页面识别按钮 (CHECK) - 识别当前页面
    # ========================================================================
    
    # 主页面/首页
    I_CHECK_MAIN = RuleImage(
        roi_front=(0, 0, 100, 50),
        roi_back=(0, 0, 200, 100),
        threshold=0.8,
        file="./tasks/GameUi/page/page_check_main.png"
    )
    
    # 登录页面
    I_CHECK_LOGIN = RuleImage(
        roi_front=(0, 0, 100, 50),
        roi_back=(0, 0, 200, 100),
        threshold=0.8,
        file="./tasks/GameUi/page/page_check_login.png"
    )

    # ========================================================================
    # 页面导航按钮 (GOTO) - 从当前页面跳转到目标页面
    # ========================================================================
    
    # 主页面 → 其他页面
    I_MAIN_GOTO_PAGE = RuleImage(
        roi_front=(0, 0, 50, 50),
        roi_back=(0, 0, 100, 100),
        threshold=0.8,
        file="./tasks/GameUi/page/page_main_goto_page.png"
    )

    # ========================================================================
    # 返回按钮 (BACK) - 返回上一页
    # ========================================================================
    
    # 通用返回按钮 (左上角)
    I_BACK_Y = RuleImage(
        roi_front=(0, 0, 60, 60),
        roi_back=(0, 0, 100, 100),
        threshold=0.8,
        file="./tasks/GameUi/page/page_back_y.png"
    )
    
    # 蓝色返回按钮
    I_BACK_BLUE = RuleImage(
        roi_front=(0, 0, 60, 60),
        roi_back=(0, 0, 150, 150),
        threshold=0.8,
        file="./tasks/GameUi/page/page_back_blue.png"
    )

    # ========================================================================
    # 弹窗关闭按钮 (ADDITIONAL) - 关闭可能出现的弹窗
    # ========================================================================
    
    # 广告关闭按钮 (红色)
    I_AD_CLOSE_RED = RuleImage(
        roi_front=(0, 0, 40, 40),
        roi_back=(0, 0, 200, 150),
        threshold=0.8,
        file="./tasks/GameUi/additional/additional_ad_close_red.png"
    )
    
    # 广告消失按钮 (点击任意处消失)
    I_AD_DISAPPEAR = RuleImage(
        roi_front=(0, 0, 50, 50),
        roi_back=(0, 0, 100, 100),
        threshold=0.75,
        file="./tasks/GameUi/additional/additional_ad_disappear.png"
    )