import { generateId, randomChoice, randomInt, shuffleArray } from '../../utils/helpers'
import { locationTypes, districtNames, locationNames } from '../templates/locationTemplates'
import { generateResidents, generateRelations } from './npcGenerator'

export const generateDistrict = (type, index) => {
  const names = districtNames[type] || districtNames.residential
  const locationTypeKeys = Object.keys(locationTypes)
  
  const locations = []
  const locationCount = randomInt(3, 5)
  
  for (let i = 0; i < locationCount; i++) {
    const locationType = randomChoice(locationTypeKeys)
    const locationInfo = locationTypes[locationType]
    const namesList = locationNames[locationType] || ['未知地点']
    
    locations.push({
      id: generateId(),
      name: randomChoice(namesList),
      type: locationType,
      address: `${names[index]}${randomInt(1, 99)}号`,
      districtId: '',
      hasSurveillance: locationInfo.hasSurveillance,
      records: generateRecords(locationInfo),
      searchable: true
    })
  }
  
  return {
    id: generateId(),
    name: names[index % names.length],
    type,
    locations
  }
}

const generateRecords = (locationInfo) => {
  const records = []
  const recordCount = randomInt(5, 15)
  
  for (let i = 0; i < recordCount; i++) {
    const recordType = randomChoice(locationInfo.recordTypes)
    const hoursAgo = randomInt(1, 72)
    const timestamp = new Date(Date.now() - hoursAgo * 3600000)
    
    records.push({
      id: generateId(),
      type: recordType,
      personId: generateId(),
      timestamp,
      details: getRecordDetails(recordType)
    })
  }
  
  return records.sort((a, b) => b.timestamp - a.timestamp)
}

const getRecordDetails = (type) => {
  const details = {
    transaction: '消费¥' + randomInt(10, 500),
    entry: '进入',
    exit: '离开',
    call: '通话记录'
  }
  return details[type] || '记录'
}

export const generateCity = (cityName) => {
  const districtTypes = ['residential', 'commercial', 'industrial', 'recreational']
  const districts = districtTypes.map((type, index) => {
    const district = generateDistrict(type, index)
    district.locations.forEach(loc => {
      loc.districtId = district.id
    })
    return district
  })
  
  const allLocations = districts.flatMap(d => d.locations)
  const residenceLocations = allLocations.filter(l => l.type === 'residence')
  const residenceIds = residenceLocations.map(l => l.id)
  
  const residents = generateResidents(randomInt(30, 50), residenceIds)
  const residentsWithRelations = generateRelations(residents)
  
  return {
    id: generateId(),
    name: cityName || '无名城',
    districts,
    residents: residentsWithRelations,
    createdAt: new Date(),
    currentTime: new Date()
  }
}

export const getLocationById = (city, locationId) => {
  for (const district of city.districts) {
    const location = district.locations.find(l => l.id === locationId)
    if (location) return location
  }
  return null
}

export const getNPCById = (city, npcId) => {
  return city.residents.find(r => r.id === npcId)
}

export const getNPCsAtLocation = (city, locationId, time) => {
  const location = getLocationById(city, locationId)
  if (!location) return []
  
  return city.residents.filter(resident => {
    const scheduleItem = resident.schedule.find(s => {
      const scheduleTime = new Date()
      const [hours, minutes] = s.time.split(':').map(Number)
      scheduleTime.setHours(hours, minutes, 0, 0)
      
      const currentHour = time.getHours()
      const scheduleHour = scheduleTime.getHours()
      
      return Math.abs(currentHour - scheduleHour) <= 2 && s.location === location.type
    })
    return scheduleItem
  })
}