from types import FunctionType
from Script.Config import game_config
from Script.Core import cache_control
from Script.Design import constant


def get_state_machine(state_machine_id: str, character_id: int) -> FunctionType | None:
    """按执行者的物种查找状态机，未注册时不借用其他物种的处理函数"""
    species = cache_control.cache.character_data[character_id].species
    return constant.handle_state_machine_data.get(species, {}).get(state_machine_id)


def handle_state_machine(state_machine_id: str, character_id: int) -> bool:
    """执行角色所属物种的状态机，返回是否已调用处理函数"""
    handler = get_state_machine(state_machine_id, character_id)
    if handler is None:
        return False
    handler(character_id)
    return True


def add_state_machine(state_machine_id: str):
    """
    添加角色状态机函数
    Keyword arguments:
    state_machine_id -- 状态机id
    """

    def decorator(func: FunctionType):
        species = game_config.config_state_machine_species.get(state_machine_id, constant.Species.HUMAN)
        constant.handle_state_machine_data.setdefault(species, {})[state_machine_id] = func
        return func

    return decorator
