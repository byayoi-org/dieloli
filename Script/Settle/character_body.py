from types import FunctionType
from Script.Design import buff, settle_behavior, constant
from Script.Core import cache_control, game_type, get_text


cache: game_type.Cache = cache_control.cache
_: FunctionType = get_text._
""" 翻译api """


@buff.add_buff_effect(constant.Buff.HOLDING_URINE, _("憋尿"))
def handle_holding_urine(
    character_data: game_type.Character,
    minutes: float,
    change_data: game_type.CharacterStatusChange,
    now_time: int,
):
    """只计算清醒时憋尿的痛苦，睡眠期间计时已推进，醒来不补算"""
    if character_data.state in constant.CharacterStatus.SLEEP_STATES:
        return
    pain = character_data.status[29] * minutes / 60
    character_data.status[9] = character_data.status.get(9, 0) + pain
    change_data.status[9] = change_data.status.get(9, 0) + pain


@settle_behavior.add_settle_behavior_effect(constant.BehaviorEffect.CLEAR_URINARY_URGE)
def handle_clear_urinary_urge(
    character_id: int,
    add_time: int,
    change_data: game_type.CharacterStatusChange,
    now_time: int,
):
    """撒尿或失禁结束后清空尿意并移除憋尿效果"""
    character_data: game_type.Character = cache.character_data[character_id]
    if character_data.dead or (
        add_time <= 0 and character_data.state != constant.CharacterStatus.STATUS_INCONTINENCE
    ):
        return
    urge = character_data.status.get(29, 0)
    character_data.status[29] = 0
    buff.sync_urinary_buff(character_data, now_time)
    change_data.status[29] = change_data.status.get(29, 0) - urge


@settle_behavior.add_settle_behavior_effect(constant.BehaviorEffect.INCONTINENCE_PENALTY)
def handle_incontinence_penalty(
    character_id: int,
    add_time: int,
    change_data: game_type.CharacterStatusChange,
    now_time: int,
):
    """清醒后发现失禁时按次增加羞耻和痛苦，不受之前行动时长影响"""
    character_data: game_type.Character = cache.character_data[character_id]
    if character_data.dead or character_data.state in constant.CharacterStatus.SLEEP_STATES:
        return
    for status_id in (13, 9):
        character_data.status[status_id] = character_data.status.get(status_id, 0) + 50
        change_data.status[status_id] = change_data.status.get(status_id, 0) + 50


@settle_behavior.add_settle_behavior_effect(constant.BehaviorEffect.ADD_SMALL_HIT_POINT)
def handle_add_small_hit_point(
    character_id: int,
    add_time: int,
    change_data: game_type.CharacterStatusChange,
    now_time: int,
):
    """
    增加少量健康
    Keyword arguments:
    character_id -- 角色id
    add_time -- 结算时间
    change_data -- 状态变更信息记录对象
    now_time -- 结算的时间戳
    """
    if not add_time:
        return
    character_data: game_type.Character = cache.character_data[character_id]
    if character_data.dead:
        return
    add_hit_point = add_time * 10
    character_data.hit_point += add_hit_point
    if character_data.hit_point > character_data.hit_point_max:
        add_hit_point -= character_data.hit_point - character_data.hit_point_max
        character_data.hit_point = character_data.hit_point_max
    change_data.hit_point += add_hit_point


@settle_behavior.add_settle_behavior_effect(constant.BehaviorEffect.ADD_MEDIUM_HIT_POINT)
def handle_add_medium_hit_point(
    character_id: int,
    add_time: int,
    change_data: game_type.CharacterStatusChange,
    now_time: int,
):
    """
    增加中量健康
    Keyword arguments:
    character_id -- 角色id
    add_time -- 结算时间
    change_data -- 状态变更信息记录对象
    now_time -- 结算的时间戳
    """
    if not add_time:
        return
    character_data: game_type.Character = cache.character_data[character_id]
    if character_data.dead:
        return
    add_hit_point = add_time * 50
    character_data.hit_point += add_hit_point
    if character_data.hit_point > character_data.hit_point_max:
        add_hit_point -= character_data.hit_point - character_data.hit_point_max
        character_data.hit_point = character_data.hit_point_max
    change_data.hit_point += add_hit_point


@settle_behavior.add_settle_behavior_effect(constant.BehaviorEffect.ADD_LARGE_HIT_POINT)
def handle_add_large_hit_point(
    character_id: int,
    add_time: int,
    change_data: game_type.CharacterStatusChange,
    now_time: int,
):
    """
    增加大量健康
    Keyword arguments:
    character_id -- 角色id
    add_time -- 结算时间
    change_data -- 状态变更信息记录对象
    now_time -- 结算的时间戳
    """
    if not add_time:
        return
    character_data: game_type.Character = cache.character_data[character_id]
    if character_data.dead:
        return
    add_hit_point = add_time * 100
    character_data.hit_point += add_hit_point
    if character_data.hit_point > character_data.hit_point_max:
        add_hit_point -= character_data.hit_point - character_data.hit_point_max
        character_data.hit_point = character_data.hit_point_max
    change_data.hit_point += add_hit_point


@settle_behavior.add_settle_behavior_effect(constant.BehaviorEffect.SUB_SMALL_HIT_POINT)
def handle_sub_small_hit_point(
    character_id: int,
    add_time: int,
    change_data: game_type.CharacterStatusChange,
    now_time: int,
):
    """
    减少少量健康
    Keyword arguments:
    character_id -- 角色id
    add_time -- 结算时间
    change_data -- 状态变更信息记录对象
    now_time -- 结算的时间戳
    """
    if not add_time:
        return
    character_data: game_type.Character = cache.character_data[character_id]
    if character_data.dead:
        return
    sub_hit_point = add_time * 10
    if character_data.hit_point >= sub_hit_point:
        character_data.hit_point -= sub_hit_point
        change_data.hit_point -= sub_hit_point
    else:
        change_data.hit_point -= character_data.hit_point
        character_data.hit_point = 0


@settle_behavior.add_settle_behavior_effect(constant.BehaviorEffect.SUB_MEDIUM_HIT_POINT)
def handle_sub_medium_hit_point(
    character_id: int,
    add_time: int,
    change_data: game_type.CharacterStatusChange,
    now_time: int,
):
    """
    减少中量健康
    Keyword arguments:
    character_id -- 角色id
    add_time -- 结算时间
    change_data -- 状态变更信息记录对象
    now_time -- 结算的时间戳
    """
    if not add_time:
        return
    character_data: game_type.Character = cache.character_data[character_id]
    if character_data.dead:
        return
    sub_hit_point = add_time * 50
    if character_data.hit_point >= sub_hit_point:
        character_data.hit_point -= sub_hit_point
        change_data.hit_point -= sub_hit_point
    else:
        change_data.hit_point -= character_data.hit_point
        character_data.hit_point = 0


@settle_behavior.add_settle_behavior_effect(constant.BehaviorEffect.SUB_LARGE_HIT_POINT)
def handle_sub_large_hit_point(
    character_id: int,
    add_time: int,
    change_data: game_type.CharacterStatusChange,
    now_time: int,
):
    """
    减少大量健康
    Keyword arguments:
    character_id -- 角色id
    add_time -- 结算时间
    change_data -- 状态变更信息记录对象
    now_time -- 结算的时间戳
    """
    if not add_time:
        return
    character_data: game_type.Character = cache.character_data[character_id]
    if character_data.dead:
        return
    sub_hit_point = add_time * 100
    if character_data.hit_point >= sub_hit_point:
        character_data.hit_point -= sub_hit_point
        change_data.hit_point -= sub_hit_point
    else:
        change_data.hit_point -= character_data.hit_point
        character_data.hit_point = 0


@settle_behavior.add_settle_behavior_effect(constant.BehaviorEffect.ADD_SMALL_MANA_POINT)
def handle_add_small_mana_point(
    character_id: int,
    add_time: int,
    change_data: game_type.CharacterStatusChange,
    now_time: int,
):
    """
    增加少量体力
    Keyword arguments:
    character_id -- 角色id
    add_time -- 结算时间
    change_data -- 状态变更信息记录对象
    now_time -- 结算的时间戳
    """
    if not add_time:
        return
    character_data: game_type.Character = cache.character_data[character_id]
    if character_data.dead:
        return
    add_mana_point = add_time * 10
    character_data.mana_point += add_mana_point
    if character_data.mana_point > character_data.mana_point_max:
        add_mana_point -= character_data.mana_point - character_data.mana_point_max
        character_data.mana_point = character_data.mana_point_max
    change_data.mana_point += add_mana_point


@settle_behavior.add_settle_behavior_effect(constant.BehaviorEffect.ADD_MEDIUM_MANA_POINT)
def handle_add_medium_mana_point(
    character_id: int,
    add_time: int,
    change_data: game_type.CharacterStatusChange,
    now_time: int,
):
    """
    增加中量体力
    Keyword arguments:
    character_id -- 角色id
    add_time -- 结算时间
    change_data -- 状态变更信息记录对象
    now_time -- 结算的时间戳
    """
    if not add_time:
        return
    character_data: game_type.Character = cache.character_data[character_id]
    if character_data.dead:
        return
    add_mana_point = add_time * 50
    character_data.mana_point += add_mana_point
    if character_data.mana_point > character_data.mana_point_max:
        add_mana_point -= character_data.mana_point - character_data.mana_point_max
        character_data.mana_point = character_data.mana_point_max
    change_data.mana_point += add_mana_point



@settle_behavior.add_settle_behavior_effect(constant.BehaviorEffect.ADD_LARGE_MANA_POINT)
def handle_add_large_mana_point(
    character_id: int,
    add_time: int,
    change_data: game_type.CharacterStatusChange,
    now_time: int,
):
    """
    增加大量体力
    Keyword arguments:
    character_id -- 角色id
    add_time -- 结算时间
    change_data -- 状态变更信息记录对象
    now_time -- 结算的时间戳
    """
    if not add_time:
        return
    character_data: game_type.Character = cache.character_data[character_id]
    if character_data.dead:
        return
    add_mana_point = add_time * 100
    character_data.mana_point += add_mana_point
    if character_data.mana_point > character_data.mana_point_max:
        add_mana_point -= character_data.mana_point - character_data.mana_point_max
        character_data.mana_point = character_data.mana_point_max
    change_data.mana_point += add_mana_point



@settle_behavior.add_settle_behavior_effect(constant.BehaviorEffect.SUB_SMALL_MANA_POINT)
def handle_sub_small_mana_point(
    character_id: int,
    add_time: int,
    change_data: game_type.CharacterStatusChange,
    now_time: int,
):
    """
    减少少量体力
    Keyword arguments:
    character_id -- 角色id
    add_time -- 结算时间
    change_data -- 状态变更信息记录对象
    now_time -- 结算的时间戳
    """
    if not add_time:
        return
    character_data: game_type.Character = cache.character_data[character_id]
    if character_data.dead:
        return
    sub_mana_point = add_time * 10
    if character_data.mana_point >= sub_mana_point:
        character_data.mana_point -= sub_mana_point
        change_data.mana_point -= sub_mana_point
    else:
        change_data.mana_point -= character_data.mana_point
        sub_mana_point -= character_data.mana_point
        character_data.mana_point = 0
        sub_hit_point = sub_mana_point / 15
        if sub_hit_point > character_data.hit_point:
            sub_hit_point = character_data.hit_point
        character_data.hit_point -= sub_hit_point
        change_data.hit_point -= sub_hit_point
    character_data.day_use_mana_point += sub_mana_point


@settle_behavior.add_settle_behavior_effect(constant.BehaviorEffect.SUB_MEDIUM_MANA_POINT)
def handle_sub_medium_mana_point(
    character_id: int,
    add_time: int,
    change_data: game_type.CharacterStatusChange,
    now_time: int,
):
    """
    减少中量体力
    Keyword arguments:
    character_id -- 角色id
    add_time -- 结算时间
    change_data -- 状态变更信息记录对象
    now_time -- 结算的时间戳
    """
    if not add_time:
        return
    character_data: game_type.Character = cache.character_data[character_id]
    if character_data.dead:
        return
    sub_mana_point = add_time * 50
    if character_data.mana_point >= sub_mana_point:
        character_data.mana_point -= sub_mana_point
        change_data.mana_point -= sub_mana_point
    else:
        change_data.mana_point -= character_data.mana_point
        sub_mana_point -= character_data.mana_point
        character_data.mana_point = 0
        sub_hit_point = sub_mana_point / 15
        if sub_hit_point > character_data.hit_point:
            sub_hit_point = character_data.hit_point
        character_data.hit_point -= sub_hit_point
        change_data.hit_point -= sub_hit_point
    character_data.day_use_mana_point += sub_mana_point


@settle_behavior.add_settle_behavior_effect(constant.BehaviorEffect.SUB_LARGE_MANA_POINT)
def handle_sub_large_mana_point(
    character_id: int,
    add_time: int,
    change_data: game_type.CharacterStatusChange,
    now_time: int,
):
    """
    减少大量体力
    Keyword arguments:
    character_id -- 角色id
    add_time -- 结算时间
    change_data -- 状态变更信息记录对象
    now_time -- 结算的时间戳
    """
    if not add_time:
        return
    character_data: game_type.Character = cache.character_data[character_id]
    if character_data.dead:
        return
    sub_mana_point = add_time * 100
    if character_data.mana_point >= sub_mana_point:
        character_data.mana_point -= sub_mana_point
        change_data.mana_point -= sub_mana_point
    else:
        change_data.mana_point -= character_data.mana_point
        sub_mana_point -= character_data.mana_point
        character_data.mana_point = 0
        sub_hit_point = sub_mana_point / 15
        if sub_hit_point > character_data.hit_point:
            sub_hit_point = character_data.hit_point
        character_data.hit_point -= sub_hit_point
        change_data.hit_point -= sub_hit_point
    character_data.day_use_mana_point += sub_mana_point


@settle_behavior.add_settle_behavior_effect(constant.BehaviorEffect.ADD_SMALL_ACHE)
def handle_add_small_ache(character_id: int, add_time: int, change_data: game_type.CharacterStatusChange, now_time: int):
    """
    角色增加少量疼痛
    Keyword arguments:
    character_id -- 角色id
    add_time -- 结算时间
    change_data -- 状态变更信息记录对象
    now_time -- 结算的时间戳
    """
    if not add_time:
        return
    character_data: game_type.Character = cache.character_data[character_id]
    if character_data.dead:
        return
    character_data.status.setdefault(23,0)
    now_value = character_data.status[23]
    now_add_value = (1 + now_value / 100) * add_time
    character_data.status[23] += now_add_value
    change_data.status.setdefault(23,0)
    change_data.status[23] += now_add_value


@settle_behavior.add_settle_behavior_effect(constant.BehaviorEffect.ADD_MEDIUM_ACHE)
def handle_add_medium_ache(character_id: int, add_time: int, change_data: game_type.CharacterStatusChange, now_time: int):
    """
    角色增加中量疼痛
    Keyword arguments:
    character_id -- 角色id
    add_time -- 结算时间
    change_data -- 状态变更信息记录对象
    now_time -- 结算的时间戳
    """
    if not add_time:
        return
    character_data: game_type.Character = cache.character_data[character_id]
    if character_data.dead:
        return
    character_data.status.setdefault(23,0)
    now_value = character_data.status[23]
    now_add_value = (1 + now_value / 50) * add_time
    character_data.status[23] += now_add_value
    change_data.status.setdefault(23,0)
    change_data.status[23] += now_add_value


@settle_behavior.add_settle_behavior_effect(constant.BehaviorEffect.ADD_LARGE_ACHE)
def handle_add_large_ache(character_id: int, add_time: int, change_data: game_type.CharacterStatusChange, now_time: int):
    """
    角色增加大量疼痛
    Keyword arguments:
    character_id -- 角色id
    add_time -- 结算时间
    change_data -- 状态变更信息记录对象
    now_time -- 结算的时间戳
    """
    if not add_time:
        return
    character_data: game_type.Character = cache.character_data[character_id]
    if character_data.dead:
        return
    character_data.status.setdefault(23,0)
    now_value = character_data.status[23]
    now_add_value = (1 + now_value / 50) * add_time
    character_data.status[23] += now_add_value
    change_data.status.setdefault(23,0)
    change_data.status[23] += now_add_value


@settle_behavior.add_settle_behavior_effect(constant.BehaviorEffect.SUB_SMALL_ACHE)
def handle_sub_small_ache(character_id: int, add_time: int, change_data: game_type.CharacterStatusChange, now_time: int):
    """
    角色减少少量疼痛
    Keyword arguments:
    character_id -- 角色id
    add_time -- 结算时间
    change_data -- 状态变更信息记录对象
    now_time -- 结算的时间戳
    """
    if not add_time:
        return
    character_data: game_type.Character = cache.character_data[character_id]
    if character_data.dead:
        return
    character_data.status.setdefault(23,0)
    if not character_data.status[23]:
        return
    now_value = character_data.status[23]
    now_sub_value = (1 + now_value / 100) * add_time
    character_data.status[23] -= now_sub_value
    character_data.status[23] = max(character_data.status[23],0)
    change_data.status.setdefault(23,0)
    change_data.status[23] -= now_sub_value


@settle_behavior.add_settle_behavior_effect(constant.BehaviorEffect.SUB_MEDIUM_ACHE)
def handle_sub_medium_ache(character_id: int, add_time: int, change_data: game_type.CharacterStatusChange, now_time: int):
    """
    角色减少中量疼痛
    Keyword arguments:
    character_id -- 角色id
    add_time -- 结算时间
    change_data -- 状态变更信息记录对象
    now_time -- 结算的时间戳
    """
    if not add_time:
        return
    character_data: game_type.Character = cache.character_data[character_id]
    if character_data.dead:
        return
    character_data.status.setdefault(23,0)
    if not character_data.status[23]:
        return
    now_value = character_data.status[23]
    now_sub_value = (1 + now_value / 50) * add_time
    character_data.status[23] -= now_sub_value
    character_data.status[23] = max(character_data.status[23],0)
    change_data.status.setdefault(23,0)
    change_data.status[23] -= now_sub_value


@settle_behavior.add_settle_behavior_effect(constant.BehaviorEffect.SUB_LARGE_ACHE)
def handle_sub_large_ache(character_id: int, add_time: int, change_data: game_type.CharacterStatusChange, now_time: int):
    """
    角色减少大量疼痛
    Keyword arguments:
    character_id -- 角色id
    add_time -- 结算时间
    change_data -- 状态变更信息记录对象
    now_time -- 结算的时间戳
    """
    if not add_time:
        return
    character_data: game_type.Character = cache.character_data[character_id]
    if character_data.dead:
        return
    character_data.status.setdefault(23,0)
    if not character_data.status[23]:
        return
    now_value = character_data.status[23]
    now_sub_value = (1 + now_value / 50) * add_time
    character_data.status[23] -= now_sub_value
    character_data.status[23] = max(character_data.status[23],0)
    change_data.status.setdefault(23,0)
    change_data.status[23] -= now_sub_value


@settle_behavior.add_settle_behavior_effect(constant.BehaviorEffect.ADD_SMALL_VERTIGO)
def handle_add_small_vertigo(character_id: int, add_time: int, change_data: game_type.CharacterStatusChange, now_time: int):
    """
    角色增加少量眩晕
    Keyword arguments:
    character_id -- 角色id
    add_time -- 结算时间
    change_data -- 状态变更信息记录对象
    now_time -- 结算的时间戳
    """
    if not add_time:
        return
    character_data: game_type.Character = cache.character_data[character_id]
    if character_data.dead:
        return
    character_data.status.setdefault(24,0)
    now_value = character_data.status[24]
    now_add_value = (1 + now_value / 100) * add_time
    character_data.status[24] += now_add_value
    change_data.status.setdefault(24,0)
    change_data.status[24] += now_add_value


@settle_behavior.add_settle_behavior_effect(constant.BehaviorEffect.ADD_MEDIUM_VERTIGO)
def handle_add_medium_vertigo(character_id: int, add_time: int, change_data: game_type.CharacterStatusChange, now_time: int):
    """
    角色增加中量眩晕
    Keyword arguments:
    character_id -- 角色id
    add_time -- 结算时间
    change_data -- 状态变更信息记录对象
    now_time -- 结算的时间戳
    """
    if not add_time:
        return
    character_data: game_type.Character = cache.character_data[character_id]
    if character_data.dead:
        return
    character_data.status.setdefault(24,0)
    now_value = character_data.status[24]
    now_add_value = (1 + now_value / 50) * add_time
    character_data.status[24] += now_add_value
    change_data.status.setdefault(24,0)
    change_data.status[24] += now_add_value


@settle_behavior.add_settle_behavior_effect(constant.BehaviorEffect.ADD_LARGE_VERTIGO)
def handle_add_large_vertigo(character_id: int, add_time: int, change_data: game_type.CharacterStatusChange, now_time: int):
    """
    角色增加大量眩晕
    Keyword arguments:
    character_id -- 角色id
    add_time -- 结算时间
    change_data -- 状态变更信息记录对象
    now_time -- 结算的时间戳
    """
    if not add_time:
        return
    character_data: game_type.Character = cache.character_data[character_id]
    if character_data.dead:
        return
    character_data.status.setdefault(24,0)
    now_value = character_data.status[24]
    now_add_value = (1 + now_value / 50) * add_time
    character_data.status[24] += now_add_value
    change_data.status.setdefault(24,0)
    change_data.status[24] += now_add_value


@settle_behavior.add_settle_behavior_effect(constant.BehaviorEffect.SUB_SMALL_VERTIGO)
def handle_sub_small_vertigo(character_id: int, add_time: int, change_data: game_type.CharacterStatusChange, now_time: int):
    """
    角色减少少量眩晕
    Keyword arguments:
    character_id -- 角色id
    add_time -- 结算时间
    change_data -- 状态变更信息记录对象
    now_time -- 结算的时间戳
    """
    if not add_time:
        return
    character_data: game_type.Character = cache.character_data[character_id]
    if character_data.dead:
        return
    character_data.status.setdefault(24,0)
    if not character_data.status[24]:
        return
    now_value = character_data.status[24]
    now_sub_value = (1 + now_value / 100) * add_time
    character_data.status[24] -= now_sub_value
    character_data.status[24] = max(character_data.status[24],0)
    change_data.status.setdefault(24,0)
    change_data.status[24] -= now_sub_value


@settle_behavior.add_settle_behavior_effect(constant.BehaviorEffect.SUB_MEDIUM_VERTIGO)
def handle_sub_medium_vertigo(character_id: int, add_time: int, change_data: game_type.CharacterStatusChange, now_time: int):
    """
    角色减少中量眩晕
    Keyword arguments:
    character_id -- 角色id
    add_time -- 结算时间
    change_data -- 状态变更信息记录对象
    now_time -- 结算的时间戳
    """
    if not add_time:
        return
    character_data: game_type.Character = cache.character_data[character_id]
    if character_data.dead:
        return
    character_data.status.setdefault(24,0)
    if not character_data.status[24]:
        return
    now_value = character_data.status[24]
    now_sub_value = (1 + now_value / 50) * add_time
    character_data.status[24] -= now_sub_value
    character_data.status[24] = max(character_data.status[24],0)
    change_data.status.setdefault(24,0)
    change_data.status[24] -= now_sub_value


@settle_behavior.add_settle_behavior_effect(constant.BehaviorEffect.SUB_LARGE_VERTIGO)
def handle_sub_large_vertigo(character_id: int, add_time: int, change_data: game_type.CharacterStatusChange, now_time: int):
    """
    角色减少大量眩晕
    Keyword arguments:
    character_id -- 角色id
    add_time -- 结算时间
    change_data -- 状态变更信息记录对象
    now_time -- 结算的时间戳
    """
    if not add_time:
        return
    character_data: game_type.Character = cache.character_data[character_id]
    if character_data.dead:
        return
    character_data.status.setdefault(24,0)
    if not character_data.status[24]:
        return
    now_value = character_data.status[24]
    now_sub_value = (1 + now_value / 50) * add_time
    character_data.status[24] -= now_sub_value
    character_data.status[24] = max(character_data.status[24],0)
    change_data.status.setdefault(24,0)
    change_data.status[24] -= now_sub_value


@settle_behavior.add_settle_behavior_effect(constant.BehaviorEffect.SUB_SMALL_TIRED)
def handle_sub_small_tired(character_id: int, add_time: int, change_data: game_type.CharacterStatusChange, now_time: int):
    """
    角色减少少量疲惫
    Keyword arguments:
    character_id -- 角色id
    add_time -- 结算时间
    change_data -- 状态变更信息记录对象
    now_time -- 结算的时间戳
    """
    if not add_time:
        return
    character_data: game_type.Character = cache.character_data[character_id]
    if character_data.dead:
        return
    character_data.status.setdefault(25,0)
    if not character_data.status[25]:
        return
    now_value = character_data.status[25]
    now_sub_value = (1 + now_value / 100) * add_time / 10
    character_data.status[25] -= now_sub_value
    character_data.status[25] = max(character_data.status[25],0)
    change_data.status.setdefault(25,0)
    change_data.status[25] -= now_sub_value


@settle_behavior.add_settle_behavior_effect(constant.BehaviorEffect.SUB_MEDIUM_TIRED)
def handle_sub_medium_tired(character_id: int, add_time: int, change_data: game_type.CharacterStatusChange, now_time: int):
    """
    角色减少中量疲惫
    Keyword arguments:
    character_id -- 角色id
    add_time -- 结算时间
    change_data -- 状态变更信息记录对象
    now_time -- 结算的时间戳
    """
    if not add_time:
        return
    character_data: game_type.Character = cache.character_data[character_id]
    if character_data.dead:
        return
    character_data.status.setdefault(25,0)
    if not character_data.status[25]:
        return
    now_value = character_data.status[25]
    now_sub_value = (1 + now_value / 50) * add_time / 10
    character_data.status[25] -= now_sub_value
    character_data.status[25] = max(character_data.status[25],0)
    change_data.status.setdefault(25,0)
    change_data.status[25] -= now_sub_value


@settle_behavior.add_settle_behavior_effect(constant.BehaviorEffect.SUB_LARGE_TIRED)
def handle_sub_large_tired(character_id: int, add_time: int, change_data: game_type.CharacterStatusChange, now_time: int):
    """
    角色减少大量疲惫
    Keyword arguments:
    character_id -- 角色id
    add_time -- 结算时间
    change_data -- 状态变更信息记录对象
    now_time -- 结算的时间戳
    """
    if not add_time:
        return
    character_data: game_type.Character = cache.character_data[character_id]
    if character_data.dead:
        return
    character_data.status.setdefault(25,0)
    if not character_data.status[25]:
        return
    now_value = character_data.status[25]
    now_sub_value = (1 + now_value / 10) * add_time / 10
    character_data.status[25] -= now_sub_value
    character_data.status[25] = max(character_data.status[25],0)
    change_data.status.setdefault(25,0)
    change_data.status[25] -= now_sub_value


@settle_behavior.add_settle_behavior_effect(constant.BehaviorEffect.ADD_SMALL_INTOXICATED)
def handle_add_small_intoxicated(character_id: int, add_time: int, change_data: game_type.CharacterStatusChange, now_time: int):
    """
    角色增加少量迷醉
    Keyword arguments:
    character_id -- 角色id
    add_time -- 结算时间
    change_data -- 状态变更信息记录对象
    now_time -- 结算的时间戳
    """
    if not add_time:
        return
    character_data: game_type.Character = cache.character_data[character_id]
    if character_data.dead:
        return
    character_data.status.setdefault(26,0)
    now_value = character_data.status[26]
    now_add_value = (1 + now_value / 100) * add_time
    character_data.status[26] += now_add_value
    change_data.status.setdefault(26,0)
    change_data.status[26] += now_add_value


@settle_behavior.add_settle_behavior_effect(constant.BehaviorEffect.ADD_MEDIUM_INTOXICATED)
def handle_add_medium_intoxicated(character_id: int, add_time: int, change_data: game_type.CharacterStatusChange, now_time: int):
    """
    角色增加中量迷醉
    Keyword arguments:
    character_id -- 角色id
    add_time -- 结算时间
    change_data -- 状态变更信息记录对象
    now_time -- 结算的时间戳
    """
    if not add_time:
        return
    character_data: game_type.Character = cache.character_data[character_id]
    if character_data.dead:
        return
    character_data.status.setdefault(26,0)
    now_value = character_data.status[26]
    now_add_value = (1 + now_value / 50) * add_time
    character_data.status[26] += now_add_value
    change_data.status.setdefault(26,0)
    change_data.status[26] += now_add_value


@settle_behavior.add_settle_behavior_effect(constant.BehaviorEffect.ADD_LARGE_INTOXICATED)
def handle_add_large_intoxicated(character_id: int, add_time: int, change_data: game_type.CharacterStatusChange, now_time: int):
    """
    角色增加大量迷醉
    Keyword arguments:
    character_id -- 角色id
    add_time -- 结算时间
    change_data -- 状态变更信息记录对象
    now_time -- 结算的时间戳
    """
    if not add_time:
        return
    character_data: game_type.Character = cache.character_data[character_id]
    if character_data.dead:
        return
    character_data.status.setdefault(26,0)
    now_value = character_data.status[26]
    now_add_value = (1 + now_value / 50) * add_time
    character_data.status[26] += now_add_value
    change_data.status.setdefault(26,0)
    change_data.status[26] += now_add_value


@settle_behavior.add_settle_behavior_effect(constant.BehaviorEffect.SUB_SMALL_INTOXICATED)
def handle_sub_small_intoxicated(character_id: int, add_time: int, change_data: game_type.CharacterStatusChange, now_time: int):
    """
    角色减少少量迷醉
    Keyword arguments:
    character_id -- 角色id
    add_time -- 结算时间
    change_data -- 状态变更信息记录对象
    now_time -- 结算的时间戳
    """
    if not add_time:
        return
    character_data: game_type.Character = cache.character_data[character_id]
    if character_data.dead:
        return
    character_data.status.setdefault(26,0)
    if not character_data.status[26]:
        return
    now_value = character_data.status[26]
    now_sub_value = (1 + now_value / 100) * add_time
    character_data.status[26] -= now_sub_value
    character_data.status[26] = max(character_data.status[26],0)
    change_data.status.setdefault(26,0)
    change_data.status[26] -= now_sub_value


@settle_behavior.add_settle_behavior_effect(constant.BehaviorEffect.SUB_MEDIUM_INTOXICATED)
def handle_sub_medium_intoxicated(character_id: int, add_time: int, change_data: game_type.CharacterStatusChange, now_time: int):
    """
    角色减少中量迷醉
    Keyword arguments:
    character_id -- 角色id
    add_time -- 结算时间
    change_data -- 状态变更信息记录对象
    now_time -- 结算的时间戳
    """
    if not add_time:
        return
    character_data: game_type.Character = cache.character_data[character_id]
    if character_data.dead:
        return
    character_data.status.setdefault(26,0)
    if not character_data.status[26]:
        return
    now_value = character_data.status[26]
    now_sub_value = (1 + now_value / 50) * add_time
    character_data.status[26] -= now_sub_value
    character_data.status[26] = max(character_data.status[26],0)
    change_data.status.setdefault(26,0)
    change_data.status[26] -= now_sub_value


@settle_behavior.add_settle_behavior_effect(constant.BehaviorEffect.SUB_LARGE_INTOXICATED)
def handle_sub_large_intoxicated(character_id: int, add_time: int, change_data: game_type.CharacterStatusChange, now_time: int):
    """
    角色减少大量迷醉
    Keyword arguments:
    character_id -- 角色id
    add_time -- 结算时间
    change_data -- 状态变更信息记录对象
    now_time -- 结算的时间戳
    """
    if not add_time:
        return
    character_data: game_type.Character = cache.character_data[character_id]
    if character_data.dead:
        return
    character_data.status.setdefault(26,0)
    if not character_data.status[26]:
        return
    now_value = character_data.status[26]
    now_sub_value = (1 + now_value / 50) * add_time
    character_data.status[26] -= now_sub_value
    character_data.status[26] = max(character_data.status[26],0)
    change_data.status.setdefault(26,0)
    change_data.status[26] -= now_sub_value
