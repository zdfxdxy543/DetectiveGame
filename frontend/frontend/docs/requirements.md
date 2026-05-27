# 侦探解密游戏 - 需求设计文档

## 1. 游戏概述

一款网页端文本冒险侦探游戏，玩家扮演侦探，在动态生成的城市中侦破各类案件。核心玩法类似于《真探》系列和《欢迎来到特调局》，注重逻辑推理和证据链构建。

## 2. 核心玩法

### 2.1 游戏流程
1. **创建城市**：玩家为城市命名，系统自动生成城市布局和居民
2. **时间流逝**：城市随自然时间运行，案件随机生成
3. **接受案件**：从案件列表中选择要调查的案件
4. **现场勘查**：前往案发地点收集证据
5. **线索追踪**：根据证据链追踪嫌疑人
6. **推理破案**：整合所有证据，指认凶手

### 2.2 案件系统
- **案件类型**：谋杀、盗窃、诈骗、失踪等
- **案件难度**：简单、中等、复杂
- **证据链**：动机 → 作案 → 遗留证据 → 追踪线索

### 2.3 城市交互
- **地点类型**：便利店、银行、地铁站、住宅区、商业中心、公园、警局
- **时间敏感信息**：监控录像有保存期限
- **NPC互动**：证人询问、获取情报

## 3. 功能模块

| 模块 | 功能 | 描述 |
|------|------|------|
| 城市系统 | 城市生成、时间流逝 | 自动生成城市地图和居民 |
| 案件系统 | 案件生成、案件管理 | AI生成完整案件数据 |
| 调查系统 | 现场勘查、证据收集 | 玩家调查交互 |
| 推理系统 | 线索分析、案件推理 | 证据链构建和推理 |
| 存档系统 | 游戏进度保存 | 本地存储游戏状态 |

## 4. 用户界面

### 4.1 页面结构
- **首页**：开始游戏、继续游戏
- **城市地图**：显示城市布局和案件位置
- **案件详情**：案件信息、证据列表
- **调查界面**：现场勘查、证据收集
- **推理面板**：线索关联、指认凶手

### 4.2 视觉风格
- 暗色调为主，营造侦探氛围
- 简洁的卡片式布局
- 打字机效果的文本展示

## 5. 游戏特色

1. **动态城市**：城市随时间变化，NPC有自己的生活轨迹
2. **完整证据链**：每个案件都有逻辑完整的证据链
3. **智能案件生成**：AI自动生成多样化案件
4. **沉浸式体验**：文本冒险形式，注重推理过程

---

# 侦探解密游戏 - 技术实现文档

## 1. 技术栈

- **框架**：Vue 3 + Vite
- **状态管理**：Pinia
- **路由**：Vue Router
- **样式**：TailwindCSS 3
- **图标**：Lucide Icons

## 2. 项目结构

```
src/
├── components/          # UI组件
│   ├── CaseCard.vue     # 案件卡片
│   ├── EvidenceItem.vue # 证据项
│   ├── CityMap.vue      # 城市地图
│   └── InvestigationPanel.vue # 调查面板
├── views/              # 页面视图
│   ├── HomeView.vue    # 首页
│   ├── CityView.vue    # 城市地图页
│   ├── CaseView.vue    # 案件详情页
│   └── InvestigationView.vue # 调查页
├── stores/             # Pinia状态管理
│   ├── gameStore.js    # 游戏状态
│   ├── cityStore.js    # 城市状态
│   └── caseStore.js    # 案件状态
├── data/               # 数据模型
│   ├── mockData.js     # Mock数据
│   └── generators.js   # 案件生成器
└── utils/              # 工具函数
    └── helpers.js      # 辅助函数
```

## 3. 数据模型

### 3.1 City（城市）
```javascript
{
  id: string,           // 城市ID
  name: string,         // 城市名称
  districts: District[], // 区域列表
  residents: NPC[],     // 居民列表
  createdAt: Date,      // 创建时间
  currentTime: Date     // 当前时间
}
```

### 3.2 District（区域）
```javascript
{
  id: string,
  name: string,         // 区域名称（如：中心商业区、老城区）
  type: string,         // 区域类型
  locations: Location[] // 地点列表
}
```

### 3.3 Location（地点）
```javascript
{
  id: string,
  name: string,         // 地点名称
  type: string,         // 地点类型（便利店、银行、住宅等）
  address: string,      // 地址
  surveillance: boolean, // 是否有监控
  records: Record[]     // 记录（交易、出入等）
}
```

### 3.4 NPC（居民）
```javascript
{
  id: string,
  name: string,         // 姓名
  age: number,          // 年龄
  occupation: string,   // 职业
  residence: string,    // 住所ID
  schedule: Schedule[], // 日程安排
  relations: Relation[] // 人际关系
}
```

### 3.5 Case（案件）
```javascript
{
  id: string,
  type: string,         // 案件类型（谋杀、盗窃、诈骗、失踪）
  title: string,        // 案件标题
  description: string,  // 案件描述
  difficulty: string,   // 难度（简单/中等/复杂）
  status: string,       // 状态（未开始/调查中/已解决/失败）
  location: string,     // 案发地点ID
  victim: string,       // 受害者ID
  suspect: string,      // 凶手ID（隐藏）
  evidence: Evidence[], // 证据列表
  createdAt: Date,      // 案发时间
  timeLimit: number     // 时间限制（分钟）
}
```

### 3.6 Evidence（证据）
```javascript
{
  id: string,
  name: string,         // 证据名称
  type: string,         // 证据类型（物理证据、数字证据、证人证言）
  description: string,  // 证据描述
  location: string,     // 发现地点ID
  owner: string,        // 关联人员ID
  isKey: boolean,       // 是否关键证据
  collected: boolean    // 是否已收集
}
```

### 3.7 Record（记录）
```javascript
{
  id: string,
  type: string,         // 记录类型（交易、出入、通话）
  personId: string,     // 相关人员ID
  timestamp: Date,      // 时间
  details: string       // 详细信息
}
```

## 4. 案件生成器

### 4.1 生成流程
1. 随机选择案件类型
2. 随机选择受害者和凶手（确保两人有关系）
3. 生成作案动机
4. 选择案发地点
5. 生成证据链
6. 设置时间限制

### 4.2 案件类型配置

| 类型 | 难度 | 证据数量 | 时间限制 |
|------|------|----------|----------|
| 盗窃 | 简单 | 2-3 | 120分钟 |
| 诈骗 | 中等 | 3-4 | 90分钟 |
| 失踪 | 中等 | 4-5 | 60分钟 |
| 谋杀 | 复杂 | 5-7 | 45分钟 |

## 5. 状态管理

### 5.1 gameStore
- currentCity: City | null
- currentCase: Case | null
- collectedEvidence: Evidence[]
- gameTime: Date
- gameStatus: 'menu' | 'playing' | 'investigating' | 'solving'

### 5.2 cityStore
- districts: District[]
- locations: Location[]
- residents: NPC[]

### 5.3 caseStore
- cases: Case[]
- activeCaseId: string | null

## 6. API接口（前端模拟）

### 6.1 城市API
- `createCity(name)` → 创建新城市
- `getTime()` → 获取当前游戏时间
- `advanceTime(minutes)` → 推进时间

### 6.2 案件API
- `generateCase()` → 生成新案件
- `getCase(id)` → 获取案件详情
- `getAllCases()` → 获取所有案件列表
- `updateCaseStatus(id, status)` → 更新案件状态

### 6.3 调查API
- `searchLocation(locationId)` → 搜索地点获取证据
- `interviewNPC(npcId)` → 询问NPC
- `analyzeEvidence(evidenceId)` → 分析证据
- `getRecords(locationId, startTime, endTime)` → 获取地点记录

### 6.4 推理API
- `connectClues(clue1, clue2)` → 关联线索
- `accuseSuspect(suspectId)` → 指认嫌疑人
- `validateEvidenceChain()` → 验证证据链

## 7. 路由配置

| 路径 | 组件 | 描述 |
|------|------|------|
| / | HomeView | 首页 |
| /city | CityView | 城市地图 |
| /case/:id | CaseView | 案件详情 |
| /investigate/:locationId | InvestigationView | 调查界面 |

## 8. 开发计划

### 阶段1：基础框架（1-2周）
- 项目初始化
- 路由配置
- 状态管理配置
- 基础UI组件

### 阶段2：数据模型（1周）
- 城市、NPC、案件数据模型
- Mock数据生成
- 案件生成器实现

### 阶段3：核心玩法（2周）
- 调查系统实现
- 证据收集功能
- 线索分析功能

### 阶段4：推理系统（1周）
- 证据链构建
- 嫌疑人指认
- 案件解决判定

### 阶段5：优化完善（1周）
- UI美化
- 音效添加
- 存档功能
- Bug修复