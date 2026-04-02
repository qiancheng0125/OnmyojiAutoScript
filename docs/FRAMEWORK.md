# OnmyojiAutoScript 框架使用手册

通用游戏自动化脚本框架 - 阴阳师自动任务脚本

---

## 目录

1. [框架概述](#1-框架概述)
2. [核心概念](#2-核心概念)
3. [原子操作层详解](#3-原子操作层详解)
4. [UI 导航系统](#4-ui-导航系统)
5. [任务开发指南](#5-任务开发指南)
6. [配置系统](#6-配置系统)
7. [高级功能](#7-高级功能)
8. [最佳实践](#8-最佳实践)
9. [故障排除](#9-故障排除)

---

## 1. 框架概述

### 1.1 架构层次

```
┌─────────────────────────────────────────────────────────────────┐
│                         用户配置层                               │
│                    (config.yaml / GUI)                          │
├─────────────────────────────────────────────────────────────────┤
│                         业务逻辑层                               │
│              (Game-specific Tasks & Assets)                     │
├─────────────────────────────────────────────────────────────────┤
│                         基础框架层                               │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌────────┐ │
│  │  Page   │  │   UI    │  │ Battle  │  │ Config  │  │ Logger │ │
│  │ System  │  │ Navigate│  │ Control │  │ Manager │  │        │ │
│  └─────────┘  └─────────┘  └─────────┘  └─────────┘  └────────┘ │
├─────────────────────────────────────────────────────────────────┤
│                         设备控制层                               │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐             │
│  │Screenshot│ │   ADB   │  │ Control │  │Platform │             │
│  └─────────┘  └─────────┘  └─────────┘  └─────────┘             │
├─────────────────────────────────────────────────────────────────┤
│                         原子操作层                               │
│  ┌───────┐ ┌───────┐ ┌───────┐ ┌───────┐ ┌───────┐ ┌────────┐  │
│  │ Image │ │ Click │ │ Swipe │ │  OCR  │ │  GIF  │ │ List   │  │
│  └───────┘ └───────┘ └───────┘ └───────┘ └───────┘ └────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

### 1.2 设计原则

1. **配置驱动** - 游戏相关资源（图片、OCR文字）全部外部配置化
2. **模块化** - 每个功能独立封装，易于替换
3. **可扩展** - 支持新游戏快速接入
4. **稳定可靠** - 内置异常处理和容错机制

### 1.3 目录结构

```
OnmyojiAutoScript/
├── module/                          # 框架核心 (不变)
│   ├── base/                        # 基础工具
│   │   ├── timer.py                 # 计时器
│   │   ├── decorator.py             # 装饰器
│   │   └── utils/                   # 工具函数
│   │
│   ├── atom/                        # 原子操作 (识别、点击、滑动等)
│   │   ├── image.py                 # 图像识别
│   │   ├── click.py                 # 点击操作
│   │   ├── swipe.py                 # 滑动操作
│   │   ├── ocr.py                   # 文字识别
│   │   ├── gif.py                   # 动图识别
│   │   ├── list.py                  # 列表操作
│   │   ├── long_click.py            # 长按操作
│   │   └── animate.py               # 动画检测
│   │
│   ├── device/                      # 设备控制
│   │   ├── device.py                # 设备主类
│   │   ├── screenshot.py             # 截图
│   │   └── control.py                # 控制
│   │
│   ├── config/                      # 配置管理
│   │
│   ├── ocr/                         # OCR 识别
│   │
│   ├── exception.py                 # 异常定义
│   └── logger.py                   # 日志系统
│
├── tasks/                           # 游戏业务逻辑 (需适配)
│   ├── base_task.py                 # 任务基类
│   ├── GameUi/                      # 通用 UI 系统
│   ├── GlobalGame/                  # 全局资源
│   ├── Component/                   # 通用组件
│   └── [GameName]/                 # 具体游戏任务
│
└── config/                          # 配置目录
```

---

## 2. 核心概念

### 2.1 Rule 类体系

框架使用统一的 Rule 类来定义所有可识别的元素和操作：

| 类名 | 用途 | 说明 |
|------|------|------|
| `RuleImage` | 图像识别 | 模板匹配/SIFT特征匹配 |
| `RuleClick` | 点击区域 | 定义可点击的矩形区域 |
| `RuleSwipe` | 滑动操作 | 定义滑动起点终点 |
| `RuleOcr` | 文字识别 | OCR 识别文字 |
| `RuleList` | 列表操作 | 列表查找和滚动 |
| `RuleGif` | 动图识别 | 检测动态画面 |
| `RuleLongClick` | 长按操作 | 长按指定时间 |
| `RuleAnimate` | 动画检测 | 检测画面是否稳定 |

### 2.2 ROI 区域概念

ROI (Region of Interest) 是框架的核心概念：

```
┌────────────────────────────────────────────┐
│                                            │
│   ┌────────────────────────────────────┐   │
│   │           roi_back (大范围)         │   │
│   │   ┌────────────────────────────┐   │   │
│   │   │    roi_front (精确范围)     │   │   │
│   │   │         ██████              │   │   │
│   │   │    ████████████             │   │   │
│   │   └────────────────────────────┘   │   │
│   └────────────────────────────────────┘   │
│                                            │
└────────────────────────────────────────────┘

roi_front:  (x, y, width, height) - 精确识别区域
roi_back:   (x, y, width, height) - 模糊搜索区域
```

**格式**: `(x, y, width, height)`
- `x, y`: 左上角坐标
- `width, height`: 区域宽高

### 2.3 坐标系统

```
屏幕坐标系:
(0,0) ──────────────────────────────→ X
  │
  │
  │
  │
  │
  ↓
  Y
```

---

## 3. 原子操作层详解

### 3.1 RuleImage - 图像识别

#### 基础用法

```python
from module.atom.image import RuleImage

# 基本模板匹配
I_MAIN_CHECK = RuleImage(
    roi_front=(807, 108, 76, 45),      # 精确匹配区域
    roi_back=(49, 98, 1033, 61),        # 搜索范围
    method="Template matching",        # 匹配方法
    threshold=0.8,                       # 阈值 0.0-1.0
    file="./assets/main_check.png"       # 模板图片路径
)
```

#### 参数说明

| 参数 | 类型 | 说明 |
|------|------|------|
| `roi_front` | tuple | 精确识别区域，用于确定匹配位置 |
| `roi_back` | tuple | 搜索区域，在大范围内搜索 |
| `method` | str | 匹配方法：`"Template matching"` 或 `"Sift Flann"` |
| `threshold` | float | 匹配阈值，通常 0.7-0.9 |
| `file` | str | 模板图片路径 |

#### 方法

| 方法 | 说明 | 返回值 |
|------|------|--------|
| `match(image)` | 执行匹配 | `bool` |
| `match_multi_scale(image, scale_range)` | 多尺度匹配 | `bool` |
| `match_all(image)` | 返回所有匹配位置 | `list[tuple]` |
| `coord()` | 获取随机点击坐标 | `tuple(x, y)` |
| `front_center()` | 获取中心坐标 | `tuple(x, y)` |

#### 多尺度匹配示例

适用于游戏画面缩放变化的情况：

```python
# 使用缩放范围
I_TARGET = RuleImage(
    roi_front=(100, 100, 50, 50),
    roi_back=(50, 50, 200, 200),
    method="Template matching",
    threshold=0.8,
    file="./assets/target.png"
)

# 在 BaseTask 中使用
if self.appear_multi_scale(I_TARGET, scale_range=(0.8, 1.2, 0.1)):
    # 识别成功
    pass

# 或者指定具体缩放比例
if self.appear_multi_scale(I_TARGET, scales=[0.8, 0.9, 1.0, 1.1, 1.2]):
    pass
```

#### SIFT 特征匹配

适用于图片有角度/尺度变化的情况：

```python
I_SIFT_TARGET = RuleImage(
    roi_front=(100, 100, 50, 50),
    roi_back=(50, 50, 200, 200),
    method="Sift Flann",    # 使用 SIFT 特征匹配
    threshold=0.8,
    file="./assets/target.png"
)
```

---

### 3.2 RuleClick - 点击区域

定义一个可点击的矩形区域：

```python
from module.atom.click import RuleClick

# 基本用法
C_CLICK_AREA = RuleClick(
    roi_front=(100, 100, 80, 40),    # 点击区域
    roi_back=(50, 50, 200, 200),    # 扩展搜索区域
    name="click_area"               # 名称标识
)

# 获取坐标
x, y = C_CLICK_AREA.coord()        # 随机获取 roi_front 内坐标
x, y = C_CLICK_AREA.coord_more()    # 随机获取 roi_back 内坐标
x, y = C_CLICK_AREA.center          # 获取中心坐标
```

---

### 3.3 RuleSwipe - 滑动操作

#### 基础滑动

```python
from module.atom.swipe import RuleSwipe

# 默认模式 - 贝塞尔曲线滑动
S_SWIPE_DOWN = RuleSwipe(
    roi_front=(640, 600, 100, 50),      # 起点区域
    roi_back=(640, 600, 100, 50),       # 终点区域
    mode="default",                      # 模式: default / vector
    name="swipe_down"
)
```

#### 向量模式 - 直线滑动

```python
# 直线滑动（用于御魂副本切换等功能）
S_SWIPE_VECTOR = RuleSwipe(
    roi_front=(200, 360, 50, 50),       # 起点
    roi_back=(1080, 360, 50, 50),       # 终点
    mode="vector",                       # 直线模式
    name="swipe_horizontal"
)
```

---

### 3.4 RuleOcr - 文字识别

#### OCR 模式详解

```python
from module.atom.ocr import RuleOcr
from module.ocr.base_ocr import OcrMode

# 1. FULL 模式 - 检测文字是否存在
O_REWARD = RuleOcr(
    roi=(400, 300, 200, 50),
    area=(400, 300, 200, 50),
    mode=OcrMode.FULL,
    keyword="",
    name="reward"
)

# 2. SINGLE 模式 - 精确匹配文字
O_LEVEL = RuleOcr(
    roi=(100, 100, 100, 40),
    area=(100, 100, 100, 40),
    mode=OcrMode.SINGLE,
    keyword="60级",        # 必须完全匹配
    name="level"
)

# 3. DIGIT 模式 - 匹配数字
O_COUNT = RuleOcr(
    roi=(100, 100, 80, 40),
    area=(100, 100, 80, 40),
    mode=OcrMode.DIGIT,
    keyword=10,            # 匹配数字 10
    name="count"
)

# 4. DIGITCOUNTER 模式 - 数字计数器 (如 10/20)
O_STAMINA = RuleOcr(
    roi=(100, 100, 150, 40),
    area=(100, 100, 150, 40),
    mode=OcrMode.DIGITCOUNTER,
    keyword="10/20",       # 匹配格式化的数字
    name="stamina"
)

# 5. DURATION 模式 - 时长格式 (如 00:30)
O_DURATION = RuleOcr(
    roi=(100, 100, 100, 40),
    area=(100, 100, 100, 40),
    mode=OcrMode.DURATION,
    keyword="00:30",       # 匹配时长格式
    name="duration"
)

# 6. QUANTITY 模式 - 数量格式 (如 1000)
O_QUANTITY = RuleOcr(
    roi=(100, 100, 100, 40),
    area=(100, 100, 100, 40),
    mode=OcrMode.QUANTITY,
    keyword="",            # 提取数量
    name="quantity"
)
```

#### OCR 配置参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `roi` | tuple | OCR 识别区域 |
| `area` | tuple | 预处理裁剪区域 |
| `mode` | OcrMode | 识别模式 |
| `keyword` | str | 匹配关键词 |
| `name` | str | 标识名称 |
| `score` | float | 识别阈值 (默认 0.6) |

---

### 3.5 RuleList - 列表操作

#### 基础列表

```python
from module.atom.list import RuleList

# 图片模式列表
L_SHIKI_LIST = RuleList(
    folder="./assets/shikigami",           # 图片文件夹
    direction="vertical",                  # 方向: vertical / horizontal
    mode="image",                          # 模式: image / ocr
    roi_back=(160, 130, 317, 500),         # 列表区域
    size=(301, 86),                        # 单项尺寸
    array=["黑童子", "白童子", "椒图"]       # 目标名称列表
)

# OCR 模式列表
L_FLOOR_LIST = RuleList(
    folder="",
    direction="vertical",
    mode="ocr",
    roi_back=(160, 130, 317, 500),
    size=(301, 86),
    array=["壹层", "贰层", "叁层", "肆层", "伍层"]
)
```

#### 列表方法

```python
# 查找并点击
result = self.list_find(L_SHIKI_LIST, name="黑童子", max_swipe=10)
if result:
    x, y = result
    self.device.click(x, y)

# 查找并自动点击
if self.list_appear_click(L_SHIKI_LIST, interval=0.5, max_swipe=10):
    # 找到并点击成功
    pass
```

---

### 3.6 RuleLongClick - 长按操作

```python
from module.atom.long_click import RuleLongClick

# 长按 2 秒
LC_LONG_PRESS = RuleLongClick(
    roi_front=(640, 360, 100, 100),
    roi_back=(640, 360, 100, 100),
    duration=2000,          # 长按时间(毫秒)
    name="long_press"
)

# 使用
self.appear_then_click(target, action=LC_LONG_PRESS)
```

---

### 3.7 RuleAnimate - 动画检测

检测画面是否停止变化（动画结束）：

```python
from module.atom.animate import RuleAnimate

# 检测加载动画是否结束
A_LOADING = RuleAnimate(
    rule=I_LOADING_ICON,           # 监测的图片
    threshold=0.75,                # 匹配阈值
    name="loading_animate"
)

# 等待动画稳定
self.wait_animate_stable(A_LOADING, interval=0.5, timeout=10)
```

---

## 4. UI 导航系统

### 4.1 页面定义

```python
# tasks/[GameName]/page.py
from tasks.GameUi.page import Page, PageRegistry
from tasks.MyGame.assets import MyGameAssets as G

# 定义页面
page_main = Page(G.I_CHECK_MAIN)
page_shop = Page(G.I_CHECK_SHOP)
page_battle = Page(G.I_CHECK_BATTLE)

# 建立跳转关系
page_main.link(button=G.I_MAIN_GOTO_SHOP, destination=page_shop)
page_shop.link(button=G.I_SHOP_BACK, destination=page_main)
page_main.link(button=G.I_MAIN_GOTO_BATTLE, destination=page_battle)
page_battle.link(button=G.I_BATTLE_BACK, destination=page_main)
```

### 4.2 页面导航

```python
# 导航到目标页面 (自动计算最短路径)
self.ui_goto(page_shop)

# 等待页面出现
if self.ui_wait_until_appear(page_main, timeout=10):
    # 页面出现
    pass

# 获取当前页面
current = self.ui_get_current_page()
```

### 4.3 弹窗处理

```python
class MyGameUi(GameUi):
    # 定义关闭弹窗的按钮列表
    ui_close = [
        GameUiAssets.I_BACK_Y,
        GameUiAssets.I_BACK_BLUE,
        GameUiAssets.I_AD_CLOSE_RED,
        MyGameAssets.I_SHOP_CLOSE,      # 自定义关闭按钮
        MyGameAssets.I_POPUP_CLOSE,
    ]
```

### 4.4 页面附加操作

```python
# 定义条件附加操作
page_main.additional = [
    # 格式: [条件元素, 操作元素]
    [MyGameAssets.I_POPUP_APPEAR, MyGameAssets.I_POPUP_CLOSE],
    # 或者直接操作
    MyGameAssets.I_AD_CLOSE,
]
```

---

## 5. 任务开发指南

### 5.1 创建游戏任务

#### 1. 目录结构

```
tasks/MyGame/
├── assets.py           # 资源定义
├── config.py           # 配置定义
├── page.py            # 页面定义
└── script_task.py     # 任务脚本
```

#### 2. 资源定义示例

```python
# tasks/MyGame/assets.py
from module.atom.image import RuleImage
from module.atom.click import RuleClick
from module.atom.ocr import RuleOcr
from module.atom.swipe import RuleSwipe
from module.ocr.base_ocr import OcrMode


class MyGameAssets:
    """游戏资源定义"""

    # ==================== 页面识别 ====================
    I_CHECK_MAIN = RuleImage(
        roi_front=(807, 108, 76, 45),
        roi_back=(49, 98, 1033, 61),
        method="Template matching",
        threshold=0.8,
        file="./tasks/MyGame/res/page_check_main.png"
    )

    I_CHECK_SHOP = RuleImage(
        roi_front=(147, 527, 82, 82),
        roi_back=(147, 527, 82, 82),
        method="Template matching",
        threshold=0.8,
        file="./tasks/MyGame/res/page_check_shop.png"
    )

    # ==================== 页面跳转 ====================
    I_MAIN_GOTO_SHOP = RuleImage(
        roi_front=(663, 623, 33, 42),
        roi_back=(620, 590, 120, 100),
        method="Template matching",
        threshold=0.5,
        file="./tasks/MyGame/res/goto_shop.png"
    )

    I_SHOP_BACK = RuleImage(
        roi_front=(15, 4, 57, 52),
        roi_back=(1, 2, 100, 91),
        method="Template matching",
        threshold=0.8,
        file="./tasks/MyGame/res/shop_back.png"
    )

    # ==================== 按钮点击 ====================
    C_BUY_BUTTON = RuleClick(
        roi_front=(640, 500, 150, 60),
        roi_back=(600, 480, 200, 100),
        name="buy_button"
    )

    # ==================== OCR 识别 ====================
    O_GOLD_COUNT = RuleOcr(
        roi=(100, 50, 120, 40),
        area=(100, 50, 120, 40),
        mode=OcrMode.DIGIT,
        keyword=1000,
        name="gold_count"
    )

    # ==================== 滑动操作 ====================
    S_SWIPE_UP = RuleSwipe(
        roi_front=(640, 600, 100, 50),
        roi_back=(640, 650, 100, 50),
        mode="default",
        name="swipe_up"
    )
```

#### 3. 配置定义示例

```python
# tasks/MyGame/config.py
from pydantic import Field
from tasks.Component.config_base import ConfigBase


class MyGameConfig(ConfigBase):
    """我的游戏任务配置"""

    # 任务开关
    enable: bool = Field(default=True, description='启用任务')

    # 金币上限
    gold_limit: int = Field(default=10000, description='金币上限')

    # 自动购买
    auto_buy: bool = Field(default=False, description='自动购买')
```

#### 4. 任务脚本示例

```python
# tasks/MyGame/script_task.py
from tasks.GameUi.game_ui import GameUi
from tasks.MyGame.assets import MyGameAssets as GA
from tasks.MyGame.config import MyGameConfig
from module.base.timer import Timer
from module.logger import logger


class MyGameTask(GameUi):
    """我的游戏任务"""

    def __init__(self, config, device):
        super().__init__(config, device)
        self.name = "MyGame"
        self.config: MyGameConfig = config.self_config
        self.asset = GA

    def run(self):
        """主入口"""
        logger.hr(f"Start {self.name}", level=1)

        try:
            # 1. 确保在主页面
            self.ui_goto(self.page_main)

            # 2. 检查金币数量
            if not self.check_gold():
                logger.warning("金币不足，任务取消")
                return

            # 3. 进入商店
            self.enter_shop()

            # 4. 执行购买
            self.execute_purchase()

            # 5. 返回主页面
            self.ui_goto(self.page_main)

            # 6. 设置下次运行
            self.set_next_run(self.name, success=True)
            logger.hr(f"{self.name} completed", level=1)

        except Exception as e:
            logger.error(f"{self.name} failed: {e}")
            self.set_next_run(self.name, success=False)

    def check_gold(self) -> bool:
        """检查金币数量"""
        self.screenshot()
        return self.ocr_appear(GA.O_GOLD_COUNT)

    def enter_shop(self):
        """进入商店"""
        logger.info("Entering shop")
        self.ui_goto(self.page_shop)

    def execute_purchase(self):
        """执行购买"""
        logger.info("Executing purchase")

        buy_timer = Timer(30)
        buy_timer.start()

        while not buy_timer.reached():
            self.screenshot()

            # 点击购买按钮
            if self.appear_then_click(GA.C_BUY_BUTTON, interval=1):
                logger.info("Purchase clicked")
                continue

            # 检查购买成功
            if self.appear(GA.I_PURCHASE_SUCCESS, interval=2):
                logger.info("Purchase success")
                break
        else:
            logger.warning("Purchase timeout")

    def execute_task(self):
        """执行主要任务逻辑"""
        # 子类实现具体业务逻辑
        pass
```

### 5.2 页面定义

```python
# tasks/MyGame/page.py
from tasks.GameUi.page import Page
from tasks.MyGame.assets import MyGameAssets as G

# 主页面
page_main = Page(G.I_CHECK_MAIN)

# 商店页面
page_shop = Page(G.I_CHECK_SHOP)
page_shop.link(button=G.I_SHOP_BACK, destination=page_main)

# 绑定到主页面
page_main.link(button=G.I_MAIN_GOTO_SHOP, destination=page_shop)
```

### 5.3 UI 类配置

```python
# tasks/MyGame/game_ui.py
from tasks.GameUi.game_ui import GameUi
from tasks.MyGame.assets import MyGameAssets


class MyGameUi(GameUi, MyGameAssets):
    """我的游戏 UI 导航"""

    ui_close = [
        # 通用关闭按钮
        GameUiAssets.I_BACK_Y,
        GameUiAssets.I_BACK_BLUE,
        GameUiAssets.I_AD_CLOSE_RED,

        # 游戏特定关闭按钮
        MyGameAssets.I_SHOP_CLOSE,
        MyGameAssets.I_POPUP_CLOSE,
    ]
```

---

## 6. 配置系统

### 6.1 配置基类

```python
# tasks/Component/config_base.py
from pydantic import BaseModel, Field


class ConfigBase(BaseModel):
    """配置基类"""

    # 任务开关
    enable: bool = Field(default=True)

    # 运行间隔
    delay: int = Field(default=1, ge=0, le=24)
```

### 6.2 配置示例

```python
# tasks/MyGame/config.py
from pydantic import Field
from tasks.Component.config_base import ConfigBase


class MyGameConfig(ConfigBase):
    """我的游戏任务配置"""

    enable: bool = Field(default=True, description='启用任务')

    # 任务数量限制
    task_count: int = Field(default=10, description='执行次数')

    # 延迟设置
    delay_seconds: int = Field(default=5, description='操作延迟')

    # 布尔选项
    auto_mode: bool = Field(default=True, description='自动模式')
```

### 6.3 定时器配置

```python
from module.base.timer import Timer

# 创建计时器
timer = Timer(limit=5, count=2)  # 限制5秒，确认2次
timer.start()

# 检查是否到达
if timer.reached():
    # 执行操作
    pass

# 重置计时器
timer.reset()

# 等待计时器
timer.wait()
```

---

## 7. 高级功能

### 7.1 多尺度图像识别

当游戏画面存在缩放变化时使用：

```python
# 在 assets.py 中定义
I_SCALABLE_TARGET = RuleImage(
    roi_front=(100, 100, 50, 50),
    roi_back=(50, 50, 200, 200),
    method="Template matching",
    threshold=0.8,
    file="./assets/target.png"
)

# 在 script_task.py 中使用
if self.appear_multi_scale(
    I_SCALABLE_TARGET,
    scale_range=(0.8, 1.2, 0.1),  # 从0.8到1.2，步长0.1
    interval=0.5
):
    logger.info("目标识别成功")
    x, y = I_SCALABLE_TARGET.coord()
    self.device.click(x, y)
```

### 7.2 列表滚动查找

```python
# 定义列表
L_FLOOR_LIST = RuleList(
    folder="./assets/floors",
    direction="vertical",
    mode="ocr",
    roi_back=(160, 130, 317, 500),
    size=(301, 86),
    array=["壹层", "贰层", "叁层", "肆层", "伍层", "陆层"]
)

# 查找目标
result = self.list_find(L_FLOOR_LIST, name="叁层", max_swipe=10)

if result:
    if isinstance(result, tuple):
        # 在当前屏幕找到
        x, y = result
        self.device.click(x, y)
    elif isinstance(result, int):
        # 返回值表示需要滚动的方向
        if result < 0:
            logger.info("目标在列表上方，需要上滑")
        else:
            logger.info("目标在列表下方，需要下滑")
```

### 7.3 条件等待

```python
# 等待多个条件之一
def wait_any_condition(*conditions, timeout=10):
    """等待任意条件满足"""
    timer = Timer(timeout)
    timer.start()

    while not timer.reached():
        self.screenshot()

        for condition in conditions:
            if isinstance(condition, RuleImage):
                if self.appear(condition):
                    return condition
            elif callable(condition):
                if condition():
                    return condition

        sleep(0.5)

    return None

# 使用示例
target = wait_any_condition(
    GA.I_SUCCESS,
    GA.I_FAILED,
    GA.I_TIMEOUT
)

if target == GA.I_SUCCESS:
    logger.info("任务成功")
elif target == GA.I_FAILED:
    logger.info("任务失败")
```

### 7.4 状态机模式

```python
class BattleStateMachine:
    """战斗状态机"""

    STATES = {
        'START': 'start_state',
        'FIGHTING': 'fighting_state',
        'VICTORY': 'victory_state',
        'FAILED': 'failed_state',
        'COMPLETE': 'complete_state'
    }

    def __init__(self, task):
        self.task = task
        self.current_state = self.STATES['START']

    def run(self):
        """运行状态机"""
        state_handlers = {
            'start_state': self.start_state,
            'fighting_state': self.fighting_state,
            'victory_state': self.victory_state,
            'failed_state': self.failed_state,
            'complete_state': self.complete_state
        }

        while self.current_state != self.STATES['COMPLETE']:
            handler = state_handlers[self.current_state]
            self.current_state = handler()

        logger.info("Battle completed")

    def start_state(self):
        """开始状态"""
        self.task.ui_goto(page_battle)
        self.task.appear_then_click(GA.I_START_BATTLE)
        return self.STATES['FIGHTING']

    def fighting_state(self):
        """战斗中状态"""
        self.task.screenshot()

        if self.task.appear(GA.I_VICTORY):
            return self.STATES['VICTORY']
        elif self.task.appear(GA.I_FAILED):
            return self.STATES['FAILED']

        sleep(1)
        return self.STATES['FIGHTING']

    def victory_state(self):
        """胜利状态"""
        self.task.ui_reward_appear_click()
        return self.STATES['COMPLETE']

    def failed_state(self):
        """失败状态"""
        logger.warning("Battle failed")
        return self.STATES['COMPLETE']

    def complete_state(self):
        """完成状态"""
        return self.STATES['COMPLETE']
```

---

## 8. 最佳实践

### 8.1 ROI 区域设置技巧

**原则**：
- `roi_front` 应该是模板图片的实际大小
- `roi_back` 应该是 `roi_front` 的 2-3 倍大小
- 对于动态元素，使用更大的 `roi_back`

**示例**：
```python
# 静态按钮
I_STATIC_BUTTON = RuleImage(
    roi_front=(100, 100, 80, 40),      # 精确匹配模板大小
    roi_back=(80, 80, 120, 80),        # 稍大范围
    threshold=0.8,
    file="./assets/button.png"
)

# 动态位置按钮
I_DYNAMIC_BUTTON = RuleImage(
    roi_front=(100, 100, 80, 40),
    roi_back=(50, 50, 200, 100),        # 更大范围
    threshold=0.7,                      # 适当降低阈值
    file="./assets/dynamic_button.png"
)
```

### 8.2 阈值选择

| 场景 | 推荐阈值 | 说明 |
|------|----------|------|
| 精确匹配 | 0.85-0.95 | 高精度要求 |
| 一般按钮 | 0.75-0.85 | 平衡精度和容错 |
| 动态元素 | 0.65-0.75 | 需要更大容错 |
| OCR 区域 | 0.60-0.70 | OCR 识别率限制 |

### 8.3 性能优化

```python
# 1. 复用 Rule 实例
class MyTask(BaseTask):
    def __init__(self):
        # 在初始化时创建，复用
        self.check_main = RuleImage(...)
        self.button_buy = RuleClick(...)

    def run(self):
        # 复用实例
        if self.appear(self.check_main):
            pass

# 2. 条件截图
def conditional_screenshot(self, condition):
    if condition:
        self.screenshot()  # 需要新截图
    return self.device.image  # 复用已有图像

# 3. 批量操作合并
def batch_operations(self):
    self.screenshot()  # 一次截图
    self.appear(I_BUTTON_1)  # 使用同一截图
    self.appear(I_BUTTON_2)
    self.appear(I_BUTTON_3)
```

### 8.4 异常处理

```python
from module.exception import (
    GameNotRunningError,
    GamePageUnknownError,
    RequestHumanTakeover,
    ScriptError
)

def run(self):
    try:
        self.ui_goto(page_main)
        self.execute_task()

    except GameNotRunningError:
        logger.error("游戏未运行，尝试重启")
        # self.restart_game()

    except GamePageUnknownError:
        logger.error("无法识别当前页面")
        # 尝试返回主页面
        self.ui_goto(page_main)

    except RequestHumanTakeover:
        logger.critical("需要人工介入")
        raise

    except ScriptError as e:
        logger.error(f"脚本错误: {e}")
        self.set_next_run(self.name, success=False)

    except Exception as e:
        logger.exception(f"未知错误: {e}")
        self.set_next_run(self.name, success=False)
```

### 8.5 日志使用

```python
from module.logger import logger

# 分级日志
logger.debug("调试信息")      # 详细调试
logger.info("一般信息")       # 正常流程
logger.warning("警告信息")    # 警告但不中断
logger.error("错误信息")      # 错误但可恢复
logger.critical("严重错误")   # 严重错误

# 分隔线
logger.hr("任务开始", level=1)  # 大分隔线
logger.hr("步骤1", level=2)     # 小分隔线

# 属性日志
logger.attr("Button", "Found")  # 记录属性状态
logger.attr("Count", 10)
```

---

## 9. 故障排除

### 9.1 常见问题

#### 图像匹配失败

**问题**: `appear()` 始终返回 `False`

**排查步骤**:
1. 检查模板图片是否存在
2. 检查 `roi_front` 是否与模板图片大小一致
3. 降低 `threshold` 尝试
4. 使用 `debug_mode` 查看匹配得分

```python
# 开启调试模式
I_TARGET.debug_mode = True
result = I_TARGET.match(self.device.image)
print(f"匹配得分: {result}")
```

#### 页面识别错误

**问题**: 页面一直无法识别

**解决方案**:
1. 检查页面识别图片是否清晰
2. 调整 `roi_back` 范围
3. 检查游戏是否在对应页面

```python
# 扩大搜索范围
I_PAGE_CHECK = RuleImage(
    roi_front=(100, 100, 80, 40),
    roi_back=(50, 50, 200, 200),  # 扩大范围
    threshold=0.75,
    file="./assets/page.png"
)
```

#### OCR 识别不准

**问题**: OCR 识别结果不正确

**解决方案**:
1. 调整 `roi` 区域，只包含目标文字
2. 使用更宽松的 `score` 阈值
3. 检查文字方向（横/竖）

```python
O_TEXT = RuleOcr(
    roi=(100, 100, 200, 50),    # 精确区域
    area=(100, 100, 200, 50),
    mode=OcrMode.SINGLE,
    keyword="目标文字",
    score=0.5  # 降低阈值
)
```

### 9.2 调试技巧

#### 截图保存

```python
import cv2

def debug_save(self, name="debug"):
    """保存当前截图用于调试"""
    if hasattr(self.device, 'image'):
        cv2.imwrite(f"./debug_{name}.png", self.device.image)
        logger.info(f"Saved debug image: debug_{name}.png")
```

#### 匹配可视化

```python
def visualize_match(self, rule, show=True):
    """可视化匹配结果"""
    image = self.device.image.copy()

    if rule.match(image):
        x, y = rule.front_center()
        # 画红点
        cv2.circle(image, (x, y), 10, (0, 0, 255), -1)
        logger.info(f"Matched at ({x}, {y})")

    if show:
        cv2.imshow("Match Result", image)
        cv2.waitKey(0)
        cv2.destroyAllWindows()

    return image
```

### 9.3 性能问题

**问题**: 运行卡顿，响应慢

**解决方案**:
1. 减少不必要的截图
2. 使用 `interval` 避免重复识别
3. 减少 `roi_back` 范围
4. 关闭调试日志

---

## 附录

### A. API 速查表

#### BaseTask 核心方法

| 方法 | 说明 | 示例 |
|------|------|------|
| `screenshot()` | 截图 | `self.screenshot()` |
| `appear(target)` | 检查元素出现 | `self.appear(I_BUTTON)` |
| `appear_then_click(target)` | 出现则点击 | `self.appear_then_click(I_BUTTON)` |
| `click(click)` | 执行点击 | `self.click(C_CLICK)` |
| `swipe(swipe)` | 执行滑动 | `self.swipe(S_SWIPE)` |
| `ocr_appear(target)` | OCR 识别 | `self.ocr_appear(O_TEXT)` |
| `list_find(target, name)` | 列表查找 | `self.list_find(L_LIST, "目标")` |
| `ui_goto(page)` | 页面导航 | `self.ui_goto(page_main)` |
| `wait_until_appear(target)` | 等待出现 | `self.wait_until_appear(I_BUTTON)` |
| `set_next_run(task)` | 设置下次运行 | `self.set_next_run("task_name")` |

#### Timer 常用方法

| 方法 | 说明 |
|------|------|
| `Timer(limit)` | 创建计时器 |
| `timer.start()` | 启动计时器 |
| `timer.reached()` | 检查是否到达 |
| `timer.reset()` | 重置计时器 |
| `timer.wait()` | 阻塞等待 |
| `timer.current()` | 获取已用时间 |
| `timer.remain()` | 获取剩余时间 |

---

*文档版本: 1.0*
*最后更新: 2026-04-02*
