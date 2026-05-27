import random
import uuid
from datetime import datetime

# ==================== 常量定义 ====================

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

NAMES = [
    '张伟', '李明', '王芳', '刘洋', '陈静', '杨帆', '赵磊', '黄婷', '周强', '吴敏',
    '徐伟', '孙丽', '马涛', '朱燕', '胡军', '林娜', '何杰', '高琴', '罗刚', '郑琳',
    '冯涛', '许敏', '杨浩', '唐静', '谢丽', '韩磊', '曹芳', '蒋伟', '邓燕', '肖强'
]

OCCUPATIONS = ['职员', '商人', '医生', '教师', '工程师', '服务员', '司机', '律师',
               '厨师', '警察', '护士', '记者', '学生', '退休人员', '自由职业者']

RELATIONS = ['朋友', '同事', '亲属', '邻居', '债主', '客户', '竞争对手', 
             '前同事', '老同学', '生意伙伴', '房东', '租客']

LOCATION_TYPES = ['公寓', '办公室', '商店', '餐厅', '公园', '车库', '医院', '学校']

# ==================== 工具函数 ====================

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

# ==================== 城市生成 ====================

def generate_city(city_name):
    districts = ['市中心', '东区', '西区', '南区', '北区']
    locations = []
    residents = []
    
    for district in districts:
        # 生成地点
        for _ in range(random_int(3, 5)):
            location_type = random_choice(LOCATION_TYPES)
            locations.append({
                'id': generate_id(),
                'name': f'{district}{location_type}',
                'type': location_type,
                'district': district,
                'description': f'位于{district}的{location_type}'
            })
        
        # 生成居民
        for _ in range(random_int(4, 6)):
            residents.append({
                'id': generate_id(),
                'name': random_choice(NAMES),
                'occupation': random_choice(OCCUPATIONS),
                'age': random_int(18, 70),
                'district': district,
                'relations': []
            })
    
    # 生成人物关系
    for _ in range(len(residents) // 2):
        person1 = random_choice(residents)
        person2 = random_choice([r for r in residents if r['id'] != person1['id']])
        
        if not any(rel['targetId'] == person2['id'] for rel in person1['relations']):
            relation_type = random_choice(RELATIONS)
            person1['relations'].append({
                'targetId': person2['id'],
                'type': relation_type,
                'description': f"{person1['name']}和{person2['name']}是{relation_type}"
            })
            person2['relations'].append({
                'targetId': person1['id'],
                'type': relation_type,
                'description': f"{person2['name']}和{person1['name']}是{relation_type}"
            })
    
    return {
        'id': generate_id(),
        'name': city_name,
        'districts': [{'name': d, 'locations': [loc for loc in locations if loc['district'] == d], 'residents': [res for res in residents if res['district'] == d]} for d in districts],
        'locations': locations,
        'residents': residents,
        'created_at': datetime.now().isoformat()
    }

# ==================== 五步骤案件生成流程 ====================

def generate_case_with_workflow(city_data):
    """
    五步骤案件生成流程：
    Step 1: 生成核心人物（受害者、凶手、嫌疑人）和作案方式
    Step 2: 生成案发现场环境和物品
    Step 3: 生成证据链
    Step 4: 生成人物详细信息
    Step 5: 设计可视化布局并校验案件
    """
    from llm_service import (
        generate_case_core_with_llm,
        generate_crime_scene_with_llm,
        generate_evidence_chain_with_llm,
        generate_person_info_with_llm,
        design_scene_layout_with_llm,
        validate_case_with_llm
    )
    
    print("\n" + "="*70)
    print("🚀 开始五步骤案件生成流程")
    print("="*70)
    
    # ==================== Step 1: 生成核心人物和作案方式 ====================
    print("\n📋 Step 1: 生成核心人物和作案方式...")
    case_core = generate_case_core_with_llm(city_data)
    
    if not case_core:
        print("❌ LLM生成核心情节失败，使用备用方案")
        case_core = generate_case_core_fallback(city_data)
    
    print(f"   ✅ 案件类型: {case_core.get('case_type')}")
    print(f"   ✅ 受害者: {case_core.get('victim', {}).get('name')}")
    print(f"   ✅ 凶手: {case_core.get('murderer', {}).get('name')}")
    print(f"   ✅ 嫌疑人数量: {len(case_core.get('suspects', []))}")
    
    # ==================== Step 2: 生成案发现场环境 ====================
    print("\n📍 Step 2: 生成案发现场环境...")
    crime_scene = generate_crime_scene_with_llm(case_core)
    
    if not crime_scene:
        print("❌ LLM生成现场失败，使用备用方案")
        crime_scene = generate_crime_scene_fallback(case_core)
    
    print(f"   ✅ 现场环境: {crime_scene.get('environment', {}).get('description')[:50]}...")
    print(f"   ✅ 现场物品数量: {len(crime_scene.get('objects', []))}")
    
    # ==================== Step 3: 生成证据链 ====================
    print("\n🔍 Step 3: 生成证据链...")
    evidence_result = generate_evidence_chain_with_llm(case_core, crime_scene)
    
    if not evidence_result:
        print("❌ LLM生成证据链失败，使用备用方案")
        evidence_chain = generate_evidence_chain_fallback(case_core, crime_scene)
    else:
        evidence_chain = evidence_result.get('evidence_chain', [])
    
    for evidence in evidence_chain:
        if 'discovered' not in evidence:
            evidence['discovered'] = False
    
    print(f"   ✅ 证据数量: {len(evidence_chain)}")
    print(f"   ✅ 关键证据: {sum(1 for e in evidence_chain if e.get('is_key'))}")
    print(f"   ✅ 误导证据: {sum(1 for e in evidence_chain if e.get('level') == 4)}")
    
    # ==================== Step 4: 生成人物信息 ====================
    print("\n👥 Step 4: 生成人物详细信息...")
    person_info = generate_person_info_with_llm(case_core)
    
    if not person_info:
        print("❌ LLM生成人物信息失败，使用备用方案")
        person_info = generate_person_info_fallback(case_core)
    
    print(f"   ✅ 受害者背景已生成")
    print(f"   ✅ 凶手证词已生成")
    print(f"   ✅ 嫌疑人信息已生成")
    
    # ==================== Step 5: 设计可视化布局并校验案件 ====================
    print("\n🎨 Step 5: 设计案发现场可视化布局...")
    
    layout_result = design_scene_layout_with_llm(case_core, crime_scene, evidence_chain)
    
    if layout_result and layout_result.get('layout_design'):
        layout_map = {item['name']: item for item in layout_result['layout_design']}
        
        for obj in crime_scene.get('objects', []):
            layout_info = layout_map.get(obj['name'], {})
            obj['x'] = layout_info.get('x', random_int(50, 350))
            obj['y'] = layout_info.get('y', random_int(50, 250))
            obj['width'] = layout_info.get('width', random_int(60, 120))
            obj['height'] = layout_info.get('height', random_int(40, 80))
            obj['radius'] = layout_info.get('radius', random_int(15, 30))
            obj['shape'] = layout_info.get('shape', 'rectangle')
            obj['color'] = layout_info.get('color', '#6B7280')
        
        print(f"   ✅ 可视化布局设计完成！({len(layout_result['layout_design'])}个物品)")
        if layout_result.get('layout_description'):
            print(f"   📝 {layout_result['layout_description'][:60]}...")
    else:
        print("   ⚠️ LLM布局设计失败，使用默认布局")
    
    # 合并所有数据
    case_data = {
        **case_core,
        'crime_scene': crime_scene,
        'evidence_chain': evidence_chain,
        'person_info': person_info,
        'id': generate_id(),
        'created_at': datetime.now().isoformat()
    }
    
    print("\n🔍 校验案件完整性...")
    validation = validate_case_with_llm(case_data)
    
    if validation and validation.get('is_valid'):
        print(f"   ✅ 校验通过！评分: {validation.get('score')}/100")
        if validation.get('suggestions'):
            print(f"   💡 建议: {', '.join(validation.get('suggestions')[:2])}")
    else:
        print("   ⚠️ 校验未完全通过，已使用备用校验逻辑")
        case_data = validate_case_fallback(case_data)
    
    print("\n" + "="*70)
    print("🎉 案件生成完成！")
    print("="*70)
    
    return case_data

# ==================== 备用生成方案（当LLM不可用时） ====================

def generate_case_core_fallback(city_data):
    """备用：随机生成案件核心要素"""
    locations = []
    residents = []
    
    if isinstance(city_data, dict):
        districts = city_data.get('districts', [])
        for district in districts:
            if isinstance(district, dict):
                locations.extend(district.get('locations', []))
                residents.extend(district.get('residents', []))
        if not residents:
            residents = city_data.get('residents', [])
    
    case_type = random_choice(CASE_TYPES)
    
    victim = random_choice(residents) if residents else {
        'id': generate_id(),
        'name': random_choice(NAMES),
        'occupation': random_choice(OCCUPATIONS),
        'age': random_int(25, 60)
    }
    
    other_residents = [r for r in residents if r['id'] != victim.get('id')]
    murderer = random_choice(other_residents) if other_residents else {
        'id': generate_id(),
        'name': random_choice([n for n in NAMES if n != victim.get('name')]),
        'occupation': random_choice(OCCUPATIONS),
        'age': random_int(25, 60)
    }
    
    remaining_residents = [r for r in other_residents if r['id'] != murderer.get('id')]
    suspect_count = min(2, len(remaining_residents))
    suspects = []
    for _ in range(suspect_count):
        if remaining_residents:
            suspect = random_choice(remaining_residents)
            remaining_residents.remove(suspect)
            suspects.append({
                'name': suspect.get('name'),
                'occupation': suspect.get('occupation'),
                'relation_to_victim': random_choice(RELATIONS),
                'reason_for_suspicion': random_choice([
                    '案发时间出现在现场附近',
                    '与受害者有经济纠纷',
                    '案发前与受害者有争吵',
                    '有犯罪前科'
                ])
            })
        else:
            suspects.append({
                'name': random_choice([n for n in NAMES if n not in [victim.get('name'), murderer.get('name')]]),
                'occupation': random_choice(OCCUPATIONS),
                'relation_to_victim': random_choice(RELATIONS),
                'reason_for_suspicion': '案发时间出现在现场附近'
            })
    
    location = random_choice(locations) if locations else {
        'name': '公寓',
        'type': 'residence',
        'description': '普通公寓'
    }
    
    motives = {
        'murder': ['仇杀', '情杀', '财杀', '灭口', '误杀'],
        'theft': ['急需用钱', '收藏癖好', '受人指使', '报复'],
        'fraud': ['贪图钱财', '债务缠身', '诈骗惯犯'],
        'missing_person': ['离家出走', '被绑架', '意外失踪']
    }
    
    methods = {
        'murder': ['刺杀', '毒杀', '勒杀', '钝器击打'],
        'theft': ['撬锁', '爬窗', '内部人员作案', '调包'],
        'fraud': ['虚假投资', '身份盗用', '伪造文件'],
        'missing_person': ['自行出走', '被诱拐', '意外']
    }
    
    return {
        'case_type': case_type,
        'victim': {
            'id': victim.get('id', generate_id()),
            'name': victim.get('name'),
            'occupation': victim.get('occupation'),
            'age': victim.get('age', random_int(25, 60)),
            'description': f"一名{victim.get('occupation')}，生活看似平静"
        },
        'murderer': {
            'id': murderer.get('id', generate_id()),
            'name': murderer.get('name'),
            'occupation': murderer.get('occupation'),
            'age': murderer.get('age', random_int(25, 60)),
            'relation_to_victim': random_choice(RELATIONS),
            'motive': random_choice(motives[case_type]),
            'method': random_choice(methods[case_type])
        },
        'suspects': suspects,
        'location': location,
        'story_summary': f"{victim.get('name')}被发现死于{location.get('name')}，{random_choice(motives[case_type])}动机明显"
    }

def generate_crime_scene_fallback(case_core):
    """备用：随机生成案发现场"""
    location_type = case_core.get('location', {}).get('type', '')
    
    object_templates = {
        'residence': ['桌子', '椅子', '窗户', '门', '沙发', '茶几', '书架', '衣柜'],
        'office': ['办公桌', '电脑', '文件柜', '椅子', '窗户', '门', '书架', '打印机'],
        'restaurant': ['餐桌', '椅子', '吧台', '厨房', '窗户', '垃圾桶', '收银台'],
        'park': ['长椅', '垃圾桶', '树木', '路灯', '小径', '凉亭'],
        'shop': ['货架', '收银台', '橱窗', '仓库', '后门', '监控']
    }
    
    objects = object_templates.get(location_type, object_templates['residence'])
    
    scene_objects = []
    for obj_name in random.sample(objects, min(6, len(objects))):
        scene_objects.append({
            'name': obj_name,
            'description': f"现场的{obj_name}",
            'status': random_choice(['完好', '破损', '移动过', '有痕迹']),
            'has_evidence': random.random() > 0.3
        })
    
    return {
        'environment': {
            'description': f"位于{case_core.get('location', {}).get('name', '')}的案发现场",
            'time_of_day': random_choice(['晚上9点', '凌晨2点', '下午3点', '早上7点']),
            'weather': random_choice(['晴朗', '下雨', '阴天', '刮风']),
            'condition': random_choice(['凌乱', '有打斗痕迹', '门窗破损', '异常安静'])
        },
        'objects': scene_objects
    }

def generate_evidence_chain_fallback(case_core, crime_scene):
    """备用：随机生成证据链"""
    victim = case_core.get('victim', {})
    murderer = case_core.get('murderer', {})
    suspects = case_core.get('suspects', [])
    
    surface_templates = [
        {'name': '指纹', 'type': 'physical', 'description': '现场发现的指纹', 'found_at': '桌子'},
        {'name': '脚印', 'type': 'physical', 'description': '地面的脚印', 'found_at': '地板'},
        {'name': '血迹', 'type': 'physical', 'description': '现场的血迹', 'found_at': '地面'},
        {'name': '毛发', 'type': 'physical', 'description': '掉落的毛发', 'found_at': '沙发'},
        {'name': '手机', 'type': 'digital', 'description': '受害者的手机', 'found_at': '桌子'}
    ]
    
    shallow_templates = [
        {'name': '指纹鉴定报告', 'type': 'report', 'description': '指纹比对结果', 'clues': ['指纹', '鉴定']},
        {'name': '监控录像', 'type': 'digital', 'description': '附近监控', 'clues': ['监控', '录像']},
        {'name': '通话记录', 'type': 'digital', 'description': '手机通话记录', 'clues': ['通话', '记录']}
    ]
    
    deep_templates = [
        {'name': 'DNA鉴定报告', 'type': 'report', 'description': 'DNA检测结果', 'is_key': True, 'clues': ['DNA', '鉴定']},
        {'name': '关键证词', 'type': 'testimony', 'description': '目击者证词', 'is_key': True, 'clues': ['证词', '目击者']}
    ]
    
    misleading_templates = [
        {'name': '可疑物品', 'type': 'physical', 'description': '不属于凶手的物品', 'level': 4, 'clues': ['物品', '可疑']}
    ]
    
    evidence_chain = []
    
    # 表面证据
    for template in random.sample(surface_templates, 3):
        evidence_chain.append({
            **template,
            'id': generate_id(),
            'hint': f"现场发现{template['name']}",
            'clues': [template['name'], template['found_at']],
            'related_person': None,
            'is_key': False,
            'level': 1,
            'discovered': False
        })
    
    # 线索证据
    for template in random.sample(shallow_templates, 2):
        evidence_chain.append({
            **template,
            'id': generate_id(),
            'hint': f"分析发现{template['name']}",
            'related_person': random_choice([murderer.get('name'), suspects[0].get('name')] if suspects else [murderer.get('name')]),
            'is_key': False,
            'level': 2,
            'discovered': False
        })
    
    # 关键证据
    for template in deep_templates:
        evidence_chain.append({
            **template,
            'id': generate_id(),
            'hint': f"关键{template['name']}",
            'related_person': murderer.get('name'),
            'is_key': True,
            'level': 3,
            'discovered': False
        })
    
    # 误导证据
    if suspects:
        evidence_chain.append({
            **random_choice(misleading_templates),
            'id': generate_id(),
            'hint': f"发现可疑{misleading_templates[0]['name']}",
            'related_person': suspects[0].get('name'),
            'is_key': False,
            'level': 4,
            'discovered': False
        })
    
    return evidence_chain

def generate_person_info_fallback(case_core):
    """备用：随机生成人物信息"""
    return {
        'victim_info': {
            'background': '普通市民，生活规律',
            'last_known_activities': '案发当天正常上下班'
        },
        'murderer_info': {
            'name': case_core.get('murderer', {}).get('name'),
            'testimony': '案发时我在家，没有外出',
            'alibi': '声称在家，但无人作证',
            'personality': '性格内向，不善言辞',
            'secret': '有不可告人的秘密'
        },
        'suspects_info': [{
            'name': s.get('name'),
            'testimony': '我当时不在现场',
            'alibi': random_choice(['有朋友作证', '有监控证明', '在家休息']),
            'personality': random_choice(['开朗', '沉默', '急躁']),
            'secret': '有一些个人秘密'
        } for s in case_core.get('suspects', [])]
    }

def validate_case_fallback(case_data):
    """备用：简单校验"""
    evidences = case_data.get('evidence_chain', [])
    key_count = sum(1 for e in evidences if e.get('is_key'))
    misleading_count = sum(1 for e in evidences if e.get('level') == 4)
    
    # 确保至少有2个关键证据
    if key_count < 2:
        print("   ⚠️ 补充关键证据")
        evidences.append({
            'id': generate_id(),
            'name': '关键物证',
            'type': 'physical',
            'description': '指向凶手的关键物证',
            'hint': '关键物证',
            'clues': ['关键', '物证'],
            'related_person': case_data.get('murderer', {}).get('name'),
            'is_key': True,
            'level': 3
        })
    
    # 确保至少有1个误导证据
    if misleading_count < 1 and case_data.get('suspects'):
        print("   ⚠️ 补充误导证据")
        evidences.append({
            'id': generate_id(),
            'name': '误导性物品',
            'type': 'physical',
            'description': '看似指向嫌疑人的物品',
            'hint': '发现可疑物品',
            'clues': ['可疑', '物品'],
            'related_person': case_data.get('suspects')[0].get('name'),
            'is_key': False,
            'level': 4
        })
    
    case_data['evidence_chain'] = evidences
    return case_data

# ==================== 原有generate_case接口（保持兼容） ====================

def generate_case(city_data, use_llm=True):
    """原有接口：生成案件（默认使用LLM）"""
    if use_llm:
        return generate_case_with_workflow(city_data)
    else:
        # 纯随机生成（旧逻辑）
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
            'name': random_choice([n for n in NAMES if n != victim['name']]),
            'occupation': random_choice(OCCUPATIONS),
            'role': 'suspect',
            'relation': random_choice(RELATIONS),
            'revealed': False,
            'is_real': True,
            'background': random_choice([
                '最近因为财务问题和受害者有纠纷',
                '曾经和受害者是好友，后来反目成仇',
                '对受害者的某个秘密有所了解',
                '一直在暗中跟踪受害者'
            ])
        }
        
        location = random_choice(city_data.get('locations', [])) if city_data.get('locations') else {
            'id': generate_id(),
            'name': '公寓',
            'type': 'residence'
        }
        
        return {
            'id': generate_id(),
            'type': case_type,
            'title': title,
            'description': description,
            'difficulty': 'medium',
            'location': location,
            'victim': victim,
            'suspect': suspect,
            'evidences': [],
            'other_npcs': [],
            'created_at': datetime.now().isoformat()
        }

# ==================== 搜索和验证功能 ====================

def search_by_clue(case_data, clue):
    """根据线索搜索证据（禁止通过人名搜索）"""
    found_evidences = []
    clue_lower = clue.lower()
    
    # 获取所有相关人物名字（用于过滤）
    person_names = set()
    
    # 受害者
    victim = case_data.get('victim', {})
    if victim.get('name'):
        person_names.add(victim['name'].lower())
    
    # 凶手
    murderer = case_data.get('murderer', {})
    if murderer.get('name'):
        person_names.add(murderer['name'].lower())
    
    # 嫌疑人列表
    suspects = case_data.get('suspects', [])
    for s in suspects:
        if s.get('name'):
            person_names.add(s['name'].lower())
    
    # 如果搜索关键词是人名，不搜索证据
    if clue_lower in person_names:
        print(f"   ⚠️ 禁止通过人名搜索证据: {clue}")
        return found_evidences
    
    all_evidence_lists = [
        case_data.get('evidences', []),
        case_data.get('evidence_chain', [])
    ]
    
    for evidence_list in all_evidence_lists:
        for evidence in evidence_list:
            if evidence.get('discovered', False):
                continue
                
            clues = evidence.get('clues', [])
            name = evidence.get('name', '').lower()
            hint = evidence.get('hint', '').lower()
            evidence_name = evidence.get('name', '')
            
            matched = False
            if clue_lower in name or clue_lower in hint:
                matched = True
            elif any(clue_lower in str(c).lower() for c in clues):
                matched = True
            elif clue_lower in evidence_name.lower():
                matched = True
            
            if matched:
                evidence['discovered'] = True
                found_evidences.append(evidence)
    
    return found_evidences

def validate_accusation(case_data, accused_name):
    """验证指控是否正确"""
    real_murderer = case_data.get('murderer', {}).get('name', '')
    return accused_name == real_murderer
