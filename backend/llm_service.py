import os
from openai import OpenAI
from dotenv import load_dotenv
import json
import re

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
)

# ==================== Step 1: 生成核心人物和作案方式 ====================

def generate_case_core_with_llm(city_info):
    """使用大模型生成案件核心要素：受害者、凶手、嫌疑人、作案动机和手法"""
    locations = []
    residents = []
    
    if isinstance(city_info, dict):
        districts = city_info.get('districts', [])
        for district in districts:
            locations.extend(district.get('locations', []))
            residents.extend(district.get('residents', []))
    
    location_names = [loc.get('name', '') for loc in locations]
    resident_names = [res.get('name', '') for res in residents[:20]]  # 限制数量
    
    prompt = f"""
你是一名资深侦探小说家，请为一个推理游戏设计案件核心情节。

【可用地点】
{', '.join(location_names)}

【可用人物】
{', '.join(resident_names)}

请设计以下案件要素：

1. **案件类型**：谋杀案、盗窃案、诈骗案、失踪案 中选择一个
2. **受害者**：从可用人物中选择，并描述其背景
3. **凶手**：从可用人物中选择（不能是受害者），并描述其与受害者的关系
4. **嫌疑人**：选择2-3名其他相关人物（用于迷惑玩家）
5. **作案动机**：详细描述凶手的作案动机
6. **作案手法**：详细描述犯罪过程和手法
7. **案发地点**：从可用地点中选择

请按以下JSON格式输出：
{{
  "case_type": "案件类型",
  "victim": {{
    "name": "姓名",
    "occupation": "职业",
    "age": 年龄,
    "description": "背景描述"
  }},
  "murderer": {{
    "name": "姓名",
    "occupation": "职业",
    "age": 年龄,
    "relation_to_victim": "与受害者关系",
    "motive": "作案动机",
    "method": "作案手法"
  }},
  "suspects": [
    {{
      "name": "姓名",
      "occupation": "职业",
      "relation_to_victim": "与受害者关系",
      "reason_for_suspicion": "被怀疑的原因"
    }}
  ],
  "location": {{
    "name": "地点名称",
    "type": "地点类型",
    "description": "地点描述"
  }},
  "story_summary": "整个案件的故事概述"
}}

输出必须是有效的JSON格式，不要包含其他文字。
"""

    try:
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-3.5-turbo"),
            messages=[
                {"role": "system", "content": "你是专业的案件策划专家，擅长设计复杂的犯罪故事。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.8,
            response_format={"type": "json_object"}
        )

        result = response.choices[0].message.content
        return json.loads(result)
    except Exception as e:
        print(f"LLM核心情节生成失败: {e}")
        return None

# ==================== Step 2: 生成案发现场环境 ====================

def generate_crime_scene_with_llm(case_core):
    """使用大模型生成案发现场环境和物品"""
    case_type = case_core.get('case_type', '')
    location = case_core.get('location', {})
    method = case_core.get('murderer', {}).get('method', '')

    prompt = f"""
你是一名犯罪现场勘查专家和室内设计师，请为以下案件设计案发现场。

【案件信息】
- 案件类型：{case_type}
- 案发地点：{location.get('name', '')}
- 地点类型：{location.get('type', '')}
- 作案手法：{method}

【设计要求】
请设计一个真实的、有层次感的案发现场平面图。SVG画布是500x350，你需要为每个物品设计：
- x, y: 物品左上角坐标
- width, height: 物品尺寸（矩形物品）或 radius: 物品半径（圆形物品）
- shape: "rectangle" 或 "circle"
- color: 参考色值（如：桌子用棕色，窗户用浅蓝色等）

【地点类型对应的常见物品布局规律】
- residence/公寓: 门在角落，窗户在墙边，家具（桌、椅、沙发的）中间
- office/办公室: 办公桌靠墙，电脑在桌上，文件柜在角落
- park/公园: 树木分散，长椅在小径旁，垃圾桶定点放置

请设计5-8个物品，要有合理的空间分布，不要重叠太多。

请按以下JSON格式输出：
{{
  "environment": {{
    "description": "现场环境描述",
    "time_of_day": "案发时间（如：晚上10点）",
    "weather": "天气情况",
    "condition": "现场状态（如：凌乱、有打斗痕迹等）"
  }},
  "objects": [
    {{
      "name": "物品名称",
      "description": "物品描述和在案件中的意义",
      "status": "状态描述",
      "has_evidence": true,
      "shape": "rectangle或circle",
      "x": 数字,
      "y": 数字,
      "width": 数字(矩形用),
      "height": 数字(矩形用),
      "radius": 数字(圆形用),
      "color": "#颜色代码"
    }}
  ],
  "layout_description": "布局描述，帮助理解物品的空间关系"
}}

输出必须是有效的JSON格式，不要包含其他文字。
"""

    try:
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-3.5-turbo"),
            messages=[
                {"role": "system", "content": "你是专业的犯罪现场设计师，擅长构建真实的、有层次感的案发现场。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.8,
            response_format={"type": "json_object"}
        )

        result = response.choices[0].message.content
        return json.loads(result)
    except Exception as e:
        print(f"LLM现场生成失败: {e}")
        return None

# ==================== Step 3: 生成证据链 ====================

def generate_evidence_chain_with_llm(case_core, crime_scene):
    """使用大模型生成完整的证据链"""
    victim = case_core.get('victim', {})
    murderer = case_core.get('murderer', {})
    suspects = case_core.get('suspects', [])
    location = case_core.get('location', {})
    scene_objects = crime_scene.get('objects', [])

    prompt = f"""
你是一名资深刑侦专家，请为以下案件设计完整的证据链。

【案件核心信息】
- 受害者：{victim.get('name', '')}，{victim.get('occupation', '')}
- 凶手：{murderer.get('name', '')}，{murderer.get('relation_to_victim', '')}
- 动机：{murderer.get('motive', '')}
- 手法：{murderer.get('method', '')}
- 案发地点：{location.get('name', '')}

【现场物品】
{chr(10).join([f"- {obj.get('name')}: {obj.get('description')}" for obj in scene_objects])}

请设计8-12个证据，形成完整证据链：

1. **表面证据（3-4个）**：可直接在现场发现的证据
2. **线索证据（2-3个）**：需要通过分析发现的证据
3. **关键证据（2-3个）**：能直接指向凶手的证据
4. **误导证据（1-2个）**：指向嫌疑人但非凶手的证据

每个证据需要：
- name：证据名称
- type：证据类型（physical/digital/testimony/document/report）
- description：详细描述
- hint：玩家搜索时看到的提示（必须包含搜索关键词）
- clues：搜索关键词列表
- related_person：相关人物（受害者/凶手/嫌疑人姓名，或null）
- is_key：是否关键证据
- level：证据层级（1=表面, 2=线索, 3=关键, 4=误导）

请按以下JSON格式输出：
{{
  "evidence_chain": [
    {{
      "name": "证据名称",
      "type": "physical",
      "description": "详细描述",
      "hint": "搜索提示，包含关键词",
      "clues": ["关键词1", "关键词2"],
      "related_person": "相关人物姓名或null",
      "is_key": false,
      "level": 1,
      "found_at": "发现位置"
    }}
  ]
}}

输出必须是有效的JSON格式，不要包含其他文字。
"""

    try:
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-3.5-turbo"),
            messages=[
                {"role": "system", "content": "你是专业的证据链设计专家，擅长构建逻辑严密的犯罪证据。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            response_format={"type": "json_object"}
        )

        result = response.choices[0].message.content
        return json.loads(result)
    except Exception as e:
        print(f"LLM证据链生成失败: {e}")
        return None

# ==================== Step 4: 生成人物信息 ====================

def generate_person_info_with_llm(case_core):
    """使用大模型生成人物详细信息（证词、不在场证明等）"""
    victim = case_core.get('victim', {})
    murderer = case_core.get('murderer', {})
    suspects = case_core.get('suspects', [])
    case_type = case_core.get('case_type', '')

    prompt = f"""
你是一名审讯专家，请为以下案件中的人物设计详细信息。

【案件信息】
- 案件类型：{case_type}
- 受害者：{victim.get('name', '')}，{victim.get('occupation', '')}

【人物列表】
1. 凶手：{murderer.get('name', '')}，与受害者关系：{murderer.get('relation_to_victim', '')}
2. 嫌疑人：
{chr(10).join([f"{i+1}. {s.get('name')}，与受害者关系：{s.get('relation_to_victim', '')}" for i, s in enumerate(suspects)])}

请为每个人物设计：
- testimony：人物的证词（凶手需要撒谎，嫌疑人可能说真话或部分真话）
- alibi：不在场证明（凶手的不在场证明是伪造的）
- personality：性格特点
- secret：人物的秘密（可能与案件相关）

请按以下JSON格式输出：
{{
  "victim_info": {{
    "background": "受害者背景故事",
    "last_known_activities": "受害者最后已知活动"
  }},
  "murderer_info": {{
    "name": "{murderer.get('name', '')}",
    "testimony": "凶手的证词（谎言）",
    "alibi": "伪造的不在场证明",
    "personality": "性格特点",
    "secret": "与案件相关的秘密"
  }},
  "suspects_info": [
    {{
      "name": "嫌疑人姓名",
      "testimony": "证词",
      "alibi": "不在场证明",
      "personality": "性格特点",
      "secret": "个人秘密"
    }}
  ]
}}

输出必须是有效的JSON格式，不要包含其他文字。
"""

    try:
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-3.5-turbo"),
            messages=[
                {"role": "system", "content": "你是专业的人物塑造专家，擅长设计有深度的角色。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            response_format={"type": "json_object"}
        )

        result = response.choices[0].message.content
        return json.loads(result)
    except Exception as e:
        print(f"LLM人物信息生成失败: {e}")
        return None

# ==================== Step 5: 设计案发现场可视化布局 ====================

def design_scene_layout_with_llm(case_core, crime_scene, evidence_chain):
    """使用大模型为案发现场物品设计可视化布局"""
    location = case_core.get('location', {})
    location_type = location.get('type', 'residence')
    objects = crime_scene.get('objects', [])
    evidences = evidence_chain or []

    objects_info = "\n".join([
        f"- {obj.get('name')}: {obj.get('description', '')[:50]}... (has_evidence: {obj.get('has_evidence', False)})"
        for obj in objects
    ])

    evidence_placements = "\n".join([
        f"- {e.get('name')} (clues: {e.get('clues', [])}, found_at: {e.get('found_at', '')})"
        for e in evidences if e.get('found_at')
    ])

    prompt = f"""
你是一名犯罪现场勘查专家和UI设计师，请为案发现场设计一个美观的平面图布局。

【画布信息】
- SVG画布尺寸：500x350像素
- 坐标系统：x从左到右，y从上到下
- 物品放置区域：x: 10-490, y: 10-340

【案发地点类型】
{location_type}

【地点类型参考布局】
- residence/公寓: 门通常在角落(左下或左上)，窗户沿墙分布，家具（桌、椅、沙发）在中间区域
- office/办公室: 办公桌靠墙排列，电脑/文件柜在桌上或旁边，走廊在中间
- park/公园: 树木分散在各处，长椅沿小径，垃圾桶在固定点
- shop/商店: 货架排列整齐，收银台靠门，橱窗靠墙

【现场物品清单】
{objects_info}

【证据与物品关联】
{evidence_placements}

请为每个物品设计：
1. shape: "rectangle"(矩形) 或 "circle"(圆形)
   - 大型家具（桌、柜、床、沙发）用矩形
   - 小型物品（灯、盆栽、垃圾桶）用圆形
   - 窗户、门可以用细长矩形

2. x, y: 左上角坐标（矩形）或中心坐标（圆形）
   - 不要超出画布边界
   - 物品之间可以有适当重叠但不严重遮挡
   - 保持视觉平衡

3. width, height: 矩形尺寸
   - 桌子/书桌: 宽100-160, 高50-80
   - 椅子: 宽40-60, 高40-60
   - 沙发: 宽120-180, 高60-100
   - 窗户: 宽60-120, 高80-150
   - 门: 宽40-60, 高120-200
   - 书架/柜子: 宽60-100, 高100-160

4. radius: 圆形半径
   - 台灯: 15-25
   - 盆栽/树木: 20-40
   - 垃圾桶: 15-25

5. color: 填充颜色（使用以下色值之一）
   - 棕色系(家具): #8B4513, #A0522D, #CD853F, #D2691E, #DEB887
   - 灰色系(电子产品): #374151, #4B5563, #6B7280
   - 蓝色系(窗户/水体): #87CEEB, #B0E0E6, #ADD8E6
   - 绿色系(植物): #228B22, #2E8B57, #3CB371
   - 黄色系(灯光): #FCD34D, #FBBF24, #FFD700
   - 红色系(警示/血迹): #DC2626, #B91C1C
   - 多彩: #6366F1, #8B5CF6, #EC4899, #14B8A6, #F97316

请按以下JSON格式输出：
{{
  "layout_design": [
    {{
      "name": "物品名称（必须与上面清单中的名称完全一致）",
      "shape": "rectangle或circle",
      "x": 数字,
      "y": 数字,
      "width": 数字(矩形用),
      "height": 数字(矩形用),
      "radius": 数字(圆形用),
      "color": "#颜色代码"
    }}
  ],
  "layout_description": "简要描述布局创意"
}}

输出必须是有效的JSON格式，不要包含其他文字。
"""

    try:
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4"),
            messages=[
                {"role": "system", "content": "你是专业的UI设计师，擅长创造美观的平面布局。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.8,
            response_format={"type": "json_object"}
        )

        result = response.choices[0].message.content
        return json.loads(result)
    except Exception as e:
        print(f"LLM布局设计失败: {e}")
        return None

# ==================== Step 5: 校验案件 ====================

def validate_case_with_llm(case_data):
    """使用大模型校验案件数据的完整性和合理性"""
    victim = case_data.get('victim', {})
    murderer = case_data.get('murderer', {})
    suspects = case_data.get('suspects', [])
    evidences = case_data.get('evidence_chain', [])
    
    evidence_summary = "\n".join([
        f"- {e.get('name')}: {e.get('description')[:30]}... (相关人物: {e.get('related_person')})"
        for e in evidences
    ])

    prompt = f"""
你是一名资深刑侦顾问，请校验以下案件设计的完整性和合理性。

【案件数据】
- 受害者：{victim.get('name', '')}
- 凶手：{murderer.get('name', '')}
- 嫌疑人数量：{len(suspects)}
- 证据数量：{len(evidences)}

【证据清单】
{evidence_summary}

请检查以下内容：
1. 证据链是否完整，能否逻辑连贯地指向凶手
2. 是否有足够的误导证据指向嫌疑人
3. 每个证据的描述是否包含可搜索的关键词
4. 人物关系是否合理
5. 是否存在逻辑漏洞或不合理之处

请按以下JSON格式输出校验结果：
{{
  "is_valid": true,
  "score": 85,
  "issues": [
    "问题1描述",
    "问题2描述"
  ],
  "suggestions": [
    "改进建议1",
    "改进建议2"
  ],
  "key_evidence_count": 3,
  "misleading_evidence_count": 2
}}

输出必须是有效的JSON格式，不要包含其他文字。
"""

    try:
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-3.5-turbo"),
            messages=[
                {"role": "system", "content": "你是专业的案件审查专家，擅长发现逻辑漏洞。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            response_format={"type": "json_object"}
        )

        result = response.choices[0].message.content
        return json.loads(result)
    except Exception as e:
        print(f"LLM案件校验失败: {e}")
        return None

# ==================== 原有功能保持兼容 ====================

def generate_evidences_with_llm(case_info):
    """原有接口：使用大模型生成证物（保持兼容性）"""
    victim = case_info.get('victim', {})
    suspect = case_info.get('suspect', {})
    location = case_info.get('location', {})

    prompt = f"""
你是一名资深侦探小说作家，请为以下案件生成证物清单。

【案件信息】
- 受害者：{victim.get('name', '')}，职业：{victim.get('occupation', '')}
- 嫌疑人：{suspect.get('name', '')}，职业：{suspect.get('occupation', '')}，与受害者关系：{suspect.get('relation', '')}
- 案发地点：{location.get('name', '') if isinstance(location, dict) else location}
- 作案动机：{suspect.get('motive', '未知')}
- 作案手法：{suspect.get('method', '未知')}

请生成8-12个证物，包括：
1. 现场证据（3-4个）：可直接在现场发现的物品
2. 线索证据（2-3个）：需要通过线索解锁的物品
3. 关键证据（2-3个）：能够直接指向凶手的关键物品
4. 其他证物（1-2个）：背景信息类物品

【重要要求】
1. 每个证物的"hint"（提示）必须包含可以供玩家搜索的关键词
2. "clues"列表必须列出玩家可以通过搜索找到该证物的所有关键词
3. 关键词可以包括：人名、地名、物品名、专业术语等
4. 确保证物之间有逻辑联系，形成完整证据链
5. 证物描述要详细，包含可供搜索的信息

请按以下JSON格式输出：
{{
  "evidences": [
    {{
      "name": "证物名称",
      "type": "证物类型",
      "description": "详细描述，包含重要信息",
      "hint": "玩家搜索时看到的提示，要包含搜索关键词",
      "clues": ["关键词1", "关键词2", "关键词3"],
      "required_clue": "解锁所需的关键线索词（可为空）",
      "is_key": false,
      "level": 1
    }}
  ]
}}

输出必须是有效的JSON格式，不要包含其他文字。
"""

    try:
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-3.5-turbo"),
            messages=[
                {"role": "system", "content": "你是专业的证物生成专家，擅长设计真实可信的犯罪证据链。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            response_format={"type": "json_object"}
        )

        result = response.choices[0].message.content
        return json.loads(result)
    except Exception as e:
        print(f"LLM证物生成失败: {e}")
        return None

def validate_evidence_searchability(case_info, evidences):
    """严格校验证物是否可以被搜索到"""
    victim_name = case_info.get('victim', {}).get('name', '')
    suspect_name = case_info.get('suspect', {}).get('name', '')
    location_name = case_info.get('location', {}).get('name', '') if isinstance(case_info.get('location', {}), dict) else case_info.get('location', '')

    print(f"\n{'='*60}")
    print("开始严格校验证物搜索性...")
    print(f"受害者: {victim_name}")
    print(f"嫌疑人: {suspect_name}")
    print(f"地点: {location_name}")
    print(f"{'='*60}")

    fixed_count = 0
    warnings = []

    common_evidence_words = [
        '指纹', '血迹', 'DNA', '毛发', '纤维', '脚印', '鞋印', '手印',
        '匕首', '刀具', '毒药', '药品', '酒瓶', '杯子', '烟灰', '烟头',
        '手机', '电话', '通话记录', '短信', '邮件', '日记', '笔记', '信件',
        '钥匙', '锁', '门', '窗', '玻璃', '碎片', '绳索', '胶带',
        '监控', '摄像头', '录像', '照片', '视频', '录音',
        '钱包', '现金', '银行卡', '转账', '支票', '发票',
        '衣服', '外套', '帽子', '手套', '鞋', '包', '手提包',
        '时间', '日期', '天气', '温度', '痕迹', '现场',
        '报告', '鉴定', '法医', '验尸', '化验', '分析',
        '证词', '口供', '陈述', '证言', '证人',
        '动机', '凶器', '手法', '计划', '预谋'
    ]

    for evidence in evidences:
        name = evidence.get('name', '')
        hint = evidence.get('hint', '')
        description = evidence.get('description', '')
        clues = list(set(evidence.get('clues', [])))

        all_text = f"{name} {hint} {description}"
        all_text_lower = all_text.lower()

        extracted_keywords = set()

        if victim_name and (victim_name in all_text or victim_name.lower() in all_text_lower):
            extracted_keywords.add(victim_name)
        if suspect_name and (suspect_name in all_text or suspect_name.lower() in all_text_lower):
            extracted_keywords.add(suspect_name)
        if location_name and (location_name in all_text or location_name.lower() in all_text_lower):
            extracted_keywords.add(location_name)

        chinese_words = re.findall(r'[\u4e00-\u9fa5]{2,}', all_text)
        for word in chinese_words:
            if len(word) >= 2:
                extracted_keywords.add(word)

        for word in common_evidence_words:
            if word in all_text or word.lower() in all_text_lower:
                extracted_keywords.add(word)

        english_words = re.findall(r'[a-zA-Z]{3,}', all_text)
        for word in english_words:
            extracted_keywords.add(word)

        numbers = re.findall(r'\d{4,}', all_text)
        extracted_keywords.update(numbers)

        clues_lower = [c.lower() for c in clues]
        missing_keywords = []

        for keyword in extracted_keywords:
            keyword_lower = keyword.lower()
            can_find = False
            
            if keyword_lower in clues_lower:
                can_find = True
            elif any(keyword_lower in clue for clue in clues_lower):
                can_find = True
            elif any(clue in keyword_lower for clue in clues_lower):
                can_find = True
            
            if not can_find:
                missing_keywords.append(keyword)

        for keyword in missing_keywords:
            if keyword not in clues:
                clues.append(keyword)
                fixed_count += 1
                warnings.append(f"证据 '{name}' 补充关键词: {keyword}")

        evidence['clues'] = clues

        print(f"证物: {name}")
        print(f"  - 类型: {evidence.get('type', '')}")
        print(f"  - 描述: {description[:60]}..." if len(description) > 60 else f"  - 描述: {description}")
        print(f"  - 提示: {hint[:60]}..." if len(hint) > 60 else f"  - 提示: {hint}")
        print(f"  - 原有线索词: {len(clues) - len(missing_keywords)} 个")
        print(f"  - 当前线索词: {clues}")
        if missing_keywords:
            print(f"  - ⚠️ 补充关键词: {missing_keywords}")
        print()

    print(f"{'='*60}")
    print(f"校验完成！共修复 {fixed_count} 个关键词")
    if warnings:
        print("修复详情:")
        for w in warnings:
            print(f"  ⚠️ {w}")
    
    return evidences

def analyze_evidence_with_llm(evidence, case_info):
    """使用大模型分析单个证据"""
    prompt = f"""
你是一名法医专家，请分析以下证据：

【证据】
- 名称：{evidence.get('name', '')}
- 描述：{evidence.get('description', '')}

【案件背景】
- 受害者：{case_info.get('victim', {}).get('name', '')}
- 嫌疑人：{case_info.get('suspect', {}).get('name', '')}
- 案发地点：{case_info.get('location', {}).get('name', '')}

请提供：
1. 证据分析结果
2. 可能指向的嫌疑人
3. 需要进一步调查的方向

输出格式：JSON
{{
  "analysis": "分析结果",
  "suspects": ["嫌疑人1", "嫌疑人2"],
  "next_steps": ["下一步调查方向1", "下一步调查方向2"]
}}
"""
    try:
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-3.5-turbo"),
            messages=[
                {"role": "system", "content": "你是专业的法医分析专家。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.5,
            response_format={"type": "json_object"}
        )
        return json.loads(response.choices[0].message.content)
    except Exception as e:
        print(f"LLM证据分析失败: {e}")
        return None

def generate_interrogation(case_info, npc_name):
    """生成NPC审讯对话"""
    prompt = f"""
你是一名侦探，正在审讯{case_info.get('victim', {}).get('name', '')}案件的相关人员。

【案件信息】
- 受害者：{case_info.get('victim', {}).get('name', '')}
- 案发地点：{case_info.get('location', {}).get('name', '')}

请生成与{npc_name}的审讯对话。

输出格式：JSON
{{
  "dialogue": [
    {{"speaker": "侦探", "text": "问题"}},
    {{"speaker": "{npc_name}", "text": "回答"}}
  ]
}}
"""
    try:
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-3.5-turbo"),
            messages=[
                {"role": "system", "content": "你是专业的审讯专家。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            response_format={"type": "json_object"}
        )
        return json.loads(response.choices[0].message.content)
    except Exception as e:
        print(f"LLM审讯生成失败: {e}")
        return None

def summarize_case(case_info):
    """总结案件"""
    prompt = f"""
请总结以下案件：

【案件信息】
{json.dumps(case_info, ensure_ascii=False, indent=2)}

请用简洁的语言总结案件要点。
"""
    try:
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-3.5-turbo"),
            messages=[
                {"role": "system", "content": "你是专业的案件总结专家。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"LLM案件总结失败: {e}")
        return None
