import random
from Script.Core import value_handle, cache_control, game_type
from Script.Design import map_handle, constant
from Script.Config import game_config


cache: game_type.Cache = cache_control.cache
""" 游戏缓存数据 """


def init_phase_course_hour():
    """初始化各年级各科目课时"""
    for school_id in game_config.config_school:
        school_config = game_config.config_school[school_id]
        school_course_session_data = game_config.config_school_session_data[school_id]
        session_max = school_config.day * (len(school_course_session_data) - 1)
        school_course_data = game_config.config_school_phase_course_data[school_id]
        for phase in school_course_data:
            now_course_set = school_course_data[phase].copy()
            now_phase_course_data = {}
            now_session_max = session_max
            more_hour = 0
            while 1:
                if not now_course_set:
                    break
                now_course_id = random.choice(list(now_course_set))
                now_course_value = random.randint(1, constant.School.MAX_TEACHING_HOURS)
                if now_course_value <= now_session_max:
                    now_session_max -= now_course_value
                    now_phase_course_data[now_course_id] = now_course_value
                else:
                    now_phase_course_data[now_course_id] = now_session_max
                    now_session_max = 0
                    if now_phase_course_data[now_course_id] == 0:
                        now_phase_course_data[now_course_id] = 1
                more_hour += now_phase_course_data[now_course_id]
                now_course_set.remove(now_course_id)
            while more_hour != session_max:
                for course in now_phase_course_data:
                    if more_hour == session_max:
                        break
                    if now_phase_course_data[course] > 1 and more_hour > session_max:
                        now_phase_course_data[course] -= 1
                        more_hour -= 1
                    elif more_hour < session_max:
                        now_phase_course_data[course] += 1
                        more_hour += 1
            cache.course_data.setdefault(school_id, {})
            cache.course_data[school_id][phase] = now_phase_course_data
    init_phase_course_hour_experience()


def init_class_time_table():
    """初始化各年级课程表"""
    class_time_table = {}
    for school_id in cache.course_data:
        school_config = game_config.config_school[school_id]
        class_time = {}
        class_time_table[school_id] = {}
        for phase in cache.course_data[school_id]:
            class_time_table[school_id][phase] = {}
            class_day = 0
            course_session = game_config.config_school_session_data[school_id]
            class_day = school_config.day
            class_hour_index = {}
            class_hour = cache.course_data[school_id][phase]
            for course in reversed(class_hour.keys()):
                class_hour_index[course] = 0
                while class_hour_index[course] < class_hour[course]:
                    for day in range(0, class_day):
                        old_day = day - 1
                        if old_day < 0:
                            old_day = class_day - 1
                        class_time_table[school_id][phase].setdefault(day, {})
                        class_time_table[school_id][phase].setdefault(old_day, {})
                        for i in range(1, len(course_session)):
                            if (
                                i not in class_time_table[school_id][phase][old_day]
                                and i not in class_time_table[school_id][phase][day]
                            ):
                                class_time_table[school_id][phase][day][i] = course
                                class_hour_index[course] += 1
                                break
                            if i not in class_time_table[school_id][phase][day]:
                                if course != class_time_table[school_id][phase][old_day][i]:
                                    class_time_table[school_id][phase][day][i] = course
                                    class_hour_index[course] += 1
                                    break
                                if i == len(class_time) - 1:
                                    class_time_table[school_id][phase][day][i] = course
                                    class_hour_index[course] += 1
                                    break
                                if all(
                                    k in class_time_table[school_id][phase][day]
                                    for k in range(i, len(course_session))
                                    if k != i
                                ):
                                    class_time_table[school_id][phase][day][i] = course
                                    class_hour_index[course] += 1
                                    break
                        if class_hour_index[course] >= class_hour[course]:
                            break
    cache.course_time_table_data = class_time_table


def get_character_school_phase(character_id: int) -> (int, int):
    """
    获取角色所属的学校和年级
    Keyword arguments:
    character_id -- 角色id
    Return arguments:
    int -- 学校id
    int -- 年级
    """
    character_data = cache.character_data[character_id]
    for school_id in game_config.config_school:
        school_config = game_config.config_school[school_id]
        if (
            character_data.age >= school_config.min_age
            and character_data.age <= school_config.max_age
        ):
            return school_id, character_data.age - school_config.min_age
    return 0, 0


teacher_data = {}
""" 各教师每周已分配的课时数 """
teacher_course_data = {}
""" 各教师已分配的科目 """


def init_class_teacher():
    """按各年级现有课表重新分配全校教师，不改变学生班级和各科上课时间"""
    teacher_data.clear()
    teacher_course_data.clear()
    cache.classroom_teacher_data.clear()
    cache.class_timetable_teacher_data.clear()
    lessons = []
    for school_id, phases in cache.course_time_table_data.items():
        school = game_config.config_school[school_id]
        for phase, timetable in phases.items():
            classroom_tag = f"Classroom_{school.min_age + phase - 6}"
            classes = cache.classroom_teacher_data.setdefault(classroom_tag, {})
            schedules = cache.class_timetable_teacher_data.setdefault(school_id, {}).setdefault(phase, {})
            course_times = {}
            for day, sessions in timetable.items():
                for session, course in sessions.items():
                    course_times.setdefault(course, []).append((day, session))
            for classroom in constant.place_data[classroom_tag]:
                classes[classroom] = {}
                schedules[classroom] = {}
                for course, times in course_times.items():
                    teachers = []
                    classes[classroom][course] = teachers
                    # 补足年级总课时后，单科课时可能超过一位教师的周上限。
                    for group in value_handle.list_of_groups(times, constant.School.MAX_TEACHING_HOURS):
                        lessons.append((course, set(group), teachers, schedules[classroom]))
    # 先安排大课时科目，优先让成年玩家教授自己经验最高的科目。
    lessons.sort(key=lambda lesson: len(lesson[1]), reverse=True)
    player_courses = {
        course: scores[0] for course, scores in cache.teacher_course_experience.items() if 0 in scores
    }
    if player_courses and lessons:
        preferred = max(lessons, key=lambda lesson: player_courses.get(lesson[0], -1))
        lessons.remove(preferred)
        lessons.insert(0, preferred)
    candidates = {
        course: list(value_handle.sorted_dict_for_values(scores))
        for course, scores in cache.teacher_course_experience.items()
    }
    occupied = {}
    for course, times, teachers, schedule in lessons:
        available = candidates.get(course, [])
        if course in player_courses and 0 not in teacher_data:
            teacher = 0
        else:
            teacher = _select_teacher(available, course, times, occupied)
        if teacher is None:
            continue
        teachers.append(teacher)
        teacher_data[teacher] = teacher_data.get(teacher, 0) + len(times)
        teacher_course_data.setdefault(teacher, set()).add(course)
        occupied.setdefault(teacher, set()).update(times)
        for day, session in times:
            schedule.setdefault(day, {})[session] = teacher


def _select_teacher(available: list, course: int, times: set, occupied: dict) -> int | None:
    """优先分配尚未任课的教师，兼课时检查课时上限和时间冲突"""
    for teacher in available:
        if teacher not in teacher_data:
            return teacher
    for teacher in available:
        if teacher_data[teacher] + len(times) > constant.School.MAX_TEACHING_HOURS:
            continue
        if course not in teacher_course_data[teacher] and not occupied[teacher] & times:
            return teacher
    return None


def init_teacher_table():
    """清除旧任课身份和课表索引，按班级每个课时的任课教师重建"""
    for teacher_id in cache.teacher_character_set:
        cache.character_data[teacher_id].identity_data.pop(1, None)
    cache.teacher_character_set.clear()
    cache.teacher_school_timetable.clear()
    cache.teacher_class_week_day_data.clear()
    cache.teacher_class_time_table.clear()
    cache.teacher_class_time_data.clear()
    for school_id, phases in cache.class_timetable_teacher_data.items():
        school = game_config.config_school[school_id]
        for phase, classes in phases.items():
            grade = school.min_age + phase - 6
            for classroom, days in classes.items():
                for day, sessions in days.items():
                    timetable = cache.teacher_class_time_table.setdefault(day, {}).setdefault(school_id, {})
                    for session, teacher in sessions.items():
                        if teacher not in cache.teacher_character_set:
                            identity = game_type.TeacherIdentity()
                            identity.officeroom = constant.place_data[f"Office_{grade}"][0]
                            cache.character_data[teacher].identity_data[identity.cid] = identity
                            cache.teacher_character_set.add(teacher)
                        course = cache.course_time_table_data[school_id][phase][day][session]
                        timetable.setdefault(phase, {}).setdefault(session, {})[teacher] = {classroom: course}
                        cache.teacher_class_week_day_data.setdefault(teacher, set()).add(day)
                        teacher_day = cache.teacher_class_time_data.setdefault(teacher, {}).setdefault(day, {})
                        teacher_day[session] = {classroom: course}
                        session_id = game_config.config_school_session_data[school_id][session]
                        session_config = game_config.config_school_session[session_id]
                        lesson = game_type.TeacherTimeTable()
                        lesson.class_room = map_handle.get_map_system_path_for_str(classroom)
                        lesson.class_times = session
                        lesson.course = course
                        lesson.time = session_config.start_time
                        lesson.week_day = day
                        lesson.end_time = session_config.end_time
                        cache.teacher_school_timetable.setdefault(teacher, []).append(lesson)


def init_phase_course_hour_experience():
    """按年级计算各科目课时经验标准量"""
    phase_knownledge_experience = {}
    phase_language_experience = {}
    for school_id in cache.course_data:
        phase_knownledge_experience[school_id] = {}
        phase_language_experience[school_id] = {}
        for phase in cache.course_data[school_id]:
            phase_knownledge_experience[school_id][phase] = {}
            phase_language_experience[school_id][phase] = {}
            course_data = cache.course_data[school_id][phase]
            for course in course_data:
                course_hour = course_data[course]
                if course in game_config.config_course_knowledge_experience_data:
                    knowledge_experience_data = game_config.config_course_knowledge_experience_data[course]
                    for knowledge in knowledge_experience_data:
                        experience = knowledge_experience_data[knowledge] * course_hour * 38
                        phase_knownledge_experience[school_id][phase].setdefault(course, {})
                        phase_knownledge_experience[school_id][phase][course].setdefault(knowledge, 0)
                        phase_knownledge_experience[school_id][phase][course][knowledge] += experience
                if course in game_config.config_course_language_experience_data:
                    language_experience_data = game_config.config_course_language_experience_data[course]
                    for language in language_experience_data:
                        experience = language_experience_data[language] * course_hour * 38
                        phase_language_experience[school_id][phase].setdefault(course, {})
                        phase_language_experience[school_id][phase][course].setdefault(language, 0)
                        phase_language_experience[school_id][phase][course][language] += experience
    cache.course_school_phase_knowledge_experience = phase_knownledge_experience
    cache.course_school_phase_language_experience = phase_language_experience


def init_all_character_knowledge():
    """
    初始化所有角色知识等级
    """
    for i in cache.character_data:
        init_character_knowledge(i)


def init_student_textbook():
    """为所有学生分发所在年级的教科书"""
    for character_id in cache.character_data:
        init_character_textbook(character_id)


def init_character_textbook(character_id: int):
    """
    按角色当前年龄更新教科书，保留其他书籍
    Keyword arguments:
    character_id -- 角色id
    """
    character_data = cache.character_data[character_id]
    grade_type = character_data.age - 7
    for book_uid, book in game_config.config_book.items():
        if not constant.BookType.PRIMARY_SCHOOL_GRADE_1 <= book.type <= constant.BookType.SENIOR_HIGH_SCHOOL_GRADE_3:
            continue
        if book.type == grade_type:
            character_data.book_bag.add(book_uid)
        else:
            character_data.book_bag.discard(book_uid)


def init_character_knowledge(i: int):
    """
    初始化所有角色知识等级
    Keyword arguments:
    i -- 角色id
    """
    for experience in cache.teacher_course_experience.values():
        experience.pop(i, None)
    init_experience_for_grade(i)
    if cache.character_data[i].age > 18:
        character_data = cache.character_data[i]
        init_teacher_knowledge(i)
        for course in game_config.config_course_knowledge_experience_data:
            cache.teacher_course_experience.setdefault(course, {})
            cache.teacher_course_experience[course].setdefault(i, 0)
            for knowledge in game_config.config_course_knowledge_experience_data[course]:
                if knowledge in character_data.knowledge:
                    cache.teacher_course_experience[course][i] += character_data.knowledge[
                        knowledge
                    ]
        for course in game_config.config_course_language_experience_data:
            cache.teacher_course_experience.setdefault(course, {})
            cache.teacher_course_experience[course].setdefault(i, 0)
            for language in game_config.config_course_language_experience_data[course]:
                if language in character_data.language:
                    cache.teacher_course_experience[course][i] += character_data.language[
                        language
                    ]


def init_teacher_knowledge(character_id: int):
    """
    按年龄修正教师知识等级
    Keyword arguments:
    character_id -- 角色id
    """
    character_data = cache.character_data[character_id]
    study_year = character_data.age - 18
    for knowledge in character_data.knowledge:
        character_data.knowledge[knowledge] += (
            character_data.knowledge[knowledge] / 12 * study_year * random.uniform(0.25, 0.75)
        )
    for language in character_data.language:
        character_data.language[language] += (
            character_data.language[language] / 12 * study_year * random.uniform(0.25, 0.75)
        )


def init_experience_for_grade(character_id: int):
    """
    按年级生成角色初始经验数据
    Keyword arguments:
    character_id -- 角色id
    """
    character_data = cache.character_data[character_id]
    character_school_id, character_phase = get_character_school_phase(character_id)
    knowledge_experience_data = cache.course_school_phase_knowledge_experience
    language_experience_data = cache.course_school_phase_language_experience
    if character_data.age > 18:
        character_school_id = 2
        character_phase = 2
    for school_id in range(0, character_school_id + 1):
        if school_id in knowledge_experience_data:
            school_knowledge_experience_data = knowledge_experience_data[school_id]
            for phase in range(0, character_phase + 1):
                if phase not in school_knowledge_experience_data:
                    continue
                phase_knownledge_experience_data = school_knowledge_experience_data[phase]
                for course in phase_knownledge_experience_data:
                    course_knowledge_experience_data = phase_knownledge_experience_data[course]
                    for knowledge in course_knowledge_experience_data:
                        knowledge_experience = course_knowledge_experience_data[knowledge]
                        knowledge_interest = character_data.knowledge_interest[knowledge]
                        knowledge_experience *= knowledge_interest
                        character_data.knowledge.setdefault(knowledge, 0)
                        character_data.knowledge[knowledge] += knowledge_experience
        if school_id in language_experience_data:
            school_language_experience_data = language_experience_data[school_id]
            for phase in range(0, character_phase + 1):
                if phase not in school_language_experience_data:
                    continue
                phase_language_experience_data = school_language_experience_data[phase]
                for course in phase_language_experience_data:
                    course_language_experience_data = phase_language_experience_data[course]
                    for language in course_language_experience_data:
                        language_experience = course_language_experience_data[language]
                        language_interest = character_data.language_interest[language]
                        language_experience *= language_interest
                        character_data.language.setdefault(language, 0)
                        character_data.language[language] += language_experience
