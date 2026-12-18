from types import FunctionType
from Script.Core import game_type
from Script.Design import constant


URGE_THRESHOLD = 6
""" 尿意超过此值后开始憋尿 """


def add_buff_effect(buff_id: str, name: str):
    """注册持续效果的显示名称和结算函数"""
    def decorator(func: FunctionType):
        constant.buff_name_data[buff_id] = name
        constant.buff_effect_data[buff_id] = func
        return func

    return decorator


def sync_urinary_buff(character_data: game_type.Character, start_time: float):
    """按尿意更新憋尿效果，持续生效时保留尚未结算的时间"""
    if not hasattr(character_data, "buffs"):
        character_data.buffs = {}
    if not character_data.dead and round(character_data.status.get(29, 0), 8) > URGE_THRESHOLD:
        character_data.buffs.setdefault(constant.Buff.HOLDING_URINE, start_time)
    else:
        character_data.buffs.pop(constant.Buff.HOLDING_URINE, None)


def settle_buffs(
    character_data: game_type.Character,
    now_time: int,
    change_data: game_type.CharacterStatusChange,
):
    """分别结算每个持续效果自上次结算以来生效的分钟数"""
    if character_data.dead or not getattr(character_data, "buffs", None):
        return
    for buff_id in list(character_data.buffs):
        last_time = character_data.buffs.get(buff_id, now_time)
        if now_time <= last_time or buff_id not in constant.buff_effect_data:
            continue
        character_data.buffs[buff_id] = now_time
        minutes = (now_time - last_time) / 60
        constant.buff_effect_data[buff_id](character_data, minutes, change_data, now_time)
