<script setup>
import { ref, computed, watch } from 'vue'
import { useCaseStore } from '../stores/caseStore'
import { X } from 'lucide-vue-next'

const emit = defineEmits(['object-clicked', 'search-clue'])

const caseStore = useCaseStore()
const hoveredObject = ref(null)
const selectedObject = ref(null)

const sceneData = computed(() => {
  const data = caseStore.activeCase?.data
  if (!data) return null
  return {
    location: data.location || {},
    crimeScene: data.crime_scene || data.crimeScene || {},
    evidenceChain: data.evidence_chain || data.evidences || []
  }
})

const sceneObjects = computed(() => {
  if (!sceneData.value) return []
  
  const { crimeScene, evidenceChain } = sceneData.value
  const objects = crimeScene.objects || []
  
  return objects.map((obj, index) => {
    const relatedEvidence = evidenceChain.filter(e => 
      e.found_at?.includes(obj.name) || 
      e.clues?.some(c => obj.name.includes(c) || c.includes(obj.name)) ||
      e.hint?.includes(obj.name)
    )
    
    const hasVisualData = obj.x !== undefined && obj.y !== undefined
    const isRect = obj.shape === 'rectangle'
    
    return {
      id: `obj-${index}`,
      name: obj.name,
      type: getObjectType(obj.name),
      shape: obj.shape || (isRect ? 'rectangle' : 'circle'),
      x: hasVisualData ? obj.x : 100 + (index % 4) * 100,
      y: hasVisualData ? obj.y : 80 + Math.floor(index / 4) * 100,
      width: obj.width || 100,
      height: obj.height || 60,
      radius: obj.radius || 25,
      color: obj.color || getObjectColor(obj.name, relatedEvidence.length > 0),
      description: obj.description || obj.status ? `${obj.name}，${obj.status || '状态正常'}` : obj.name,
      status: obj.status || '正常',
      hasEvidence: relatedEvidence.length > 0 || obj.has_evidence,
      relatedEvidence: relatedEvidence,
      clues: obj.clues || relatedEvidence.flatMap(e => e.clues || [])
    }
  })
})

const environment = computed(() => {
  if (!sceneData.value?.crimeScene?.environment) return null
  return sceneData.value.crimeScene.environment
})

function generateLayout(locationType, objectCount) {
  const layouts = {
    residence: [
      { x: 80, y: 60, width: 140, height: 70 },
      { x: 150, y: 140, width: 50, height: 60 },
      { x: 300, y: 30, width: 100, height: 120 },
      { x: 420, y: 50, width: 60, height: 160 },
      { x: 180, y: 220, width: 160, height: 80 },
      { x: 220, y: 310, width: 80, height: 45 },
      { x: 10, y: 20, width: 50, height: 200 },
      { x: 400, y: 250, radius: 30 },
      { x: 100, y: 50, radius: 18 },
      { x: 320, y: 200, width: 90, height: 110 }
    ],
    office: [
      { x: 100, y: 80, width: 180, height: 90 },
      { x: 320, y: 80, width: 60, height: 90 },
      { x: 100, y: 200, width: 100, height: 120 },
      { x: 250, y: 200, width: 150, height: 120 },
      { x: 420, y: 30, width: 60, height: 80 },
      { x: 10, y: 180, width: 70, height: 150 }
    ],
    park: [
      { x: 50, y: 250, width: 120, height: 50 },
      { x: 200, y: 150, radius: 35 },
      { x: 350, y: 50, radius: 40 },
      { x: 100, y: 80, width: 300, height: 10 },
      { x: 400, y: 150, width: 80, height: 100 },
      { x: 50, y: 150, radius: 25 }
    ],
    shop: [
      { x: 50, y: 50, width: 120, height: 200 },
      { x: 200, y: 250, width: 150, height: 80 },
      { x: 380, y: 50, width: 100, height: 150 },
      { x: 380, y: 220, width: 100, height: 100 },
      { x: 200, y: 50, width: 150, height: 80 }
    ],
    default: [
      { x: 100, y: 80, width: 120, height: 70 },
      { x: 250, y: 100, width: 100, height: 80 },
      { x: 380, y: 50, width: 80, height: 120 },
      { x: 150, y: 200, width: 140, height: 80 },
      { x: 320, y: 200, width: 120, height: 100 },
      { x: 50, y: 150, width: 60, height: 60 }
    ]
  }
  
  const layout = layouts[locationType] || layouts.default
  return layout.slice(0, objectCount)
}

function getObjectType(name, locationType) {
  const furniture = ['桌', '椅', '沙', '床', '柜', '橱', '架', '沙']
  const structure = ['门', '窗', '墙', '壁']
  const outdoor = ['树', '灯', '桶', '径', '亭', '长椅']
  
  if (furniture.some(f => name.includes(f))) return 'furniture'
  if (structure.some(s => name.includes(s))) return 'structure'
  if (outdoor.some(o => name.includes(o))) return 'outdoor'
  return 'object'
}

function getObjectShape(name) {
  const round = ['灯', '树', '盆', '桶', '亭']
  if (round.some(r => name.includes(r))) return 'circle'
  return 'rectangle'
}

function getObjectColor(name, hasEvidence) {
  if (hasEvidence) return '#A855F7'

  const colorPalette = [
    { keywords: ['桌', '茶几', '柜'], colors: ['#8B5A2B', '#A0522D', '#CD853F', '#D2691E'] },
    { keywords: ['椅', '沙发', '床'], colors: ['#6B7280', '#4B5563', '#9CA3AF', '#78716C'] },
    { keywords: ['窗'], colors: ['#87CEEB', '#B0E0E6', '#ADD8E6'] },
    { keywords: ['门'], colors: ['#8B4513', '#654321', '#A0522D'] },
    { keywords: ['书', '架', '文件'], colors: ['#D2691E', '#CD853F', '#8B4513'] },
    { keywords: ['电脑', '电视', '屏'], colors: ['#374151', '#1F2937', '#111827'] },
    { keywords: ['灯', '光'], colors: ['#FCD34D', '#FBBF24', '#F59E0B'] },
    { keywords: ['树', '植', '草'], colors: ['#228B22', '#2E8B57', '#3CB371'] },
    { keywords: ['桶', '箱'], colors: ['#6B7280', '#78716C', '#9CA3AF'] },
    { keywords: ['监控', '摄'], colors: ['#DC2626', '#B91C1C'] },
    { keywords: ['长椅', '椅'], colors: ['#92400E', '#78350F', '#B45309'] }
  ]

  for (const item of colorPalette) {
    if (item.keywords.some(k => name.includes(k))) {
      return item.colors[Math.floor(Math.random() * item.colors.length)]
    }
  }
  
  const defaultColors = ['#6366F1', '#8B5CF6', '#EC4899', '#14B8A6', '#F97316']
  return defaultColors[Math.floor(Math.random() * defaultColors.length)]
}

const handleMouseEnter = (obj) => {
  hoveredObject.value = obj
}

const handleMouseLeave = () => {
  hoveredObject.value = null
}

const handleClick = (obj) => {
  selectedObject.value = obj
  emit('object-clicked', obj)
}

const handleSearchClue = (keyword) => {
  emit('search-clue', keyword)
}

const closeModal = () => {
  selectedObject.value = null
}

const getShapeStyle = (obj) => {
  if (obj.shape === 'rectangle') {
    return {
      x: obj.x,
      y: obj.y,
      width: obj.width,
      height: obj.height
    }
  } else if (obj.shape === 'circle') {
    return {
      cx: obj.x,
      cy: obj.y,
      r: obj.radius
    }
  }
  return {}
}

const getTextPosition = (obj) => {
  if (obj.shape === 'rectangle') {
    return {
      x: obj.x + obj.width / 2,
      y: obj.y + obj.height / 2 - 5
    }
  } else {
    return {
      x: obj.x,
      y: obj.y - (obj.radius || 30) - 8
    }
  }
}

const getTooltipPosition = (obj) => {
  if (obj.shape === 'rectangle') {
    return {
      left: Math.min(obj.x + obj.width / 2, 400),
      top: obj.y + obj.height + 10
    }
  } else {
    return {
      left: Math.min(obj.x, 400),
      top: obj.y - (obj.radius || 30) - 60
    }
  }
}
</script>

<template>
  <div class="bg-slate-800 rounded-xl p-4">
    <div class="flex items-center justify-between mb-4">
      <h2 class="font-semibold flex items-center gap-2">
        <svg class="w-5 h-5 text-purple-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" />
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 11a3 3 0 11-6 0 3 3 0 016 0z" />
        </svg>
        案发现场平面图
      </h2>
      <div v-if="environment" class="text-xs text-slate-400">
        {{ environment.time_of_day || '时间未知' }} · {{ environment.weather || '' }} · {{ environment.condition || '' }}
      </div>
    </div>
    
    <div v-if="!sceneData" class="text-center py-8 text-slate-400">
      暂无案发现场数据
    </div>
    
    <div v-else class="relative bg-slate-900 rounded-lg overflow-hidden" style="height: 350px;">
      <svg viewBox="0 0 500 350" class="w-full h-full">
        <defs>
          <pattern id="grid" width="20" height="20" patternUnits="userSpaceOnUse">
            <path d="M 20 0 L 0 0 0 20" fill="none" stroke="#1F2937" stroke-width="0.5"/>
          </pattern>
          <filter id="shadow" x="-20%" y="-20%" width="140%" height="140%">
            <feDropShadow dx="2" dy="2" stdDeviation="2" flood-opacity="0.5"/>
          </filter>
          <filter id="glow">
            <feGaussianBlur stdDeviation="4" result="coloredBlur"/>
            <feMerge>
              <feMergeNode in="coloredBlur"/>
              <feMergeNode in="SourceGraphic"/>
            </feMerge>
          </filter>
          <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stop-color="#0F172A"/>
            <stop offset="100%" stop-color="#1E293B"/>
          </linearGradient>
        </defs>
        
        <rect width="500" height="350" fill="url(#bgGrad)" />
        <rect width="500" height="350" fill="url(#grid)" opacity="0.3"/>
        
        <rect x="5" y="5" width="490" height="340" fill="none" stroke="#475569" stroke-width="2" rx="4" stroke-dasharray="8,4"/>
        
        <g v-for="obj in sceneObjects" :key="obj.id">
          <g v-if="obj.shape === 'rectangle'">
            <rect
              :x="obj.x"
              :y="obj.y"
              :width="obj.width"
              :height="obj.height"
              :fill="obj.color"
              :stroke="hoveredObject?.id === obj.id ? '#C084FC' : obj.hasEvidence ? '#A855F7' : '#374151'"
              :stroke-width="obj.hasEvidence ? 3 : 2"
              :filter="obj.hasEvidence ? 'url(#glow)' : 'url(#shadow)'"
              rx="4"
              class="cursor-pointer transition-all duration-200"
              :class="{ 'opacity-70': hoveredObject && hoveredObject.id !== obj.id, 'scale-105': hoveredObject?.id === obj.id }"
              @mouseenter="handleMouseEnter(obj)"
              @mouseleave="handleMouseLeave"
              @click="handleClick(obj)"
            />
            <rect
              v-if="obj.hasEvidence"
              :x="obj.x + 4"
              :y="obj.y + 4"
              :width="obj.width - 8"
              :height="obj.height - 8"
              fill="none"
              stroke="#E9D5FF"
              stroke-width="1"
              stroke-dasharray="4,2"
              rx="2"
              class="pointer-events-none"
            />
          </g>
          
          <g v-else-if="obj.shape === 'circle'">
            <circle
              :cx="obj.x"
              :cy="obj.y"
              :r="obj.radius"
              :fill="obj.color"
              :stroke="hoveredObject?.id === obj.id ? '#C084FC' : obj.hasEvidence ? '#A855F7' : '#374151'"
              :stroke-width="obj.hasEvidence ? 3 : 2"
              :filter="obj.hasEvidence ? 'url(#glow)' : 'url(#shadow)'"
              class="cursor-pointer transition-all duration-200"
              :class="{ 'opacity-70': hoveredObject && hoveredObject.id !== obj.id, 'scale-110': hoveredObject?.id === obj.id }"
              @mouseenter="handleMouseEnter(obj)"
              @mouseleave="handleMouseLeave"
              @click="handleClick(obj)"
            />
          </g>
          
          <text
            v-if="obj.shape === 'rectangle' && obj.width > 40 && obj.height > 20"
            :x="obj.x + obj.width/2"
            :y="obj.y + obj.height/2 + 4"
            text-anchor="middle"
            fill="white"
            font-size="10"
            font-weight="500"
            class="pointer-events-none select-none drop-shadow-md"
          >
            {{ obj.name }}
          </text>
          
          <text
            v-else-if="obj.shape === 'circle' && obj.radius > 15"
            :x="obj.x"
            :y="obj.y + 4"
            text-anchor="middle"
            fill="white"
            font-size="9"
            font-weight="500"
            class="pointer-events-none select-none drop-shadow-md"
          >
            {{ obj.name }}
          </text>
          
          <circle
            v-if="obj.hasEvidence"
            :cx="obj.shape === 'rectangle' ? obj.x + obj.width - 8 : obj.x + obj.radius - 5"
            :cy="obj.shape === 'rectangle' ? obj.y + 8 : obj.y - obj.radius + 5"
            r="5"
            fill="#EF4444"
            stroke="white"
            stroke-width="1"
            class="animate-pulse"
          />
        </g>
      </svg>
      
      <div
        v-if="hoveredObject"
        class="absolute bg-slate-700/95 text-white px-3 py-2 rounded-lg text-sm pointer-events-none z-10 whitespace-nowrap"
        :style="{
          left: getTooltipPosition(hoveredObject).left + 'px',
          top: getTooltipPosition(hoveredObject).top + 'px'
        }"
      >
        <div class="font-medium">{{ hoveredObject.name }}</div>
        <div class="text-xs text-slate-300">{{ hoveredObject.description }}</div>
        <div v-if="hoveredObject.hasEvidence" class="text-xs text-purple-400 mt-1">
          🔍 存在线索
        </div>
      </div>
    </div>
    
    <div v-if="sceneObjects.some(o => o.hasEvidence)" class="mt-2 text-xs text-slate-400 flex items-center gap-2">
      <span class="text-purple-400">●</span> 发光物品可能藏有线索，点击查看详情
    </div>
  </div>

  <Teleport to="body">
    <div 
      v-if="selectedObject" 
      class="fixed inset-0 bg-black/80 flex items-center justify-center p-4 z-50"
      @click.self="closeModal"
    >
      <div class="bg-slate-800 rounded-xl max-w-md w-full p-6 relative">
        <button 
          @click="closeModal" 
          class="absolute top-4 right-4 text-slate-400 hover:text-white"
        >
          <X class="w-5 h-5" />
        </button>
        
        <h3 class="text-xl font-bold mb-2">{{ selectedObject.name }}</h3>
        <p class="text-slate-400 text-sm mb-4">{{ selectedObject.description }}</p>
        
        <div class="mb-4">
          <div class="text-sm text-slate-300 mb-2">状态: {{ selectedObject.status }}</div>
          <div class="text-sm text-slate-300">
            类型: {{ 
              selectedObject.type === 'furniture' ? '家具' : 
              selectedObject.type === 'structure' ? '建筑结构' : 
              selectedObject.type === 'outdoor' ? '户外设施' : '物品' 
            }}
          </div>
        </div>
        
        <div v-if="selectedObject.relatedEvidence?.length > 0" class="mb-4">
          <div class="text-sm font-medium text-purple-400 mb-2">相关线索:</div>
          <div class="space-y-2">
            <div 
              v-for="evidence in selectedObject.relatedEvidence" 
              :key="evidence.id"
              class="bg-slate-700/50 rounded-lg p-3"
            >
              <div class="font-medium text-sm">{{ evidence.name }}</div>
              <div class="text-xs text-slate-400 mt-1">{{ caseStore.maskPersonName(evidence.hint) }}</div>
            </div>
          </div>
        </div>
        
        <div class="flex flex-wrap gap-2 mt-4">
          <button
            v-for="clue in selectedObject.clues?.slice(0, 4) || []"
            :key="clue"
            @click="handleSearchClue(clue); closeModal()"
            class="text-xs bg-purple-600/50 hover:bg-purple-600 px-3 py-1.5 rounded-full transition-colors"
          >
            搜索: {{ clue }}
          </button>
        </div>
      </div>
    </div>
  </Teleport>
</template>
