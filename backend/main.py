from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import uvicorn
from dotenv import load_dotenv
import os
import copy
import random
import json

load_dotenv()

from database import SessionLocal, engine, Base
from models import City, Case, Evidence, NPC, Relation
from schemas import CityCreate, CityResponse, CaseResponse, EvidenceResponse, NPCResponse
from generators import generate_city, generate_case, generate_case_with_workflow, search_by_clue, validate_accusation, generate_id
from llm_service import (
    generate_case_core_with_llm,
    generate_crime_scene_with_llm,
    generate_evidence_chain_with_llm,
    generate_person_info_with_llm,
    validate_case_with_llm,
    generate_evidences_with_llm, 
    validate_evidence_searchability, 
    analyze_evidence_with_llm, 
    generate_interrogation, 
    summarize_case
)

Base.metadata.create_all(bind=engine)

app = FastAPI(title=os.getenv("GAME_NAME", "Detective Game API"), version="2.0.0")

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

# ==================== 城市相关接口 ====================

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

# ==================== 案件相关接口（新版本） ====================

@app.post("/api/cities/{city_id}/cases/", response_model=dict)
def create_case(city_id: str, db: Session = Depends(get_db)):
    """创建案件（使用五步骤LLM生成流程）"""
    db_city = db.query(City).filter(City.id == city_id).first()
    if db_city is None:
        raise HTTPException(status_code=404, detail="City not found")
    
    city_data = db_city.data
    case_data = generate_case_with_workflow(city_data)
    
    # 确保数据格式兼容
    case_data = normalize_case_data(case_data)
    
    db_case = Case(
        id=case_data["id"],
        city_id=city_id,
        type=case_data["type"],
        title=case_data.get("title", generate_case_title(case_data)),
        description=case_data.get("description", case_data.get("story_summary", "案件描述")),
        difficulty=case_data.get("difficulty", "medium"),
        status="pending",
        data=case_data,
        created_at=datetime.now()
    )
    db.add(db_case)
    db.commit()
    db.refresh(db_case)
    
    # 打印调试信息
    print_case_debug_info(case_data)
    
    return case_data

@app.get("/api/cities/{city_id}/cases/", response_model=list)
def list_cases(city_id: str, db: Session = Depends(get_db)):
    """获取城市的所有案件"""
    db_city = db.query(City).filter(City.id == city_id).first()
    if db_city is None:
        raise HTTPException(status_code=404, detail="City not found")
    
    cases = db.query(Case).filter(Case.city_id == city_id).all()
    return [case.data for case in cases]

@app.get("/api/cases/{case_id}", response_model=dict)
def get_case(case_id: str, db: Session = Depends(get_db)):
    db_case = db.query(Case).filter(Case.id == case_id).first()
    if db_case is None:
        raise HTTPException(status_code=404, detail="Case not found")
    
    case_data = db_case.data
    print_case_debug_info(case_data)
    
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
    
    # 处理嫌疑人揭示逻辑（支持新旧数据格式）
    murderer_name = case_data.get('murderer', {}).get('name', '') or case_data.get('suspect', {}).get('name', '')
    if murderer_name and (search_keyword in murderer_name or murderer_name in search_keyword):
        if 'murderer' in case_data:
            case_data['murderer']['revealed'] = True
        if 'suspect' in case_data:
            case_data['suspect']['revealed'] = True
    
    # 搜索证据（支持新旧数据格式）
    results = search_by_clue(case_data, search_keyword)
    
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
    accused_name = suspect_id.get("suspect_id", "")
    
    # 支持新旧数据格式
    real_murderer = case_data.get('murderer', {}).get('name', '') or case_data.get('suspect', {}).get('name', '')
    is_correct = accused_name == real_murderer
    
    case_data["status"] = "solved" if is_correct else "failed"
    db_case.status = case_data["status"]
    db_case.data = case_data
    db.commit()
    
    return {
        "success": is_correct,
        "message": "案件告破！" if is_correct else "指控失败，请继续调查。"
    }

# ==================== 五步骤流程分步接口 ====================

@app.post("/api/cities/{city_id}/cases/workflow/step1/", response_model=dict)
def workflow_step1(city_id: str, db: Session = Depends(get_db)):
    """Step 1: 生成核心人物和作案方式"""
    db_city = db.query(City).filter(City.id == city_id).first()
    if db_city is None:
        raise HTTPException(status_code=404, detail="City not found")
    
    city_data = db_city.data
    case_core = generate_case_core_with_llm(city_data)
    
    if not case_core:
        case_core = generate_case_core_fallback(city_data)
    
    # 保存到session（临时）
    db_city.data['_workflow_state'] = {'step1': case_core}
    db.commit()
    
    return case_core

@app.post("/api/cities/{city_id}/cases/workflow/step2/", response_model=dict)
def workflow_step2(city_id: str, case_core: dict = None, db: Session = Depends(get_db)):
    """Step 2: 生成案发现场"""
    db_city = db.query(City).filter(City.id == city_id).first()
    if db_city is None:
        raise HTTPException(status_code=404, detail="City not found")
    
    # 使用传入的case_core或从session获取
    core = case_core or db_city.data.get('_workflow_state', {}).get('step1')
    if not core:
        raise HTTPException(status_code=400, detail="Step 1 not completed")
    
    crime_scene = generate_crime_scene_with_llm(core)
    
    if not crime_scene:
        crime_scene = generate_crime_scene_fallback(core)
    
    # 更新session状态
    db_city.data['_workflow_state'] = {
        'step1': core,
        'step2': crime_scene
    }
    db.commit()
    
    return crime_scene

@app.post("/api/cities/{city_id}/cases/workflow/step3/", response_model=dict)
def workflow_step3(city_id: str, case_core: dict = None, crime_scene: dict = None, db: Session = Depends(get_db)):
    """Step 3: 生成证据链"""
    db_city = db.query(City).filter(City.id == city_id).first()
    if db_city is None:
        raise HTTPException(status_code=404, detail="City not found")
    
    state = db_city.data.get('_workflow_state', {})
    core = case_core or state.get('step1')
    scene = crime_scene or state.get('step2')
    
    if not core or not scene:
        raise HTTPException(status_code=400, detail="Step 1 or Step 2 not completed")
    
    evidence_result = generate_evidence_chain_with_llm(core, scene)
    
    if not evidence_result:
        evidence_chain = generate_evidence_chain_fallback(core, scene)
    else:
        evidence_chain = evidence_result.get('evidence_chain', [])
    
    db_city.data['_workflow_state'] = {
        'step1': core,
        'step2': scene,
        'step3': evidence_chain
    }
    db.commit()
    
    return {"evidence_chain": evidence_chain}

@app.post("/api/cities/{city_id}/cases/workflow/step4/", response_model=dict)
def workflow_step4(city_id: str, case_core: dict = None, db: Session = Depends(get_db)):
    """Step 4: 生成人物信息"""
    db_city = db.query(City).filter(City.id == city_id).first()
    if db_city is None:
        raise HTTPException(status_code=404, detail="City not found")
    
    core = case_core or db_city.data.get('_workflow_state', {}).get('step1')
    if not core:
        raise HTTPException(status_code=400, detail="Step 1 not completed")
    
    person_info = generate_person_info_with_llm(core)
    
    if not person_info:
        person_info = generate_person_info_fallback(core)
    
    state = db_city.data.get('_workflow_state', {})
    db_city.data['_workflow_state'] = {
        **state,
        'step4': person_info
    }
    db.commit()
    
    return person_info

@app.post("/api/cities/{city_id}/cases/workflow/step5/", response_model=dict)
def workflow_step5(city_id: str, case_data: dict = None, db: Session = Depends(get_db)):
    """Step 5: 校验并创建完整案件"""
    db_city = db.query(City).filter(City.id == city_id).first()
    if db_city is None:
        raise HTTPException(status_code=404, detail="City not found")
    
    # 使用传入的case_data或从session组装
    if case_data:
        full_case = case_data
    else:
        state = db_city.data.get('_workflow_state', {})
        if not all(k in state for k in ['step1', 'step2', 'step3', 'step4']):
            raise HTTPException(status_code=400, detail="Not all steps completed")
        
        full_case = {
            **state['step1'],
            'crime_scene': state['step2'],
            'evidence_chain': state['step3'],
            'person_info': state['step4'],
            'id': generate_id(),
            'created_at': datetime.now().isoformat()
        }
    
    # LLM校验
    validation = validate_case_with_llm(full_case)
    
    if validation and validation.get('is_valid'):
        print(f"✅ 校验通过！评分: {validation.get('score')}/100")
    else:
        full_case = validate_case_fallback(full_case)
    
    # 标准化数据格式
    full_case = normalize_case_data(full_case)
    
    # 保存到数据库
    db_case = Case(
        id=full_case["id"],
        city_id=city_id,
        type=full_case["type"],
        title=full_case.get("title", generate_case_title(full_case)),
        description=full_case.get("description", full_case.get("story_summary", "案件描述")),
        difficulty=full_case.get("difficulty", "medium"),
        status="pending",
        data=full_case,
        created_at=datetime.now()
    )
    db.add(db_case)
    db.commit()
    db.refresh(db_case)
    
    # 清除session状态
    if '_workflow_state' in db_city.data:
        del db_city.data['_workflow_state']
    db.commit()
    
    print_case_debug_info(full_case)
    
    return {
        "case": full_case,
        "validation": validation,
        "message": "案件创建成功！"
    }

# ==================== 辅助函数 ====================

def normalize_case_data(case_data):
    """标准化案件数据格式，确保兼容性"""
    # 添加缺失的字段
    if 'title' not in case_data:
        case_data['title'] = generate_case_title(case_data)
    
    if 'description' not in case_data:
        case_data['description'] = case_data.get('story_summary', '案件描述')
    
    if 'difficulty' not in case_data:
        case_data['difficulty'] = 'medium'
    
    # 确保type字段存在
    if 'type' not in case_data:
        case_data['type'] = case_data.get('case_type', 'murder')
    
    # 确保evidence_chain格式正确
    if 'evidence_chain' in case_data:
        for evidence in case_data['evidence_chain']:
            if 'id' not in evidence:
                evidence['id'] = generate_id()
            if 'discovered' not in evidence:
                evidence['discovered'] = False
            if 'analyzed' not in evidence:
                evidence['analyzed'] = False
    
    # 兼容旧格式（evidences字段）
    if 'evidences' not in case_data and 'evidence_chain' in case_data:
        case_data['evidences'] = case_data['evidence_chain']
    
    # 添加案件状态
    if 'status' not in case_data:
        case_data['status'] = 'pending'
    
    return case_data

def generate_case_title(case_data):
    """生成案件标题"""
    case_type = case_data.get('case_type', 'case')
    victim = case_data.get('victim', {})
    victim_name = victim.get('name', '受害者')
    
    titles = {
        'murder': f"{victim_name}谋杀案",
        'theft': f"{victim_name}家被盗",
        'fraud': f"{victim_name}被骗",
        'missing_person': f"{victim_name}失踪"
    }
    
    return titles.get(case_type, f"{victim_name}案件")

def print_case_debug_info(case_data):
    """打印案件调试信息"""
    print("\n" + "="*80)
    print("📋 案件详情 - 控制台调试信息")
    print("="*80)
    print(f"案件ID: {case_data.get('id', 'N/A')}")
    print(f"案件类型: {case_data.get('case_type', case_data.get('type', 'N/A'))}")
    print(f"案件标题: {case_data.get('title', 'N/A')}")
    print(f"案件描述: {case_data.get('description', case_data.get('story_summary', 'N/A'))[:100]}...")
    print(f"难度: {case_data.get('difficulty', 'N/A')}")
    print(f"状态: {case_data.get('status', 'N/A')}")
    print(f"案发地点: {case_data.get('location', {}).get('name', 'N/A')}")
    
    print("\n👤【受害者信息】")
    victim = case_data.get('victim', {})
    print(f"  姓名: {victim.get('name', 'N/A')}")
    print(f"  职业: {victim.get('occupation', 'N/A')}")
    print(f"  年龄: {victim.get('age', 'N/A')}")
    
    print("\n🔪【凶手信息】")
    murderer = case_data.get('murderer', case_data.get('suspect', {}))
    print(f"  姓名: {murderer.get('name', 'N/A')}")
    print(f"  职业: {murderer.get('occupation', 'N/A')}")
    print(f"  与受害者关系: {murderer.get('relation_to_victim', murderer.get('relation', 'N/A'))}")
    print(f"  动机: {murderer.get('motive', 'N/A')}")
    print(f"  手法: {murderer.get('method', 'N/A')}")
    
    print("\n👥【嫌疑人列表】")
    suspects = case_data.get('suspects', [])
    for idx, suspect in enumerate(suspects, 1):
        print(f"  {idx}. {suspect.get('name', 'N/A')} - {suspect.get('relation_to_victim', 'N/A')}")
    
    print("\n🔍【证据链】")
    evidences = case_data.get('evidence_chain', case_data.get('evidences', []))
    level_names = {1: '表面', 2: '线索', 3: '关键', 4: '误导'}
    
    for idx, evidence in enumerate(evidences, 1):
        level = level_names.get(evidence.get('level'), '未知')
        key_mark = ' ⭐' if evidence.get('is_key') else ''
        print(f"  {idx}. [{level}]{key_mark} {evidence.get('name', 'N/A')}")
        print(f"     类型: {evidence.get('type', 'N/A')}")
        print(f"     关联人物: {evidence.get('related_person', '无')}")
        print(f"     描述: {evidence.get('description', 'N/A')[:50]}...")
    
    print("\n" + "="*80)

# ==================== 备用生成函数（从generators.py导入） ====================

def generate_case_core_fallback(city_data):
    from generators import generate_case_core_fallback as fallback
    return fallback(city_data)

def generate_crime_scene_fallback(case_core):
    from generators import generate_crime_scene_fallback as fallback
    return fallback(case_core)

def generate_evidence_chain_fallback(case_core, crime_scene):
    from generators import generate_evidence_chain_fallback as fallback
    return fallback(case_core, crime_scene)

def generate_person_info_fallback(case_core):
    from generators import generate_person_info_fallback as fallback
    return fallback(case_core)

def validate_case_fallback(case_data):
    from generators import validate_case_fallback as fallback
    return fallback(case_data)

# ==================== 健康检查 ====================

@app.get("/api/health")
def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
