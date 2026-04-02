# This Python file uses the following encoding: utf-8
"""
Emergency Configuration
突发事件配置模板 - 需适配具体游戏
"""
from datetime import datetime, time
from enum import Enum
from pydantic import BaseModel, Field


class FriendInvitation(str, Enum):
    """
    好友邀请处理方式
    """
    ACCEPT = 'accept'           # 接受所有邀请
    REJECT = 'reject'           # 拒绝所有邀请
    IGNORE = 'ignore'           # 忽略
    ONLY_JADE = 'only_jade'    # 仅接受特定邀请 (示例)
    JADE_AND_FOOD = 'jade_and_food'  # 接受特定类型 (示例)


class WhenNetworkAbnormal(str, Enum):
    """网络异常处理"""
    RESTART = 'restart'        # 重启游戏
    WAIT_10S = 'wait_10s'      # 等待 10 秒


class WhenNetworkError(str, Enum):
    """网络错误处理"""
    RESTART = 'restart'         # 重启游戏


class Emergency(BaseModel):
    """突发事件配置"""
    friend_invitation: FriendInvitation = Field(
        default=FriendInvitation.ACCEPT,
        description='friend_invitation_help'
    )
    when_network_abnormal: WhenNetworkAbnormal = Field(
        default=WhenNetworkAbnormal.WAIT_10S,
        description='when_network_abnormal_help'
    )
    when_network_error: WhenNetworkError = Field(
        default=WhenNetworkError.RESTART,
        description='when_network_error_help'
    )
    home_client_clear: bool = Field(
        default=True,
        description='home_client_clear_help'
    )
