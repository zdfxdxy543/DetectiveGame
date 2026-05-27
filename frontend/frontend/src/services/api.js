const BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api'

export const api = {
  cities: {
    getAll: async () => {
      const response = await fetch(`${BASE_URL}/cities/`)
      return response.json()
    },
    
    getById: async (cityId) => {
      const response = await fetch(`${BASE_URL}/cities/${cityId}`)
      return response.json()
    },
    
    create: async (name) => {
      const response = await fetch(`${BASE_URL}/cities/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ name })
      })
      return response.json()
    },
    
    delete: async (cityId) => {
      const response = await fetch(`${BASE_URL}/cities/${cityId}`, {
        method: 'DELETE'
      })
      return response.json()
    }
  },
  
  cases: {
    getAll: async (cityId) => {
      const response = await fetch(`${BASE_URL}/cities/${cityId}/cases/`)
      return response.json()
    },
    
    getById: async (caseId) => {
      const response = await fetch(`${BASE_URL}/cases/${caseId}`)
      return response.json()
    },
    
    create: async (cityId) => {
      const response = await fetch(`${BASE_URL}/cities/${cityId}/cases/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        }
      })
      return response.json()
    },
    
    createWithLLM: async (cityId) => {
      const response = await fetch(`${BASE_URL}/cities/${cityId}/cases/llm/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        }
      })
      return response.json()
    },
    
    update: async (caseId, data) => {
      const response = await fetch(`${BASE_URL}/cases/${caseId}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(data)
      })
      return response.json()
    },
    
    search: async (caseId, keyword) => {
      const response = await fetch(`${BASE_URL}/cases/${caseId}/search/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ keyword })
      })
      return response.json()
    },
    
    accuse: async (caseId, suspectId) => {
      const response = await fetch(`${BASE_URL}/cases/${caseId}/accuse/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ suspect_id: suspectId })
      })
      return response.json()
    },
    
    getNPCs: async (caseId) => {
      const response = await fetch(`${BASE_URL}/cases/${caseId}/npcs`)
      return response.json()
    },
    
    interrogate: async (caseId, npcName) => {
      const response = await fetch(`${BASE_URL}/cases/${caseId}/interrogate/${encodeURIComponent(npcName)}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        }
      })
      return response.json()
    }
  },
  
  health: {
    check: async () => {
      const response = await fetch(`${BASE_URL}/health`)
      return response.json()
    }
  }
}