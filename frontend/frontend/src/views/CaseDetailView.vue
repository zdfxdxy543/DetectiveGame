<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useGameStore } from '../stores/gameStore'
import { useCaseStore } from '../stores/caseStore'
import CrimeSceneMap from '../components/CrimeSceneMap.vue'
import { 
  ArrowLeft, Clock, MapPin, User, Search, FileText, ChevronRight, 
  AlertCircle, Eye, Lightbulb, History, X, Sparkles, Map
} from 'lucide-vue-next'
import { formatTime, formatDate } from '../utils/helpers'

const route = useRoute()
const router = useRouter()
const gameStore = useGameStore()
const caseStore = useCaseStore()

const clueInput = ref('')
const selectedEvidence = ref(null)
const selectedNPC = ref(null)
const showAccuseModal = ref(false)
const accusedSuspect = ref(null)
const accusationResult = ref(null)
const showSearchHistory = ref(false)
const hasSearched = ref(false)
const showSceneMap = ref(true)

const caseId = computed(() => route.params.id)

const currentTime = ref(new Date())

const goBack = () => {
  gameStore.goToCity()
  router.push('/city')
}

const searchClue = async (keyword = null) => {
  const searchKeyword = (typeof keyword === 'string' ? keyword : null) || clueInput.value.trim()
  if (!searchKeyword) return
  
  hasSearched.value = true
  await caseStore.searchClue(searchKeyword)
  gameStore.advanceTime(15)
  if (!keyword || typeof keyword !== 'string') {
    clueInput.value = ''
  }
}

const handleSceneObjectClick = (obj) => {
  console.log('Clicked object:', obj)
}

const handleSearchFromMap = (keyword) => {
  clueInput.value = keyword
  searchClue(keyword)
}

const viewEvidence = (evidence) => {
  selectedEvidence.value = evidence
}

const viewNPC = (npc) => {
  selectedNPC.value = npc
}

const accuse = (suspect) => {
  accusedSuspect.value = suspect
  accusationResult.value = null
  showAccuseModal.value = true
}

const confirmAccusation = async () => {
  if (!accusedSuspect.value) return
  
  const result = await caseStore.accuseSuspect(accusedSuspect.value.id)
  accusationResult.value = result.success
  
  if (result.success) {
    gameStore.endCase(true)
    setTimeout(() => {
      showAccuseModal.value = false
      router.push('/city')
    }, 2000)
  }
}

const getEvidenceTypeLabel = (type) => {
  const types = {
    physical: '物证',
    testimony: '证词',
    document: '文件',
    report: '报告'
  }
  return types[type] || type
}

const getLevelLabel = (level) => {
  const labels = {
    1: '现场',
    2: '线索',
    3: '关键',
    4: '隐藏'
  }
  return labels[level] || '未知'
}

const getNPCRoleLabel = (role) => {
  const roles = {
    victim: '受害者',
    suspect: '嫌疑人',
    witness: '证人',
    neighbor: '邻居',
    colleague: '同事',
    friend: '朋友',
    family_member: '家人',
    shopkeeper: '店主',
    security_guard: '保安',
    delivery_person: '快递员',
    cleaner: '保洁'
  }
  return roles[role] || role
}

onMounted(async () => {
  await caseStore.loadCase(caseId.value)
  
  setInterval(() => {
    currentTime.value = new Date(gameStore.gameTime)
  }, 1000)
})
</script>

<template>
  <div class="min-h-screen bg-slate-900 text-white">
    <header class="bg-slate-800/80 backdrop-blur border-b border-slate-700 sticky top-0 z-50">
      <div class="max-w-6xl mx-auto px-4 py-3 flex items-center justify-between">
        <button @click="goBack" class="flex items-center gap-2 hover:text-purple-400 transition-colors">
          <ArrowLeft class="w-5 h-5" />
          <span>返回城市</span>
        </button>
        <div class="flex items-center gap-4">
          <div class="flex items-center gap-2 text-sm">
            <Clock class="w-4 h-4 text-purple-400" />
            <span>{{ formatTime(currentTime) }}</span>
          </div>
          <div class="text-sm text-slate-400">
            进度: {{ caseStore.progress }}%
          </div>
        </div>
      </div>
    </header>

    <main class="max-w-6xl mx-auto px-4 py-6">
      <div v-if="caseStore.activeCase" class="space-y-6">
        <div class="bg-gradient-to-r from-purple-900/50 to-pink-900/50 rounded-xl p-6">
          <div class="flex items-start justify-between">
            <div>
              <div class="flex items-center gap-3 mb-2">
                <span class="bg-purple-600 px-3 py-1 rounded-full text-sm">
                  {{ caseStore.caseType === 'murder' ? '谋杀案' : 
                     caseStore.caseType === 'theft' ? '盗窃案' : 
                     caseStore.caseType === 'assault' ? '袭击案' : 
                     caseStore.caseType === 'fraud' ? '诈骗案' : '失踪案' }}
                </span>
                <span class="text-slate-400">案件编号: {{ caseStore.activeCase?.id?.slice(0, 8).toUpperCase() || 'N/A' }}</span>
              </div>
              <h1 class="text-2xl font-bold mb-2">{{ caseStore.caseTitle }}</h1>
              <p class="text-purple-200">{{ caseStore.caseDescription }}</p>
            </div>
            <div class="text-right">
              <div class="text-sm text-slate-400">案发时间</div>
              <div class="font-mono">{{ caseStore.activeCase?.data?.created_at ? formatDate(new Date(caseStore.activeCase.data.created_at)) : 'N/A' }}</div>
            </div>
          </div>
        </div>

        <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div class="lg:col-span-2 space-y-6">
            <div class="bg-slate-800 rounded-xl p-4">
              <div class="flex items-center gap-2 mb-4">
                <MapPin class="w-5 h-5 text-purple-400" />
                <h2 class="font-semibold">案发地点</h2>
              </div>
              <div class="bg-slate-700/50 rounded-lg p-4">
                <div>
                  <div class="font-medium">{{ caseStore.location?.name || '未知' }}</div>
                  <div class="text-sm text-slate-400">{{ caseStore.location?.type || '未知' }}</div>
                </div>
              </div>
            </div>

            <div v-if="showSceneMap" class="bg-slate-800 rounded-xl p-4">
              <div class="flex items-center gap-2 mb-4">
                <Map class="w-5 h-5 text-purple-400" />
                <h2 class="font-semibold">案发现场平面图</h2>
              </div>
              <CrimeSceneMap 
                @object-clicked="handleSceneObjectClick"
                @search-clue="handleSearchFromMap"
              />
            </div>

            <div class="bg-slate-800 rounded-xl p-4">
              <div class="flex items-center gap-2 mb-4">
                <Search class="w-5 h-5 text-purple-400" />
                <h2 class="font-semibold">线索搜索</h2>
              </div>
              
              <div class="space-y-4">
                <div class="relative">
                  <input
                    v-model="clueInput"
                    type="text"
                    placeholder="输入线索关键词，如：血迹、指纹、监控..."
                    class="w-full bg-slate-700 text-white placeholder-slate-400 rounded-lg px-4 py-3 pr-12 focus:outline-none focus:ring-2 focus:ring-purple-500 transition-all"
                    @keyup.enter="searchClue"
                  />
                  <button
                    @click="searchClue"
                    class="absolute right-2 top-1/2 -translate-y-1/2 bg-purple-600 hover:bg-purple-700 p-2 rounded-lg transition-colors"
                  >
                    <Search class="w-4 h-4" />
                  </button>
                </div>

                <div v-if="caseStore.lastSearchResult" class="bg-slate-700/50 rounded-lg p-4">
                  <div class="flex items-center gap-2 mb-2">
                    <Sparkles v-if="caseStore.lastSearchResult.found" class="w-4 h-4 text-green-400" />
                    <AlertCircle v-else class="w-4 h-4 text-yellow-400" />
                    <span :class="caseStore.lastSearchResult.found ? 'text-green-400' : 'text-yellow-400'">
                      搜索 "{{ caseStore.lastSearchResult.keyword }}"
                    </span>
                  </div>
                  <div v-if="caseStore.lastSearchResult.found" class="text-sm text-slate-300">
                    发现 {{ caseStore.lastSearchResult.evidences.length }} 条新线索！
                  </div>
                  <div v-else class="text-sm text-slate-400">
                    未找到相关线索，请尝试其他关键词
                  </div>
                </div>

                <div class="flex items-center gap-2 flex-wrap">
                  <span class="text-xs text-slate-400">可尝试的关键词：</span>
                  <button
                    v-for="clue in ['血迹', '指纹', '监控', '通话记录', 'DNA']"
                    :key="clue"
                    @click="clueInput = clue"
                    class="text-xs bg-slate-700 hover:bg-slate-600 px-2 py-1 rounded transition-colors"
                  >
                    {{ clue }}
                  </button>
                </div>

                <div v-if="caseStore.searchHistory.length > 0" class="pt-2 border-t border-slate-700">
                  <button
                    @click="showSearchHistory = !showSearchHistory"
                    class="flex items-center gap-2 text-sm text-slate-400 hover:text-slate-300 transition-colors"
                  >
                    <History class="w-4 h-4" />
                    搜索历史 ({{ caseStore.searchHistory.length }})
                    <ChevronRight class="w-4 h-4" :class="{ 'rotate-90': showSearchHistory }" />
                  </button>
                  <div v-if="showSearchHistory" class="mt-2 flex flex-wrap gap-2">
                    <span
                      v-for="keyword in caseStore.searchHistory"
                      :key="keyword"
                      class="text-xs bg-slate-700/50 px-2 py-1 rounded text-slate-400"
                    >
                      {{ keyword }}
                    </span>
                  </div>
                </div>
              </div>
            </div>

            <div v-if="hasSearched && (caseStore.surfaceEvidences.length + caseStore.shallowEvidences.length + caseStore.deepEvidences.length > 0)" class="bg-slate-800 rounded-xl p-4">
              <div class="flex items-center gap-2 mb-4">
                <FileText class="w-5 h-5 text-purple-400" />
                <h2 class="font-semibold">已发现证据</h2>
                <span class="text-xs bg-purple-600 px-2 py-0.5 rounded-full">
                  {{ caseStore.surfaceEvidences.length + caseStore.shallowEvidences.length + caseStore.deepEvidences.length }}
                </span>
              </div>

              <div v-if="caseStore.surfaceEvidences.length > 0" class="mb-4">
                <div class="text-xs text-slate-400 mb-2 flex items-center gap-1">
                  <Eye class="w-3 h-3" /> 现场证据
                </div>
                <div class="space-y-2">
                  <div
                    v-for="evidence in caseStore.surfaceEvidences"
                    :key="evidence.id"
                    @click="viewEvidence(evidence)"
                    class="bg-slate-700/50 rounded-lg p-3 cursor-pointer hover:bg-slate-700 transition-colors"
                  >
                    <div class="flex items-center justify-between">
                      <div class="flex items-center gap-2">
                        <span class="text-xs bg-blue-500/20 text-blue-400 px-2 py-0.5 rounded">
                          {{ getEvidenceTypeLabel(evidence.type) }}
                        </span>
                        <span class="font-medium">{{ evidence.name }}</span>
                      </div>
                      <ChevronRight class="w-4 h-4 text-slate-400" />
                    </div>
                    <p class="text-sm text-slate-400 mt-1">{{ caseStore.maskPersonName(evidence.hint) }}</p>
                  </div>
                </div>
              </div>

              <div v-if="caseStore.shallowEvidences.length > 0" class="mb-4">
                <div class="text-xs text-slate-400 mb-2 flex items-center gap-1">
                  <Lightbulb class="w-3 h-3" /> 线索证据
                </div>
                <div class="space-y-2">
                  <div
                    v-for="evidence in caseStore.shallowEvidences"
                    :key="evidence.id"
                    @click="viewEvidence(evidence)"
                    class="bg-slate-700/50 rounded-lg p-3 cursor-pointer hover:bg-slate-700 transition-colors border-l-2 border-blue-500"
                  >
                    <div class="flex items-center justify-between">
                      <div class="flex items-center gap-2">
                        <span class="text-xs bg-green-500/20 text-green-400 px-2 py-0.5 rounded">
                          {{ getEvidenceTypeLabel(evidence.type) }}
                        </span>
                        <span class="font-medium">{{ evidence.name }}</span>
                      </div>
                      <ChevronRight class="w-4 h-4 text-slate-400" />
                    </div>
                    <p class="text-sm text-slate-400 mt-1">{{ caseStore.maskPersonName(evidence.hint) }}</p>
                  </div>
                </div>
              </div>

              <div v-if="caseStore.deepEvidences.length > 0">
                <div class="text-xs text-slate-400 mb-2 flex items-center gap-1">
                  <Sparkles class="w-3 h-3" /> 关键证据
                </div>
                <div class="space-y-2">
                  <div
                    v-for="evidence in caseStore.deepEvidences"
                    :key="evidence.id"
                    @click="viewEvidence(evidence)"
                    class="bg-gradient-to-r from-purple-900/50 to-pink-900/50 rounded-lg p-3 cursor-pointer hover:from-purple-900/70 hover:to-pink-900/70 transition-colors border-l-2 border-purple-500"
                  >
                    <div class="flex items-center justify-between">
                      <div class="flex items-center gap-2">
                        <span class="text-xs bg-red-500/20 text-red-400 px-2 py-0.5 rounded">
                          {{ getEvidenceTypeLabel(evidence.type) }}
                        </span>
                        <span class="font-medium">{{ evidence.name }}</span>
                        <span class="text-xs bg-purple-500 px-1.5 py-0.5 rounded">关键</span>
                      </div>
                      <ChevronRight class="w-4 h-4 text-slate-400" />
                    </div>
                    <p class="text-sm text-slate-300 mt-1">{{ caseStore.maskPersonName(evidence.hint) }}</p>
                  </div>
                </div>
              </div>
            </div>

            <div v-if="hasSearched && (caseStore.surfaceEvidences.length + caseStore.shallowEvidences.length + caseStore.deepEvidences.length === 0)" class="bg-slate-800 rounded-xl p-4 text-center">
              <AlertCircle class="w-12 h-12 mx-auto mb-2 text-yellow-400 opacity-50" />
              <p class="text-slate-400">暂未发现相关证据</p>
              <p class="text-sm text-slate-500 mt-1">尝试其他关键词搜索</p>
            </div>
          </div>

          <div class="space-y-4">
            <div v-if="hasSearched" class="bg-slate-800 rounded-xl p-4">
              <div class="flex items-center gap-2 mb-3">
                <User class="w-5 h-5 text-purple-400" />
                <h3 class="font-semibold">相关人员</h3>
                <span class="text-xs bg-slate-700 px-2 py-0.5 rounded-full text-slate-400">
                  {{ caseStore.relatedNPCs.length }}人
                </span>
              </div>
              
              <div v-if="caseStore.relatedNPCs.length === 0" class="text-center py-4 text-slate-400 text-sm">
                暂无相关人员信息
              </div>
              
              <div v-else class="space-y-3">
                <div
                  v-for="npc in caseStore.relatedNPCs"
                  :key="npc.id"
                  @click="viewNPC(npc)"
                  class="bg-slate-700/50 rounded-lg p-3 cursor-pointer hover:bg-slate-700 transition-colors"
                >
                  <div class="flex items-center justify-between">
                    <div>
                      <div class="font-medium flex items-center gap-2">
                        {{ npc.name }}
                        <span v-if="npc.role === 'victim'" class="text-xs bg-red-500 px-2 py-0.5 rounded">受害者</span>
                        <span v-else-if="npc.role === 'suspect'" class="text-xs bg-yellow-500 text-black px-2 py-0.5 rounded">嫌疑人</span>
                        <span v-else class="text-xs bg-blue-500 px-2 py-0.5 rounded">证人</span>
                      </div>
                      <div class="text-sm text-slate-400">{{ npc.occupation }}</div>
                    </div>
                    <div class="flex items-center gap-2">
                      <button
                        v-if="npc.role === 'suspect'"
                        @click.stop="accuse(npc)"
                        class="bg-red-600 hover:bg-red-700 px-3 py-1 rounded text-sm transition-colors"
                      >
                        指控
                      </button>
                      <ChevronRight class="w-4 h-4 text-slate-400" />
                    </div>
                  </div>
                  <div v-if="npc.relation" class="mt-2 text-xs text-slate-500">
                    与受害者关系: {{ npc.relation }}
                  </div>
                </div>
              </div>
            </div>

            <div class="bg-slate-800 rounded-xl p-4">
              <h3 class="font-semibold mb-3">案件摘要</h3>
              <div class="space-y-2 text-sm">
                <div class="flex justify-between">
                  <span class="text-slate-400">案件类型</span>
                  <span>{{ caseStore.caseType === 'murder' ? '谋杀案' : 
                          caseStore.caseType === 'theft' ? '盗窃案' : 
                          caseStore.caseType === 'assault' ? '袭击案' : 
                          caseStore.caseType === 'fraud' ? '诈骗案' : '失踪案' }}</span>
                </div>
                <div class="flex justify-between">
                  <span class="text-slate-400">难度</span>
                  <span :class="[
                    caseStore.activeCase?.data?.difficulty === 'easy' ? 'text-green-400' :
                    caseStore.activeCase?.data?.difficulty === 'medium' ? 'text-yellow-400' : 'text-red-400'
                  ]">
                    {{ caseStore.activeCase?.data?.difficulty === 'easy' ? '简单' : 
                        caseStore.activeCase?.data?.difficulty === 'medium' ? '中等' : '复杂' }}
                  </span>
                </div>
                <div class="flex justify-between">
                  <span class="text-slate-400">受害者</span>
                  <span>{{ caseStore.victim?.name || '未知' }}</span>
                </div>
                <div class="flex justify-between">
                  <span class="text-slate-400">案发地点</span>
                  <span>{{ caseStore.location?.name || '未知' }}</span>
                </div>
              </div>
            </div>

            <div v-if="hasSearched" class="bg-gradient-to-br from-purple-900/50 to-pink-900/50 rounded-xl p-4">
              <button
                @click="accuse(caseStore.relatedNPCs.find(n => n.role === 'suspect'))"
                :disabled="!caseStore.suspectRevealed"
                :class="[
                  'w-full px-4 py-3 rounded-lg font-semibold transition-colors',
                  !caseStore.suspectRevealed
                    ? 'bg-slate-600 text-slate-400 cursor-not-allowed'
                    : 'bg-red-600 hover:bg-red-700'
                ]"
              >
                指认凶手
              </button>
              <p v-if="!caseStore.suspectRevealed" class="text-xs text-slate-400 mt-2 text-center">
                需要先发现嫌疑人
              </p>
            </div>
          </div>
        </div>
      </div>

      <div v-if="selectedEvidence" class="fixed inset-0 bg-black/80 flex items-center justify-center p-4 z-50" @click.self="selectedEvidence = null">
        <div class="bg-slate-800 rounded-xl p-6 max-w-lg w-full">
          <div class="flex items-center justify-between mb-4">
            <div class="flex items-center gap-2">
              <h3 class="text-lg font-semibold">{{ selectedEvidence.name }}</h3>
              <span class="text-xs bg-blue-500/20 text-blue-400 px-2 py-0.5 rounded">
                {{ getEvidenceTypeLabel(selectedEvidence.type) }}
              </span>
            </div>
            <button @click="selectedEvidence = null" class="text-slate-400 hover:text-white">
              <X class="w-5 h-5" />
            </button>
          </div>
          
          <div class="space-y-4">
            <div>
              <div class="text-sm text-slate-400 mb-1">描述</div>
              <p>{{ selectedEvidence.type === 'report' ? selectedEvidence.description : caseStore.maskPersonName(selectedEvidence.description) }}</p>
            </div>
            
            <div>
              <div class="text-sm text-slate-400 mb-1">发现内容</div>
              <p class="text-purple-300">{{ caseStore.maskPersonName(selectedEvidence.hint) }}</p>
            </div>

            <div v-if="selectedEvidence.clues && selectedEvidence.clues.length > 0">
              <div class="text-sm text-slate-400 mb-1">相关线索</div>
              <div class="flex flex-wrap gap-2">
                <span
                  v-for="clue in selectedEvidence.clues"
                  :key="clue"
                  class="text-xs bg-slate-700 px-2 py-1 rounded cursor-pointer hover:bg-slate-600"
                  @click="clueInput = clue; selectedEvidence = null"
                >
                  {{ clue }}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div v-if="selectedNPC" class="fixed inset-0 bg-black/80 flex items-center justify-center p-4 z-50" @click.self="selectedNPC = null">
        <div class="bg-slate-800 rounded-xl p-6 max-w-lg w-full">
          <div class="flex items-center justify-between mb-4">
            <div class="flex items-center gap-2">
              <User class="w-6 h-6 text-purple-400" />
              <h3 class="text-lg font-semibold">{{ selectedNPC.name }}</h3>
              <span :class="[
                'text-xs px-2 py-0.5 rounded',
                selectedNPC.role === 'victim' ? 'bg-red-500' :
                selectedNPC.role === 'suspect' ? 'bg-yellow-500 text-black' : 'bg-blue-500'
              ]">
                {{ getNPCRoleLabel(selectedNPC.role) }}
              </span>
            </div>
            <button @click="selectedNPC = null" class="text-slate-400 hover:text-white">
              <X class="w-5 h-5" />
            </button>
          </div>
          
          <div class="space-y-4">
            <div>
              <div class="text-sm text-slate-400 mb-1">职业</div>
              <p>{{ selectedNPC.occupation || '未知' }}</p>
            </div>
            
            <div v-if="selectedNPC.relation">
              <div class="text-sm text-slate-400 mb-1">与受害者关系</div>
              <p class="text-purple-300">{{ selectedNPC.relation }}</p>
            </div>

            <div v-if="selectedNPC.background">
              <div class="text-sm text-slate-400 mb-1">背景信息</div>
              <p>{{ selectedNPC.background }}</p>
            </div>

            <div v-if="selectedNPC.statements && selectedNPC.statements.length > 0">
              <div class="text-sm text-slate-400 mb-1">证词/陈述</div>
              <div class="space-y-2">
                <div
                  v-for="(statement, index) in selectedNPC.statements"
                  :key="index"
                  class="bg-slate-700/50 rounded-lg p-3 border-l-2 border-purple-500"
                >
                  <p class="text-sm">{{ statement }}</p>
                </div>
              </div>
            </div>

            <div v-if="selectedNPC.role === 'victim'">
              <div class="text-sm text-slate-400 mb-1">案件关联</div>
              <p class="text-sm text-slate-300">此人为案件受害者，调查其社会关系和近期活动可能有助于发现线索。</p>
            </div>

            <div v-if="selectedNPC.role === 'suspect'">
              <div class="text-sm text-slate-400 mb-1">调查建议</div>
              <p class="text-sm text-yellow-300">此人为重要嫌疑人，建议收集更多证据来证实或排除其嫌疑。</p>
            </div>
          </div>

          <div class="mt-4 pt-4 border-t border-slate-700">
            <button
              v-if="selectedNPC.role !== 'victim'"
              @click="accuse(selectedNPC); selectedNPC = null"
              :disabled="selectedNPC.role !== 'suspect'"
              :class="[
                'w-full px-4 py-2 rounded-lg font-semibold transition-colors',
                selectedNPC.role === 'suspect'
                  ? 'bg-red-600 hover:bg-red-700'
                  : 'bg-slate-600 text-slate-400 cursor-not-allowed'
              ]"
            >
              {{ selectedNPC.role === 'suspect' ? '指控此人' : '非嫌疑人' }}
            </button>
          </div>
        </div>
      </div>

      <div v-if="showAccuseModal" class="fixed inset-0 bg-black/80 flex items-center justify-center p-4 z-50">
        <div class="bg-slate-800 rounded-xl p-6 max-w-md w-full text-center">
          <div v-if="accusationResult === null">
            <AlertCircle class="w-16 h-16 mx-auto mb-4 text-yellow-500" />
            <h3 class="text-xl font-bold mb-2">确认指控</h3>
            <p class="text-slate-400 mb-4">你确定要指控 <span class="text-white font-medium">{{ accusedSuspect?.name }}</span> 吗？</p>
            <div class="flex gap-3">
              <button
                @click="showAccuseModal = false"
                class="flex-1 bg-slate-700 hover:bg-slate-600 px-4 py-2 rounded-lg transition-colors"
              >
                取消
              </button>
              <button
                @click="confirmAccusation"
                class="flex-1 bg-red-600 hover:bg-red-700 px-4 py-2 rounded-lg transition-colors"
              >
                确认指控
              </button>
            </div>
          </div>

          <div v-else-if="accusationResult">
            <div class="w-16 h-16 mx-auto mb-4 bg-green-500 rounded-full flex items-center justify-center text-2xl">
              ✓
            </div>
            <h3 class="text-xl font-bold mb-2 text-green-400">案件告破！</h3>
            <p class="text-slate-400">恭喜你成功找出了真凶！</p>
          </div>

          <div v-else>
            <div class="w-16 h-16 mx-auto mb-4 bg-red-500 rounded-full flex items-center justify-center text-2xl">
              ✗
            </div>
            <h3 class="text-xl font-bold mb-2 text-red-400">指控失败</h3>
            <p class="text-slate-400">你指控的人不是真凶，请继续调查。</p>
            <button
              @click="showAccuseModal = false"
              class="mt-4 bg-purple-600 hover:bg-purple-700 px-4 py-2 rounded-lg transition-colors"
            >
              继续调查
            </button>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>