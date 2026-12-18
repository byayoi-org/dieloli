from Script.Design import character, handle_state_machine, constant
from Script.Core import cache_control, game_type

cache: game_type.Cache = cache_control.cache
""" 游戏缓存数据 """


@handle_state_machine.add_state_machine(constant.StateMachine.URINATE)
def character_urinate(character_id: int):
    """角色在当前场景撒尿，结束时由事件结算尿意"""
    character_data: game_type.Character = cache.character_data[character_id]
    character.init_character_behavior_start_time(character_id, cache.game_time)
    character_data.behavior.behavior_id = constant.Behavior.URINATE
    character_data.behavior.duration = 1
    character_data.state = constant.CharacterStatus.STATUS_URINATE


@handle_state_machine.add_state_machine(constant.StateMachine.INCONTINENCE)
def character_incontinence(character_id: int):
    """失禁是即时触发的状态，开始和结束事件在同一时刻结算"""
    character_data: game_type.Character = cache.character_data[character_id]
    character.init_character_behavior_start_time(character_id, cache.game_time)
    character_data.behavior.behavior_id = constant.Behavior.INCONTINENCE
    character_data.behavior.duration = 0
    character_data.state = constant.CharacterStatus.STATUS_INCONTINENCE


@handle_state_machine.add_state_machine(constant.StateMachine.SLEEP)
def character_sleep(character_id: int):
    """
    睡觉
    Keyword arguments:
    character_id -- 角色id
    """
    character_data: game_type.Character = cache.character_data[character_id]
    character_data.behavior.behavior_id = constant.Behavior.SLEEP
    character_data.behavior.duration = 480
    character_data.state = constant.CharacterStatus.STATUS_SLEEP


@handle_state_machine.add_state_machine(constant.StateMachine.REST)
def character_rest(character_id: int):
    """
    休息
    Keyword arguments:
    character_id -- 角色id
    """
    character_data: game_type.Character = cache.character_data[character_id]
    character_data.behavior.behavior_id = constant.Behavior.REST
    character_data.behavior.duration = 10
    character_data.state = constant.CharacterStatus.STATUS_REST


@handle_state_machine.add_state_machine(constant.StateMachine.SIESTA)
def character_siesta(character_id: int):
    """
    睡午觉
    Keyword arguments:
    character_id -- 角色id
    """
    character_data: game_type.Character = cache.character_data[character_id]
    character_data.behavior.behavior_id = constant.Behavior.SIESTA
    character_data.behavior.duration = 30
    character_data.state = constant.CharacterStatus.STATUS_SIESTA
