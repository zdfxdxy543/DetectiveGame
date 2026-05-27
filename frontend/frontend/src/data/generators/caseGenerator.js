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
      clues: [],
      locationId: location.id,
      relatedPersonId: suspect.id,
      isKey: true,
      discovered: false,
      analyzed: false,
      requiredClues: template.requiredClues,
      revealsPerson: true,
      unlockMessage: `通过"${template.requiredClues.join('和')}"发现了关键证据！`
    })
  }
  
  return evidences
}

const generateHint = (template, suspect, victim) => {
  return template
    .replace('{person}', randomChoice([suspect.name, victim.name]))
    .replace('{bloodType}', randomChoice(['A', 'B', 'AB', 'O']))
    .replace('{height}', randomInt(165, 185))
    .replace('{size}', randomInt(38, 44))
    .replace('{time}', `${randomInt(18, 23)}:${String(randomInt(0, 59)).padStart(2, '0')}`)
    .replace('{appearance}', randomChoice(['穿黑色外套', '戴帽子', '戴口罩', '身材高大']))
    .replace('{amount}', randomInt(5000, 50000))
    .replace('{item}', randomChoice(['钱包', '手机', '钥匙', '手套']))
    .replace('{clue}', randomChoice(['指纹', 'DNA', '痕迹']))
}

export const searchByClue = (caseObj, keyword) => {
  const normalizedKeyword = keyword.trim()
  const category = getClueCategory(normalizedKeyword)
  
  const newlyDiscovered = []
  
  for (const evidence of caseObj.evidences) {
    if (evidence.discovered) continue
    
    if (evidence.level === evidenceLevels.shallow && evidence.requiredClue) {
      const matches = evidence.requiredClue === normalizedKeyword ||
        (category && getClueCategory(evidence.requiredClue) === category)
      
      if (matches) {
        evidence.discovered = true
        newlyDiscovered.push(evidence)
      }
    }
    
    if (evidence.level === evidenceLevels.deep && evidence.requiredClues) {
      if (!caseObj.discoveredClues.includes(normalizedKeyword)) {
        caseObj.discoveredClues.push(normalizedKeyword)
      }
      
      const allCluesFound = evidence.requiredClues.every(clue => {
        const clueCategory = getClueCategory(clue)
        return caseObj.discoveredClues.some(dc => 
          dc === clue || getClueCategory(dc) === clueCategory
        )
      })
      
      if (allCluesFound) {
        evidence.discovered = true
        newlyDiscovered.push(evidence)
      }
    }
  }
  
  for (const evidence of newlyDiscovered) {
    if (evidence.revealsPerson && evidence.relatedPersonId) {
      if (!caseObj.revealedPersons.includes(evidence.relatedPersonId)) {
        caseObj.revealedPersons.push(evidence.relatedPersonId)
      }
    }
  }
  
  return newlyDiscovered
}

export const getSurfaceEvidences = (caseObj) => {
  return caseObj.evidences.filter(e => 
    e.level === evidenceLevels.surface && e.discovered
  )
}

export const getDiscoveredEvidences = (caseObj) => {
  return caseObj.evidences.filter(e => e.discovered)
}

export const getUndiscoveredEvidences = (caseObj) => {
  return caseObj.evidences.filter(e => !e.discovered)
}

export const analyzeEvidence = (evidence) => {
  return {
    ...evidence,
    analyzed: true
  }
}

export const validateAccusation = (caseObj, suspectId) => {
  return caseObj.suspectId === suspectId
}

export const getCaseProgress = (caseObj) => {
  const discoveredCount = caseObj.evidences.filter(e => e.discovered).length
  const analyzedCount = caseObj.evidences.filter(e => e.analyzed).length
  const totalCount = caseObj.evidences.length
  
  return Math.round(((discoveredCount * 2 + analyzedCount) / (totalCount * 3)) * 100)
}

export const getRelatedNPCs = (city, caseObj) => {
  if (!city || !caseObj) return []
  
  return city.residents
    .filter(r => caseObj.revealedPersons.includes(r.id))
    .map(r => ({
      ...r,
      role: r.id === caseObj.victimId ? 'victim' : 
            r.id === caseObj.suspectId ? 'suspect' : 'witness'
    }))
}