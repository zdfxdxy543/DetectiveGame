<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useGameStore } from '../stores/gameStore'
import { Search, Play, User, Building2, Trash2 } from 'lucide-vue-next'

const router = useRouter()
const gameStore = useGameStore()

const playerName = ref('')
const cityName = ref('')
const showCityForm = ref(false)

onMounted(async () => {
  await gameStore.loadCities()
})

const startGame = () => {
  if (playerName.value.trim()) {
    gameStore.initializeGame(playerName.value.trim())
    showCityForm.value = true
  }
}

const createCity = async () => {
  if (cityName.value.trim()) {
    await gameStore.createCity(cityName.value.trim())
    router.push('/city')
  }
}

const selectCity = async (city) => {
  await gameStore.loadCity(city.id)
  router.push('/city')
}

const removeCity = async (cityId) => {
  await gameStore.deleteCity(cityId)
}
</script>

<template>
  <div class="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 flex items-center justify-center p-4">
    <div class="max-w-lg w-full">
      <div class="text-center mb-8">
        <div class="inline-flex items-center justify-center w-20 h-20 bg-purple-600 rounded-full mb-4">
          <Search class="w-10 h-10 text-white" />
        </div>
        <h1 class="text-4xl font-bold text-white mb-2">侦探档案</h1>
        <p class="text-purple-300">揭开真相，还原正义</p>
      </div>

      <div v-if="!showCityForm" class="bg-slate-800/80 backdrop-blur rounded-xl p-6 shadow-xl">
        <div class="space-y-4">
          <div>
            <label class="block text-purple-200 text-sm mb-2">侦探姓名</label>
            <div class="relative">
              <User class="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-purple-400" />
              <input
                v-model="playerName"
                type="text"
                placeholder="输入你的侦探代号"
                class="w-full bg-slate-700 text-white placeholder-slate-400 rounded-lg px-10 py-3 focus:outline-none focus:ring-2 focus:ring-purple-500 transition-all"
                @keyup.enter="startGame"
              />
            </div>
          </div>

          <button
            @click="startGame"
            class="w-full bg-gradient-to-r from-purple-600 to-pink-600 text-white font-semibold py-3 rounded-lg hover:from-purple-700 hover:to-pink-700 transition-all flex items-center justify-center gap-2"
          >
            <Play class="w-5 h-5" />
            开始新游戏
          </button>
        </div>

        <div v-if="gameStore.cities.length > 0" class="mt-6 pt-6 border-t border-slate-700">
          <h3 class="text-purple-200 text-sm font-semibold mb-3">已保存的城市</h3>
          <div class="space-y-2">
            <div
              v-for="city in gameStore.cities"
              :key="city.id"
              class="flex items-center justify-between bg-slate-700/50 rounded-lg p-3 hover:bg-slate-700 transition-colors"
            >
              <button
                @click="selectCity(city)"
                class="flex items-center gap-3 flex-1 text-left"
              >
                <Building2 class="w-5 h-5 text-purple-400" />
                <span class="text-white">{{ city.name }}</span>
              </button>
              <button
                @click="removeCity(city.id)"
                class="p-2 text-slate-400 hover:text-red-400 transition-colors"
              >
                <Trash2 class="w-4 h-4" />
              </button>
            </div>
          </div>
        </div>
      </div>

      <div v-else class="bg-slate-800/80 backdrop-blur rounded-xl p-6 shadow-xl">
        <div class="text-center mb-6">
          <h2 class="text-2xl font-bold text-white mb-2">创建你的城市</h2>
          <p class="text-purple-300 text-sm">为你的侦探之旅选择一个城市</p>
        </div>

        <div class="space-y-4">
          <div>
            <label class="block text-purple-200 text-sm mb-2">城市名称</label>
            <input
              v-model="cityName"
              type="text"
              placeholder="输入城市名称"
              class="w-full bg-slate-700 text-white placeholder-slate-400 rounded-lg px-4 py-3 focus:outline-none focus:ring-2 focus:ring-purple-500 transition-all"
              @keyup.enter="createCity"
            />
          </div>

          <button
            @click="createCity"
            class="w-full bg-gradient-to-r from-purple-600 to-pink-600 text-white font-semibold py-3 rounded-lg hover:from-purple-700 hover:to-pink-700 transition-all flex items-center justify-center gap-2"
          >
            <Play class="w-5 h-5" />
            创建城市并开始调查
          </button>

          <button
            @click="showCityForm = false"
            class="w-full bg-slate-700 text-slate-300 font-semibold py-2 rounded-lg hover:bg-slate-600 transition-all"
          >
            返回
          </button>
        </div>
      </div>

      <div class="mt-6 text-center text-slate-400 text-sm">
        <p>灵感来源：《真探》系列 | 《欢迎来到特调局》</p>
      </div>
    </div>
  </div>
</template>