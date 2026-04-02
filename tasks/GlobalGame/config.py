# This Python file uses the following encoding: utf-8
"""
Global Game Configuration
全局游戏配置 - 需适配具体游戏
"""
from enum import Enum
from pydantic import BaseModel, Field

from tasks.GlobalGame.config_emergency import Emergency


class Transport(str, Enum):
    """MQTT 传输协议"""
    TCP = 'TCP'
    SSL_TLS = 'SSL/TLS'


class TeamFlow(BaseModel):
    """组队流程配置"""
    enable: bool = Field(default=False, description='enable_help')
    broker: str = Field(default='', description='broker_help')
    port: int = Field(default=8883, description='port_help')
    transport: Transport = Field(default=Transport.TCP, description='transport_help')
    ca: str = Field(default='', description='ca_help')
    username: str = Field(default='', description='username_help')
    password: str = Field(default='', description='password_help')


class GlobalGame(BaseModel):
    """全局游戏配置"""
    emergency: Emergency = Field(default_factory=Emergency)
    costume_config: dict = Field(default_factory=dict, description='costume_config_help')
    team_flow: TeamFlow = Field(default_factory=TeamFlow)
