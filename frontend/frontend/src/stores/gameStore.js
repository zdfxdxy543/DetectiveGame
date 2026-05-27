import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { api } from '../services/api'

export const useGameStore = defineStore('game', () => {
  const currentCity = ref(null)
  const currentCase = ref(null)
  const collectedEvidence = ref([])
  const gameTime = ref(new Date())
  const gamePhase = ref('menu')
  const playerName = ref('')
  const stats = ref({
    casesSolved: 0,
    casesFailed: 0,
    totalTime: 0
  })
  const cities = ref([])
  const npcs = ref([])
  const interrogationHistory = ref([])

  const isPlaying = computed(() => gamePhase.value === 'city' || gamePhase.value === 'investigation')

  const initializeGame = (name) => {
    playerName.value = name
    gamePhase.value = 'menu'
  }

  const loadCities = async () => {
    try {
      cities.value = await api.cities.getAll()
    } catch (error) {
      console.error('Failed to load cities:', error)
    }
  }

  const createCity = async (name) => {
    try {
      const city = await api.cities.create(name)
      currentCity.value = city
      await loadCities()
      gamePhase.value = 'city'
      gameTime.value = new Date()
    } catch (error) {
      console.error('Failed to create city:', error)
    }
  }

  const loadCity = async (cityId) => {
    try {
      const city = await api.cities.getById(cityId)
      currentCity.value = city
      gamePhase.value = 'city'
    } catch (error) {
      console.error('Failed to load city:', error)
    }
  }

  const deleteCity = async (cityId) => {
    try {
      await api.cities.delete(cityId)
      await loadCities()
    } catch (error) {
      console.error('Failed to delete city:', error)
    }
  }

  const advanceTime = (minutes) => {
    gameTime.value = new Date(gameTime.value.getTime() + minutes * 60000)
    stats.value.totalTime += minutes
  }

  const startCase = async (caseObj) => {
    currentCase.value = caseObj
    collectedEvidence.value = []
    gamePhase.value = 'investigation'
  }

  const endCase = (success) => {
    if (success) {
      stats.value.casesSolved++
    } else {
      stats.value.casesFailed++
    }
    currentCase.value = null
    collectedEvidence.value = []
    gamePhase.value = 'city'
  }

  const collectEvidence = (evidence) => {
    if (!collectedEvidence.value.find(e => e.id === evidence.id)) {
      collectedEvidence.value.push({ ...evidence, collected: true })
    }
  }

  const analyzeEvidence = (evidenceId) => {
    const index = collectedEvidence.value.findIndex(e => e.id === evidenceId)
    if (index !== -1) {
      collectedEvidence.value[index] = {
        ...collectedEvidence.value[index],
        analyzed: true
      }
    }
  }

  const goToMenu = () => {
    gamePhase.value = 'menu'
    currentCity.value = null
    currentCase.value = null
    collectedEvidence.value = []
  }

  const goToCity = () => {
    gamePhase.value = 'city'
    currentCase.value = null
    collectedEvidence.value = []
    npcs.value = []
    interrogationHistory.value = []
  }

  const loadNPCs = async (caseId) => {
    try {
      const result = await api.cases.getNPCs(caseId)
      npcs.value = result.npcs || []
    } catch (error) {
      console.error('Failed to load NPCs:', error)
    }
  }

  const interrogateNPC = async (npcName) => {
    try {
      const result = await api.cases.interrogate(currentCase.value.id, npcName)
      
      const record = {
        npcName: result.npc_name,
        response: result.response,
        timestamp: new Date().toLocaleTimeString(),
        source: result.source
      }
      
      interrogationHistory.value.push(record)
      
      return result
    } catch (error) {
      console.error('Failed to interrogate NPC:', error)
      throw error
    }
  }

  const getRevealedNPCs = computed(() => {
    return npcs.value.filter(npc => npc.revealed || npc.role === 'victim')
  })

  return {
    currentCity,
    currentCase,
    collectedEvidence,
    gameTime,
    gamePhase,
    playerName,
    stats,
    cities,
    npcs,
    interrogationHistory,
    isPlaying,
    getRevealedNPCs,
    initializeGame,
    loadCities,
    createCity,
    loadCity,
    deleteCity,
    saveCity: () => {},
    advanceTime,
    startCase,
    endCase,
    collectEvidence,
    analyzeEvidence,
    loadNPCs,
    interrogateNPC,
    goToMenu,
    goToCity
  }
})