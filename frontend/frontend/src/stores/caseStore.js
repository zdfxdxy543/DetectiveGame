import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { api } from '../services/api'

export const useCaseStore = defineStore('case', () => {
  const activeCase = ref(null)
  const searchHistory = ref([])
  const lastSearchResult = ref(null)
  const progress = ref(0)
  const gameTime = ref(new Date())

  const surfaceEvidences = computed(() => {
    if (!activeCase.value) return []
    return activeCase.value.data?.evidences?.filter(e => e.level === 1 && e.discovered) || []
  })

  const shallowEvidences = computed(() => {
    if (!activeCase.value) return []
    return activeCase.value.data?.evidences?.filter(e => e.level === 2 && e.discovered) || []
  })

  const deepEvidences = computed(() => {
    if (!activeCase.value) return []
    return activeCase.value.data?.evidences?.filter(e => e.level >= 3 && e.discovered) || []
  })

  const relatedNPCs = computed(() => {
    if (!activeCase.value) return []
    const npcs = []
    
    if (activeCase.value.data?.victim) {
      npcs.push(activeCase.value.data.victim)
    }
    
    if (activeCase.value.data?.suspect?.revealed) {
      npcs.push(activeCase.value.data.suspect)
    }
    
    if (activeCase.value.data?.other_npcs) {
      activeCase.value.data.other_npcs.forEach(npc => {
        if (npc.revealed) {
          npcs.push(npc)
        }
      })
    }
    
    return npcs
  })

  const suspectRevealed = computed(() => {
    return activeCase.value?.data?.suspect?.revealed || false
  })

  const loadCase = async (caseId) => {
    try {
      const caseData = await api.cases.getById(caseId)
      activeCase.value = { id: caseId, data: caseData }
      updateProgress()
    } catch (error) {
      console.error('Failed to load case:', error)
    }
  }

  const createCase = async (cityId, useLLM = false) => {
    try {
      const caseData = useLLM 
        ? await api.cases.createWithLLM(cityId)
        : await api.cases.create(cityId)
      activeCase.value = { id: caseData.id, data: caseData }
      updateProgress()
      return caseData
    } catch (error) {
      console.error('Failed to create case:', error)
    }
  }

  const searchClue = async (keyword) => {
    if (!activeCase.value) return []

    const trimmedKeyword = keyword.trim()
    if (!trimmedKeyword) return []

    if (!searchHistory.value.includes(trimmedKeyword)) {
      searchHistory.value.push(trimmedKeyword)
    }

    try {
      const result = await api.cases.search(activeCase.value.id, trimmedKeyword)
      
      console.log('搜索结果:', result)
      
      lastSearchResult.value = {
        keyword: trimmedKeyword,
        found: result.found,
        evidences: result.evidences
      }

      activeCase.value = {
        ...activeCase.value,
        data: result.updated_case
      }
      console.log('更新后的案件数据:', activeCase.value.data)
      console.log('已发现证据数量:', activeCase.value.data.evidences.filter(e => e.discovered).length)
      
      updateProgress()

      return result.evidences
    } catch (error) {
      console.error('Failed to search clue:', error)
      lastSearchResult.value = {
        keyword: trimmedKeyword,
        found: false,
        evidences: []
      }
      return []
    }
  }

  const accuseSuspect = async (suspectId) => {
    if (!activeCase.value) return { success: false, message: 'No active case' }

    try {
      const result = await api.cases.accuse(activeCase.value.id, suspectId)
      activeCase.value.data.status = result.success ? 'solved' : 'failed'
      return result
    } catch (error) {
      console.error('Failed to accuse suspect:', error)
      return { success: false, message: '指控失败' }
    }
  }

  const updateProgress = () => {
    if (!activeCase.value?.data?.evidences) {
      progress.value = 0
      return
    }

    const total = activeCase.value.data.evidences.length
    const discovered = activeCase.value.data.evidences.filter(e => e.discovered).length
    
    progress.value = Math.round((discovered / total) * 100)
  }

  const advanceTime = (minutes) => {
    gameTime.value = new Date(gameTime.value.getTime() + minutes * 60000)
  }

  const reset = () => {
    activeCase.value = null
    searchHistory.value = []
    lastSearchResult.value = null
    progress.value = 0
  }

  return {
    activeCase,
    searchHistory,
    lastSearchResult,
    progress,
    gameTime,
    surfaceEvidences,
    shallowEvidences,
    deepEvidences,
    relatedNPCs,
    suspectRevealed,
    loadCase,
    createCase,
    searchClue,
    accuseSuspect,
    advanceTime,
    reset
  }
})