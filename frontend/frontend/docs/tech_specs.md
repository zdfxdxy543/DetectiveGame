# Detective Game - Technical Specification

## System Overview
A web-based text adventure detective game where players investigate AI-generated cases in a dynamically created city.

---

## 1. Technical Stack
| Layer | Technology | Version |
|-------|------------|---------|
| Framework | Vue | 3.5.x |
| Build Tool | Vite | 8.0.x |
| State Management | Pinia | 3.0.x |
| Routing | Vue Router | 5.0.x |
| Styling | TailwindCSS | 3.x |
| Icons | Lucide Vue | Latest |

---

## 2. Project Structure

```
src/
├── components/
│   ├── common/          # Reusable components
│   │   ├── Card.vue
│   │   ├── Button.vue
│   │   └── Modal.vue
│   ├── game/            # Game-specific components
│   │   ├── CaseCard.vue
│   │   ├── EvidenceItem.vue
│   │   ├── CityMap.vue
│   │   ├── InvestigationPanel.vue
│   │   └── Timeline.vue
│   └── ui/              # UI elements
│       └── TypewriterText.vue
├── views/
│   ├── HomeView.vue
│   ├── CityView.vue
│   ├── CaseDetailView.vue
│   └── InvestigationView.vue
├── stores/
│   ├── gameStore.js
│   ├── cityStore.js
│   └── caseStore.js
├── data/
│   ├── generators/      # Data generators
│   │   ├── cityGenerator.js
│   │   ├── caseGenerator.js
│   │   └── npcGenerator.js
│   └── templates/       # Data templates
│       ├── locationTemplates.js
│       ├── caseTemplates.js
│       └── npcTemplates.js
├── utils/
│   ├── timeManager.js   # Time simulation
│   ├── evidenceChain.js # Evidence chain logic
│   └── helpers.js
└── assets/
    └── styles/
        └── theme.css
```

---

## 3. Data Models

### 3.1 City Model
```typescript
interface City {
  id: string;
  name: string;
  districts: District[];
  residents: NPC[];
  createdAt: Date;
  currentTime: Date;
  caseHistory: string[];
}
```

### 3.2 District Model
```typescript
interface District {
  id: string;
  name: string;
  type: 'residential' | 'commercial' | 'industrial' | 'recreational';
  locations: Location[];
}
```

### 3.3 Location Model
```typescript
interface Location {
  id: string;
  name: string;
  type: 'convenience_store' | 'bank' | 'subway' | 'residence' | 'mall' | 'park' | 'police_station';
  address: string;
  districtId: string;
  hasSurveillance: boolean;
  records: LocationRecord[];
  searchable: boolean;
}
```

### 3.4 NPC Model
```typescript
interface NPC {
  id: string;
  name: string;
  age: number;
  occupation: string;
  residenceId: string;
  avatar: string;
  schedule: DailySchedule[];
  relations: NPCRelation[];
  personality: 'friendly' | 'neutral' | 'suspicious' | 'hostile';
}
```

### 3.5 Case Model
```typescript
interface Case {
  id: string;
  type: 'murder' | 'theft' | 'fraud' | 'missing_person';
  title: string;
  description: string;
  difficulty: 1 | 2 | 3;
  status: 'pending' | 'investigating' | 'solved' | 'failed';
  locationId: string;
  victimId: string;
  suspectId: string;
  evidences: Evidence[];
  createdAt: Date;
  timeLimit: number; // minutes
  progress: number; // 0-100
}
```

### 3.6 Evidence Model
```typescript
interface Evidence {
  id: string;
  name: string;
  type: 'physical' | 'digital' | 'testimony';
  description: string;
  locationId: string;
  relatedPersonId: string | null;
  isKey: boolean;
  collected: boolean;
  analyzed: boolean;
  details: string; // Hidden details revealed after analysis
}
```

### 3.7 LocationRecord Model
```typescript
interface LocationRecord {
  id: string;
  type: 'transaction' | 'entry' | 'exit' | 'call';
  personId: string;
  timestamp: Date;
  details: string;
}
```

---

## 4. Core Systems

### 4.1 City Generation System

**Input:**
- City name (string)

**Output:**
- Complete City object with:
  - 3-5 districts
  - 10-15 locations per district
  - 50-100 NPCs
  - Random relationships between NPCs

**Algorithm:**
1. Generate districts based on type distribution
2. Generate locations within each district
3. Generate NPCs with random attributes
4. Create relationships between NPCs (family, friends, enemies, colleagues)
5. Assign daily schedules to NPCs

### 4.2 Case Generation System

**Input:**
- City object
- Difficulty level (optional)

**Output:**
- Complete Case object with:
  - Case type
  - Victim and suspect (with motive)
  - Evidence chain
  - Time-limited investigation window

**Algorithm:**
1. Select case type based on difficulty
2. Randomly select victim from residents
3. Select suspect with established relationship to victim
4. Generate motive based on relationship type
5. Select appropriate location for crime
6. Generate evidence chain:
   - Physical evidence at crime scene
   - Digital records (if location has surveillance)
   - Witness testimonies
7. Set time limit based on difficulty

### 4.3 Investigation System

**Actions:**
- `searchLocation(locationId)` → Returns available evidence
- `interviewNPC(npcId, topic?)` → Returns NPC response
- `analyzeEvidence(evidenceId)` → Reveals hidden details
- `requestRecords(locationId, timeRange)` → Returns location records

**State Management:**
- Track collected evidence
- Track NPC interviews
- Track analysis progress

### 4.4 Reasoning System

**Input:**
- Collected evidence
- NPC testimonies
- Location records

**Process:**
1. Build evidence chain graph
2. Identify connections between evidence
3. Highlight contradictions
4. Suggest next steps

**Output:**
- Reasoning suggestions
- Suspect list with confidence levels
- Evidence chain validation

### 4.5 Time System

**Features:**
- Real-time game clock
- Time advancement on player actions
- Time-limited cases
- Evidence decay over time

**Mechanics:**
- Each investigation action consumes time (5-15 minutes)
- Surveillance footage expires after 48 hours
- Witness memories fade over time

---

## 5. Store Specifications

### 5.1 gameStore
**State:**
```typescript
{
  currentCity: City | null;
  currentCase: Case | null;
  collectedEvidence: Evidence[];
  gameTime: Date;
  gamePhase: 'menu' | 'city' | 'investigation' | 'reasoning';
  playerName: string;
  stats: {
    casesSolved: number;
    casesFailed: number;
    totalTime: number;
  };
}
```

**Actions:**
- `initializeGame(playerName: string)`
- `createCity(cityName: string)`
- `loadCity(cityId: string)`
- `advanceTime(minutes: number)`
- `startCase(caseId: string)`
- `endCase(success: boolean)`

### 5.2 cityStore
**State:**
```typescript
{
  districts: District[];
  locations: Location[];
  residents: NPC[];
  selectedLocationId: string | null;
}
```

**Actions:**
- `generateDistricts(count: number)`
- `generateLocations(districtId: string)`
- `generateResidents(count: number)`
- `selectLocation(locationId: string)`
- `getRecords(locationId: string, startTime: Date, endTime: Date)`

### 5.3 caseStore
**State:**
```typescript
{
  cases: Case[];
  activeCaseId: string | null;
  investigationNotes: string;
}
```

**Actions:**
- `generateNewCase()`
- `selectCase(caseId: string)`
- `collectEvidence(evidenceId: string)`
- `analyzeEvidence(evidenceId: string)`
- `updateInvestigationNotes(notes: string)`
- `accuseSuspect(suspectId: string)`

---

## 6. Component Specifications

### 6.1 CityMap.vue
**Props:**
- districts: District[]
- currentCaseLocationId?: string

**Events:**
- select-location(locationId: string)

**Features:**
- Visual representation of city districts
- Clickable locations
- Case markers
- Time display

### 6.2 CaseCard.vue
**Props:**
- case: Case

**Events:**
- select(caseId: string)

**Features:**
- Case title and description
- Difficulty indicator
- Time remaining
- Status badge

### 6.3 InvestigationPanel.vue
**Props:**
- location: Location
- case: Case

**Events:**
- collect-evidence(evidenceId: string)
- interview-npc(npcId: string)
- request-records()

**Features:**
- Location description
- Available actions
- Evidence list
- NPC list

### 6.4 EvidenceItem.vue
**Props:**
- evidence: Evidence
- collected: boolean
- analyzed: boolean

**Events:**
- analyze()
- view-details()

**Features:**
- Evidence icon based on type
- Status indicators
- Analysis button

---

## 7. Routing

| Route | Component | Required Params |
|-------|-----------|-----------------|
| `/` | HomeView | None |
| `/city` | CityView | None |
| `/case/:id` | CaseDetailView | id: string |
| `/investigate/:locationId` | InvestigationView | locationId: string |

---

## 8. Styling Guidelines

### 8.1 Color Scheme
| Element | Color |
|---------|-------|
| Background | #0f0f1a |
| Primary | #1a1a2e |
| Secondary | #16213e |
| Accent | #e94560 |
| Text | #eaeaea |
| Text Muted | #888888 |
| Success | #4ade80 |
| Warning | #fbbf24 |
| Danger | #ef4444 |

### 8.2 Typography
- Font: 'Courier New', monospace
- Heading Size: 1.5rem
- Body Size: 1rem
- Monospace for investigation logs

### 8.3 Animations
- Typewriter effect for text
- Fade transitions between screens
- Evidence collection animation

---

## 9. Development Milestones

### Phase 1: Foundation (Week 1)
- Project setup
- Routing configuration
- State management setup
- Basic UI components

### Phase 2: Data Layer (Week 2)
- City generator implementation
- NPC generator implementation
- Mock data generation
- Location templates

### Phase 3: Case System (Week 3)
- Case generator implementation
- Evidence system
- Time system integration

### Phase 4: Investigation (Week 4)
- Investigation panel
- Evidence collection
- NPC interviews
- Records retrieval

### Phase 5: Reasoning (Week 5)
- Evidence chain builder
- Reasoning suggestions
- Case resolution logic

### Phase 6: Polish (Week 6)
- UI improvements
- Sound effects
- Save/load functionality
- Bug fixes

---

## 10. API Endpoints (Mock)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/city | Create new city |
| GET | /api/city/:id | Get city details |
| POST | /api/case | Generate new case |
| GET | /api/case/:id | Get case details |
| PUT | /api/case/:id/status | Update case status |
| GET | /api/location/:id/search | Search location for evidence |
| GET | /api/npc/:id/interview | Get NPC testimony |
| GET | /api/location/:id/records | Get location records |