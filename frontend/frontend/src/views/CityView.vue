<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useGameStore } from '../stores/gameStore'
import { useCaseStore } from '../stores/caseStore'
import { MapPin, Clock, AlertTriangle, ChevronRight, Menu, X, Plus, Sparkles } from 'lucide-vue-next'
import { formatTime, formatDate } from '../utils/helpers'

const router = useRouter()
const gameStore = useGameStore()
const caseStore = useCaseStore()

const selectedDistrict = ref(null)
const showMenu = ref(false)
const currentTime = ref(new Date())
const pendingCases = ref([])
const useLLM = ref(false)

const difficulties = {
  easy: { label: '简单', color: 'bg-green-500' },
  medium: { label: '中等', color: 'bg-yellow-500' },
  hard: { label: '复杂', color: 'bg-red-500' }
}

const city = computed(() => gameStore.currentCity)

const districts = computed(() => {
  if (!city.value?.data?.districts) return []
  return city.value.data.districts.map(name => ({
    id: name,
    name: name,
    type: 'residential'
  }))
})

const getLocationsByDistrict = (districtName) => {
  if (!city.value?.data?.locations) return []
  return city.value.data.locations.filter(l => l.district === districtName)
}

const generateCase = async () => {
  if (city.value) {
    await caseStore.createCase(city.value.id, useLLM.value)
    gameStore.advanceTime(30)
    await loadCases()
  }
}

const viewCase = (caseObj) => {
  gameStore.startCase(caseObj)
  router.push(`/case/${caseObj.id}`)
}

const handleTimeAdvance = () => {
  gameStore.advanceTime(60)
  currentTime.value = new Date(gameStore.gameTime)
}

const loadCases = async () => {
  if (city.value) {
    try {
      const response = await fetch(`http://localhost:8000/api/cities/${city.value.id}/cases/`)
      pendingCases.value = await response.json()
    } catch (error) {
      console.error('Failed to load cases:', error)
    }
  }
}

onMounted(() => {
  currentTime.value = new Date(gameStore.gameTime)
  loadCases()
})

setInterval(() => {
  currentTime.value = new Date(gameStore.gameTime)
}, 1000)
</script>

<template>
  <div class="min-h-screen bg-slate-900 text-white">
    <header class="bg-slate-800/80 backdrop-blur border-b border-slate-700 sticky top-0 z-50">
      <div class="max-w-6xl mx-auto px-4 py-3 flex items-center justify-between">
        <div class="flex items-center gap-3">
          <button @click="showMenu = !showMenu" class="lg:hidden p-2">
            <Menu v-if="!showMenu" class="w-6 h-6" />
            <X v-else class="w-6 h-6" />
          </button>
          <div>
            <h1 class="text-xl font-bold text-purple-400">{{ city?.name || '无名城' }}</h1>
            <p class="text-xs text-slate-400">侦探：{{ gameStore.playerName }}</p>
          </div>
        </div>

        <div class="flex items-center gap-4">
          <div class="flex items-center gap-2 text-sm">
            <Clock class="w-4 h-4 text-purple-400" />
            <span>{{ formatDate(currentTime) }}</span>
            <span class="text-purple-400 font-mono">{{ formatTime(currentTime) }}</span>
          </div>
          <button
            @click="handleTimeAdvance"
            class="bg-purple-600 hover:bg-purple-700 px-3 py-1 rounded text-sm transition-colors"
          >
            推进时间
          </button>
        </div>
      </div>
    </header>

    <nav v-if="showMenu" class="lg:hidden bg-slate-800 border-b border-slate-700 p-4">
      <div class="space-y-2">
        <button
          @click="generateCase"
          class="w-full bg-purple-600 hover:bg-purple-700 px-4 py-2 rounded text-left transition-colors"
        >
          生成新案件
        </button>
        <div class="flex items-center justify-between px-2 py-2 bg-slate-700/50 rounded">
          <div class="flex items-center gap-2 text-sm text-slate-300">
            <Sparkles class="w-4 h-4 text-yellow-400" />
            <span>AI增强生成</span>
          </div>
          <button
            @click="useLLM = !useLLM"
            :class="[
              'relative w-10 h-5 rounded-full transition-colors',
              useLLM ? 'bg-purple-600' : 'bg-slate-600'
            ]"
          >
            <span
              :class="[
                'absolute top-0.5 w-4 h-4 bg-white rounded-full transition-transform',
                useLLM ? 'left-5 translate-x-0' : 'left-0.5'
              ]"
            ></span>
          </button>
        </div>
        <button
          @click="gameStore.goToMenu"
          class="w-full bg-slate-700 hover:bg-slate-600 px-4 py-2 rounded text-left transition-colors"
        >
          返回主菜单
        </button>
      </div>
    </nav>

    <main class="max-w-6xl mx-auto px-4 py-6">
      <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div class="lg:col-span-2">
          <div class="mb-6">
            <h2 class="text-lg font-semibold mb-4 flex items-center gap-2">
              <MapPin class="w-5 h-5 text-purple-400" />
              城市地图
            </h2>
          </div>

          <div class="space-y-4">
            <div
              v-for="district in districts"
              :key="district.id"
              class="bg-slate-800 rounded-xl overflow-hidden"
            >
              <button
                @click="selectedDistrict = selectedDistrict === district.id ? null : district.id"
                class="w-full px-4 py-3 flex items-center justify-between hover:bg-slate-700/50 transition-colors"
              >
                <div class="flex items-center gap-2">
                  <span class="text-lg">{{ district.name }}</span>
                  <span class="text-xs bg-slate-700 px-2 py-0.5 rounded text-slate-300">
                    {{ district.type === 'residential' ? '住宅区' : district.type === 'commercial' ? '商业区' : district.type === 'industrial' ? '工业区' : '休闲区' }}
                  </span>
                </div>
                <ChevronRight
                  class="w-5 h-5 transition-transform"
                  :class="{ 'rotate-90': selectedDistrict === district.id }"
                />
              </button>

              <div
                v-if="selectedDistrict === district.id"
                class="px-4 pb-4 grid grid-cols-2 sm:grid-cols-3 gap-2"
              >
                <div
                  v-for="location in getLocationsByDistrict(district.name)"
                  :key="location.id"
                  class="bg-slate-700/50 rounded-lg p-3 text-sm cursor-pointer hover:bg-slate-700 transition-colors"
                >
                  <div class="font-medium">{{ location.name }}</div>
                  <div class="text-xs text-slate-400">{{ location.type }}</div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div class="space-y-4">
          <div class="bg-gradient-to-br from-purple-900/50 to-pink-900/50 rounded-xl p-4">
            <div class="flex items-center gap-2 mb-3">
              <AlertTriangle class="w-5 h-5 text-yellow-400" />
              <h2 class="font-semibold">待办案件</h2>
              <span class="ml-auto bg-yellow-500 text-black text-xs px-2 py-0.5 rounded-full">
                {{ pendingCases.length }}
              </span>
            </div>

            <div class="space-y-3">
              <div
                v-for="caseObj in pendingCases.slice(0, 3)"
                :key="caseObj.id"
                @click="viewCase(caseObj)"
                class="bg-slate-800/80 rounded-lg p-3 cursor-pointer hover:bg-slate-700/80 transition-colors"
              >
                <div class="flex items-start justify-between mb-2">
                  <span class="font-medium text-sm">{{ caseObj.title }}</span>
                  <span :class="['text-xs px-2 py-0.5 rounded', difficulties[caseObj.difficulty]?.color || 'bg-gray-500']">
                    {{ difficulties[caseObj.difficulty]?.label || '未知' }}
                  </span>
                </div>
                <p class="text-xs text-slate-400 line-clamp-2">{{ caseObj.description }}</p>
                <div class="flex items-center justify-between mt-2 text-xs text-slate-500">
                  <span>{{ caseObj.type === 'murder' ? '谋杀案' : caseObj.type === 'theft' ? '盗窃案' : caseObj.type === 'assault' ? '袭击案' : caseObj.type === 'fraud' ? '诈骗案' : '失踪案' }}</span>
                  <span>{{ caseObj.location?.name }}</span>
                </div>
              </div>

              <button
                @click="generateCase"
                class="w-full bg-slate-700/50 hover:bg-slate-700 px-3 py-2 rounded text-sm transition-colors flex items-center justify-center gap-2"
              >
                <Plus class="w-4 h-4" />
                生成新案件
              </button>
              <div class="flex items-center justify-between px-1 py-2">
                <div class="flex items-center gap-2 text-xs text-slate-300">
                  <Sparkles class="w-4 h-4 text-yellow-400" />
                  <span>AI增强生成</span>
                </div>
                <button
                  @click="useLLM = !useLLM"
                  :class="[
                    'relative w-10 h-5 rounded-full transition-colors',
                    useLLM ? 'bg-purple-600' : 'bg-slate-600'
                  ]"
                >
                  <span
                    :class="[
                      'absolute top-0.5 w-4 h-4 bg-white rounded-full transition-transform',
                      useLLM ? 'left-5 translate-x-0' : 'left-0.5'
                    ]"
                  ></span>
                </button>
              </div>
            </div>
          </div>

          <div class="hidden lg:block bg-slate-800 rounded-xl p-4">
            <h3 class="font-semibold mb-3">统计数据</h3>
            <div class="space-y-2 text-sm">
              <div class="flex justify-between">
                <span class="text-slate-400">已破案件</span>
                <span class="text-green-400">{{ gameStore.stats.casesSolved }}</span>
              </div>
              <div class="flex justify-between">
                <span class="text-slate-400">未破案件</span>
                <span class="text-red-400">{{ gameStore.stats.casesFailed }}</span>
              </div>
              <div class="flex justify-between">
                <span class="text-slate-400">游戏时长</span>
                <span>{{ Math.floor(gameStore.stats.totalTime / 60) }}小时</span>
              </div>
            </div>
          </div>

          <div class="hidden lg:block bg-slate-800 rounded-xl p-4">
            <h3 class="font-semibold mb-3">操作</h3>
            <button
              @click="gameStore.goToMenu"
              class="w-full bg-slate-700 hover:bg-slate-600 px-3 py-2 rounded text-sm transition-colors"
            >
              返回主菜单
            </button>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>