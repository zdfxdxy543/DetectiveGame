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
    '徐伟', '孙丽', '马涛', '朱燕', '胡军', '林娜', '何杰', '高琴', '罗刚', '郑琳',
    '冯涛', '许敏', '杨浩', '唐静', '谢丽', '韩磊', '曹芳', '蒋伟', '邓燕', '肖强'
]

OCCUPATIONS = ['职员', '商人', '医生', '教师', '工程师', '服务员', '司机', '律师',
               '厨师', '警察', '护士', '记者', '学生', '退休人员', '自由职业者']

RELATIONS = ['朋友', '同事', '亲属', '邻居', '债主', '客户', '竞争对手', 
             '前同事', '老同学', '生意伙伴', '房东', '租客']

LOCATION_TYPES = ['公寓', '办公室', '商店', '餐厅', '公园', '车库', '医院', '学校']

# NPC角色类型
NPC_ROLES = ['witness', 'neighbor', 'colleague', 'friend', 'family_member', 
             'shopkeeper', 'security_guard', 'delivery_person', 'cleaner']

# NPC背景故事模板
NPC_BACKSTORY_TEMPLATES = {
    'witness': [
        '在案发当天正好路过现场，看到了一些可疑情况',
        '是附近店铺的常客，对周边环境很熟悉',
        '在附近散步时听到了奇怪的声音',
        '从窗户看到了案发经过的一部分'
    ],
    'neighbor': [
        '住在受害者隔壁，经常和受害者打招呼',
        '最近几天注意到有陌生人出入受害者家',
        '听到过受害者家中有争吵声',
        '知道受害者最近有些不对劲'
    ],
    'colleague': [
        '和受害者在同一家公司工作',
        '最近和受害者有工作上的合作',
        '知道受害者最近的工作压力很大',
        '见过受害者和某人有争执'
    ],
    'friend': [
        '和受害者是多年好友',
        '最近刚和受害者见过面',
        '知道受害者的一些秘密',
        '对受害者的人际关系比较了解'
    ],
    'family_member': [
        '是受害者的亲属',
        '经常和受害者联系',
        '知道受害者最近的财务状况',
        '对受害者的感情生活有所了解'
    ],
    'shopkeeper': [
        '在附近开了一家小店',
        '受害者是店里的常客',
        '记得受害者最后一次来店里的情况',
        '可能见过可疑人员'
    ],
    'security_guard': [
        '负责案发地点的安保工作',
        '记得案发当天的出入情况',
        '查看过监控录像',
        '注意到一些异常情况'
    ],
    'delivery_person': [
        '案发当天给受害者送过包裹',
        '记得当时的情况',
        '可能见过其他人',
        '对当时的环境有印象'
    ],
    'cleaner': [
        '负责案发地点的清洁工作',
        '最后一个见到受害者的人之一',
        '注意到现场有一些不寻常的地方',
        '可能发现了一些线索'
    ]
}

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
    
    # 获取所有人物列表
    victim = case_data.get('victim')
    suspect = case_data.get('suspect')
    other_npcs = case_data.get('other_npcs', [])
    all_people = []
    if victim:
        all_people.append(victim)
    if suspect:
        all_people.append(suspect)
    all_people.extend(other_npcs)
    
    for evidence in case_data['evidences']:
        # 如果证据没有关联人物，随机分配一个
        if not evidence.get('person_info') and all_people:
            # 根据证据等级决定是否关联人物
            level = evidence.get('level', 1)
            # Level 1: 30%概率关联人物
            # Level 2: 70%概率关联人物
            # Level 3: 100%概率关联人物
            probability = 0.3 if level == 1 else 0.7 if level == 2 else 1.0
            
            if random.random() <= probability:
                person = random_choice(all_people)
                evidence['person_info'] = person
                evidence['related_person_id'] = person['id']
        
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

def generate_case(city_data, use_llm=True):
    print("\n=== 生成案件 ===")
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
    
    # 使用LLM生成NPC（带回退机制）
    case_info = {
        'victim': victim,
        'suspect': suspect,
        'location': city_data['locations'][0] if city_data['locations'] else {'name': '未知地点'}
    }
    other_npcs = generate_npcs_with_fallback(case_info, use_llm)
    
    location = random_choice(city_data['locations'])
    
    evidences = generate_layered_evidences(location, victim, suspect, other_npcs)
    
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

def generate_npc_statements(role, victim_name, suspect_name):
    """为NPC生成预设的对话语句"""
    statements = {
        'witness': [
            f"我当时就在附近，看到{victim_name}一个人走进了那栋楼。",
            "那天晚上我听到了一声尖叫，但不敢出去看。",
            "我好像看到一个人影从现场跑出来，但没看清楚是谁。",
            f"{victim_name}平时看起来人挺好的，没想到会发生这种事。"
        ],
        'neighbor': [
            f"{victim_name}是个挺安静的人，很少和邻居打交道。",
            "前几天我看到有个陌生人来找{victim_name}，他们好像吵了一架。",
            "那天晚上大概10点左右，我听到隔壁有很大的响声。",
            f"我记得{victim_name}提到过他有个{random_choice(['朋友', '同事', '亲戚'])}最近不太对劲。"
        ],
        'colleague': [
            f"{victim_name}工作很努力，最近好像在忙一个大项目。",
            "我听说他和{suspect_name}在工作上有一些分歧。",
            f"{victim_name}那天下午看起来很烦躁，好像有心事。",
            "公司里没人想到会发生这种事，大家都很震惊。"
        ],
        'friend': [
            f"{victim_name}和我认识很多年了，他是个值得信赖的人。",
            "他最近确实有些不对劲，问他也不说发生了什么。",
            f"我知道他和{suspect_name}以前关系不错，但最近好像疏远了。",
            "出事前一天我们还一起吃饭，他说感觉有人在跟踪他。"
        ],
        'family_member': [
            f"{victim_name}是个孝顺的孩子，经常回家看望父母。",
            "他最近经济上有些困难，可能是因为投资失败了。",
            "我们家人都很担心他，他最近总是躲着我们。",
            f"他提到过{suspect_name}，说那个人一直在纠缠他。"
        ],
        'shopkeeper': [
            f"{victim_name}经常来我店里买东西，是个老顾客了。",
            "他最后一次来是上周，买了一些日用品，看起来很正常。",
            "我记得那天有个男人跟着他进来，在门口站了很久。",
            "那个人看起来有点可疑，但我没太在意。"
        ],
        'security_guard': [
            f"{victim_name}那天晚上9点左右进入了小区，我记得很清楚。",
            "大概10点半的时候，有个人匆匆忙忙地跑了出去。",
            "监控录像应该能看到更多细节，需要我帮你调出来吗？",
            "那个人穿着黑色外套，戴着帽子，看不清脸。"
        ],
        'delivery_person': [
            f"我那天给{victim_name}送了一个包裹，是下午3点左右。",
            "他当时在家，签收的时候看起来挺正常的。",
            "我离开的时候看到楼下有辆黑色轿车，好像在等着什么。",
            "那个地址我送过很多次，从来没出过问题。"
        ],
        'cleaner': [
            f"我每天都会去{victim_name}家打扫，那天也不例外。",
            "下午打扫的时候一切正常，没想到晚上就出事了。",
            "我注意到客厅的窗户没关严，当时还提醒过他。",
            "他家里很整洁，不像是会有陌生人来的样子。"
        ]
    }
    
    return random_choice(statements.get(role, ["我没什么好说的。"]))

def generate_npcs_with_fallback(case_info, use_llm=True):
    """生成案件相关人员，优先使用LLM，失败时使用本地模板"""
    victim = case_info.get('victim', {})
    suspect = case_info.get('suspect', {})
    victim_name = victim.get('name', '')
    suspect_name = suspect.get('name', '')
    
    # 如果启用LLM，先尝试使用LLM生成
    if use_llm:
        try:
            from llm_service import generate_npcs_with_llm
            llm_result = generate_npcs_with_llm(case_info)
            
            if llm_result and llm_result.get('npcs'):
                print(f"\n✅ LLM成功生成了 {len(llm_result['npcs'])} 个NPC")
                npcs = []
                for npc_data in llm_result['npcs']:
                    npcs.append({
                        'id': generate_id(),
                        'name': npc_data.get('name', ''),
                        'occupation': npc_data.get('occupation', ''),
                        'role': npc_data.get('role', 'witness'),
                        'relation': npc_data.get('relation', ''),
                        'revealed': False,
                        'is_real': False,
                        'background': npc_data.get('background', ''),
                        'statements': npc_data.get('statements', [])
                    })
                return npcs
            else:
                print("⚠️ LLM返回为空，使用本地生成...")
        except Exception as e:
            print(f"⚠️ LLM NPC生成失败: {e}，使用本地生成...")
    
    # 回退到本地模板生成
    return generate_npcs_locally(victim_name, suspect_name)

def generate_npcs_locally(victim_name, suspect_name):
    """使用本地模板生成NPC"""
    other_npcs = []
    available_roles = NPC_ROLES.copy()
    used_names = [victim_name, suspect_name]
    
    for _ in range(random_int(3, 5)):
        role = random_choice(available_roles)
        available_roles.remove(role) if len(available_roles) > 1 else None
        
        # 确保名字不重复
        npc_names = [n for n in NAMES if n not in used_names]
        npc_name = random_choice(npc_names) if npc_names else random_choice(NAMES)
        used_names.append(npc_name)
        
        # 根据角色类型选择合适的职业
        role_occupations = {
            'neighbor': ['职员', '教师', '退休人员'],
            'colleague': ['职员', '工程师', '商人'],
            'friend': ['职员', '自由职业者', '商人'],
            'family_member': ['职员', '医生', '教师'],
            'shopkeeper': ['商人'],
            'security_guard': ['警察'],
            'delivery_person': ['司机'],
            'cleaner': ['服务员'],
            'witness': ['职员', '学生', '退休人员']
        }
        
        occupation = random_choice(role_occupations.get(role, OCCUPATIONS))
        
        # 获取背景故事
        backstories = NPC_BACKSTORY_TEMPLATES.get(role, [])
        backstory = random_choice(backstories) if backstories else '暂无信息'
        
        other_npcs.append({
            'id': generate_id(),
            'name': npc_name,
            'occupation': occupation,
            'role': role,
            'relation': random_choice(RELATIONS),
            'revealed': False,
            'is_real': False,
            'background': backstory,
            'statements': generate_npc_statements(role, victim_name, suspect_name)
        })
    
    return other_npcs

def generate_layered_evidences(location, victim, suspect, other_npcs=None):
    evidences = []
    other_npcs = other_npcs or []
    
    # 所有可能关联的人物
    all_people = [victim, suspect] + other_npcs
    print(f"可用人物: {[p['name'] for p in all_people]}")
    
    # 生成现场证据（Level 1）- 这些是基础证据，可直接发现
    surface_count = random_int(3, 5)
    shuffled_surface = shuffle_array(SURFACE_EVIDENCE_TEMPLATES)
    
    # 存储已生成的现场证据ID，用于建立依赖关系
    surface_evidence_ids = []
    
    for i in range(surface_count):
        template = shuffled_surface[i]
        clue = random_choice(template['clues'])
        evidence_id = generate_id()
        
        # 50%概率让现场证据关联到人物
        person = None
        if random.random() > 0.5 and all_people:
            person = random_choice(all_people)
        
        ev_data = {
            'id': evidence_id,
            'name': template['name'],
            'type': template['type'],
            'level': EVIDENCE_LEVELS['surface'],
            'description': template['description'],
            'hint': template['hint'].replace('{clue}', clue),
            'clues': template['clues'],
            'location_id': location['id'],
            'related_person_id': person['id'] if person else None,
            'is_key': False,
            'discovered': True,
            'analyzed': False,
            'required_clue': None,
            'reveals_person': False,
            'person_info': person,
            'depends_on': []
        }
        
        evidences.append(ev_data)
        surface_evidence_ids.append(evidence_id)
        
        print(f"生成现场证据: {ev_data['name']} - 关联人物: {person['name'] if person else '无'}")
    
    # 添加涉及NPC的现场证据
    if other_npcs:
        npc_evidence_templates = [
            {
                'name': '邻居证词',
                'type': 'testimony',
                'description': '邻居提供的证词',
                'hint': '{npc_name}称听到了争吵声',
                'clues': ['争吵声', '邻居', '{npc_name}']
            },
            {
                'name': '保安记录',
                'type': 'document',
                'description': '保安的值班记录',
                'hint': '{npc_name}记录了{time}有人出入',
                'clues': ['记录', '保安', '{npc_name}']
            },
            {
                'name': '监控录像',
                'type': 'report',
                'description': '监控摄像头拍摄的画面',
                'hint': '录像显示{npc_name}在{time}经过现场',
                'clues': ['监控', '录像', '{npc_name}']
            }
        ]
        
        for template in npc_evidence_templates[:random_int(1, 2)]:
            npc = random_choice(other_npcs)
            clues = [c.replace('{npc_name}', npc['name']) for c in template['clues']]
            evidence_id = generate_id()
            
            evidences.append({
                'id': evidence_id,
                'name': template['name'],
                'type': template['type'],
                'level': EVIDENCE_LEVELS['surface'],
                'description': template['description'],
                'hint': template['hint'].replace('{npc_name}', npc['name'])\
                                        .replace('{time}', f'{random_int(1, 23)}:{random_int(0, 59):02d}'),
                'clues': clues,
                'location_id': location['id'],
                'related_person_id': npc['id'],
                'is_key': False,
                'discovered': True,
                'analyzed': False,
                'required_clue': None,
                'reveals_person': True,
                'person_info': npc,
                'depends_on': []
            })
            
            surface_evidence_ids.append(evidence_id)
    
    # 生成线索证据（Level 2）- 这些证据依赖于现场证据
    shuffled_shallow = shuffle_array(SHALLOW_EVIDENCE_TEMPLATES)
    for template in shuffled_shallow[:random_int(2, 4)]:
        # 随机选择提到的人物（受害者、嫌疑人或其他NPC）
        all_people = [victim, suspect] + other_npcs
        person = random_choice(all_people)
        person_name = person['name']
        
        blood_types = ['A', 'B', 'AB', 'O']
        clue = random_choice(template['clues'])
        
        # 70%的概率让证据关联到人物
        reveals_person = random.random() > 0.3
        
        # 随机选择1-2个现场证据作为依赖
        dependencies = []
        if surface_evidence_ids:
            dependency_count = min(random_int(1, 2), len(surface_evidence_ids))
            shuffled_surface_ids = shuffle_array(surface_evidence_ids.copy())
            dependencies = shuffled_surface_ids[:dependency_count]
        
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
            'clues': template['clues'] + [person_name],
            'location_id': location['id'],
            'related_person_id': person['id'],
            'is_key': False,
            'discovered': False,
            'analyzed': False,
            'required_clue': template['required_clue'],
            'reveals_person': reveals_person,
            'person_info': person,
            'depends_on': dependencies
        })
    
    # 添加涉及NPC的线索证据
    if other_npcs:
        npc_clue_templates = [
            {
                'name': '{npc_name}的证词',
                'type': 'testimony',
                'required_clue': '{npc_name}',
                'description': '{npc_name}提供的详细证词',
                'hint': '{npc_name}说看到{person_name}在案发时间出现在现场附近',
                'clues': ['证词', '{npc_name}', '{person_name}']
            },
            {
                'name': '{npc_name}的陈述',
                'type': 'document',
                'required_clue': '{npc_name}',
                'description': '{npc_name}的书面陈述',
                'hint': '{npc_name}声称听到了{victim_name}的呼救声',
                'clues': ['陈述', '{npc_name}', '{victim_name}']
            }
        ]
        
        for template in npc_clue_templates[:random_int(1, 2)]:
            npc = random_choice(other_npcs)
            mentioned_person = random_choice([victim, suspect])
            
            clues = [c.replace('{npc_name}', npc['name']) 
                      .replace('{person_name}', mentioned_person['name'])
                      .replace('{victim_name}', victim['name']) 
                     for c in template['clues']]
            
            # 随机选择1个现场证据作为依赖
            npc_dependencies = []
            if surface_evidence_ids:
                npc_dependencies = [random_choice(surface_evidence_ids)]
            
            evidences.append({
                'id': generate_id(),
                'name': template['name'].replace('{npc_name}', npc['name']),
                'type': template['type'],
                'level': EVIDENCE_LEVELS['shallow'],
                'description': template['description'].replace('{npc_name}', npc['name']),
                'hint': template['hint'].replace('{npc_name}', npc['name'])\
                                        .replace('{person_name}', mentioned_person['name'])\
                                        .replace('{victim_name}', victim['name']),
                'clues': clues,
                'location_id': location['id'],
                'related_person_id': npc['id'],
                'is_key': False,
                'discovered': False,
                'analyzed': False,
                'required_clue': npc['name'],
                'reveals_person': True,
                'person_info': npc,
                'depends_on': npc_dependencies
            })
    
    # 生成关键证据（Level 3）- 这些证据依赖于线索证据
    shuffled_deep = shuffle_array(DEEP_EVIDENCE_TEMPLATES)
    
    # 获取所有Level 2证据的ID作为关键证据的潜在依赖
    shallow_evidence_ids = [ev['id'] for ev in evidences if ev['level'] == EVIDENCE_LEVELS['shallow']]
    
    # 所有可能关联的人物
    all_people = [victim, suspect] + other_npcs
    
    for template in shuffled_deep[:random_int(1, 2)]:
        causes = ['钝器击打', '利器刺伤', '窒息', '中毒']
        reveals_person = template.get('reveals_person', False)
        
        # 随机选择关联的人物（不再固定为嫌疑人）
        person = random_choice(all_people)
        person_name = person['name']
        
        # 关键证据依赖于2-3个线索证据
        deep_dependencies = []
        if shallow_evidence_ids:
            dependency_count = min(random_int(2, 3), len(shallow_evidence_ids))
            shuffled_shallow_ids = shuffle_array(shallow_evidence_ids.copy())
            deep_dependencies = shuffled_shallow_ids[:dependency_count]
        
        evidences.append({
            'id': generate_id(),
            'name': template['name'],
            'type': template['type'],
            'level': EVIDENCE_LEVELS['deep'],
            'description': template['description'],
            'hint': template['hint'].replace('{person}', person_name)\
                                    .replace('{cause}', random_choice(causes))\
                                    .replace('{time}', f'{random_int(1, 23)}:{random_int(0, 59):02d}')\
                                    .replace('{amount}', f'{random_int(100, 500)}万'),
            'clues': template['clues'] + [person_name],
            'location_id': location['id'],
            'related_person_id': person['id'],
            'is_key': template.get('is_key', False),
            'discovered': False,
            'analyzed': False,
            'required_clue': template['required_clues'],
            'reveals_person': reveals_person,
            'person_info': person,
            'depends_on': deep_dependencies
        })
    
    return evidences

def search_by_clue(case_data, keyword):
    normalized_keyword = keyword.strip()
    if not normalized_keyword:
        return []
    
    newly_discovered = []
    
    # 获取已发现的证据ID列表（用于依赖检查）
    discovered_evidence_ids = set()
    for ev in case_data['evidences']:
        if ev.get('discovered', False):
            discovered_evidence_ids.add(ev['id'])
    
    # 获取案件中涉及的关键名称（人名、地名等）
    victim_name = case_data.get('victim', {}).get('name', '')
    suspect_name = case_data.get('suspect', {}).get('name', '')
    location_name = case_data.get('location', {}).get('name', '')
    
    # 标记是否搜索的是人名
    is_searching_person = False
    
    # 首先检查是否搜索的是人名，如果是则直接揭示该人物
    # 搜索嫌疑人
    if suspect_name and (normalized_keyword in suspect_name or suspect_name in normalized_keyword):
        is_searching_person = True
        if not case_data['suspect'].get('revealed', False):
            case_data['suspect']['revealed'] = True
    
    # 搜索受害者
    if victim_name and (normalized_keyword in victim_name or victim_name in normalized_keyword):
        is_searching_person = True
    
    # 搜索其他NPC
    for npc in case_data.get('other_npcs', []):
        npc_name = npc.get('name', '')
        if npc_name and (normalized_keyword in npc_name or npc_name in normalized_keyword):
            is_searching_person = True
            if not npc.get('revealed', False):
                npc['revealed'] = True
    
    # 如果搜索的是人名，只揭示人物，不搜索证据
    if is_searching_person:
        return []
    
    for evidence in case_data['evidences']:
        if evidence['discovered']:
            continue
        
        required_clue = evidence.get('required_clue')
        required_clues = evidence.get('required_clues', [])
        evidence_hint = evidence.get('hint', '')
        evidence_name = evidence.get('name', '')
        evidence_description = evidence.get('description', '')
        evidence_clues = evidence.get('clues', [])
        depends_on = evidence.get('depends_on', [])
        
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
        
        # 9. 匹配其他NPC名字
        if not matched:
            for npc in case_data.get('other_npcs', []):
                npc_name = npc.get('name', '')
                if npc_name and (normalized_keyword in npc_name or npc_name in normalized_keyword):
                    matched = True
                    break
        
        # 10. 检查依赖条件是否满足
        if matched and depends_on:
            all_dependencies_met = True
            for dep_id in depends_on:
                if dep_id not in discovered_evidence_ids:
                    all_dependencies_met = False
                    break
            if not all_dependencies_met:
                matched = False
        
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