import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { api } from '../services/api'

export const useCaseStore = defineStore('case', () => {
  const activeCase = ref(null)
  const searchHistory = ref([])
  const lastSearchResult = ref(null)
  const progress = ref(0)
  const gameTime = ref(new Date())

  const evidences = computed(() => {
    if (!activeCase.value?.data) return []
    const data = activeCase.value.data
    return data.evidence_chain || data.evidences || []
  })

  const surfaceEvidences = computed(() => {
    return evidences.value.filter(e => e.level === 1 && e.discovered)
  })

  const shallowEvidences = computed(() => {
    return evidences.value.filter(e => e.level === 2 && e.discovered)
  })

  const deepEvidences = computed(() => {
    return evidences.value.filter(e => e.level >= 3 && e.discovered)
  })

  const relatedNPCs = computed(() => {
    if (!activeCase.value?.data) return []
    const data = activeCase.value.data
    const npcs = []
    
    if (data.victim) {
      npcs.push({ ...data.victim, role: 'victim' })
    }
    
    if (data.murderer) {
      const murdererRevealed = data.murderer.revealed || data._murdererRevealed
      if (murdererRevealed) {
        npcs.push({ ...data.murderer, role: 'suspect', is_murderer: true })
      }
    }
    
    if (data.suspect && data.suspect.revealed) {
      npcs.push({ ...data.suspect, role: 'suspect' })
    }
    
    if (data.suspects && Array.isArray(data.suspects)) {
      data.suspects.forEach(s => {
        if (s.revealed) {
          npcs.push({ ...s, role: 'suspect' })
        }
      })
    }
    
    if (data.person_info) {
      if (data.person_info.suspects_info) {
        data.person_info.suspects_info.forEach(s => {
          if (s.revealed === true) {
            npcs.push({ name: s.name, role: 'suspect', testimony: s.testimony, alibi: s.alibi })
          }
        })
      }
    }
    
    return npcs
  })

  const suspectRevealed = computed(() => {
    const data = activeCase.value?.data
    if (!data) return false
    return data.murderer?.revealed || data.suspect?.revealed || data._murdererRevealed || false
  })

  const caseTitle = computed(() => {
    const data = activeCase.value?.data
    if (!data) return '案件'
    return data.title || data.story_summary || '案件'
  })

  const caseType = computed(() => {
    const data = activeCase.value?.data
    if (!data) return 'murder'
    return data.type || data.case_type || 'murder'
  })

  const caseDescription = computed(() => {
    const data = activeCase.value?.data
    if (!data) return ''
    return data.description || data.story_summary || ''
  })

  const location = computed(() => {
    const data = activeCase.value?.data
    if (!data) return null
    return data.location || null
  })

  const murderer = computed(() => {
    const data = activeCase.value?.data
    if (!data) return null
    return data.murderer || data.suspect || null
  })

  const victim = computed(() => {
    const data = activeCase.value?.data
    if (!data) return null
    return data.victim || null
  })

  const suspects = computed(() => {
    const data = activeCase.value?.data
    if (!data) return []
    return data.suspects || []
  })

  const revealedPersons = computed(() => {
    const data = activeCase.value?.data
    if (!data) return []
    
    const persons = []
    
    if (data.victim?.name) {
      persons.push(data.victim.name)
    }
    
    if (data.murderer?.revealed && data.murderer?.name) {
      persons.push(data.murderer.name)
    }
    
    if (data.suspect?.revealed && data.suspect?.name) {
      persons.push(data.suspect.name)
    }
    
    if (data.suspects && Array.isArray(data.suspects)) {
      data.suspects.forEach(s => {
        if (s.revealed && s.name) {
          persons.push(s.name)
        }
      })
    }
    
    if (data.person_info?.suspects_info) {
      data.person_info.suspects_info.forEach(s => {
        if (s.revealed === true && s.name) {
          persons.push(s.name)
        }
      })
    }
    
    return persons
  })

  const maskPersonName = (text, isReport = false) => {
    if (!text) return text
    
    if (isReport) {
      return text
    }
    
    const revealed = revealedPersons.value
    
    let result = text
    const allPersons = []
    
    const data = activeCase.value?.data
    if (data) {
      if (data.victim?.name) allPersons.push(data.victim.name)
      if (data.murderer?.name) allPersons.push(data.murderer.name)
      if (data.suspect?.name) allPersons.push(data.suspect.name)
      if (data.suspects && Array.isArray(data.suspects)) {
        data.suspects.forEach(s => s.name && allPersons.push(s.name))
      }
      if (data.person_info?.suspects_info) {
        data.person_info.suspects_info.forEach(s => s.name && allPersons.push(s.name))
      }
    }
    
    allPersons.forEach(name => {
      if (!revealed.includes(name)) {
        result = result.replace(new RegExp(name, 'g'), '<未知>')
      }
    })
    
    return result
  }

  const storySummary = computed(() => {
    const data = activeCase.value?.data
    if (!data) return ''
    return data.story_summary || ''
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

    const keywordStr = typeof keyword === 'string' ? keyword.trim() : String(keyword || '').trim()
    if (!keywordStr) return []

    if (!searchHistory.value.includes(keywordStr)) {
      searchHistory.value.push(keywordStr)
    }

    try {
      const result = await api.cases.search(activeCase.value.id, keywordStr)
      
      lastSearchResult.value = {
        keyword: keywordStr,
        found: result.found,
        evidences: result.evidences || []
      }

      if (result.updated_case) {
        activeCase.value = {
          ...activeCase.value,
          data: result.updated_case
        }
        
        if (result.updated_case.murderer?.revealed) {
          activeCase.value.data._murdererRevealed = true
        }
      }
      
      updateProgress()
      return result.evidences || []
    } catch (error) {
      console.error('Failed to search clue:', error)
      lastSearchResult.value = {
        keyword: keywordStr,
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
      if (activeCase.value.data) {
        activeCase.value.data.status = result.success ? 'solved' : 'failed'
      }
      return result
    } catch (error) {
      console.error('Failed to accuse suspect:', error)
      return { success: false, message: '指控失败' }
    }
  }

  const accuseByName = async (suspectName) => {
    if (!activeCase.value) return { success: false, message: 'No active case' }

    try {
      const result = await api.cases.accuse(activeCase.value.id, { suspect_id: suspectName })
      if (activeCase.value.data) {
        activeCase.value.data.status = result.success ? 'solved' : 'failed'
      }
      return result
    } catch (error) {
      console.error('Failed to accuse suspect:', error)
      return { success: false, message: '指控失败' }
    }
  }

  const updateProgress = () => {
    const allEvidences = evidences.value
    if (allEvidences.length === 0) {
      progress.value = 0
      return
    }

    const discovered = allEvidences.filter(e => e.discovered).length
    progress.value = Math.round((discovered / allEvidences.length) * 100)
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
    caseTitle,
    caseType,
    caseDescription,
    location,
    murderer,
    victim,
    suspects,
    storySummary,
    evidences,
    revealedPersons,
    maskPersonName,
    loadCase,
    createCase,
    searchClue,
    accuseSuspect,
    accuseByName,
    advanceTime,
    reset,
    updateProgress
  }
})
