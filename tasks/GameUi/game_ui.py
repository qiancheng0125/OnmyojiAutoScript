# This Python file uses the following encoding: utf-8
"""
Game UI Navigation System
游戏 UI 导航系统

功能:
- 自动识别当前页面
- 自动计算最短路径
- 自动执行页面跳转

使用说明:
1. 继承 GameUi 实现具体游戏的 UI 类
2. 在 __init__ 中定义 ui_close 列表 (关闭未知弹窗的按钮)
3. 使用 ui_goto(page) 导航到目标页面
"""
import time

import importlib
from pathlib import Path

from datetime import datetime
from time import sleep

import random
from collections import deque

from module.atom.click import RuleClick
from module.atom.gif import RuleGif
from module.atom.image import RuleImage
from module.atom.list import RuleList
from module.atom.ocr import RuleOcr
from module.base.decorator import run_once
from module.base.timer import Timer
from module.exception import (GameNotRunningError, GamePageUnknownError)
from module.logger import logger

from tasks.base_task import BaseTask
from tasks.GameUi.assets import GameUiAssets


class GameUi(BaseTask, GameUiAssets):
    """
    游戏 UI 导航基类
    
    属性:
        ui_current: 当前页面
        ui_close: 关闭未知弹窗的按钮列表
    """
    ui_current = None
    
    # 关闭未知弹窗的按钮列表 (需根据具体游戏配置)
    ui_close = [
        GameUiAssets.I_BACK_Y,
        GameUiAssets.I_BACK_BLUE,
        GameUiAssets.I_AD_CLOSE_RED,
    ]

    def __init__(self, config, device):
        super().__init__(config, device)
        self._import_all_pages()

    @staticmethod
    def _import_all_pages():
        """动态加载 tasks/**/page.py"""
        base_dir = Path(__file__).resolve().parent.parent  # tasks 目录
        for task_dir in base_dir.iterdir():
            if not task_dir.is_dir():
                continue
            page_file = task_dir / "page.py"
            if not page_file.exists():
                continue
            module_name = f"tasks.{task_dir.name}.page"
            spec = importlib.util.spec_from_file_location(module_name, page_file)
            if spec and spec.loader:
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)

    @property
    def ui_pages(self) -> list:
        """获取所有注册的页面"""
        from tasks.GameUi.page import PageRegistry
        return PageRegistry.all()

    def ui_page_appear(self, page, skip_first_screenshot: bool = True, interval: float = None) -> bool:
        """
        判断当前页面是否为指定页面
        
        Args:
            page: Page 实例
            skip_first_screenshot: 是否跳过首次截图
            interval: 匹配间隔
        
        Returns:
            bool: 是否匹配
        """
        self.maybe_screenshot(skip_first_screenshot)
        
        # 支持多个识别按钮
        if isinstance(page.check_button, list):
            for button in page.check_button:
                if self.appear(button, interval):
                    return True
            return False
        
        return self.appear(page.check_button, interval)

    def ui_wait_until_appear(self, page, timeout: float = 5, interval: float = 0.5,
                             skip_first_screenshot: bool = True) -> bool:
        """
        等待页面出现
        
        Args:
            page: Page 实例
            timeout: 超时时间 (秒)
            interval: 检查间隔
            skip_first_screenshot: 是否跳过首次截图
        
        Returns:
            bool: 页面出现返回 True, 否则返回 False
        """
        logger.info(f'Waiting for {page}')
        timeout_timer = Timer(timeout).start()
        
        while not timeout_timer.reached():
            if self.ui_page_appear(page, skip_first_screenshot, interval=interval):
                return True
            skip_first_screenshot = False
        return False

    def ui_get_current_page(self, skip_first_screenshot=True):
        """
        获取当前页面
        
        遍历所有已注册的页面，找到第一个匹配的
        
        Args:
            skip_first_screenshot: 是否跳过首次截图
        
        Returns:
            Page: 当前页面
        
        Raises:
            GameNotRunningError: 游戏未运行
            GamePageUnknownError: 无法识别当前页面
        """
        logger.info("UI get current page")

        @run_once
        def app_check():
            if not self.device.app_is_running():
                raise GameNotRunningError("Game not running")

        @run_once
        def minicap_check():
            if self.config.script.device.control_method == "uiautomator2":
                self.device.uninstall_minicap()

        @run_once
        def rotation_check():
            self.device.get_orientation()

        timeout = Timer(10, count=20).start()
        
        while 1:
            self.maybe_screenshot(skip_first_screenshot)
            skip_first_screenshot = False
            
            # 超时则退出
            if timeout.reached():
                break
            
            # 遍历已注册页面
            for page in self.ui_pages:
                if not page.check_button:
                    continue
                if self.ui_page_appear(page=page, interval=None):
                    logger.attr("UI", page.name)
                    self.ui_current = page
                    return page
            
            # 尝试关闭未知弹窗
            if self.try_close_unknown_page():
                timeout = Timer(10, count=20).start()
            else:
                # 未知页面，点击安全区域
                from tasks.GameUi.page import random_click
                self.click(random_click(), interval=4)
            
            # 等待并检查
            sleep(0.3)
            app_check()
            minicap_check()
            rotation_check()

        # 无法识别页面
        logger.warning("Unknown ui page")
        logger.attr("EMULATOR__SCREENSHOT_METHOD", self.config.script.device.screenshot_method)
        logger.attr("EMULATOR__CONTROL_METHOD", self.config.script.device.control_method)
        logger.warning("Starting from current page is not supported")
        logger.warning(f"Supported page: {[str(page) for page in self.ui_pages]}")
        logger.warning('Supported page: Any page with a "HOME" button on the upper-right')
        logger.critical("Please switch to a supported page before starting script")
        raise GamePageUnknownError

    def ui_button_interval_reset(self, button):
        """
        重置按钮的间隔计时器，避免重复点击
        
        Args:
            button: 按钮对象
        """
        if getattr(button, 'name', None) and button.name in self.interval_timer:
            self.interval_timer[button.name].reset()

    def build_reverse_path_dict(self, destination) -> dict:
        """
        构建从每个页面到目标页面的最短路径 (反向 BFS)
        
        Args:
            destination: 目标页面
        
        Returns:
            dict[Page, list[Page]]: {起始页: [页面1, ..., 目标页], ...}
        """
        paths = {destination: [destination]}
        queue = deque([destination])
        
        while queue:
            cur = queue.popleft()
            for page in self.ui_pages:
                if page not in paths and cur in page.links:
                    # page -> cur
                    paths[page] = [page] + paths[cur]
                    queue.append(page)
        
        return paths

    def build_reverse_paths(self, destination) -> list:
        """
        构建从每个页面到目标页面的最短路径 (反向 BFS)
        路径从短到长排序
        
        Args:
            destination: 目标页面
        
        Returns:
            list[(Page, list[Page])]: [(起始页, [页面1, ..., 目标页]), ...]
        """
        paths = self.build_reverse_path_dict(destination)
        sorted_paths = sorted(paths.items(), key=lambda kv: len(kv[1]))
        return sorted_paths

    def ui_goto_page(self, dest_page, confirm_wait=0, skip_first_screenshot=True, timeout: int = 60) -> bool:
        """
        前往指定页面 (自动获取当前页)
        
        Args:
            dest_page: 目标页面
            confirm_wait: 确认等待时间
            skip_first_screenshot: 是否跳过首次截图
            timeout: 超时时间 (秒)
        
        Returns:
            bool: 是否成功到达
        """
        self.ui_get_current_page()
        return self.ui_goto(dest_page, confirm_wait, skip_first_screenshot, timeout)

    def ui_goto(self, destination, confirm_wait=0, skip_first_screenshot=True, timeout: int = 60) -> bool:
        """
        导航到目标页面
        
        Args:
            destination: 目标页面
            confirm_wait: 确认等待时间
            skip_first_screenshot: 是否跳过首次截图
            timeout: 超时时间 (秒)
        
        Returns:
            bool: 是否成功到达
        """
        logger.hr(f"UI goto {destination}")
        
        timeout_timer = Timer(timeout).start()
        confirm_timer = Timer(confirm_wait, count=int(confirm_wait // 0.5)).start()
        close_unknown_timer = Timer(3).start()
        
        # 构建路径映射
        path_dict = self.build_reverse_path_dict(destination)

        found = False
        while not timeout_timer.reached():
            if found:
                confirm_timer.wait()
                return True
            
            confirm_timer.reset()
            path = path_dict.get(self.ui_current, None)
            
            # 找不到路径则重新获取页面重试
            if not path:
                self.ui_get_current_page(skip_first_screenshot)
                continue
            
            skip_first_screenshot = False
            logger.info(f"Current page: {self.ui_current}. Following shortest path:")
            show_paths = ' -> '.join([p.name for p in path])
            logger.info(f"{show_paths}")
            
            # 执行路径
            found = self._execute_path(path, timeout_timer)
            
            if not found:
                if close_unknown_timer.reached_and_reset():
                    self.try_close_unknown_page(skip_screenshot=False)
                    self.ui_current = None
        else:
            logger.error(f'Cannot goto page[{destination}], timeout[{timeout}s] reached')
        return False

    def try_close_unknown_page(self, skip_screenshot: bool = True) -> bool:
        """
        尝试关闭未知界面
        
        Args:
            skip_screenshot: 是否跳过截图
        
        Returns:
            bool: 执行了关闭返回 True, 否则 False
        """
        self.maybe_screenshot(skip_screenshot)
        timer = Timer(None).start()
        
        for close in self.ui_close:
            if self.appear_then_click(close, interval=1.5):
                logger.warning('Trying to switch to supported page')
                logger.info(f'[{timer.current():.1f}s]Click {close} on {self.ui_current} success')
                return True
        return False

    def _execute_path(self, path: list, timeout_timer) -> bool:
        """
        执行路径跳转
        
        Args:
            path: 页面路径 [当前页, 页面1, ..., 目标页]
            timeout_timer: 超时定时器
        
        Returns:
            bool: 是否到达目标页
        """
        from tasks.GameUi.page import random_click
        
        for i, current_page in enumerate(path):
            if timeout_timer.reached():
                return False
            
            # 当前页不等于路径中对应页, 尝试下一页
            if self.ui_current != current_page:
                continue
            
            # 执行附加操作 (弹窗关闭等)
            self.run_additional(current_page, interval=0.6, skip_first_screenshot=False)
            
            # 如果已经是最后一页，不再跳转
            if i == len(path) - 1:
                if len(path) == 1:
                    logger.info(f'Page arrived {current_page}')
                break
            
            next_page = path[i + 1]
            logger.info(f'Page switch: {current_page} -> {next_page}')
            
            # 获取页面跳转操作
            button = current_page.links.get(next_page)
            if not button:
                logger.warning(f"No link from {current_page} to {next_page}")
                continue
            
            # 执行跳转
            max_wait_timer = Timer(6).start()
            logger.info(f'Wait appear and operate {button} on {current_page}')
            
            while not max_wait_timer.reached():
                if timeout_timer.reached():
                    return False
                
                if isinstance(button, list):
                    # 支持多个按钮 (任一成功即可)
                    exec_operates = [self.appear_then_operate(btn, interval=0.8, skip_first_screenshot=False)
                                     for btn in button]
                    if exec_operates[0]:
                        break
                
                if self.appear_then_operate(button, interval=0.8, skip_first_screenshot=False):
                    break
            else:
                logger.warning(f'Failed recognize {button} on {current_page}')
                self.ui_get_current_page(skip_first_screenshot=False)
                if self.ui_current != current_page:
                    continue
            
            # 等待目标页面出现
            max_wait_timer.reset()
            while not max_wait_timer.reached():
                if timeout_timer.reached():
                    return False
                
                if self.ui_wait_until_appear(next_page, timeout=2.5, skip_first_screenshot=False):
                    logger.info(f'[{max_wait_timer.current():.1f}s]Page arrived {next_page}')
                    self.ui_current = next_page
                    break
            else:
                self.ui_get_current_page(skip_first_screenshot=False)
        
        return self.ui_current == path[-1]

    def run_additional(self, page, interval: float = None, skip_first_screenshot: bool = True):
        """
        执行页面附加操作 (弹窗关闭等)
        
        Args:
            page: Page 实例
            interval: 操作间隔
            skip_first_screenshot: 是否跳过首次截图
        """
        if not page.additional:
            return
        
        for btn in page.additional:
            # 支持条件触发: [条件元素, 操作元素]
            if isinstance(btn, list) and len(btn) == 2:
                condition, action = btn
                self.maybe_screenshot(skip_first_screenshot)
                if self.appear(condition):
                    if self.appear_then_operate(action, interval=interval, skip_first_screenshot=False):
                        logger.info(f'Page {page} additional conditional {condition} -> {action} executed')
                        skip_first_screenshot = False
            elif self.appear_then_operate(btn, interval=interval, skip_first_screenshot=skip_first_screenshot):
                logger.info(f'Page {page} additional {btn} clicked')
                skip_first_screenshot = False

    def appear_then_operate(self, target, interval: float = None, skip_first_screenshot: bool = True) -> bool:
        """
        出现目标后执行操作
        
        Args:
            target: 目标 (RuleList/RuleImage/RuleGif/RuleOcr/RuleClick)
            interval: 操作间隔
            skip_first_screenshot: 是否跳过首次截图
        
        Returns:
            bool: 是否成功操作
        """
        self.maybe_screenshot(skip_first_screenshot)
        operated = False
        
        if isinstance(target, RuleList):
            operated = self.list_appear_click(target, interval=interval)
        elif isinstance(target, (RuleImage, RuleGif)):
            operated = self.appear_then_click(target, interval=interval)
        elif isinstance(target, RuleOcr):
            operated = self.ocr_appear_click(target, interval=interval)
        elif isinstance(target, RuleClick):
            operated = self.click(target, interval=interval)
        
        return operated


if __name__ == '__main__':
    from module.config.config import Config
    from module.device.device import Device
    from tasks.GameUi.page import Page
    
    c = Config('config_name')
    d = Device(c)
    game = GameUi(config=c, device=d)
    print("UI Navigation System initialized")
    print(f"Registered pages: {[p.name for p in game.ui_pages]}")