#!/usr/bin/python3
# -*- coding: UTF-8 -*-
import os
import sys
import Script.Config.normal_config
from Script import Config, Core


Config.normal_config.init_normal_config()


if __name__ in ("__main__", "__hot_reload__"):
    if getattr(sys, 'frozen', False):
        os.chdir(os.path.dirname(sys.executable))
    else:
        os.chdir(os.path.dirname(os.path.abspath(__file__)))

    # 只在入口持有包引用，重载后由包指向新的代码和运行数据。
    import Script.Core.game_type
    import Script.Core.cache_control

    Core.cache_control.cache = Core.game_type.Cache()

    import Script.Core.get_text

    Core.get_text.rebuild_mo()
    Core.get_text.init_translation()

    import Script.Config.game_config
    import Script.Config.name_config

    Config.game_config.init()
    Config.name_config.init_name_data()

    import Script.Config.map_config

    Config.map_config.init_map_data(globals().get("previous_routes"))

    import Script.Design.start_flow
    import Script.Design.instruct
    import Script.Design.handle_achieve
    import Script.Design.achieve
    import Script.Design.adv
    import Script.Design.ai_api
    import Script.Core.game_init
    import Script.Core.hot_reload
    import Script.Core.save_handle
    import Script.Premise
    import Script.Settle
    import Script.StateMachine
    import Script.UI.Flow

    Core.hot_reload.init(auto_reload="--hot-reload" in sys.argv)
    if __name__ == "__main__":
        Script.Design.handle_achieve.load_achieve()
        Core.game_init.start_workers()
        Core.main_frame.run()
