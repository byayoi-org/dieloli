"""游戏线程在当前输入点重载代码，保留 Qt 窗口、面板和游戏进度。"""
import gc
import importlib
import io
import pickle
import queue
import runpy
import sys
import traceback
from importlib.machinery import PathFinder, SourceFileLoader
from pathlib import Path
from types import FunctionType
from Script import Config, Core, Design
from Script.Core import cache_control, game_path_config, game_type, get_text, io_init, main_frame
from Script.Design.constant import HotReload


cache: game_type.Cache = cache_control.cache
""" 游戏缓存数据 """
_: FunctionType = get_text._
""" 翻译api """
_root = Path(__file__).resolve().parents[2]
""" 游戏根目录 """
_versions: dict | None = None
""" 自动重载上次尝试读取的文件版本，关闭时为 None """
_previous_modules: dict | None = None
""" 新流程首次等待输入前保留旧模块，供回退使用 """
_redraw: bool = False
""" 文本暂停时已切换版本，当前操作结束后用新代码绘制下一页 """


class ReloadRequested(Exception):
    """退出旧面板和主循环，在游戏线程中切换版本"""


class RedrawRequested(ReloadRequested):
    """已在文本暂停处重载，只需释放上一次操作的调用栈"""


def init(auto_reload: bool):
    """
    初始化源码版热重载
    Keyword arguments:
    auto_reload -- 是否自动检查源码变化
    """
    global _versions
    if auto_reload and not getattr(sys, "frozen", False):
        _versions = _source_versions()


def _source_versions() -> dict:
    """监视游戏入口、除 Qt 渲染器外的全部游戏源码及运行配置"""
    renderer = Path(main_frame.__file__).resolve()
    paths = [
        _root / "game.py", Path(game_path_config.CONFIG_PATH), Path(Config.game_config.data_path),
        Path(Config.name_config.name_json_path), Path(Config.name_config.family_json_path),
        Path(Config.map_config.all_move_time_path), Path(Config.map_config.scene_path_edge_path),
    ]
    paths.extend((_root / "Script").rglob("*.py"))
    paths.extend(Path(get_text.po_data).rglob("*.po"))
    versions = {}
    for path in paths:
        if path == renderer:
            continue
        try:
            stat = path.stat()
            versions[path] = (stat.st_mtime_ns, stat.st_size)
        except OSError:
            continue
    return versions


def _wait_for_order():
    """等待输入时轮询文件，连续两次相同才处理，以免读到保存中的文件"""
    if _versions is None:
        return io_init.get_order()
    previous = None
    while True:
        try:
            return io_init.get_order(timeout=HotReload.CHECK_INTERVAL)
        except queue.Empty:
            current = _source_versions()
            if current != _versions and current == previous:
                return main_frame.window.reload_request
            previous = current


def read_order(wait_for_continue: bool = False) -> str:
    """
    在游戏线程处理重载请求，其他输入按原顺序交给面板
    Keyword arguments:
    wait_for_continue -- 当前是否在等待玩家继续未完成的操作
    Return arguments:
    str -- 玩家输入
    """
    global _redraw
    if _redraw and not wait_for_continue:
        _redraw = False
        raise RedrawRequested
    if _previous_modules is not None:
        _commit()
    while True:
        order = Core.hot_reload._wait_for_order()
        if order is not main_frame.window.reload_request:
            return order
        if Core.hot_reload._versions is not None:
            Core.hot_reload._versions = Core.hot_reload._source_versions()
        if not wait_for_continue:
            raise ReloadRequested
        # 事件和结算可能只执行了一半，不能离开调用栈或重复执行。
        Core.hot_reload.reload_game(continue_action=True)


class GameSourceLoader(SourceFileLoader):
    """直接编译源码，避免同一秒内等长修改误用旧的 pyc"""

    def exec_module(self, module):
        """模块只保存标准加载器，避免经由本加载器的类引用上个版本的整个缓存"""
        module.__loader__ = module.__spec__.loader = SourceFileLoader(self.name, self.path)
        super().exec_module(module)

    def get_code(self, fullname):
        """编译磁盘上的最新源码"""
        return self.source_to_code(self.get_data(self.path), self.path)


class GameModuleFinder:
    """重新导入期间只为游戏模块替换源码加载器"""

    def find_spec(self, fullname, path, target=None):
        """查找需要从源码加载的游戏模块"""
        if fullname.startswith("Script.") and fullname != main_frame.__name__:
            spec = PathFinder.find_spec(fullname, path)
            if spec and isinstance(spec.loader, SourceFileLoader):
                spec.loader = GameSourceLoader(fullname, spec.origin)
            return spec


class ProgressPickler(pickle.Pickler):
    """沿用存档序列化方式，让已有游戏对象先取得新版构造函数的默认字段"""

    live_objects: list | None = None
    """ 暂停中的操作仍持有的游戏数据对象 """

    def reducer_override(self, obj):
        """新对象使用新版类型，之后再覆盖已有字段，保留对象之间的引用关系"""
        if type(obj).__module__ != game_type.__name__:
            return NotImplemented
        args = ()
        if isinstance(obj, game_type.InteractionSession):
            args = (obj.initiator, [], obj.type)
        if self.live_objects is not None:
            self.live_objects.append((obj, args))
        return type(obj), args, vars(obj)


def _save_progress(live_objects: list | None = None):
    """在内存中暂存局内数据及后台任务进度，不读写玩家存档"""
    # 地图布局和场景描述由新配置生成，只移交局内的角色位置和互动。
    progress = vars(cache).copy()
    del progress["map_data"]
    scenes = progress.pop("scene_data")
    occupants = {}
    for path, scene in scenes.items():
        social_fields = getattr(scene, "social_fields", {})
        if scene.character_list or social_fields:
            occupants[path] = (scene.character_list, social_fields)
    stream = io.BytesIO()
    data = (
        progress, occupants, cache_control.achieve, Design.course.teacher_data, Design.course.teacher_course_data,
        Design.ai_api.now_ai_score, Design.ai_api.add_score, Design.ai_run.action_sequence,
    )
    pickler = ProgressPickler(stream, protocol=pickle.HIGHEST_PROTOCOL)
    pickler.live_objects = live_objects
    panels = (Core.flow_handle.panel_stack, Core.flow_handle.panel_state)
    if live_objects is not None:
        # 仅遍历进度，收集暂停的调用栈仍引用的对象。子面板入口单独切换到新版。
        pickler.dump(data)
        return data, pickle.dumps(panels, protocol=pickle.HIGHEST_PROTOCOL)
    pickler.dump((data, panels))
    return None, stream.getvalue()


def _restore_progress(progress):
    """将进度恢复到已完成配置初始化的新版缓存中"""
    # 字体及字号由 Qt 按实际屏幕尺寸计算，配置文件中的字号可能为 0。
    old_config = main_frame.normal_config.config_normal
    Config.normal_config.config_normal.font = old_config.font
    Config.normal_config.config_normal.font_size = old_config.font_size
    Config.normal_config.config_normal.order_font_size = old_config.order_font_size
    data, serialized = progress
    if data is None:
        data, panels = pickle.loads(serialized)
    else:
        panels = pickle.loads(serialized)
    Core.flow_handle.panel_stack, Core.flow_handle.panel_state = panels
    (
        saved_cache, occupants, achieve, Design.course.teacher_data, Design.course.teacher_course_data,
        Design.ai_api.now_ai_score, Design.ai_api.add_score, Design.ai_run.action_sequence,
    ) = data
    cache.__dict__.update(saved_cache)
    for path, (characters, social_fields) in occupants.items():
        scene = cache.scene_data[path]
        scene.character_list = characters
        scene.social_fields = social_fields
    cache_control.achieve.__dict__.update(achieve.__dict__)
    if not callable(Design.constant.panel_data.get(cache.now_panel_id)):
        raise ValueError(_("无法重新进入当前面板 {panel_id}").format(panel_id=cache.now_panel_id))


def _detach_modules() -> dict:
    """只保留 Qt 渲染器和没有代码的命名空间包，清除父包上的旧引用"""
    modules = {
        name: module for name, module in sys.modules.copy().items()
        if name.startswith("Script.") and module is not main_frame and getattr(module, "__file__", None)
    }
    for name, module in modules.items():
        del sys.modules[name]
        parent, child = name.rsplit(".", 1)
        # 包初始化失败时 Python 可能已移除父包，子模块仍在。
        owner = sys.modules.get(parent)
        if parent not in modules and getattr(owner, child, None) is module:
            delattr(owner, child)
    return modules


def reload_game(continue_action: bool = False):
    """
    重新执行游戏入口，面板重绘成功或暂停中的操作就绪后再切换后台任务
    Keyword arguments:
    continue_action -- 是否保留文本暂停处尚未完成的操作
    """
    global _previous_modules
    io_init.put_queue({"reload_status": _("正在重载游戏代码…")})
    try:
        Core.game_init.stop_workers()
        live_objects = [] if continue_action else None
        progress = _save_progress(live_objects)
        previous_routes = Config.map_config.route_cache
        _previous_modules = _detach_modules()
        importlib.invalidate_caches()
        finder = GameModuleFinder()
        sys.meta_path.insert(0, finder)
        try:
            runpy.run_path(
                str(_root / "game.py"),
                init_globals={"previous_routes": previous_routes},
                run_name="__hot_reload__",
            )
            Core.hot_reload._restore_progress(progress)
        finally:
            sys.meta_path.remove(finder)
        # 暂存新面板的输出，绘制出错时不把半个面板送给窗口。
        Core.io_init._send_queue = queue.Queue()
        # 加载期间再次保存的文件应在下一次等待输入时被检测到。
        if _versions is not None and Core.hot_reload._versions is not None:
            Core.hot_reload._versions = _versions
        Core.hot_reload._previous_modules = _previous_modules
        _previous_modules = None
    except Exception as error:
        if not rollback(error):
            Core.game_init.start_workers()
            _report_error(error)
        return
    if continue_action:
        try:
            Core.hot_reload._continue_action(live_objects)
        except Exception as error:
            if not Core.hot_reload.rollback(error):
                raise


def _continue_action(live_objects: list):
    """保留文本暂停处的局部引用，后续函数调用切换到新版游戏代码"""
    global _redraw
    changed = []
    try:
        for obj, args in live_objects:
            old_type = type(obj)
            new_type = getattr(game_type, old_type.__name__)
            defaults = vars(new_type(*args))
            missing = defaults.keys() - vars(obj).keys()
            obj.__class__ = new_type
            changed.append((obj, old_type, missing))
            for name in missing:
                setattr(obj, name, defaults[name])
        Core.flow_handle.wait_switch = True
        _commit()
    except Exception:
        for obj, old_type, missing in changed:
            obj.__class__ = old_type
            for name in missing:
                vars(obj).pop(name, None)
        raise
    _redraw = True
    # 目前正在执行的帧仍使用旧模块的全局字典，保留其局部变量和返回位置。
    for frame, _ in traceback.walk_stack(None):
        name = frame.f_globals.get("__name__", "")
        if name.startswith("Script.") and name in sys.modules:
            frame.f_globals.update(vars(sys.modules[name]))


def _commit():
    """新流程已到达输入点，切换窗口使用的缓存、快捷键和消息队列"""
    global _previous_modules
    try:
        Core.game_init.start_workers()
    except Exception:
        Core.game_init.stop_workers()
        raise
    main_frame.cache_control = cache_control
    main_frame.game_type = game_type
    main_frame.cache = cache
    main_frame.normal_config = Config.normal_config
    main_frame.game_config = Config.game_config
    main_frame.HotReload = HotReload
    messages = io_init._send_queue
    io_init._send_queue = main_frame.window.main_queue
    while not messages.empty():
        io_init.put_queue(messages.get_nowait())
    io_init.put_queue({"reload_status": _("游戏代码已重载"), "reload_shortcut": HotReload.SHORTCUT})
    _previous_modules = None
    # 游戏模块和注册函数之间互相引用，及时释放上一版的大型地图和角色数据。
    gc.collect()


def _report_error(error: Exception):
    """终端输出堆栈，在输入框旁显示错误摘要"""
    traceback.print_exception(error, chain=False)
    message = _("热重载失败，已恢复原代码。{error}").format(error=str(error).split("\n")[0])
    io_init.put_queue({"reload_status": message})


def rollback(error: Exception) -> bool:
    """
    导入或首次绘制失败时恢复旧模块和旧流程
    Keyword arguments:
    error -- 导入或绘制时发生的错误
    Return arguments:
    bool -- 是否已回退到旧版本
    """
    global _previous_modules
    if _previous_modules is None:
        return False
    _detach_modules()
    sys.modules.update(_previous_modules)
    for name, module in _previous_modules.items():
        parent, child = name.rsplit(".", 1)
        if parent not in _previous_modules:
            setattr(sys.modules[parent], child, module)
    _previous_modules = None
    Core.get_text.translation.install()
    Core.game_init.start_workers()
    Core.hot_reload._report_error(error)
    return True
