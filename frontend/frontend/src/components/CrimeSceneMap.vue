<script setup>import { ref } from 'vue';
import { X } from 'lucide-vue-next';
const emit = defineEmits(['object-clicked']);
const hoveredObject = ref(null);
const selectedObject = ref(null);
const sceneObjects = ref([
 {
 id: 'desk',
 name: '书桌',
 type: 'furniture',
 shape: 'rectangle',
 x: 100,
 y: 80,
 width: 120,
 height: 60,
 color: '#8B4513',
 description: '一张木质书桌，表面有些凌乱，上面散落着一些文件和书籍。',
 clues: ['文件', '书籍', '书桌']
 },
 {
 id: 'chair',
 name: '椅子',
 type: 'furniture',
 shape: 'rectangle',
 x: 140,
 y: 145,
 width: 40,
 height: 50,
 color: '#A0522D',
 description: '一把办公椅，看起来有些陈旧，椅面上有一些污渍。',
 clues: ['椅子', '污渍']
 },
 {
 id: 'window',
 name: '窗户',
 type: 'structure',
 shape: 'rectangle',
 x: 300,
 y: 30,
 width: 80,
 height: 100,
 color: '#87CEEB',
 description: '一扇窗户，窗帘半拉开，可以看到窗外的景色。窗框上有一些灰尘。',
 clues: ['窗户', '窗帘', '灰尘']
 },
 {
 id: 'bookshelf',
 name: '书架',
 type: 'furniture',
 shape: 'rectangle',
 x: 400,
 y: 50,
 width: 60,
 height: 150,
 color: '#D2691E',
 description: '一个高大的书架，上面摆满了各种书籍，有几本书看起来recently被翻动过。',
 clues: ['书架', '书籍']
 },
 {
 id: 'sofa',
 name: '沙发',
 type: 'furniture',
 shape: 'rectangle',
 x: 200,
 y: 200,
 width: 150,
 height: 80,
 color: '#808080',
 description: '一张灰色沙发，看起来很舒适。沙发上有一个靠垫，旁边放着一个茶杯。',
 clues: ['沙发', '靠垫', '茶杯']
 },
 {
 id: 'table',
 name: '茶几',
 type: 'furniture',
 shape: 'rectangle',
 x: 240,
 y: 290,
 width: 70,
 height: 40,
 color: '#DEB887',
 description: '一个玻璃茶几，上面放着一些水果和一个果盘。',
 clues: ['茶几', '水果', '果盘']
 },
 {
 id: 'door',
 name: '门',
 type: 'structure',
 shape: 'rectangle',
 x: 20,
 y: 20,
 width: 40,
 height: 180,
 color: '#654321',
 description: '房间的入口门，门锁看起来完好。门把手上有一些指纹。',
 clues: ['门', '门锁', '指纹']
 },
 {
 id: 'plant',
 name: '盆栽',
 type: 'object',
 shape: 'circle',
 x: 450,
 y: 250,
 radius: 25,
 color: '#228B22',
 description: '一盆绿色植物，看起来有些枯萎，花盆旁边有一些泥土。',
 clues: ['植物', '泥土', '花盆']
 },
 {
 id: 'lamp',
 name: '台灯',
 type: 'object',
 shape: 'circle',
 x: 180,
 y: 50,
 radius: 15,
 color: '#FFD700',
 description: '一盏台灯，灯罩是黄色的，灯泡有些昏暗。',
 clues: ['台灯', '灯光']
 },
 {
 id: 'cabinet',
 name: '柜子',
 type: 'furniture',
 shape: 'rectangle',
 x: 350,
 y: 200,
 width: 80,
 height: 100,
 color: '#BC8F8F',
 description: '一个木质柜子，柜门紧闭，上面有一个小锁。',
 clues: ['柜子', '锁']
 }
]);
const handleMouseEnter = (obj) => {
 hoveredObject.value = obj;
};
const handleMouseLeave = () => {
 hoveredObject.value = null;
};
const handleClick = (obj) => {
 selectedObject.value = obj;
 emit('object-clicked', obj);
};
const closeModal = () => {
 selectedObject.value = null;
};
const getShapeStyle = (obj) => {
 if (obj.shape === 'rectangle') {
 return {
 x: obj.x,
 y: obj.y,
 width: obj.width,
 height: obj.height
 };
 }
 else if (obj.shape === 'circle') {
 return {
 cx: obj.x,
 cy: obj.y,
 r: obj.radius
 };
 }
 return {};
};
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
      <span class="text-xs text-slate-400">点击物体查看详情</span>
    </div>
    
    <div class="relative bg-slate-900 rounded-lg overflow-hidden" style="height: 350px;">
      <svg viewBox="0 0 500 350" class="w-full h-full">
        <defs>
          <pattern id="grid" width="20" height="20" patternUnits="userSpaceOnUse">
            <path d="M 20 0 L 0 0 0 20" fill="none" stroke="#374151" stroke-width="0.5"/>
          </pattern>
        </defs>
        
        <rect width="500" height="350" fill="url(#grid)" />
        
        <rect x="5" y="5" width="490" height="340" fill="none" stroke="#6B7280" stroke-width="2" rx="4" />
        
        <g v-for="obj in sceneObjects" :key="obj.id">
          <rect
            v-if="obj.shape === 'rectangle'"
            :x="obj.x"
            :y="obj.y"
            :width="obj.width"
            :height="obj.height"
            :fill="obj.color"
            :stroke="hoveredObject?.id === obj.id ? '#A855F7' : '#1F2937'"
            stroke-width="2"
            class="cursor-pointer transition-all duration-200"
            :class="{ 'opacity-70': hoveredObject && hoveredObject.id !== obj.id }"
            @mouseenter="handleMouseEnter(obj)"
            @mouseleave="handleMouseLeave"
            @click="handleClick(obj)"
          />
          
          <circle
            v-else-if="obj.shape === 'circle'"
            :cx="obj.x"
            :cy="obj.y"
            :r="obj.radius"
            :fill="obj.color"
            :stroke="hoveredObject?.id === obj.id ? '#A855F7' : '#1F2937'"
            stroke-width="2"
            class="cursor-pointer transition-all duration-200"
            :class="{ 'opacity-70': hoveredObject && hoveredObject.id !== obj.id }"
            @mouseenter="handleMouseEnter(obj)"
            @mouseleave="handleMouseLeave"
            @click="handleClick(obj)"
          />
          
          <text
            :x="obj.shape === 'rectangle' ? obj.x + obj.width/2 : obj.x"
            :y="obj.shape === 'rectangle' ? obj.y + obj.height/2 - 5 : obj.y - 5"
            text-anchor="middle"
            fill="white"
            font-size="12"
            class="pointer-events-none select-none"
          >
            {{ obj.name }}
          </text>
        </g>
      </svg>
      
      <div
        v-if="hoveredObject"
        class="absolute bg-slate-700/95 text-white px-3 py-2 rounded-lg text-sm pointer-events-none z-10"
        :style="{
          left: hoveredObject.x + 'px',
          top: hoveredObject.y + (hoveredObject.shape === 'rectangle' ? hoveredObject.height + 10 : hoveredObject.radius + 10) + 'px'
        }"
      >
        {{ hoveredObject.name }} - {{ hoveredObject.type === 'furniture' ? '家具' : hoveredObject.type === 'structure' ? '结构' : '物品' }}
      </div>
    </div>
    
    <div class="mt-4 flex flex-wrap gap-2">
      <div class="flex items-center gap-2 text-xs text-slate-400">
        <span class="w-4 h-4 rounded" style="background-color: #8B4513;"></span>
        <span>家具</span>
      </div>
      <div class="flex items-center gap-2 text-xs text-slate-400">
        <span class="w-4 h-4 rounded" style="background-color: #87CEEB;"></span>
        <span>结构</span>
      </div>
      <div class="flex items-center gap-2 text-xs text-slate-400">
        <span class="w-4 h-4 rounded-full" style="background-color: #228B22;"></span>
        <span>物品</span>
      </div>
    </div>
  </div>
  
  <div v-if="selectedObject" class="fixed inset-0 bg-black/80 flex items-center justify-center p-4 z-50" @click.self="closeModal">
    <div class="bg-slate-800 rounded-xl p-6 max-w-md w-full">
      <div class="flex items-center justify-between mb-4">
        <div class="flex items-center gap-2">
          <svg class="w-6 h-6 text-purple-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
          </svg>
          <h3 class="text-lg font-semibold">{{ selectedObject.name }}</h3>
        </div>
        <button @click="closeModal" class="text-slate-400 hover:text-white">
          <X class="w-5 h-5" />
        </button>
      </div>
      
      <div class="space-y-4">
        <div>
          <div class="text-sm text-slate-400 mb-1">描述</div>
          <p class="text-slate-200">{{ selectedObject.description }}</p>
        </div>
        
        <div>
          <div class="text-sm text-slate-400 mb-1">可能的搜索关键词</div>
          <div class="flex flex-wrap gap-2">
            <span
              v-for="clue in selectedObject.clues"
              :key="clue"
              class="text-xs bg-purple-600/30 text-purple-300 px-2 py-1 rounded cursor-pointer hover:bg-purple-600/50"
              @click="closeModal(); $emit('search-clue', clue)"
            >
              {{ clue }}
            </span>
          </div>
        </div>
      </div>
      
      <div class="mt-4 pt-4 border-t border-slate-700">
        <button
          @click="closeModal()"
          class="w-full bg-slate-700 hover:bg-slate-600 px-4 py-2 rounded-lg transition-colors"
        >
          关闭
        </button>
      </div>
    </div>
  </div>
</template>