# This Python file uses the following encoding: utf-8
"""
Global Game Assets Template
全局游戏资源模板 - 需适配具体游戏

包含:
- 通用确认/取消按钮
- 返回按钮
- 奖励弹窗
- 网络异常检测
- 突发事件处理
"""
from module.atom.image import RuleImage
from module.atom.click import RuleClick
from module.atom.long_click import RuleLongClick


class GlobalGameAssets:
    """
    全局游戏资源
    
    使用方法:
    1. 创建具体游戏资源文件继承此类
    2. 根据游戏修改资源配置
    
    示例:
        class MyGameGlobalAssets(GlobalGameAssets):
            # 自定义确认按钮
            I_UI_CONFIRM = RuleImage(
                roi_front=(0, 0, 180, 60),
                roi_back=(0, 0, 300, 100),
                threshold=0.8,
                file="./assets/confirm.png"
            )
    """
    
    # ========================================================================
    # 确认/取消按钮
    # ========================================================================
    
    # 确认按钮 (大)
    I_UI_CONFIRM = RuleImage(
        roi_front=(0, 0, 180, 60),
        roi_back=(0, 0, 300, 100),
        threshold=0.8,
        file="./tasks/GlobalGame/ui/ui_ui_confirm.png"
    )
    
    # 确认按钮 (小)
    I_UI_CONFIRM_SAMLL = RuleImage(
        roi_front=(0, 0, 130, 60),
        roi_back=(0, 0, 250, 100),
        threshold=0.8,
        file="./tasks/GlobalGame/ui/ui_ui_confirm_small.png"
    )
    
    # 取消按钮 (大)
    I_UI_CANCEL = RuleImage(
        roi_front=(0, 0, 180, 60),
        roi_back=(0, 0, 300, 100),
        threshold=0.8,
        file="./tasks/GlobalGame/ui/ui_ui_cancel.png"
    )
    
    # 取消按钮 (小)
    I_UI_CANCEL_SAMLL = RuleImage(
        roi_front=(0, 0, 130, 60),
        roi_back=(0, 0, 250, 100),
        threshold=0.8,
        file="./tasks/GlobalGame/ui/ui_ui_cancel_small.png"
    )
    
    # ========================================================================
    # 返回按钮
    # ========================================================================
    
    # 红色返回按钮 (右上角)
    I_UI_BACK_RED = RuleImage(
        roi_front=(0, 0, 40, 40),
        roi_back=(0, 0, 400, 250),
        threshold=0.8,
        file="./tasks/GlobalGame/ui/ui_ui_back_red.png"
    )
    
    # 黄色返回按钮 (左上角)
    I_UI_BACK_YELLOW = RuleImage(
        roi_front=(0, 0, 50, 50),
        roi_back=(0, 0, 100, 100),
        threshold=0.8,
        file="./tasks/GlobalGame/ui/ui_ui_back_yellow.png"
    )
    
    # 蓝色返回按钮 (左上角)
    I_UI_BACK_BLUE = RuleImage(
        roi_front=(0, 0, 50, 50),
        roi_back=(0, 0, 150, 120),
        threshold=0.8,
        file="./tasks/GlobalGame/ui/ui_ui_back_blue.png"
    )
    
    # ========================================================================
    # 奖励弹窗
    # ========================================================================
    
    # "获得奖励" 标识
    I_UI_REWARD = RuleImage(
        roi_front=(0, 0, 320, 40),
        roi_back=(0, 0, 350, 150),
        threshold=0.73,
        file="./tasks/GlobalGame/ui/ui_ui_reward.png"
    )
    
    # 奖励确认按钮
    I_UI_AWARD = RuleImage(
        roi_front=(0, 0, 100, 100),
        roi_back=(0, 0, 200, 220),
        threshold=0.8,
        file="./tasks/GlobalGame/ui/ui_ui_award.png"
    )
    
    # "知道了" 按钮
    I_UI_GOTIT_SMALL = RuleImage(
        roi_front=(0, 0, 130, 60),
        roi_back=(0, 0, 250, 100),
        threshold=0.8,
        file="./tasks/GlobalGame/ui/ui_ui_gotit_small.png"
    )
    
    # ========================================================================
    # 勾选框
    # ========================================================================
    
    # 已勾选
    I_UI_CHECK = RuleImage(
        roi_front=(0, 0, 40, 40),
        roi_back=(0, 0, 170, 80),
        threshold=0.8,
        file="./tasks/GlobalGame/ui/ui_ui_check.png"
    )
    
    # 未勾选
    I_UI_UNCHECK = RuleImage(
        roi_front=(0, 0, 35, 35),
        roi_back=(0, 0, 220, 100),
        threshold=0.8,
        file="./tasks/GlobalGame/ui/ui_ui_uncheck.png"
    )
    
    # ========================================================================
    # 网络异常
    # ========================================================================
    
    # 网络异常提示
    I_NETWORK_ABNORMAL = RuleImage(
        roi_front=(0, 0, 220, 70),
        roi_back=(0, 0, 220, 70),
        threshold=0.8,
        file="./tasks/GlobalGame/gg/gg_network_abnormal.png"
    )
    
    # 网络错误提示
    I_NETWORK_ERROR = RuleImage(
        roi_front=(0, 0, 420, 210),
        roi_back=(0, 0, 420, 210),
        threshold=0.8,
        file="./tasks/GlobalGame/gg/gg_network_error.png"
    )
    
    # ========================================================================
    # 突发事件 (好友邀请等)
    # ========================================================================
    
    # 接受按钮
    I_G_ACCEPT = RuleImage(
        roi_front=(0, 0, 60, 50),
        roi_back=(0, 0, 120, 110),
        threshold=0.8,
        file="./tasks/GlobalGame/gg/gg_g_accept.png"
    )
    
    # 拒绝按钮
    I_G_REJECT = RuleImage(
        roi_front=(0, 0, 60, 50),
        roi_back=(0, 0, 110, 100),
        threshold=0.8,
        file="./tasks/GlobalGame/gg/gg_g_reject.png"
    )
    
    # 忽略按钮
    I_G_IGNORE = RuleImage(
        roi_front=(0, 0, 25, 25),
        roi_back=(0, 0, 50, 50),
        threshold=0.8,
        file="./tasks/GlobalGame/gg/gg_g_ignore.png"
    )
    
    # ========================================================================
    # 点击区域定义
    # ========================================================================
    
    # 奖励弹窗点击区域
    C_UI_REWARD = RuleClick(
        roi_front=(0, 0, 210, 370),
        roi_back=(0, 0, 250, 510),
        name="ui_reward"
    )