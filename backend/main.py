from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import uvicorn
from dotenv import load_dotenv
import os
import copy
import random

load_dotenv()

from database import SessionLocal, engine, Base
from models import City, Case, Evidence, NPC, Relation
from schemas import CityCreate, CityResponse, CaseResponse, EvidenceResponse, NPCResponse
from generators import generate_city, generate_case, search_by_clue, validate_accusation, generate_id
from llm_service import generate_evidences_with_llm, validate_evidence_searchability, analyze_evidence_with_llm, generate_interrogation, summarize_case

Base.metadata.create_all(bind=engine)

app = FastAPI(title=os.getenv("GAME_NAME", "Detective Game API"), version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/api/cities/", response_model=CityResponse)
def create_city(city_create: CityCreate, db: Session = Depends(get_db)):
    city_data = generate_city(city_create.name)
    db_city = City(
        id=city_data["id"],
        name=city_data["name"],
        data=city_data,
        created_at=datetime.now()
    )
    db.add(db_city)
    db.commit()
    db.refresh(db_city)
    return db_city

@app.get("/api/cities/{city_id}", response_model=CityResponse)
def get_city(city_id: str, db: Session = Depends(get_db)):
    db_city = db.query(City).filter(City.id == city_id).first()
    if db_city is None:
        raise HTTPException(status_code=404, detail="City not found")
    return db_city

@app.get("/api/cities/")
def list_cities(db: Session = Depends(get_db)):
    return db.query(City).all()

@app.delete("/api/cities/{city_id}")
def delete_city(city_id: str, db: Session = Depends(get_db)):
    db_city = db.query(City).filter(City.id == city_id).first()
    if db_city is None:
        raise HTTPException(status_code=404, detail="City not found")
    db.delete(db_city)
    db.commit()
    return {"message": "City deleted successfully"}

@app.post("/api/cities/{city_id}/cases/", response_model=dict)
def create_case(city_id: str, db: Session = Depends(get_db)):
    db_city = db.query(City).filter(City.id == city_id).first()
    if db_city is None:
        raise HTTPException(status_code=404, detail="City not found")
    
    city_data = db_city.data
    case_data = generate_case(city_data)
    
    db_case = Case(
        id=case_data["id"],
        city_id=city_id,
        type=case_data["type"],
        title=case_data["title"],
        description=case_data["description"],
        difficulty=case_data["difficulty"],
        status="pending",
        data=case_data,
        created_at=datetime.now()
    )
    db.add(db_case)
    db.commit()
    db.refresh(db_case)
    
    return case_data

@app.get("/api/cities/{city_id}/cases/", response_model=list)
def list_cases(city_id: str, db: Session = Depends(get_db)):
    cases = db.query(Case).filter(Case.city_id == city_id).all()
    return [case.data for case in cases]

@app.get("/api/cases/{case_id}", response_model=dict)
def get_case(case_id: str, db: Session = Depends(get_db)):
    db_case = db.query(Case).filter(Case.id == case_id).first()
    if db_case is None:
        raise HTTPException(status_code=404, detail="Case not found")
    
    case_data = db_case.data
    
    print("\n" + "="*80)
    print("案件详情 - 控制台调试信息")
    print("="*80)
    print(f"案件ID: {case_data['id']}")
    print(f"案件类型: {case_data['type']}")
    print(f"案件标题: {case_data['title']}")
    print(f"案件描述: {case_data['description']}")
    print(f"难度: {case_data['difficulty']}")
    print(f"状态: {case_data['status']}")
    print(f"案发地点: {case_data['location']['name']}")
    print("\n【受害者信息】")
    print(f"  姓名: {case_data['victim']['name']}")
    print(f"  职业: {case_data['victim']['occupation']}")
    print("\n【嫌疑人信息】")
    print(f"  姓名: {case_data['suspect']['name']}")
    print(f"  职业: {case_data['suspect']['occupation']}")
    print("\n【证据列表】")
    for idx, evidence in enumerate(case_data['evidences'], 1):
        status = "已发现" if evidence['discovered'] else "未发现"
        level = {1: '现场证据', 2: '线索证据', 3: '关键证据', 4: '隐藏证据'}.get(evidence['level'], '未知')
        print(f"  {idx}. [{level}] {evidence['name']} - {status}")
        if evidence['discovered']:
            print(f"     描述: {evidence['description']}")
            print(f"     提示: {evidence['hint']}")
            if evidence.get('required_clue'):
                print(f"     需要线索: {evidence['required_clue']}")
    print("="*80 + "\n")
    
    return case_data

@app.put("/api/cases/{case_id}", response_model=dict)
def update_case(case_id: str, update_data: dict, db: Session = Depends(get_db)):
    db_case = db.query(Case).filter(Case.id == case_id).first()
    if db_case is None:
        raise HTTPException(status_code=404, detail="Case not found")
    
    if "status" in update_data:
        db_case.status = update_data["status"]
    
    if "data" in update_data:
        db_case.data = update_data["data"]
    
    db.commit()
    db.refresh(db_case)
    return db_case.data

@app.post("/api/cases/{case_id}/search/", response_model=dict)
def search_clue(case_id: str, keyword: dict, db: Session = Depends(get_db)):
    db_case = db.query(Case).filter(Case.id == case_id).first()
    if db_case is None:
        raise HTTPException(status_code=404, detail="Case not found")
    
    case_data = copy.deepcopy(db_case.data)
    search_keyword = keyword.get("keyword", "").strip()
    
    # 直接在API中处理嫌疑人揭示逻辑
    suspect_name = case_data['suspect'].get('name', '')
    if suspect_name and (search_keyword in suspect_name or suspect_name in search_keyword):
        case_data['suspect']['revealed'] = True
    
    results = search_by_clue(case_data, search_keyword)
    
    # 使用深度复制确保SQLAlchemy检测到所有嵌套变化
    db_case.data = copy.deepcopy(case_data)
    db.commit()
    db.refresh(db_case)
    
    return {
        "keyword": search_keyword,
        "found": len(results) > 0,
        "evidences": results,
        "updated_case": db_case.data
    }

@app.post("/api/cases/{case_id}/accuse/", response_model=dict)
def accuse_suspect(case_id: str, suspect_id: dict, db: Session = Depends(get_db)):
    db_case = db.query(Case).filter(Case.id == case_id).first()
    if db_case is None:
        raise HTTPException(status_code=404, detail="Case not found")
    
    case_data = db_case.data
    is_correct = validate_accusation(case_data, suspect_id.get("suspect_id", ""))
    
    case_data["status"] = "solved" if is_correct else "failed"
    db_case.status = case_data["status"]
    db_case.data = case_data
    db.commit()
    
    return {
        "success": is_correct,
        "message": "案件告破！" if is_correct else "指控失败，请继续调查。"
    }

@app.get("/api/health")
def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

def _generate_fallback_evidences(case_info):
    """本地回退生成证物（当大模型调用失败时使用）"""
    victim = case_info.get("victim", {})
    suspect = case_info.get("suspect", {})
    location = case_info.get("location", {})

    victim_name = victim.get("name", "")
    suspect_name = suspect.get("name", "")
    location_name = location.get("name", "") if isinstance(location, dict) else location

    evidences = []

    surface_templates = [
        {"name": f"现场照片", "type": "现场证据", "description": f"在{location_name}拍摄的照片，显示现场状态", "clues": ["照片", "现场"]},
        {"name": f"指纹样本", "type": "现场证据", "description": f"在{location_name}发现的指纹，需要对比", "clues": ["指纹"]},
        {"name": f"目击者证词", "type": "现场证据", "description": f"有人看到{suspect_name}在{location_name}附近出现", "clues": ["证词", "目击者", suspect_name]},
        {"name": f"破损物品", "type": "现场证据", "description": f"在{location_name}发现的破损物品", "clues": ["物品"]},
    ]

    shallow_templates = [
        {"name": f"{victim_name}的手机", "type": "线索证据", "description": f"里面有和{suspect_name}的通话记录", "clues": ["手机", "通话", suspect_name, victim_name]},
        {"name": f"{suspect_name}的车辆", "type": "线索证据", "description": f"{suspect_name}的车辆在{location_name}附近被监控拍到", "clues": ["车辆", "监控", suspect_name]},
        {"name": f"银行转账记录", "type": "线索证据", "description": f"显示{victim_name}向{suspect_name}转账", "clues": ["转账", "银行", victim_name, suspect_name]},
    ]

    deep_templates = [
        {"name": f"{victim_name}的日记", "type": "关键证据", "description": f"记录了{victim_name}与{suspect_name}之间的矛盾", "clues": ["日记", victim_name, suspect_name]},
        {"name": f"法医鉴定报告", "type": "关键证据", "description": f"确认{victim_name}的死亡原因", "clues": ["法医", "鉴定", victim_name]},
        {"name": f"{suspect_name}的不在场证明", "type": "关键证据", "description": f"证明{suspect_name}在案发时间不在{location_name}", "clues": ["不在场证明", suspect_name]},
    ]

    # 所有可能关联的人物
    all_people = [victim_data, suspect_data] + npc_list
    
    for i, template in enumerate(surface_templates):
        # 随机选择关联人物（现场证据可能不关联任何人）
        person = random.choice(all_people) if random.random() > 0.5 else None
        
        evidences.append({
            "id": str(uuid.uuid4()),
            "name": template["name"],
            "type": template["type"],
            "level": 1,
            "description": template["description"],
            "hint": template["description"],
            "clues": template["clues"],
            "required_clue": "",
            "is_key": False,
            "discovered": True,
            "related_person_id": person["id"] if person else None,
            "person_info": person,
            "depends_on": []
        })

    for template in shallow_templates:
        # 随机选择关联人物
        person = random.choice(all_people)
        
        evidences.append({
            "id": str(uuid.uuid4()),
            "name": template["name"],
            "type": template["type"],
            "level": 2,
            "description": template["description"],
            "hint": template["description"],
            "clues": template["clues"],
            "required_clue": template["clues"][0],
            "is_key": False,
            "discovered": False,
            "related_person_id": person["id"],
            "person_info": person,
            "depends_on": []
        })

    for template in deep_templates:
        # 随机选择关联人物（不再固定为嫌疑人）
        person = random.choice(all_people)
        
        evidences.append({
            "id": str(uuid.uuid4()),
            "name": template["name"],
            "type": template["type"],
            "level": 3,
            "description": template["description"],
            "hint": template["description"],
            "clues": template["clues"],
            "required_clue": "",
            "is_key": True,
            "discovered": False,
            "related_person_id": person["id"],
            "person_info": person,
            "depends_on": []
        })

    print(f"本地回退生成了 {len(evidences)} 个证物:")
    for e in evidences:
        print(f"  - {e.get('name')}: {e.get('type')}")

    return evidences

@app.post("/api/cities/{city_id}/cases/llm/", response_model=dict)
def create_case_with_llm(city_id: str, db: Session = Depends(get_db)):
    db_city = db.query(City).filter(City.id == city_id).first()
    if db_city is None:
        raise HTTPException(status_code=404, detail="City not found")

    city_data = db_city.data

    print("\n" + "="*60)
    print("步骤1: 本地生成案件基本信息")
    print("="*60)

    # 使用LLM生成NPC（use_llm=True）
    local_case = generate_case(city_data, use_llm=True)

    victim = local_case["victim"]
    suspect = local_case["suspect"]
    location = local_case["location"]
    other_npcs = local_case.get("other_npcs", [])

    print(f"受害者: {victim['name']} ({victim['occupation']})")
    print(f"嫌疑人: {suspect['name']} ({suspect['occupation']})")
    print(f"关系: {suspect.get('relation', '未知')}")
    print(f"地点: {location['name']}")
    print(f"其他NPC: {len(other_npcs)} 人")
    for npc in other_npcs:
        print(f"  - {npc['name']}: {npc['role']} ({npc['occupation']})")

    print("\n" + "="*60)
    print("步骤2: 调用大模型生成证物")
    print("="*60)

    case_info_for_llm = {
        "victim": victim,
        "suspect": suspect,
        "location": location,
        "other_npcs": other_npcs
    }

    try:
        llm_result = generate_evidences_with_llm(case_info_for_llm)

        if llm_result is None:
            print("⚠️ 大模型返回为空，尝试使用本地生成...")
            llm_evidences = _generate_fallback_evidences(case_info_for_llm)
        else:
            llm_evidences = llm_result.get("evidences", [])
            print(f"大模型生成了 {len(llm_evidences)} 个证物:")
            for e in llm_evidences:
                print(f"  - {e.get('name')}: {e.get('type')}")
    except Exception as e:
        print(f"⚠️ 大模型调用失败: {e}")
        print("自动回退到本地生成...")
        llm_evidences = _generate_fallback_evidences(case_info_for_llm)

    print("\n" + "="*60)
    print("步骤3: 本地校验证物搜索性")
    print("="*60)

    validation_result = validate_evidence_searchability(case_info_for_llm, llm_evidences)

    validated_evidences = validation_result["evidences"]

    print("\n" + "="*60)
    print("步骤4: 组装最终案件数据")
    print("="*60)

    # 所有可能关联的人物
    all_people = [victim, suspect] + other_npcs
    
    # 为证据添加人物关联
    evidences_with_person = []
    for e in validated_evidences:
        level = e.get("level", 1)
        person_info = None
        related_person_id = None
        
        # 根据证据等级决定是否关联人物
        probability = 0.3 if level == 1 else 0.7 if level == 2 else 1.0
        
        if all_people and random.random() <= probability:
            person = random.choice(all_people)
            person_info = person
            related_person_id = person["id"]
        
        evidences_with_person.append({
            "id": generate_id(),
            "name": e.get("name", ""),
            "type": e.get("type", "现场证据"),
            "level": level,
            "description": e.get("description", ""),
            "hint": e.get("hint", ""),
            "clues": e.get("clues", []),
            "location_id": location.get("id", generate_id()),
            "related_person_id": related_person_id,
            "is_key": e.get("is_key", False),
            "discovered": level == 1,
            "analyzed": False,
            "required_clue": e.get("required_clue"),
            "reveals_person": False,
            "person_info": person_info,
            "depends_on": []
        })
    
    case_data = {
        "id": generate_id(),
        "type": "llm_evidence",
        "title": local_case.get("title", "神秘案件"),
        "description": local_case.get("description", "一宗离奇的谋杀案"),
        "difficulty": "hard",
        "status": "pending",
        "city_id": city_id,
        "location": location,
        "victim": victim,
        "suspect": suspect,
        "other_npcs": local_case.get("other_npcs", []),
        "evidences": evidences_with_person,
        "created_at": datetime.now().isoformat()
    }

    print(f"案件标题: {case_data['title']}")
    print(f"受害者: {case_data['victim']['name']}")
    print(f"嫌疑人: {case_data['suspect']['name']}")
    print(f"共 {len(case_data['evidences'])} 个证物")

    print("\n" + "="*60)
    print("步骤5: 保存到数据库")
    print("="*60)

    db_case = Case(
        id=case_data["id"],
        city_id=city_id,
        type=case_data["type"],
        title=case_data["title"],
        description=case_data["description"],
        difficulty=case_data["difficulty"],
        status="pending",
        data=case_data,
        created_at=datetime.now()
    )
    db.add(db_case)
    db.commit()
    db.refresh(db_case)

    print(f"案件已保存，ID: {db_case.id}")
    print("="*60 + "\n")

    return case_data

@app.post("/api/cases/{case_id}/evidence/{evidence_name}/analyze", response_model=dict)
def analyze_evidence(case_id: str, evidence_name: str, db: Session = Depends(get_db)):
    db_case = db.query(Case).filter(Case.id == case_id).first()
    if db_case is None:
        raise HTTPException(status_code=404, detail="Case not found")
    
    analysis = analyze_evidence_with_llm(db_case.data, evidence_name)
    
    return {
        "evidence_name": evidence_name,
        "analysis": analysis
    }

@app.post("/api/cases/{case_id}/interrogate/{npc_name}", response_model=dict)
def interrogate_npc(case_id: str, npc_name: str, db: Session = Depends(get_db)):
    db_case = db.query(Case).filter(Case.id == case_id).first()
    if db_case is None:
        raise HTTPException(status_code=404, detail="Case not found")
    
    case_data = db_case.data
    
    # 查找NPC信息
    npc_info = None
    if case_data['victim']['name'] == npc_name:
        npc_info = case_data['victim']
        npc_info['role'] = 'victim'
    elif case_data['suspect']['name'] == npc_name:
        npc_info = case_data['suspect']
        npc_info['role'] = 'suspect'
    else:
        for npc in case_data.get('other_npcs', []):
            if npc['name'] == npc_name:
                npc_info = npc
                break
    
    # 如果找到NPC，先尝试使用预设的陈述
    if npc_info and npc_info.get('statements'):
        # 如果有预设陈述，返回其中一个
        import random
        response = random.choice(npc_info['statements'])
        source = "预设陈述"
    else:
        # 否则使用LLM生成
        response = generate_interrogation(db_case.data, npc_name)
        source = "AI生成"
    
    return {
        "npc_name": npc_name,
        "response": response,
        "source": source,
        "npc_info": npc_info if npc_info else None
    }

@app.get("/api/cases/{case_id}/npcs", response_model=dict)
def get_case_npcs(case_id: str, db: Session = Depends(get_db)):
    """获取案件中的所有相关人员"""
    db_case = db.query(Case).filter(Case.id == case_id).first()
    if db_case is None:
        raise HTTPException(status_code=404, detail="Case not found")
    
    case_data = db_case.data
    
    npcs = []
    
    # 添加受害者
    npcs.append({
        'id': case_data['victim']['id'],
        'name': case_data['victim']['name'],
        'role': 'victim',
        'occupation': case_data['victim']['occupation'],
        'revealed': True,
        'is_real': False
    })
    
    # 添加嫌疑人
    npcs.append({
        'id': case_data['suspect']['id'],
        'name': case_data['suspect']['name'],
        'role': 'suspect',
        'occupation': case_data['suspect']['occupation'],
        'relation': case_data['suspect'].get('relation', ''),
        'revealed': case_data['suspect']['revealed'],
        'is_real': True,
        'background': case_data['suspect'].get('background', '')
    })
    
    # 添加其他NPC
    for npc in case_data.get('other_npcs', []):
        npcs.append({
            'id': npc['id'],
            'name': npc['name'],
            'role': npc['role'],
            'occupation': npc['occupation'],
            'relation': npc.get('relation', ''),
            'revealed': npc['revealed'],
            'is_real': npc['is_real'],
            'background': npc.get('background', '')
        })
    
    return {
        "npcs": npcs,
        "count": len(npcs)
    }

@app.post("/api/cases/{case_id}/summarize", response_model=dict)
def summarize_case_progress(case_id: str, db: Session = Depends(get_db)):
    db_case = db.query(Case).filter(Case.id == case_id).first()
    if db_case is None:
        raise HTTPException(status_code=404, detail="Case not found")
    
    summary = summarize_case(db_case.data)
    
    return {
        "summary": summary
    }

if __name__ == "__main__":
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8000))
    debug = os.getenv("DEBUG", "true").lower() == "true"
    
    print(f"Starting {os.getenv('GAME_NAME', 'Detective Game')} API")
    print(f"Host: {host}:{port}")
    print(f"Debug Mode: {'Enabled' if debug else 'Disabled'}")
    
    uvicorn.run("main:app", host=host, port=port, reload=debug)