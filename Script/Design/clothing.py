import random
import math
import uuid
from typing import Dict, Iterator
from Script.Core import game_type, cache_control
from Script.Config import game_config

cache: game_type.Cache = cache_control.cache
""" 游戏缓存数据 """


def missing_daily_clothing(character_data: game_type.Character) -> Iterator[int]:
    """
    依次返回衣柜里能补穿的日常衣物部位，裤子和裙子只选一件。
    Keyword arguments:
    character_data -- 角色数据
    """
    wardrobe = character_data.clothing
    put_on = character_data.put_on
    # 没有上衣时可以用外套，正常穿衣无需额外加外套。
    top = 1 if wardrobe.get(1) else 0
    for slot in (7, 6, top, 5, 4):
        if wardrobe.get(slot) and put_on.get(slot) not in wardrobe[slot]:
            yield slot
    if any(put_on.get(slot) in wardrobe.get(slot, {}) for slot in (2, 3)):
        return
    bottoms = (3, 2) if character_data.sex == 1 else (2, 3)
    for slot in bottoms:
        if wardrobe.get(slot):
            yield slot
            return


def creator_suit(suit_name: str) -> Dict[int, game_type.Clothing]:
    """
    创建套装
    Keyword arguments:
    suit_name -- 套装模板名字
    Return arguments:
    Dict[int,game_type.Clothing] -- 套装数据 服装穿戴位置:服装数据
    """
    suit_id = game_config.config_clothing_suit_name_data[suit_name]
    suit_data = game_config.config_clothing_suit[suit_id]
    clothing_data = {}
    for clothing_id in suit_data.clothing_wear.values():
        clothing = creator_clothing(clothing_id)
        clothing_data[clothing.wear] = clothing
    return clothing_data


def creator_clothing(clothing_tem_id: str) -> game_type.Clothing:
    """
    创建服装的基础函数
    Keyword arguments:
    clothing_tem_id -- 服装id
    Return arguments:
    game_type.Clothing -- 生成的服装数据
    """
    clothing_data = game_type.Clothing()
    clothing_data.uid = uuid.uuid4()
    clothing_data.sexy = random.randint(1, 1000)
    clothing_data.handsome = random.randint(1, 1000)
    clothing_data.elegant = random.randint(1, 1000)
    clothing_data.fresh = random.randint(1, 1000)
    clothing_data.sweet = random.randint(1, 1000)
    clothing_data.warm = random.randint(0, 30)
    clothing_data.price = sum(
        [
            clothing_data.__dict__[x]
            for x in clothing_data.__dict__
            if isinstance(clothing_data.__dict__[x], int)
        ]
    )
    clothing_data.cleanliness = 100
    clothing_data.evaluation = game_config.config_clothing_evaluate_list[
        math.floor(clothing_data.price / 480) - 1
    ]
    clothing_data.tem_id = clothing_tem_id
    clothing_data.wear = game_config.config_clothing_tem[clothing_tem_id].clothing_type
    return clothing_data


def init_clothing_shop_data():
    """初始化服装商店内的衣服数据"""
    cache.clothing_shop = {}
    max_people = len(cache.character_data)
    clothing_config_data = game_config.config_clothing_tem
    clothing_id_list = list(clothing_config_data.keys())
    for _unused in range(max_people):
        now_id = random.choice(clothing_id_list)
        clothing = creator_clothing(now_id)
        cache.clothing_shop.setdefault(now_id, {})
        cache.clothing_shop[now_id][clothing.uid] = clothing
