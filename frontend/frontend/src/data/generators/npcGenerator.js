import { generateId, randomChoice, randomInt } from '../../utils/helpers'
import { firstNames, lastNames, occupations, personalityTypes, relationTypes, schedules, defaultSchedule } from '../templates/npcTemplates'

export const generateNPC = (residenceId) => {
  const firstName = randomChoice(firstNames)
  const lastName = randomChoice(lastNames)
  const occupation = randomChoice(occupations)
  
  return {
    id: generateId(),
    name: lastName ? lastName + firstName : firstName,
    age: randomInt(18, 70),
    occupation,
    residenceId,
    personality: randomChoice(personalityTypes),
    schedule: schedules[occupation] || defaultSchedule,
    avatar: `avatar-${randomInt(1, 8)}`,
    relations: []
  }
}

export const generateResidents = (count, residenceIds) => {
  const residents = []
  for (let i = 0; i < count; i++) {
    const residenceId = randomChoice(residenceIds)
    residents.push(generateNPC(residenceId))
  }
  return residents
}

export const generateRelations = (residents) => {
  const relationsCount = Math.floor(residents.length * 0.3)
  
  for (let i = 0; i < relationsCount; i++) {
    const person1 = randomChoice(residents)
    let person2 = randomChoice(residents)
    
    while (person2.id === person1.id) {
      person2 = randomChoice(residents)
    }
    
    const existingRelation = person1.relations.find(r => r.targetId === person2.id)
    if (!existingRelation) {
      const relationType = randomChoice(relationTypes)
      person1.relations.push({
        targetId: person2.id,
        type: relationType,
        description: getRelationDescription(relationType, person1, person2)
      })
      person2.relations.push({
        targetId: person1.id,
        type: relationType,
        description: getRelationDescription(relationType, person2, person1)
      })
    }
  }
  
  return residents
}

const getRelationDescription = (type, person1, person2) => {
  const descriptions = {
    family: `${person1.name}是${person2.name}的${randomChoice(['家人', '亲戚', '兄妹', '父母'])}`,
    friend: `${person1.name}和${person2.name}是朋友`,
    colleague: `${person1.name}和${person2.name}是同事`,
    enemy: `${person1.name}和${person2.name}关系不和`,
    lover: `${person1.name}和${person2.name}是恋人关系`,
    neighbor: `${person1.name}和${person2.name}是邻居`
  }
  return descriptions[type]
}