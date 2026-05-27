import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { generateCity, getLocationById, getNPCById, getNPCsAtLocation } from '../data/generators/cityGenerator'

export const useCityStore = defineStore('city', () => {
  const districts = ref([])
  const locations = ref([])
  const residents = ref([])
  const selectedLocationId = ref(null)
  const cityName = ref('')

  const selectedLocation = computed(() => {
    if (!selectedLocationId.value) return null
    return getLocationById({ districts: districts.value, residents: residents.value }, selectedLocationId.value)
  })

  const generateNewCity = (name) => {
    cityName.value = name
    const city = generateCity(name)
    districts.value = city.districts
    residents.value = city.residents
    locations.value = city.districts.flatMap(d => d.locations)
    selectedLocationId.value = null
    return city
  }

  const selectLocation = (locationId) => {
    selectedLocationId.value = locationId
  }

  const getRecords = (locationId, startTime, endTime) => {
    const location = getLocationById({ districts: districts.value, residents: residents.value }, locationId)
    if (!location) return []
    
    return location.records.filter(record => {
      const recordTime = new Date(record.timestamp)
      return recordTime >= startTime && recordTime <= endTime
    })
  }

  const getResident = (residentId) => {
    return getNPCById({ districts: districts.value, residents: residents.value }, residentId)
  }

  const getResidentsAtLocation = (locationId, time) => {
    return getNPCsAtLocation(
      { districts: districts.value, residents: residents.value },
      locationId,
      time || new Date()
    )
  }

  return {
    districts,
    locations,
    residents,
    selectedLocationId,
    selectedLocation,
    cityName,
    generateNewCity,
    selectLocation,
    getRecords,
    getResident,
    getResidentsAtLocation
  }
})