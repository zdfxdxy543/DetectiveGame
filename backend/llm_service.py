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

def generate_evidences_with_llm(case_info):
    """使用大模型生成证物（基于已有的案件基本信息）"""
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
    """严格校验证物是否可以被搜索到，确保描述中提到的所有内容都能被搜索到"""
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

    # 定义专业术语和常见物品词库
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
        clues = list(set(evidence.get('clues', [])))  # 去重

        all_text = f"{name} {hint} {description}"
        all_text_lower = all_text.lower()

        # 提取所有可能的搜索关键词
        extracted_keywords = set()

        # 1. 添加案件关键人物和地点
        if victim_name and (victim_name in all_text or victim_name.lower() in all_text_lower):
            extracted_keywords.add(victim_name)
        if suspect_name and (suspect_name in all_text or suspect_name.lower() in all_text_lower):
            extracted_keywords.add(suspect_name)
        if location_name and (location_name in all_text or location_name.lower() in all_text_lower):
            extracted_keywords.add(location_name)

        # 2. 从文本中提取中文名词（2个及以上汉字）
        chinese_words = re.findall(r'[\u4e00-\u9fa5]{2,}', all_text)
        for word in chinese_words:
            # 过滤掉无意义的常用词
            if len(word) >= 2:
                extracted_keywords.add(word)

        # 3. 检查专业术语和常见物品
        for word in common_evidence_words:
            if word in all_text or word.lower() in all_text_lower:
                extracted_keywords.add(word)

        # 4. 检查是否有英文关键词
        english_words = re.findall(r'[a-zA-Z]{3,}', all_text)
        for word in english_words:
            extracted_keywords.add(word)

        # 5. 检查是否有数字相关的线索（如编号、日期等）
        numbers = re.findall(r'\d{4,}', all_text)  # 4位以上数字可能是日期或编号
        extracted_keywords.update(numbers)

        # 检查每个提取的关键词是否能被搜索到
        clues_lower = [c.lower() for c in clues]
        missing_keywords = []

        for keyword in extracted_keywords:
            keyword_lower = keyword.lower()
            
            # 检查关键词是否能通过clues搜索到（双向匹配）
            can_find = False
            
            # 方式1: 关键词在clues中
            if keyword_lower in clues_lower:
                can_find = True
            # 方式2: clues中有包含关键词的项
            elif any(keyword_lower in clue for clue in clues_lower):
                can_find = True
            # 方式3: 关键词包含某个clue（模糊匹配）
            elif any(clue in keyword_lower for clue in clues_lower):
                can_find = True
            
            if not can_find:
                missing_keywords.append(keyword)

        # 补充缺失的关键词到clues中
        for keyword in missing_keywords:
            if keyword not in clues:
                clues.append(keyword)
                fixed_count += 1
                warnings.append(f"证据 '{name}' 补充关键词: {keyword}")

        evidence['clues'] = clues

        # 打印校验信息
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
    print(f"{'='*60}\n")

    return {
        "fixed_count": fixed_count,
        "warnings": warnings,
        "evidences": evidences
    }

def extract_keywords_from_text(text):
    """从文本中提取所有可能是关键词的内容"""
    keywords = set()

    keywords.update(re.findall(r'[\u4e00-\u9fa5]{2,}', text))

    words = re.findall(r'[a-zA-Z0-9]{3,}', text)
    keywords.update([w for w in words if len(w) >= 3])

    return list(keywords)

def generate_case_with_llm(city_data):
    """使用大模型生成完整案件"""
    locations = [loc['name'] for loc in city_data.get('locations', [])]

    prompt = f"""
你是一名资深侦探小说作家，请为侦探游戏生成一个精彩的谋杀案件。

城市地点：{', '.join(locations)}

请按照以下JSON格式输出：
{{
  "title": "案件标题",
  "description": "案件概述，100字左右",
  "victim": {{
    "name": "受害者姓名",
    "occupation": "职业",
    "age": 年龄
  }},
  "suspect": {{
    "name": "嫌疑人姓名",
    "occupation": "职业",
    "relation": "与受害者关系",
    "motive": "作案动机",
    "method": "作案手法"
  }},
  "location": "案发地点（从城市地点中选择）",
  "time": "案发时间",
  "evidences": [
    {{
      "name": "证据名称",
      "type": "证据类型（现场证据/线索证据/关键证据）",
      "description": "证据描述",
      "hint": "提示信息，包含可以搜索的关键词",
      "clues": ["关键词1", "关键词2"],
      "required_clue": "解锁此证据需要的线索词（可为空）",
      "is_key": false
    }}
  ]
}}

要求：
1. 案件必须逻辑严谨，证据链完整
2. 证据的hint中要包含可搜索的关键词
3. 确保每个提到的人名、地名、物品名都能被搜索到
4. 至少包含5个证据，要有层次感
"""

    try:
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-3.5-turbo"),
            messages=[
                {"role": "system", "content": "你是专业的案件生成专家，擅长设计复杂的谋杀谜案。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            response_format={"type": "json_object"}
        )

        result = response.choices[0].message.content
        return json.loads(result)
    except Exception as e:
        print(f"LLM调用失败: {e}")
        return None

def analyze_evidence_with_llm(case_data, evidence_name):
    """使用大模型分析证据"""
    evidences = case_data.get('evidences', [])
    evidence = next((e for e in evidences if e['name'] == evidence_name), None)

    if not evidence:
        return "未找到该证据"

    prompt = f"""
你是一名资深法医/侦探专家，请分析以下证据：

案件背景：{case_data.get('description', '')}
受害者：{case_data.get('victim', {}).get('name', '')}

证据信息：
名称：{evidence['name']}
类型：{evidence.get('type', '')}
描述：{evidence.get('description', '')}
提示：{evidence.get('hint', '')}

请分析：
1. 这个证据说明了什么？
2. 可能指向谁？
3. 有什么调查建议？

请用简洁专业的语言回答，不要超过200字。
"""

    try:
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-3.5-turbo"),
            messages=[
                {"role": "system", "content": "你是专业的刑侦分析专家。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3
        )

        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"LLM分析失败: {e}")
        return "分析失败"

def generate_interrogation(case_data, npc_name):
    """使用大模型生成NPC对话"""
    victim = case_data.get('victim', {}).get('name', '')
    location = case_data.get('location', {}).get('name', '')

    prompt = f"""
你是一名证人或嫌疑人，请根据以下信息回答侦探的问题：

案件信息：
- 案件描述：{case_data.get('description', '')}
- 受害者：{victim}
- 案发地点：{location}
- 你的身份：{npc_name}（可能是嫌疑人或证人）

请用自然语言描述你的背景、你所知道的事情，以及你的不在场证明。保持对话自然，不要太正式。
"""

    try:
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-3.5-turbo"),
            messages=[
                {"role": "system", "content": "你是案件相关人员，请真实地回答问题。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.8
        )

        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"LLM对话生成失败: {e}")
        return "无可奉告"

def generate_npcs_with_llm(case_info):
    """使用大模型生成案件相关人员（NPC）"""
    victim = case_info.get('victim', {})
    suspect = case_info.get('suspect', {})
    location = case_info.get('location', {})

    victim_name = victim.get('name', '')
    suspect_name = suspect.get('name', '')
    location_name = location.get('name', '') if isinstance(location, dict) else location

    prompt = f"""
你是一名资深侦探小说作家，请为以下案件生成相关的人物角色。

【案件信息】
- 受害者：{victim_name}，职业：{victim.get('occupation', '')}
- 嫌疑人：{suspect_name}，职业：{suspect.get('occupation', '')}，与受害者关系：{suspect.get('relation', '')}
- 案发地点：{location_name}

请生成4-6个与案件相关的人物，包括：
1. 邻居：住在受害者附近的人
2. 同事：与受害者或嫌疑人一起工作的人
3. 朋友：受害者的朋友
4. 家人：受害者的亲属
5. 目击者：案发时在现场附近的人
6. 其他相关人员：如保安、店主、快递员等

【人物要求】
1. 每个人物要有独特的姓名、职业、与受害者的关系
2. 每个人物要有简短的背景故事（20-30字）
3. 每个人物要有2-3条可以说的陈述/证词
4. 人物之间可以有联系，但不要太多
5. 部分人物可能掌握关键线索

【输出格式要求】
请按以下JSON格式输出，不要包含其他文字：
{{
  "npcs": [
    {{
      "name": "人物姓名",
      "occupation": "职业",
      "role": "角色类型（neighbor/colleague/friend/family_member/witness/other）",
      "relation": "与受害者关系",
      "background": "背景故事",
      "statements": ["陈述1", "陈述2", "陈述3"]
    }}
  ]
}}
"""

    try:
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-3.5-turbo"),
            messages=[
                {"role": "system", "content": "你是专业的人物角色生成专家，擅长为侦探故事设计丰富的人物关系网。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.8,
            response_format={"type": "json_object"}
        )

        result = response.choices[0].message.content
        return json.loads(result)
    except Exception as e:
        print(f"LLM NPC生成失败: {e}")
        return None

def summarize_case(case_data):
    """使用大模型总结案件"""
    evidences = "\n".join([f"- {e['name']}: {e.get('hint', '')}" for e in case_data.get('evidences', []) if e.get('discovered')])

    prompt = f"""
请总结以下案件调查进展：

案件标题：{case_data.get('title', '')}
案件描述：{case_data.get('description', '')}
受害者：{case_data.get('victim', {}).get('name', '')}
已发现证据：
{evidences}

请总结调查进展，指出关键线索，并给出下一步调查建议。
"""

    try:
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-3.5-turbo"),
            messages=[
                {"role": "system", "content": "你是侦探助手，擅长总结案件和提供建议。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.5
        )

        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"LLM总结失败: {e}")
        return "总结失败"
