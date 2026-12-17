# -*- coding: UTF-8 -*-
from Script.Core import py_cmd, cache_control, game_type, flow_handle
from Script.Design import constant


cache: game_type.Cache = cache_control.cache
""" 游戏缓存数据 """


def start_frame():
    """
    游戏主流程
    """
    while True:
        # 角色创建入口会重置缓存，创建完毕后才能重新进入面板。
        flow_handle.panel_allows_reload = cache.now_panel_id != constant.Panel.CREATOR_CHARACTER
        py_cmd.clr_cmd()
        constant.panel_data[cache.now_panel_id]()
