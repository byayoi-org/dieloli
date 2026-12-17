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
        py_cmd.clr_cmd()
        if flow_handle.panel_stack:
            flow_handle.resume_panel()
            continue
        constant.panel_data[cache.now_panel_id]()
        flow_handle.panel_state.clear()
