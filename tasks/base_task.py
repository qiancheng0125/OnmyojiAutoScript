# This Python file uses the following encoding: utf-8
"""
Base Task
任务基类 - 提供自动化脚本的基础功能

功能:
- 图像识别与点击
- OCR 文字识别
- 页面导航
- 定时器管理
- 奖励领取
"""
from time import sleep, time

import random
from datetime import datetime, timedelta
from module.atom.animate import RuleAnimate
from module.atom.click import RuleClick
from module.atom.gif import RuleGif
from module.atom.image import RuleImage
from module.atom.list import RuleList
from module.atom.long_click import RuleLongClick
from module.atom.ocr import RuleOcr
from module.atom.swipe import RuleSwipe
from module.base.timer import Timer
from module.config.config import Config
from module.device.device import Device
from module.exception import ScriptError
from module.logger import logger
from module.ocr.base_ocr import OcrMode
from tasks.GlobalGame.assets import GlobalGameAssets
from typing import Union


class BaseTask(GlobalGameAssets):
    """
    任务基类
    
    所有游戏任务都应该继承此类
    
    属性:
        config: 配置对象
        device: 设备对象
        folder: 资源文件夹
        name: 任务名称
        stage: 当前阶段
        limit_time: 运行时间限制
        limit_count: 运行次数限制
        current_count: 当前运行次数
    """
    config: Config = None
    device: Device = None

    folder: str = ""
    name: str = ""
    stage: str = ""

    limit_time: timedelta = None  # 运行时间限制 (软限制)
    limit_count: int = None  # 运行次数限制
    current_count: int = None  # 当前运行次数

    def __init__(self, config: Config, device: Device) -> None:
        """
        初始化任务
        
        Args:
            config: 配置对象
            device: 设备对象
        """
        self.config = config
        self.device = device

        self.interval_timer = {}  # 匹配间隔计时器
        self.animates = {}  # 动画缓存
        self.start_time = datetime.now()  # 启动时间
        
        # 战斗次数相关
        self.current_count = 0
        self._boss_mark_flag = False

    def screenshot(self):
        """
        截图
        
        Returns:
            np.ndarray: 截图图像
        """
        self.device.screenshot()
        return self.device.image

    def maybe_screenshot(self, soft_skip: bool = False):
        """
        条件截图
        
        Args:
            soft_skip: True 则如果已有图像则跳过截图
        
        Returns:
            np.ndarray: 截图图像
        """
        if not soft_skip or not self.exist_image():
            return self.screenshot()
        return self.device.image

    def exist_image(self) -> bool:
        """
        判断是否有图像
        
        Returns:
            bool: 有图像返回 True
        """
        return hasattr(self.device, 'image') and self.device.image is not None

    def appear(self,
               target: RuleImage | RuleGif | RuleOcr,
               interval: float = None,
               threshold: float = None):
        """
        检查元素是否出现
        
        Args:
            target: 匹配目标 (RuleImage, RuleGif, RuleOcr)
            interval: 匹配间隔 (秒)
            threshold: 匹配阈值
        
        Returns:
            bool: 匹配成功返回 True
        """
        if interval:
            if target.name in self.interval_timer:
                if self.interval_timer[target.name].limit != interval:
                    self.interval_timer[target.name] = Timer(interval)
            else:
                self.interval_timer[target.name] = Timer(interval)
            if not self.interval_timer[target.name].reached():
                return False
        
        if isinstance(target, RuleOcr):
            appear = self.ocr_appear(target, interval)
        else:
            appear = target.match(self.device.image, threshold=threshold)

        if appear and interval:
            self.interval_timer[target.name].reset()

        return appear

    def appear_then_click(self,
                          target: RuleImage | RuleGif | RuleOcr,
                          action: Union[RuleClick, RuleLongClick] = None,
                          interval: float = None,
                          threshold: float = None,
                          duration: float = None):
        """
        出现则点击
        
        Args:
            target: 目标元素
            action: 点击位置 (可选，默认点击 target)
            interval: 操作间隔
            threshold: 匹配阈值
            duration: 长按时间 (毫秒)
        
        Returns:
            bool: 操作是否成功
        """
        appear = self.appear(target, interval=interval, threshold=threshold)
        if appear and not action:
            x, y = target.coord()
            self.device.click(x, y, control_name=target.name)
        elif appear and action:
            x, y = action.coord()
            if isinstance(action, RuleLongClick):
                dur = duration if duration else action.duration / 1000
                self.device.long_click(x, y, duration=dur, control_name=target.name)
            elif isinstance(action, RuleClick):
                self.device.click(x, y, control_name=target.name)
        return appear

    def appear_multi_scale(self,
                           target: RuleImage,
                           interval: float = None,
                           threshold: float = None,
                           scales: list = None,
                           scale_range: tuple = None):
        """
        多尺度图片识别
        
        Args:
            target: RuleImage 对象
            interval: 匹配间隔
            threshold: 匹配阈值
            scales: 缩放比例列表
            scale_range: 缩放范围 (start, end, step)
        
        Returns:
            bool: 匹配成功返回 True
        """
        if interval:
            if target.name in self.interval_timer:
                if self.interval_timer[target.name].limit != interval:
                    self.interval_timer[target.name] = Timer(interval)
            else:
                self.interval_timer[target.name] = Timer(interval)
            if not self.interval_timer[target.name].reached():
                return False

        appear = target.match_multi_scale(self.device.image, threshold=threshold, scales=scales, scale_range=scale_range)

        if appear and interval:
            self.interval_timer[target.name].reset()

        return appear

    def appear_then_click_multi_scale(self,
                                      target: RuleImage,
                                      action: Union[RuleClick, RuleLongClick] = None,
                                      interval: float = None,
                                      threshold: float = None,
                                      scales: list = None,
                                      scale_range: tuple = None,
                                      duration: float = None):
        """
        多尺度识别并点击
        
        Returns:
            bool: 操作是否成功
        """
        appear = self.appear_multi_scale(target, interval=interval, threshold=threshold, scales=scales, scale_range=scale_range)

        if appear and not action:
            x, y = target.coord()
            self.device.click(x, y, control_name=target.name)
        elif appear and action:
            x, y = action.coord()
            if isinstance(action, RuleLongClick):
                dur = duration if duration else action.duration / 1000
                self.device.long_click(x, y, duration=dur, control_name=target.name)
            elif isinstance(action, RuleClick):
                self.device.click(x, y, control_name=target.name)
        return appear

    def wait_until_appear(self,
                          target: RuleImage | RuleOcr,
                          skip_first_screenshot=False,
                          wait_time: int = None) -> bool:
        """
        等待元素出现
        
        Args:
            target: 目标元素
            skip_first_screenshot: 是否跳过首次截图
            wait_time: 等待时间 (秒)
        
        Returns:
            bool: 出现返回 True, 超时返回 False
        """
        wait_timer = None
        if wait_time:
            wait_timer = Timer(wait_time)
            wait_timer.start()
        while 1:
            if skip_first_screenshot:
                skip_first_screenshot = False
            else:
                self.screenshot()
            if wait_timer and wait_timer.reached():
                logger.warning(f"Wait until appear {target.name} timeout")
                return False
            if isinstance(target, RuleImage) and self.appear(target):
                return True
            if isinstance(target, RuleOcr) and self.ocr_appear(target):
                return True

    def wait_until_appear_then_click(self,
                                     target: RuleImage,
                                     action: Union[RuleClick, RuleLongClick] = None,
                                     wait_time: int = None) -> bool:
        """
        等待元素出现并点击
        
        Returns:
            bool: 成功返回 True
        """
        if not self.wait_until_appear(target, wait_time):
            return False
        click_x, click_y = target.coord()
        if action is None:
            self.device.click(click_x, click_y, control_name=target.name)
        elif isinstance(action, RuleLongClick):
            self.device.long_click(click_x, click_y, duration=action.duration / 1000, control_name=target.name)
        elif isinstance(action, RuleClick):
            self.device.click(click_x, click_y, control_name=target.name)
        return True

    def wait_until_disappear(self, target: RuleImage) -> None:
        """等待元素消失"""
        while 1:
            self.screenshot()
            if not self.appear(target):
                break

    def wait_until_stable(self,
                          target: RuleImage,
                          timer=Timer(0.3, count=1),
                          timeout=Timer(5, count=10),
                          skip_first_screenshot=True):
        """
        等待目标稳定 (连续多次匹配成功)
        
        Args:
            target: 目标图像
            timer: 稳定判定计时器
            timeout: 超时计时器
            skip_first_screenshot: 是否跳过首次截图
        """
        target._match_init = False
        timeout.reset()
        while 1:
            if skip_first_screenshot:
                skip_first_screenshot = False
            else:
                self.screenshot()

            if target._match_init:
                if target.match(self.device.image):
                    if timer.reached():
                        break
                else:
                    timer.reset()
            else:
                target._match_init = True

            if timeout.reached():
                logger.warning(f'Wait_until_stable({target}) timeout')
                break

    def wait_animate_stable(self, rule: RuleAnimate, interval: float = None, timeout: float = None):
        """
        等待动画稳定
        
        Args:
            rule: 动画规则
            interval: 匹配间隔
            timeout: 超时时间
        """
        if not isinstance(rule, RuleAnimate):
            rule = RuleAnimate(rule)
        timeout_timer = Timer(timeout).start() if timeout is not None else None
        while 1:
            self.screenshot()

            if interval:
                if rule.name in self.interval_timer:
                    if self.interval_timer[rule.name].limit != interval:
                        self.interval_timer[rule.name] = Timer(interval)
                else:
                    self.interval_timer[rule.name] = Timer(interval)
                if not self.interval_timer[rule.name].reached():
                    return False

            stable = rule.stable(self.device.image)
            if stable:
                if interval:
                    self.interval_timer[rule.name].reset()
                break

            if timeout_timer and timeout_timer.reached():
                logger.info(f'Wait_animate_stable({rule}) timeout')
                break

    def swipe(self, swipe: RuleSwipe, interval: float = None) -> None:
        """
        执行滑动操作
        
        Args:
            swipe: 滑动规则
            interval: 操作间隔
        """
        if not isinstance(swipe, RuleSwipe):
            return

        if interval:
            if swipe.name in self.interval_timer:
                if self.interval_timer[swipe.name].limit != interval:
                    self.interval_timer[swipe.name] = Timer(interval)
            else:
                self.interval_timer[swipe.name] = Timer(interval)
            if not self.interval_timer[swipe.name].reached():
                return

        x1, y1, x2, y2 = swipe.coord()
        self.device.swipe(p1=(x1, y1), p2=(x2, y2), control_name=swipe.name)

        if interval:
            self.interval_timer[swipe.name].reset()

    def click(self, click: Union[RuleClick, RuleLongClick, RuleImage, RuleOcr] = None, interval: float = None) -> bool:
        """
        点击或长按
        
        Args:
            click: 点击规则
            interval: 操作间隔
        
        Returns:
            bool: 操作是否成功
        """
        if not click:
            return False

        if interval:
            if click.name in self.interval_timer:
                if self.interval_timer[click.name].limit != interval:
                    self.interval_timer[click.name] = Timer(interval)
            else:
                self.interval_timer[click.name] = Timer(interval)
            if not self.interval_timer[click.name].reached():
                return False

        x, y = click.coord()
        if isinstance(click, RuleLongClick):
            self.device.long_click(x=x, y=y, duration=click.duration / 1000, control_name=click.name)
        elif isinstance(click, (RuleClick, RuleImage, RuleOcr)):
            self.device.click(x=x, y=y, control_name=click.name)

        if interval:
            self.interval_timer[click.name].reset()
            return True
        return False

    def ocr_appear(self, target: RuleOcr, interval: float = None) -> bool:
        """
        OCR 识别目标
        
        Args:
            target: OCR 规则
            interval: 匹配间隔
        
        Returns:
            bool: 识别成功返回 True
        """
        if not isinstance(target, RuleOcr):
            return None

        if interval:
            if target.name in self.interval_timer:
                if self.interval_timer[target.name].limit != interval:
                    self.interval_timer[target.name] = Timer(interval)
            else:
                self.interval_timer[target.name] = Timer(interval)
            if not self.interval_timer[target.name].reached():
                return None

        result = target.ocr(self.device.image)
        appear = False

        if not target.keyword or target.keyword == '':
            appear = False
        match target.mode:
            case OcrMode.FULL:  # 全匹配
                appear = result != (0, 0, 0, 0)
            case OcrMode.SINGLE:
                appear = result == target.keyword
            case OcrMode.DIGIT:
                appear = result == int(target.keyword)
            case OcrMode.DIGITCOUNTER:
                appear = result == target.ocr_str_digit_counter(target.keyword)
            case OcrMode.DURATION:
                appear = result == target.parse_time(target.keyword)

        if interval and appear:
            self.interval_timer[target.name].reset()

        return appear

    def ocr_appear_click(self,
                         target: RuleOcr,
                         action: Union[RuleClick, RuleLongClick] = None,
                         interval: float = None,
                         duration: float = None) -> bool:
        """
        OCR 识别并点击
        
        Args:
            target: OCR 规则
            action: 点击位置
            interval: 操作间隔
            duration: 长按时间
        
        Returns:
            bool: 成功返回 True
        """
        appear = self.ocr_appear(target, interval)

        if not appear:
            return False

        if action:
            x, y = action.coord()
            self.click(action, interval)
        else:
            x, y = target.coord()
            self.device.click(x=x, y=y, control_name=target.name)
        return True

    def list_find(self, target: RuleList, name: str | list[str], max_swipe: int = 10) -> bool | tuple:
        """
        在列表中查找目标
        
        Args:
            target: 列表规则
            name: 目标名称
            max_swipe: 最大滑动次数
        
        Returns:
            tuple: 找到则返回坐标, 否则返回 False
        """
        swipe_down = False
        swipe_distance_ratio = None
        result = None
        if not target:
            return False
        appear = False
        for _ in range(max_swipe):
            self.screenshot()
            if target.is_image:
                result = target.image_appear(self.device.image, name=name)
                swipe_down = True
            elif target.is_ocr:
                result = target.ocr_appear(self.device.image, name=name)
                swipe_down = result is not None and isinstance(result, int) and result > 0
                swipe_distance_ratio = 1
            if result is not None and isinstance(result, tuple):
                appear = True
                break
            if swipe_distance_ratio:
                x1, y1, x2, y2 = target.swipe_pos(number=swipe_distance_ratio, after=swipe_down)
            else:
                x1, y1, x2, y2 = target.swipe_pos(after=swipe_down)
            self.device.swipe(p1=(x1, y1), p2=(x2, y2))
            sleep(random.uniform(0.8, 1.3))
        if appear:
            return result
        return False

    def list_appear_click(self, target: RuleList, interval: float = None, max_swipe: int = 10) -> bool:
        """
        列表查找并点击
        
        Returns:
            bool: 成功返回 True
        """
        if interval:
            if target.name in self.interval_timer:
                if self.interval_timer[target.name].limit != interval:
                    self.interval_timer[target.name] = Timer(interval)
            else:
                self.interval_timer[target.name] = Timer(interval)
            if not self.interval_timer[target.name].reached():
                return False
        appear = self.list_find(target, name=target.array[0], max_swipe=max_swipe)
        if isinstance(appear, tuple) and interval:
            x, y = appear
            self.device.click(x, y)
            self.interval_timer[target.name].reset()
            return True
        return False

    def set_next_run(self, task: str, finish: bool = False,
                     success: bool = None, server: bool = True, target: datetime = None) -> None:
        """
        设置下次运行时间
        
        Args:
            task: 任务名称
            finish: 是否以完成时间为基准
            success: 成功/失败间隔
            server: 是否使用服务器时间
            target: 指定时间
        """
        if finish:
            start_time = datetime.now().replace(microsecond=0)
        else:
            start_time = self.start_time
        self.config.task_delay(task, start_time=start_time, success=success, server=server, target=target)

    # ========================================================================
    # UI 操作
    # ========================================================================

    def ui_reward_appear_click(self, screenshot=False) -> bool:
        """出现奖励弹窗则点击"""
        if screenshot:
            self.screenshot()
        return self.appear_then_click(self.I_UI_REWARD, action=self.C_UI_REWARD, interval=0.4, threshold=0.6)

    def ui_get_reward(self, click_image, click_interval: float = 1):
        """
        领取奖励
        
        Args:
            click_image: 点击的图片
            click_interval: 点击间隔
        """
        _timer = Timer(10)
        _timer.start()
        while 1:
            self.screenshot()

            if self.ui_reward_appear_click():
                sleep(0.5)
                while 1:
                    self.screenshot()
                    if not self.appear(self.I_UI_REWARD, threshold=0.6):
                        logger.info('Get reward success')
                        break
                    if self.ui_reward_appear_click():
                        continue
                break
            if _timer.reached():
                logger.warning('Get reward timeout')
                break

            if isinstance(click_image, RuleImage):
                if self.appear_then_click(click_image, interval=click_interval):
                    continue
            elif isinstance(click_image, RuleOcr):
                if self.ocr_appear_click(click_image, interval=click_interval):
                    continue
            elif isinstance(click_image, RuleClick):
                if self.click(click_image, interval=click_interval):
                    continue
        return True

    def ui_click(self, click, stop, interval=1, timeout=None):
        """
        循环点击直到出现停止条件
        
        Args:
            click: 点击目标
            stop: 停止条件
            interval: 点击间隔
            timeout: 超时时间
        """
        timer = Timer(timeout).start() if timeout else None
        while 1:
            self.screenshot()
            if self.appear(stop):
                return True
            if timer and timer.reached():
                logger.warning(f'ui_click timeout after {timeout}s')
                return False
            if isinstance(click, RuleImage) and self.appear_then_click(click, interval=interval):
                continue
            if isinstance(click, RuleClick) and self.click(click, interval=interval):
                continue
            elif isinstance(click, RuleOcr) and self.ocr_appear_click(click, interval=interval):
                continue

    def ui_click_until_disappear(self, click, interval: float = 1):
        """点击直到元素消失"""
        while 1:
            self.screenshot()
            if not self.appear(click):
                break
            elif self.appear_then_click(click, interval=interval):
                continue

    def ui_click_multi_scale(self, click, stop, interval=1, scale_range=None, timeout=None):
        """
        多尺度循环点击
        
        Args:
            click: 点击目标
            stop: 停止条件
            interval: 点击间隔
            scale_range: 缩放范围
            timeout: 超时时间
        
        Returns:
            bool: 成功返回 True
        """
        timer = Timer(timeout).start() if timeout else None
        while 1:
            self.screenshot()
            if self.appear(stop):
                return True
            if timer and timer.reached():
                logger.warning(f'ui_click_multi_scale timeout after {timeout}s')
                return False
            if isinstance(click, RuleImage) and self.appear_then_click_multi_scale(click, scale_range=scale_range, interval=interval):
                continue
            if isinstance(click, RuleClick) and self.click(click, interval=interval):
                continue
            elif isinstance(click, RuleOcr) and self.ocr_appear_click(click, interval=interval):
                continue

    def push_notify(self, content='', title=None, level=3):
        """推送通知"""
        logger.info(f'Push notify: {content}')

    def save_image(self, task_name=None, content=None, wait_time=2, image_type=False, push_flag=False, level=3):
        """保存图像"""
        logger.info(f'Save image: {task_name}')
