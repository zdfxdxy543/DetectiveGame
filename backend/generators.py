import random
import uuid
from datetime import datetime

EVIDENCE_LEVELS = {
    'surface': 1,
    'shallow': 2,
    'deep': 3,
    'hidden': 4
}

CASE_TYPES = ['murder', 'theft', 'assault', 'fraud', 'missing_person']

CASE_TITLES = {
    'murder': ['离奇命案', '密室杀人', '深夜凶案', '神秘死亡'],
    'theft': ['珠宝失窃', '名画被盗', '金库劫案', '文物失踪'],
    'assault': ['街头袭击', '恶意伤人', '报复伤害', '暴力冲突'],
    'fraud': ['商业欺诈', '投资骗局', '身份盗用', '网络诈骗'],
    'missing_person': ['失踪案', '离奇失踪', '人口失踪', '失联人员']
}

CASE_DESCRIPTIONS = {
    'murder': '一名受害者被发现死于家中，现场留有可疑痕迹。',
    'theft': '一件贵重物品在安保严密的环境中不翼而飞。',
    'assault': '一名受害者在街头遭到不明人士袭击，身受重伤。',
    'fraud': '多名受害者声称被同一人以投资名义骗取钱财。',
    'missing_person': '一名市民在外出后失去联系，家人焦急寻找。'
}

SURFACE_EVIDENCE_TEMPLATES = [
    {
        'type': 'physical',
        'name': '桌子',
        'description': '一张普通的桌子，上面有些痕迹',
        'clues': ['血迹', '指纹', '划痕', '灰尘'],
        'hint': '桌面上似乎有一些{clue}的痕迹'
    },
    {
        'type': 'physical',
        'name': '椅子',
        'description': '一把木质椅子',
        'clues': ['纤维', '毛发', '磨损'],
        'hint': '椅子上发现了一些{clue}'
    },
    {
        'type': 'physical',
        'name': '窗户',
        'description': '一扇窗户',
        'clues': ['脚印', '手印', '破损'],
        'hint': '窗户边有{clue}'
    },
    {
        'type': 'physical',
        'name': '地板',
        'description': '房间的地板',
        'clues': ['脚印', '血迹', '拖拽痕迹'],
        'hint': '地板上有明显的{clue}'
    },
    {
        'type': 'testimony',
        'name': '邻居证词',
        'description': '邻居提供的证词',
        'clues': ['争吵声', '陌生人', '时间'],
        'hint': '邻居称听到了{clue}'
    },
    {
        'type': 'testimony',
        'name': '保安证词',
        'description': '保安提供的证词',
        'clues': ['监控', '出入记录', '可疑人员'],
        'hint': '保安提到了{clue}'
    },
    {
        'type': 'document',
        'name': '日记',
        'description': '受害者的私人日记',
        'clues': ['债务', '秘密', '约会'],
        'hint': '日记中提到了{clue}'
    },
    {
        'type': 'document',
        'name': '手机',
        'description': '受害者的手机',
        'clues': ['通话记录', '短信', '照片'],
        'hint': '手机里有{clue}'
    }
]

SHALLOW_EVIDENCE_TEMPLATES = [
    {
        'type': 'report',
        'name': '血迹鉴定报告',
        'required_clue': '血迹',
        'description': '法医对血迹的鉴定结果',
        'clues': ['DNA', '血型', '嫌疑人'],
        'hint': '血迹属于{person}，血型为{blood_type}型',
        'reveals_person': True
    },
    {
        'type': 'report',
        'name': '指纹鉴定报告',
        'required_clue': '指纹',
        'description': '指纹比对结果',
        'clues': ['匹配', '嫌疑人', '数据库'],
        'hint': '指纹与{person}的指纹匹配',
        'reveals_person': True
    },
    {
        'type': 'report',
        'name': '监控录像',
        'required_clue': '监控',
        'description': '案发现场附近的监控录像',
        'clues': ['时间', '人物', '车辆'],
        'hint': '录像显示{person}在{time}出现在现场附近',
        'reveals_person': True
    },
    {
        'type': 'document',
        'name': '通话记录',
        'required_clue': '通话记录',
        'description': '受害者的通话记录',
        'clues': ['联系人', '时间', '地点'],
        'hint': '{time}与{person}有过通话',
        'reveals_person': True
    },
    {
        'type': 'report',
        'name': 'DNA鉴定报告',
        'required_clue': 'DNA',
        'description': 'DNA检测结果',
        'clues': ['匹配', '亲属', '数据库'],
        'hint': 'DNA与{person}匹配度达99.9%',
        'reveals_person': True
    }
]

DEEP_EVIDENCE_TEMPLATES = [
    {
        'type': 'report',
        'name': '完整尸检报告',
        'required_clues': ['血迹', 'DNA'],
        'description': '详细的法医尸检报告',
        'clues': ['死因', '时间', '凶手'],
        'hint': '受害者死于{cause}，死亡时间约为{time}',
        'is_key': True
    },
    {
        'type': 'document',
        'name': '合同',
        'required_clues': ['债务', '秘密'],
        'description': '一份关键合同',
        'clues': ['签名', '金额', '日期'],
        'hint': '{person}签署了一份金额为{amount}的合同',
        'reveals_person': True,
        'is_key': True
    },
    {
        'type': 'testimony',
        'name': '关键证人证词',
        'required_clues': ['陌生人', '可疑人员'],
        'description': '一位关键证人的证词',
        'clues': ['描述', '时间', '证据'],
        'hint': '证人看到{person}在现场附近出现',
        'reveals_person': True,
        'is_key': True
    }
]

NAMES = [
    '张伟', '李明', '王芳', '刘洋', '陈静', '杨帆', '赵磊', '黄婷', '周强', '吴敏',
    '徐伟', '孙丽', '马涛', '朱燕', '胡军', '林娜', '何杰', '高琴', '罗刚', '郑琳'
]

OCCUPATIONS = ['职员', '商人', '医生', '教师', '工程师', '服务员', '司机', '律师']

RELATIONS = ['朋友', '同事', '亲属', '邻居', '债主', '客户', '竞争对手']

LOCATION_TYPES = ['公寓', '办公室', '商店', '餐厅', '公园', '车库', '医院', '学校']

def generate_id():
    return str(uuid.uuid4())

def random_choice(items):
    return random.choice(items)

def random_int(min_val, max_val):
    return random.randint(min_val, max_val)

def shuffle_array(arr):
    shuffled = arr.copy()
    random.shuffle(shuffled)
    return shuffled

def generate_city(city_name):
    districts = ['市中心', '东区', '西区', '南区', '北区']
    locations = []
    
    for district in districts:
        for _ in range(random_int(3, 5)):
            location_type = random_choice(LOCATION_TYPES)
            locations.append({
                'id': generate_id(),
                'name': f'{district}{location_type}',
                'type': location_type,
                'district': district,
                'description': f'位于{district}的{location_type}'
            })
    
    return {
        'id': generate_id(),
        'name': city_name,
        'districts': districts,
        'locations': locations,
        'created_at': datetime.now().isoformat()
    }

def validate_evidences(case_data):
    victim_name = case_data.get('victim', {}).get('name', '')
    suspect_name = case_data.get('suspect', {}).get('name', '')
    location_name = case_data.get('location', {}).get('name', '')
    
    for evidence in case_data['evidences']:
        hint = evidence.get('hint', '')
        name = evidence.get('name', '')
        clues = evidence.get('clues', [])
        required_clue = evidence.get('required_clue', '')
        required_clues = evidence.get('required_clues', [])
        
        searchable_keywords = []
        
        if victim_name and (victim_name in hint or victim_name in name):
            searchable_keywords.append(victim_name)
        if suspect_name and (suspect_name in hint or suspect_name in name):
            searchable_keywords.append(suspect_name)
        if location_name and (location_name in hint or location_name in name):
            searchable_keywords.append(location_name)
        
        missing_keywords = []
        for keyword in searchable_keywords:
            can_find = False
            
            if keyword in name or keyword in hint:
                can_find = True
            
            if not can_find and isinstance(clues, list):
                for clue in clues:
                    if keyword in clue or clue in keyword:
                        can_find = True
                        break
            
            if not can_find and isinstance(required_clues, list):
                for clue in required_clues:
                    if keyword in clue or clue in keyword:
                        can_find = True
                        break
            
            if not can_find and required_clue:
                if keyword in required_clue or required_clue in keyword:
                    can_find = True
            
            if not can_find:
                missing_keywords.append(keyword)
        
        if missing_keywords:
            print(f"\n⚠️ 警告：证据 '{name}' 的提示中提到了以下关键词，但无法通过搜索找到:")
            for kw in missing_keywords:
                print(f"   - '{kw}'")
                if not isinstance(clues, list):
                    clues = []
                if kw not in clues:
                    clues.append(kw)
            evidence['clues'] = clues
            print(f"   ✅ 已自动修复：添加 {missing_keywords} 到 clues 列表")
    
    return case_data

def generate_case(city_data):
    case_type = random_choice(CASE_TYPES)
    title = random_choice(CASE_TITLES[case_type])
    description = CASE_DESCRIPTIONS[case_type]
    
    victim = {
        'id': generate_id(),
        'name': random_choice(NAMES),
        'occupation': random_choice(OCCUPATIONS),
        'role': 'victim',
        'revealed': True
    }
    
    suspect = {
        'id': generate_id(),
        'name': random_choice(NAMES),
        'occupation': random_choice(OCCUPATIONS),
        'role': 'suspect',
        'relation': random_choice(RELATIONS),
        'revealed': False,
        'is_real': True
    }
    
    other_npcs = []
    for _ in range(random_int(1, 3)):
        other_npcs.append({
            'id': generate_id(),
            'name': random_choice(NAMES),
            'occupation': random_choice(OCCUPATIONS),
            'role': 'witness',
            'relation': random_choice(RELATIONS),
            'revealed': False,
            'is_real': False
        })
    
    location = random_choice(city_data['locations'])
    
    evidences = generate_layered_evidences(location, victim, suspect)
    
    case = {
        'id': generate_id(),
        'type': case_type,
        'title': title,
        'description': description,
        'difficulty': random_choice(['easy', 'medium', 'hard']),
        'status': 'pending',
        'city_id': city_data['id'],
        'location': location,
        'victim': victim,
        'suspect': suspect,
        'other_npcs': other_npcs,
        'evidences': evidences,
        'created_at': datetime.now().isoformat()
    }
    
    validate_evidences(case)
    
    return case

def generate_layered_evidences(location, victim, suspect):
    evidences = []
    
    surface_count = random_int(3, 5)
    shuffled_surface = shuffle_array(SURFACE_EVIDENCE_TEMPLATES)
    for i in range(surface_count):
        template = shuffled_surface[i]
        clue = random_choice(template['clues'])
        
        evidences.append({
            'id': generate_id(),
            'name': template['name'],
            'type': template['type'],
            'level': EVIDENCE_LEVELS['surface'],
            'description': template['description'],
            'hint': template['hint'].replace('{clue}', clue),
            'clues': template['clues'],
            'location_id': location['id'],
            'related_person_id': None,
            'is_key': False,
            'discovered': True,
            'analyzed': False,
            'required_clue': None,
            'reveals_person': False,
            'person_info': None
        })
    
    shuffled_shallow = shuffle_array(SHALLOW_EVIDENCE_TEMPLATES)
    for template in shuffled_shallow[:random_int(2, 3)]:
        person_name = suspect['name'] if random.random() > 0.5 else victim['name']
        blood_types = ['A', 'B', 'AB', 'O']
        clue = random_choice(template['clues'])
        
        evidences.append({
            'id': generate_id(),
            'name': template['name'],
            'type': template['type'],
            'level': EVIDENCE_LEVELS['shallow'],
            'description': template['description'],
            'hint': template['hint'].replace('{clue}', clue)\
                                    .replace('{person}', person_name)\
                                    .replace('{blood_type}', random_choice(blood_types))\
                                    .replace('{time}', f'{random_int(1, 23)}:{random_int(0, 59):02d}'),
            'clues': template['clues'],
            'location_id': location['id'],
            'related_person_id': suspect['id'] if template['reveals_person'] else None,
            'is_key': False,
            'discovered': False,
            'analyzed': False,
            'required_clue': template['required_clue'],
            'reveals_person': template['reveals_person'],
            'person_info': suspect if template['reveals_person'] else None
        })
    
    shuffled_deep = shuffle_array(DEEP_EVIDENCE_TEMPLATES)
    for template in shuffled_deep[:random_int(1, 2)]:
        causes = ['钝器击打', '利器刺伤', '窒息', '中毒']
        reveals_person = template.get('reveals_person', False)
        
        evidences.append({
            'id': generate_id(),
            'name': template['name'],
            'type': template['type'],
            'level': EVIDENCE_LEVELS['deep'],
            'description': template['description'],
            'hint': template['hint'].replace('{person}', suspect['name'])\
                                    .replace('{cause}', random_choice(causes))\
                                    .replace('{time}', f'{random_int(1, 23)}:{random_int(0, 59):02d}')\
                                    .replace('{amount}', f'{random_int(10, 100)}万'),
            'clues': template['clues'],
            'location_id': location['id'],
            'related_person_id': suspect['id'] if reveals_person else None,
            'is_key': template.get('is_key', False),
            'discovered': False,
            'analyzed': False,
            'required_clue': template['required_clues'],
            'reveals_person': reveals_person,
            'person_info': suspect if reveals_person else None
        })
    
    return evidences

def search_by_clue(case_data, keyword):
    normalized_keyword = keyword.strip()
    if not normalized_keyword:
        return []
    
    newly_discovered = []
    
    # 获取案件中涉及的关键名称（人名、地名等）
    victim_name = case_data.get('victim', {}).get('name', '')
    suspect_name = case_data.get('suspect', {}).get('name', '')
    location_name = case_data.get('location', {}).get('name', '')
    
    for evidence in case_data['evidences']:
        if evidence['discovered']:
            continue
        
        required_clue = evidence.get('required_clue')
        required_clues = evidence.get('required_clues', [])
        evidence_hint = evidence.get('hint', '')
        evidence_name = evidence.get('name', '')
        evidence_description = evidence.get('description', '')
        evidence_clues = evidence.get('clues', [])
        
        matched = False
        
        # 1. 匹配证据名称（最优先）
        if normalized_keyword in evidence_name or evidence_name in normalized_keyword:
            matched = True
        
        # 2. 匹配证据描述
        if not matched:
            if normalized_keyword in evidence_description or evidence_description in normalized_keyword:
                matched = True
        
        # 3. 匹配证据提示内容（包含所有提到的人名、地名、物品名等）
        if not matched:
            if normalized_keyword in evidence_hint or evidence_hint in normalized_keyword:
                matched = True
        
        # 4. 匹配证据自带的线索词列表
        if not matched and isinstance(evidence_clues, list):
            for clue in evidence_clues:
                if normalized_keyword in clue or clue in normalized_keyword:
                    matched = True
                    break
        
        # 5. 匹配预设的解锁线索词（required_clue/required_clues）
        if not matched:
            if isinstance(required_clues, list):
                for clue in required_clues:
                    if normalized_keyword in clue or clue in normalized_keyword:
                        matched = True
                        break
            elif required_clue:
                if normalized_keyword in required_clue or required_clue in normalized_keyword:
                    matched = True
        
        # 6. 匹配受害者名字
        if not matched and victim_name:
            if normalized_keyword in victim_name or victim_name in normalized_keyword:
                matched = True
        
        # 7. 匹配嫌疑人名字
        if not matched and suspect_name:
            if normalized_keyword in suspect_name or suspect_name in normalized_keyword:
                matched = True
        
        # 8. 匹配地点名称
        if not matched and location_name:
            if normalized_keyword in location_name or location_name in normalized_keyword:
                matched = True
        
        if matched:
            evidence['discovered'] = True
            newly_discovered.append(evidence)
            
            if evidence.get('reveals_person') and evidence.get('person_info'):
                evidence['person_info']['revealed'] = True
                
                if case_data['suspect']['id'] == evidence['person_info']['id']:
                    case_data['suspect']['revealed'] = True
                else:
                    for npc in case_data.get('other_npcs', []):
                        if npc['id'] == evidence['person_info']['id']:
                            npc['revealed'] = True
                            break
    
    return newly_discovered

def validate_accusation(case_data, suspect_id):
    return case_data['suspect']['id'] == suspect_id