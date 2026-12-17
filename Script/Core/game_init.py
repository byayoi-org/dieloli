# -*- coding: UTF-8 -*-
import os
import traceback
from Script.Core import flow_handle, io_init, hot_reload, cache_control
from Script.Config import normal_config
from Script.Design import ai_api, ai_run, handle_instruct, start_flow

# 字符串定义###########################################################
NO_EVENT_FUNC = "no_event_func"

# 系统函数#############################################################
# 初始化函数
_main_flow = None
error_path = os.path.join("error.log")


def init(main_flow: object):
    """
    游戏流程初始化
    Keyword argument:
    main_flow -- 游戏主流程
    """
    io_init.clear_screen()
    flow_handle.cmd_clear()
    # 设置背景颜色
    io_init.set_background(normal_config.config_normal.background)
    # 初始化字体
    io_init.init_style()
    # 初始化地图数据
    global _main_flow
    _main_flow = main_flow

    _have_run = False

    def run_main_flow():
        nonlocal _have_run
        while True:
            if not _have_run:
                main_flow()
                _have_run = True
            askfor_order()
            flow_handle.call_default_flow()
            if flow_handle.exit_flag:
                break

    run_main_flow()


def start_workers():
    """启用当前版本的输入、指令处理、AI 服务和看海模式"""
    io_init.bind_input()
    handle_instruct.start_worker()
    ai_api.start_server()
    if cache_control.cache.observe_switch:
        ai_run.start_observing()


def stop_workers():
    """停止后台任务，避免旧代码继续处理指令"""
    ai_run.stop_observing()
    ai_api.stop_server()
    handle_instruct.stop_worker()


def run():
    """执行当前版本的主流程，切换代码前先退出旧面板和主循环"""
    try:
        init(start_flow.start_frame)
    except hot_reload.ReloadRequested as request:
        flow_handle.save_panel_pages()
        if not isinstance(request, hot_reload.RedrawRequested):
            hot_reload.reload_game()
    except Exception as error:
        if not hot_reload.rollback(error):
            with open(error_path, "a") as error_file:
                traceback.print_exc(file=error_file)
            os._exit(0)


def console_log(string: str):
    """
    向后台打印日志
    Keyword arguments:
    string -- 游戏日志信息
    """
    print("game log:")
    print(string + "\n")


# 请求输入命令
askfor_order = flow_handle.order_deal

# 请求输入一个字符串
askfor_str = flow_handle.askfor_str

# 请求输入一个数字
askfor_int = flow_handle.askfor_int
askfor_list = flow_handle.askfor_list
askfor_all = flow_handle.askfor_all

# 设置尾命令处理函数
set_deal_cmd_func = flow_handle.set_tail_deal_cmd_func

# 设置尾命令处理函数装饰器
set_deal_cmd_func_deco = flow_handle.deco_set_tail_deal_cmd_func
