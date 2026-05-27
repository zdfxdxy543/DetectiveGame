import { generateId, randomChoice, randomInt, shuffleArray } from '../../utils/helpers'
import { caseTypes, motives } from '../templates/caseTemplates'
import { 
  evidenceLevels, 
  surfaceEvidenceTemplates, 
  shallowEvidenceTemplates, 
  deepEvidenceTemplates,
  getClueCategory
} from '../templates/evidenceTemplates'
import { getLocationById } from './cityGenerator'

// ==================== 原有generateCase接口（保持兼容） ====================

export const generateCase = (city, difficulty = null) => {
  const caseType = difficulty ? 
    Object.keys(caseTypes).find(k => caseTypes[k].difficulty === difficulty) || randomChoice(Object.keys(caseTypes)) :
    randomChoice(Object.keys(caseTypes))
  
  const caseInfo = caseTypes[caseType]
  const validLocationTypes = ['residence', 'office', 'park', 'mall', 'convenience_store']
  
  const districtWithValidLocation = city.districts.find(d => 
    d.locations.some(l => validLocationTypes.includes(l.type))
  )
  
  const location = randomChoice(
    districtWithValidLocation.locations.filter(l => validLocationTypes.includes(l.type))
  )
  
  const victim = randomChoice(city.residents)
  const suspects = city.residents.filter(r => 
    r.id !== victim.id && 
    r.relations.some(rel => rel.targetId === victim.id)
  )
  
  const suspect = suspects.length > 0 ? randomChoice(suspects) : randomChoice(city.residents.filter(r => r.id !== victim.id))
  
  const motive = randomChoice(motives[caseType])
  
  const evidences = generateLayeredEvidences(city, caseInfo, location, victim, suspect)
  
  const revealedPersons = [victim.id]
  
  return {
    id: generateId(),
    type: caseType,
    title: generateTitle(caseType, victim),
    description: generateDescription(caseType, victim, location, motive),
    difficulty: caseInfo.difficulty,
    status: 'pending',
    locationId: location.id,
    victimId: victim.id,
    suspectId: suspect.id,
    motive,
    evidences,
    revealedPersons,
    discoveredClues: [],
    createdAt: new Date(),
    timeLimit: caseInfo.timeLimit,
    progress: 0
  }
}

const generateTitle = (caseType, victim) => {
  const titles = {
    murder: `${victim.name}谋杀案`,
    theft: `${victim.name}家被盗`,
    fraud: `${victim.name}被骗`,
    missing_person: `${victim.name}失踪`
  }
  return titles[caseType] || '案件'
}

const generateDescription = (caseType, victim, location, motive) => {
  const descriptions = {
    murder: `${victim.name}被发现死于${location.name}。请调查现场，找出真凶。`,
    theft: `${victim.name}报案称家中财物被盗。请调查现场，找回失物。`,
    fraud: `${victim.name}声称被人诈骗。请调查相关线索。`,
    missing_person: `${victim.name}已失踪超过24小时。请调查其下落。`
  }
  return descriptions[caseType] || '案件描述'
}

const generateLayeredEvidences = (city, caseInfo, location, victim, suspect) => {
  const evidences = []
  
  const surfaceCount = randomInt(3, 5)
  const shuffledSurface = shuffleArray([...surfaceEvidenceTemplates])
  
  for (let i = 0; i < surfaceCount; i++) {
    const template = shuffledSurface[i]
    const clue = randomChoice(template.clues)
    
    evidences.push({
      id: generateId(),
      name: template.name,
      type: template.type,
      level: evidenceLevels.surface,
      description: template.description,
      hint: template.hint.replace('{clue}', clue),
      clues: template.clues,
      locationId: location.id,
      relatedPersonId: null,
      isKey: false,
      discovered: true,
      analyzed: false,
      requiredClue: null,
      revealsPerson: false
    })
  }
  
  const shallowCount = randomInt(3, 5)
  const shuffledShallow = shuffleArray([...shallowEvidenceTemplates])
  
  for (let i = 0; i < shallowCount; i++) {
    const template = shuffledShallow[i]
    const revealsPerson = template.revealsPerson && randomInt(0, 100) > 50
    
    evidences.push({
      id: generateId(),
      name: template.name,
      type: template.type,
      level: evidenceLevels.shallow,
      description: template.description,
      hint: generateHint(template.hint, suspect, victim),
      clues: template.clues || [],
      locationId: location.id,
      relatedPersonId: revealsPerson ? suspect.id : null,
      isKey: revealsPerson,
      discovered: false,
      analyzed: false,
      requiredClue: template.requiredClue,
      revealsPerson,
      unlockMessage: `通过"${template.requiredClue}"发现了新线索！`
    })
  }
  
  const deepCount = randomInt(1, 3)
  const shuffledDeep = shuffleArray([...deepEvidenceTemplates])
  
  for (let i = 0; i < deepCount; i++) {
    const template = shuffledDeep[i]
    
    evidences.push({
      id: generateId(),
      name: template.name,
      type: template.type,
      level: evidenceLevels.deep,
      description: template.description,
      hint: template.hint
        .replace('{suspect}', suspect.name)
        .replace('{time}', `${randomInt(18, 23)}:${String(randomInt(0, 59)).padStart(2, '0')}`),
      clues: template.clues || [],
      locationId: location.id,
      relatedPersonId: suspect.id,
      isKey: template.isKey || false,
      discovered: false,
      analyzed: false,
      requiredClues: template.requiredClues,
      revealsPerson: true,
      unlockMessage: '发现了关键证据！'
    })
  }
  
  return evidences
}

const generateHint = (hint, suspect, victim) => {
  const bloodTypes = ['A', 'B', 'AB', 'O']
  const amounts = ['5万', '10万', '20万', '50万', '100万']
  
  return hint
    .replace('{person}', suspect.name)
    .replace('{victim}', victim.name)
    .replace('{blood_type}', randomChoice(bloodTypes))
    .replace('{amount}', randomChoice(amounts))
    .replace('{time}', `${randomInt(8, 22)}:${String(randomInt(0, 59)).padStart(2, '0')}`)
}

// ==================== 五步骤案件生成流程（前端版本） ====================

export const generateCaseWithWorkflow = async (city) => {
  console.log('🚀 开始五步骤案件生成流程')
  
  // Step 1: 生成核心人物和作案方式
  console.log('📋 Step 1: 生成核心人物和作案方式...')
  const caseCore = await generateCaseCore(city)
  
  // Step 2: 生成案发现场
  console.log('📍 Step 2: 生成案发现场...')
  const crimeScene = await generateCrimeScene(caseCore)
  
  // Step 3: 生成证据链
  console.log('🔍 Step 3: 生成证据链...')
  const evidenceChain = await generateEvidenceChain(caseCore, crimeScene)
  
  // Step 4: 生成人物信息
  console.log('👥 Step 4: 生成人物信息...')
  const personInfo = await generatePersonInfo(caseCore)
  
  // Step 5: 校验并组装
  console.log('✅ Step 5: 校验并组装...')
  const caseData = await validateAndAssemble(caseCore, crimeScene, evidenceChain, personInfo)
  
  console.log('🎉 案件生成完成！')
  return caseData
}

// Step 1: 生成核心人物和作案方式
const generateCaseCore = async (city) => {
  // 尝试调用后端API
  try {
    const response = await fetch(`/api/cities/${city.id}/cases/workflow/step1/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' }
    })
    
    if (response.ok) {
      return await response.json()
    }
  } catch (error) {
    console.warn('后端Step1调用失败，使用前端备用方案')
  }
  
  // 前端备用方案
  const caseTypesList = Object.keys(caseTypes)
  const caseType = randomChoice(caseTypesList)
  
  const victim = randomChoice(city.residents)
  
  const otherResidents = city.residents.filter(r => r.id !== victim.id)
  const murderer = randomChoice(otherResidents)
  
  const remainingResidents = otherResidents.filter(r => r.id !== murderer.id)
  const suspectCount = Math.min(2, remainingResidents.length)
  const suspects = []
  
  for (let i = 0; i < suspectCount; i++) {
    const suspect = randomChoice(remainingResidents)
    remainingResidents.splice(remainingResidents.indexOf(suspect), 1)
    suspects.push({
      name: suspect.name,
      occupation: suspect.occupation,
      relation_to_victim: randomChoice(['朋友', '同事', '邻居', '亲戚']),
      reason_for_suspicion: randomChoice([
        '案发时间出现在现场附近',
        '与受害者有经济纠纷',
        '案发前与受害者有争吵'
      ])
    })
  }
  
  const validLocationTypes = ['residence', 'office', 'park', 'mall']
  const location = randomChoice(city.locations.filter(l => validLocationTypes.includes(l.type)))
  
  return {
    case_type: caseType,
    victim: {
      id: victim.id,
      name: victim.name,
      occupation: victim.occupation,
      age: victim.age,
      description: `${victim.name}是一名${victim.occupation}`
    },
    murderer: {
      id: murderer.id,
      name: murderer.name,
      occupation: murderer.occupation,
      age: murderer.age,
      relation_to_victim: randomChoice(['朋友', '同事', '亲戚', '邻居']),
      motive: randomChoice(motives[caseType]),
      method: randomChoice(['刺杀', '毒杀', '勒杀', '钝器击打'])
    },
    suspects,
    location: {
      id: location.id,
      name: location.name,
      type: location.type,
      description: location.description
    },
    story_summary: `${victim.name}被发现死于${location.name}`
  }
}

// Step 2: 生成案发现场
const generateCrimeScene = async (caseCore) => {
  try {
    const response = await fetch('/api/cities/test/cases/workflow/step2/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(caseCore)
    })
    
    if (response.ok) {
      return await response.json()
    }
  } catch (error) {
    console.warn('后端Step2调用失败，使用前端备用方案')
  }
  
  const objectTemplates = {
    residence: ['桌子', '椅子', '窗户', '门', '沙发', '茶几', '书架'],
    office: ['办公桌', '电脑', '文件柜', '椅子', '窗户', '打印机'],
    park: ['长椅', '垃圾桶', '树木', '路灯', '凉亭'],
    mall: ['货架', '收银台', '橱窗', '监控']
  }
  
  const locationType = caseCore.location.type
  const objects = objectTemplates[locationType] || objectTemplates.residence
  
  const sceneObjects = []
  const selectedObjects = shuffleArray(objects).slice(0, 6)
  
  selectedObjects.forEach(objName => {
    sceneObjects.push({
      name: objName,
      description: `现场的${objName}`,
      status: randomChoice(['完好', '破损', '移动过', '有痕迹']),
      has_evidence: Math.random() > 0.3
    })
  })
  
  return {
    environment: {
      description: `位于${caseCore.location.name}的案发现场`,
      time_of_day: randomChoice(['晚上9点', '凌晨2点', '下午3点']),
      weather: randomChoice(['晴朗', '下雨', '阴天']),
      condition: randomChoice(['凌乱', '有打斗痕迹', '门窗破损'])
    },
    objects: sceneObjects
  }
}

// Step 3: 生成证据链
const generateEvidenceChain = async (caseCore, crimeScene) => {
  try {
    const response = await fetch('/api/cities/test/cases/workflow/step3/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ case_core: caseCore, crime_scene: crimeScene })
    })
    
    if (response.ok) {
      const result = await response.json()
      return result.evidence_chain || []
    }
  } catch (error) {
    console.warn('后端Step3调用失败，使用前端备用方案')
  }
  
  const evidenceChain = []
  
  // 表面证据
  const surfaceTemplates = [
    { name: '指纹', type: 'physical', description: '现场发现的指纹', found_at: '桌子' },
    { name: '脚印', type: 'physical', description: '地面的脚印', found_at: '地板' },
    { name: '血迹', type: 'physical', description: '现场的血迹', found_at: '地面' },
    { name: '手机', type: 'digital', description: '受害者的手机', found_at: '桌子' }
  ]
  
  surfaceTemplates.slice(0, 3).forEach(template => {
    evidenceChain.push({
      id: generateId(),
      name: template.name,
      type: template.type,
      description: template.description,
      hint: `现场发现${template.name}`,
      clues: [template.name, template.found_at],
      related_person: null,
      is_key: false,
      level: 1,
      found_at: template.found_at
    })
  })
  
  // 线索证据
  const shallowTemplates = [
    { name: '指纹鉴定报告', type: 'report', description: '指纹比对结果', clues: ['指纹', '鉴定'] },
    { name: '监控录像', type: 'digital', description: '附近监控', clues: ['监控', '录像'] },
    { name: '通话记录', type: 'digital', description: '手机通话记录', clues: ['通话', '记录'] }
  ]
  
  shallowTemplates.slice(0, 2).forEach(template => {
    evidenceChain.push({
      id: generateId(),
      name: template.name,
      type: template.type,
      description: template.description,
      hint: `分析发现${template.name}`,
      clues: template.clues,
      related_person: caseCore.murderer.name,
      is_key: false,
      level: 2
    })
  })
  
  // 关键证据
  const deepTemplates = [
    { name: 'DNA鉴定报告', type: 'report', description: 'DNA检测结果', is_key: true, clues: ['DNA', '鉴定'] },
    { name: '关键证词', type: 'testimony', description: '目击者证词', is_key: true, clues: ['证词', '目击者'] }
  ]
  
  deepTemplates.forEach(template => {
    evidenceChain.push({
      id: generateId(),
      name: template.name,
      type: template.type,
      description: template.description,
      hint: `关键${template.name}`,
      clues: template.clues,
      related_person: caseCore.murderer.name,
      is_key: template.is_key,
      level: 3
    })
  })
  
  // 误导证据
  if (caseCore.suspects.length > 0) {
    evidenceChain.push({
      id: generateId(),
      name: '可疑物品',
      type: 'physical',
      description: '看似指向嫌疑人的物品',
      hint: '发现可疑物品',
      clues: ['可疑', '物品'],
      related_person: caseCore.suspects[0].name,
      is_key: false,
      level: 4
    })
  }
  
  return evidenceChain
}

// Step 4: 生成人物信息
const generatePersonInfo = async (caseCore) => {
  try {
    const response = await fetch('/api/cities/test/cases/workflow/step4/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(caseCore)
    })
    
    if (response.ok) {
      return await response.json()
    }
  } catch (error) {
    console.warn('后端Step4调用失败，使用前端备用方案')
  }
  
  return {
    victim_info: {
      background: `${caseCore.victim.name}是一名${caseCore.victim.occupation}，生活看似平静`,
      last_known_activities: '案发当天正常上下班'
    },
    murderer_info: {
      name: caseCore.murderer.name,
      testimony: '案发时我在家，没有外出',
      alibi: '声称在家，但无人作证',
      personality: '性格内向，不善言辞',
      secret: '有不可告人的秘密'
    },
    suspects_info: caseCore.suspects.map(suspect => ({
      name: suspect.name,
      testimony: '我当时不在现场',
      alibi: randomChoice(['有朋友作证', '有监控证明', '在家休息']),
      personality: randomChoice(['开朗', '沉默', '急躁']),
      secret: '有一些个人秘密'
    }))
  }
}

// Step 5: 校验并组装
const validateAndAssemble = async (caseCore, crimeScene, evidenceChain, personInfo) => {
  // 合并所有数据
  const caseData = {
    ...caseCore,
    crime_scene: crimeScene,
    evidence_chain: evidenceChain,
    person_info: personInfo,
    id: generateId(),
    created_at: new Date().toISOString(),
    status: 'pending',
    difficulty: 'medium'
  }
  
  // 添加兼容字段
  caseData.type = caseData.case_type
  caseData.title = generateTitle(caseData.case_type, caseData.victim)
  caseData.description = caseData.story_summary
  caseData.evidences = evidenceChain
  
  // 校验证据链
  const keyCount = evidenceChain.filter(e => e.is_key).length
  const misleadingCount = evidenceChain.filter(e => e.level === 4).length
  
  if (keyCount < 2) {
    evidenceChain.push({
      id: generateId(),
      name: '关键物证',
      type: 'physical',
      description: '指向凶手的关键物证',
      hint: '关键物证',
      clues: ['关键', '物证'],
      related_person: caseCore.murderer.name,
      is_key: true,
      level: 3
    })
  }
  
  if (misleadingCount < 1 && caseCore.suspects.length > 0) {
    evidenceChain.push({
      id: generateId(),
      name: '误导性物品',
      type: 'physical',
      description: '看似指向嫌疑人的物品',
      hint: '发现可疑物品',
      clues: ['可疑', '物品'],
      related_person: caseCore.suspects[0].name,
      is_key: false,
      level: 4
    })
  }
  
  return caseData
}
