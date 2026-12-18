import math
from Script.Design import handle_premise, constant
from Script.Core import game_type, cache_control

cache: game_type.Cache = cache_control.cache
""" 游戏缓存数据 """


@handle_premise.add_premise(constant.Premise.HP_IS_HIGHT)
def handle_hp_is_hight(character_id: int) -> int:
    """
    校验角色是否身体健康
    Keyword arguments:
    character_id -- 角色id
    Return arguments:
    int -- 权重
    """
    character_data: game_type.Character = cache.character_data[character_id]
    hit_point_weight = 0
    if character_data.hit_point:
        hit_point_weight = character_data.hit_point / character_data.hit_point_max
    if hit_point_weight >= 0.75:
        return 1
    return 0


@handle_premise.add_premise(constant.Premise.HP_IS_LOW)
def handle_hp_is_low(character_id: int) -> int:
    """
    校验角色是否身体不健康
    Keyword arguments:
    character_id -- 角色id
    Return arguments:
    int -- 权重
    """
    character_data: game_type.Character = cache.character_data[character_id]
    hit_point_weight = 0
    if character_data.hit_point:
        hit_point_weight = character_data.hit_point / character_data.hit_point_max
    if hit_point_weight < 0.75:
        return 1
    return 0


@handle_premise.add_premise(constant.Premise.MP_IS_HIGHT)
def handle_mp_is_hight(character_id: int) -> int:
    """
    校验角色是否体力充沛
    Keyword arguments:
    character_id -- 角色id
    Return arguments:
    int -- 权重
    """
    character_data: game_type.Character = cache.character_data[character_id]
    mana_point_weight = 0
    if character_data.mana_point:
        mana_point_weight = character_data.mana_point / character_data.mana_point_max
    if mana_point_weight >= 0.5:
        return 1
    return 0


@handle_premise.add_premise(constant.Premise.MP_IS_LOW)
def handle_mp_is_low(character_id: int) -> int:
    """
    校验角色是否体力不足
    Keyword arguments:
    character_id -- 角色id
    Return arguments:
    int -- 权重
    """
    character_data: game_type.Character = cache.character_data[character_id]
    mana_point_weight = 0
    if character_data.mana_point:
        mana_point_weight = character_data.mana_point / character_data.mana_point_max
    if mana_point_weight < 0.5:
        return 1
    return 0


@handle_premise.add_premise(constant.Premise.IS_WARM)
def handle_is_warm(character_id: int) -> int:
    """
    校验角色是否感觉温暖
    Keyword arguments:
    character_id -- 角色id
    Return arguments:
    int -- 权重
    """
    character_data: game_type.Character = cache.character_data[character_id]
    now_warm = 0
    for clothing_type in character_data.put_on:
        clothing_id = character_data.put_on[clothing_type]
        if clothing_id is not None and clothing_id != "":
            now_clothing: game_type.Clothing = character_data.clothing[clothing_type][clothing_id]
            now_warm += now_clothing.warm
    if now_warm > 50:
        return 1
    return 0


@handle_premise.add_premise(constant.Premise.NOT_WARM)
def handle_not_warm(character_id: int) -> int:
    """
    校验角色是否未感觉温暖
    Keyword arguments:
    character_id -- 角色id
    Return arguments:
    int -- 权重
    """
    character_data: game_type.Character = cache.character_data[character_id]
    now_warm = 0
    for clothing_type in character_data.put_on:
        clothing_id = character_data.put_on[clothing_type]
        if clothing_id is not None and clothing_id != "":
            now_clothing: game_type.Clothing = character_data.clothing[clothing_type][clothing_id]
            now_warm += now_clothing.warm
    if now_warm < 50:
        return 1
    return 0


@handle_premise.add_premise(constant.Premise.IS_ACHE)
def handle_is_ache(character_id: int) -> int:
    """
    校验角色是否感到疼痛
    Keyword arguments:
    character_id -- 角色id
    Return arguments:
    int -- 权重
    """
    character_data: game_type.Character = cache.character_data[character_id]
    character_data.status.setdefault(23, 0)
    if character_data.status[23] > 10:
        return 1
    return 0


@handle_premise.add_premise(constant.Premise.NOT_ACHE)
def handle_not_ache(character_id: int) -> int:
    """
    校验角色是否未感到疼痛
    Keyword arguments:
    character_id -- 角色id
    Return arguments:
    int -- 权重
    """
    character_data: game_type.Character = cache.character_data[character_id]
    character_data.status.setdefault(23, 0)
    if character_data.status[23] <= 10:
        return 1
    return 0


@handle_premise.add_premise(constant.Premise.IS_VERTIGO)
def handle_is_vetigo(character_id: int) -> int:
    """
    校验角色是否感到眩晕
    Keyword arguments:
    character_id -- 角色id
    Return arguments:
    int -- 权重
    """
    character_data: game_type.Character = cache.character_data[character_id]
    character_data.status.setdefault(24, 0)
    if character_data.status[24] > 10:
        return 1
    return 0


@handle_premise.add_premise(constant.Premise.NOT_VERTIGO)
def handle_not_vertigo(character_id: int) -> int:
    """
    校验角色是否未感到眩晕
    Keyword arguments:
    character_id -- 角色id
    Return arguments:
    int -- 权重
    """
    character_data: game_type.Character = cache.character_data[character_id]
    character_data.status.setdefault(24, 0)
    if character_data.status[24] <= 10:
        return 1
    return 0


@handle_premise.add_premise(constant.Premise.IS_TIRED)
def handle_is_tired(character_id: int) -> int:
    """
    校验角色是否感到疲惫
    Keyword arguments:
    character_id -- 角色id
    Return arguments:
    int -- 权重
    """
    character_data: game_type.Character = cache.character_data[character_id]
    character_data.status.setdefault(25, 0)
    if character_data.status[25] > 50:
        return 1
    return 0


@handle_premise.add_premise(constant.Premise.NOT_TIRED)
def handle_not_tired(character_id: int) -> int:
    """
    校验角色是否未感到疲惫
    Keyword arguments:
    character_id -- 角色id
    Return arguments:
    int -- 权重
    """
    character_data: game_type.Character = cache.character_data[character_id]
    character_data.status.setdefault(25, 0)
    if character_data.status[25] <= 50:
        return 1
    return 0


@handle_premise.add_premise(constant.Premise.IS_EXTREME_EXHAUSTION)
def handle_is_extreme_exhaustion(character_id: int) -> int:
    """
    校验角色是否感到极度疲惫
    Keyword arguments:
    character_id -- 角色id
    Return arguments:
    int -- 权重
    """
    character_data: game_type.Character = cache.character_data[character_id]
    character_data.status.setdefault(25, 0)
    if character_data.status[25] > 50:
        return 1
    return 0


@handle_premise.add_premise(constant.Premise.IS_INTOXICATED)
def handle_is_intoxicated(character_id: int) -> int:
    """
    校验角色是否处于迷醉状态
    Keyword arguments:
    character_id -- 角色id
    Return arguments:
    int -- 权重
    """
    character_data: game_type.Character = cache.character_data[character_id]
    character_data.status.setdefault(26, 0)
    if character_data.status[26] > 10:
        return 1
    return 0


@handle_premise.add_premise(constant.Premise.NOT_INTOXICATED)
def handle_not_intoxicated(character_id: int) -> int:
    """
    校验角色是否未处于迷醉状态
    Keyword arguments:
    character_id -- 角色id
    Return arguments:
    int -- 权重
    """
    character_data: game_type.Character = cache.character_data[character_id]
    character_data.status.setdefault(26, 0)
    if character_data.status[26] <= 10:
        return 1
    return 0


@handle_premise.add_premise(constant.Premise.HUNGER)
def handle_hunger(character_id: int) -> int:
    """
    校验角色是否处于饥饿状态
    Keyword arguments:
    character_id -- 角色id
    Return arguments:
    int -- 权重
    """
    character_data: game_type.Character = cache.character_data[character_id]
    character_data.status.setdefault(27, 0)
    if character_data.status[27] > 15:
        return 1
    return 0


@handle_premise.add_premise(constant.Premise.NOT_HUNGER)
def handle_not_hunger(character_id: int) -> int:
    """
    校验角色是否未处于饥饿状态
    Keyword arguments:
    character_id -- 角色id
    Return arguments:
    int -- 权重
    """
    character_data: game_type.Character = cache.character_data[character_id]
    character_data.status.setdefault(27, 0)
    if character_data.status[27] <= 15:
        return 1
    return 0


@handle_premise.add_premise(constant.Premise.THIRSTY)
def handle_thirsty(character_id: int) -> int:
    """
    校验角色是否处于口渴状态
    Keyword arguments:
    character_id -- 角色id
    Return arguments:
    int -- 权重
    """
    character_data: game_type.Character = cache.character_data[character_id]
    character_data.status.setdefault(28, 0)
    if character_data.status[28] > 15:
        return 1
    return 0


@handle_premise.add_premise(constant.Premise.NOT_THIRSTY)
def handle_not_thirsty(character_id: int) -> int:
    """
    校验角色是否未处于口渴状态
    Keyword arguments:
    character_id -- 角色id
    Return arguments:
    int -- 权重
    """
    character_data: game_type.Character = cache.character_data[character_id]
    character_data.status.setdefault(28, 0)
    if character_data.status[28] <= 15:
        return 1
    return 0


@handle_premise.add_premise(constant.Premise.HAS_URINARY_URGE)
def handle_has_urinary_urge(character_id: int) -> int:
    """校验角色是否有尿意，旧存档默认没有尿意"""
    return int(cache.character_data[character_id].status.get(29, 0) > 0)


@handle_premise.add_premise(constant.Premise.HIGH_URINARY_URGE)
def handle_high_urinary_urge(character_id: int) -> int:
    """尿意达到 6 点（约五小时）时需要找厕所"""
    urge = cache.character_data[character_id].status.get(29, 0)
    return int(round(urge, 2) >= 6)


@handle_premise.add_premise(constant.Premise.LOW_URINARY_URGE)
def handle_low_urinary_urge(character_id: int) -> int:
    """校验角色尿意是否低于尿急阈值"""
    return 1 - handle_premise.handle_premise(constant.Premise.HIGH_URINARY_URGE, character_id)


@handle_premise.add_premise(constant.Premise.EXTREME_URINARY_URGE)
def handle_extreme_urinary_urge(character_id: int) -> int:
    """在可能失禁的尿意范围内，区分尿意是否已达到8点"""
    urge = cache.character_data[character_id].status.get(29, 0)
    return int(round(urge, 8) >= 8)


@handle_premise.add_premise(constant.Premise.NOT_EXTREME_URINARY_URGE)
def handle_not_extreme_urinary_urge(character_id: int) -> int:
    """校验角色尿意是否低于8点"""
    return 1 - handle_premise.handle_premise(constant.Premise.EXTREME_URINARY_URGE, character_id)


@handle_premise.add_premise(constant.Premise.INCONTINENCE_DURING_SLEEP)
def handle_incontinence_during_sleep(character_id: int) -> int:
    """按已经结算的睡觉行为判断尿床，不依赖醒来时的位置"""
    return int(cache.character_data[character_id].behavior.incontinence_source == constant.Behavior.SLEEP)


@handle_premise.add_premise(constant.Premise.INCONTINENCE_DURING_SIESTA)
def handle_incontinence_during_siesta(character_id: int) -> int:
    """午睡可能在教室等没有床的场景发生"""
    return int(cache.character_data[character_id].behavior.incontinence_source == constant.Behavior.SIESTA)


@handle_premise.add_premise(constant.Premise.INCONTINENCE_SPRING_TRANSFORMED)
def handle_incontinence_spring_transformed(character_id: int) -> int:
    """按本次喝水前的性别区分变身事件，不依赖成就记录"""
    temporary = cache.character_data[character_id].behavior.temporary_status
    return int(temporary.spring_drinker_sex == 0)


@handle_premise.add_premise(constant.Premise.INCONTINENCE_SPRING_UNCHANGED)
def handle_incontinence_spring_unchanged(character_id: int) -> int:
    """喝下娘溺泉但未变身"""
    temporary = cache.character_data[character_id].behavior.temporary_status
    return int(temporary.spring_drinker_sex is not None and temporary.spring_drinker_sex != 0)


@handle_premise.add_premise(constant.Premise.INCONTINENCE_WHILE_AWAKE)
def handle_incontinence_while_awake(character_id: int) -> int:
    """清醒时按当前位置选择普通失禁事件，娘溺泉另有专属事件"""
    behavior = cache.character_data[character_id].behavior
    return int(
        behavior.incontinence_source not in {constant.Behavior.SLEEP, constant.Behavior.SIESTA}
        and behavior.temporary_status.spring_drinker_sex is None
    )
