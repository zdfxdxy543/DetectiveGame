export const evidenceLevels = {
  surface: 1,    // 浅层证据：现场勘查直接获得
  shallow: 2,    // 浅层线索：需要线索词解锁
  deep: 3,       // 深层线索：需要多个线索词解锁
  hidden: 4      // 隐藏证据：需要分析才能获得
}

export const evidenceTypes = {
  physical: {
    name: '物证',
    icon: 'Package',
    color: 'green'
  },
  digital: {
    name: '数字证据',
    icon: 'Monitor',
    color: 'blue'
  },
  testimony: {
    name: '证词',
    icon: 'MessageSquare',
    color: 'yellow'
  },
  document: {
    name: '文件',
    icon: 'FileText',
    color: 'purple'
  },
  report: {
    name: '鉴定报告',
    icon: 'Clipboard',
    color: 'red'
  }
}

export const surfaceEvidenceTemplates = [
  {
    type: 'physical',
    name: '桌子',
    description: '一张普通的桌子，上面有些痕迹',
    clues: ['血迹', '指纹', '划痕'],
    hint: '桌面上似乎有一些{clue}的痕迹'
  },
  {
    type: 'physical',
    name: '椅子',
    description: '一把翻倒的椅子',
    clues: ['挣扎痕迹', '脚印'],
    hint: '椅子倒在地上，周围有{clue}'
  },
  {
    type: 'physical',
    name: '窗户',
    description: '一扇半开的窗户',
    clues: ['指纹', '脚印', '攀爬痕迹'],
    hint: '窗框上有明显的{clue}'
  },
  {
    type: 'physical',
    name: '地板',
    description: '地板上有一些痕迹',
    clues: ['血迹', '脚印', '拖拽痕迹'],
    hint: '地板上残留着{clue}'
  },
  {
    type: 'physical',
    name: '垃圾桶',
    description: '一个普通的垃圾桶',
    clues: ['手套', '纸巾', '票据'],
    hint: '垃圾桶里发现了一个{clue}'
  },
  {
    type: 'testimony',
    name: '邻居证词',
    description: '邻居提供了一些信息',
    clues: ['争吵声', '陌生人', '时间'],
    hint: '邻居说昨晚听到了{clue}'
  },
  {
    type: 'testimony',
    name: '保安证词',
    description: '小区保安的回忆',
    clues: ['监控', '访客记录', '可疑人员'],
    hint: '保安提到{clue}'
  },
  {
    type: 'testimony',
    name: '路人证词',
    description: '路过的行人看到了一些情况',
    clues: ['时间', '外貌', '车辆'],
    hint: '路人描述了{clue}'
  }
]

export const shallowEvidenceTemplates = [
  {
    type: 'report',
    name: '血迹鉴定报告',
    requiredClue: '血迹',
    description: '法医对血迹的鉴定结果',
    clues: ['DNA', '血型', '嫌疑人'],
    hint: '血迹属于{person}，血型为{bloodType}型',
    revealsPerson: true
  },
  {
    type: 'report',
    name: '指纹鉴定报告',
    requiredClue: '指纹',
    description: '指纹比对结果',
    clues: ['嫌疑人', '时间'],
    hint: '指纹与{person}匹配',
    revealsPerson: true
  },
  {
    type: 'report',
    name: '脚印分析报告',
    requiredClue: '脚印',
    description: '脚印分析结果',
    clues: ['身高', '体重', '鞋码'],
    hint: '脚印显示嫌疑人身高约{height}cm，鞋码{size}'
  },
  {
    type: 'digital',
    name: '监控录像',
    requiredClue: '监控',
    description: '相关时间段的监控录像',
    clues: ['时间', '外貌', '嫌疑人'],
    hint: '监控显示{time}有一名{appearance}的人出现',
    revealsPerson: true
  },
  {
    type: 'document',
    name: '通话记录',
    requiredClue: '通话',
    description: '受害者的通话记录',
    clues: ['联系人', '时间', '内容'],
    hint: '受害者生前与{person}通话频繁',
    revealsPerson: true
  },
  {
    type: 'document',
    name: '银行流水',
    requiredClue: '转账',
    description: '相关的银行交易记录',
    clues: ['金额', '时间', '账户'],
    hint: '发现一笔{amount}元的可疑转账'
  },
  {
    type: 'physical',
    name: '遗留物品',
    requiredClue: '物品',
    description: '现场遗留的个人物品',
    clues: ['DNA', '指纹', '身份'],
    hint: '发现一个{item}，上面有{clue}',
    revealsPerson: true
  }
]

export const deepEvidenceTemplates = [
  {
    type: 'report',
    name: 'DNA鉴定报告',
    requiredClues: ['DNA', '嫌疑人'],
    description: 'DNA比对结果',
    hint: 'DNA与{suspect}完全匹配，确认身份'
  },
  {
    type: 'document',
    name: '聊天记录',
    requiredClues: ['联系人', '手机'],
    description: '嫌疑人的聊天记录',
    hint: '聊天记录显示{suspect}曾讨论过{topic}'
  },
  {
    type: 'testimony',
    name: '关键证人证词',
    requiredClues: ['证人', '时间'],
    description: '关键证人的详细证词',
    hint: '证人确认看到{suspect}在{time}出现在现场',
    revealsPerson: true
  }
]

export const clueKeywords = {
  blood: ['血迹', '血液', '血', '血型', 'DNA'],
  fingerprint: ['指纹', '手印', '掌纹'],
  footprint: ['脚印', '足迹', '鞋印', '鞋码'],
  surveillance: ['监控', '录像', '摄像头', '视频'],
  struggle: ['挣扎', '打斗', '搏斗', '痕迹'],
  time: ['时间', '几点', '时刻', '时段'],
  stranger: ['陌生人', '可疑人员', '可疑人物', '外人'],
  vehicle: ['车辆', '车', '汽车', '摩托车'],
  document: ['文件', '票据', '收据', '单据'],
  phone: ['手机', '通话', '电话', '短信'],
  transfer: ['转账', '汇款', '银行', '流水'],
  relationship: ['关系', '认识', '朋友', '仇人'],
  motive: ['动机', '原因', '目的', '为什么']
}

export const getClueCategory = (keyword) => {
  for (const [category, keywords] of Object.entries(clueKeywords)) {
    if (keywords.includes(keyword)) {
      return category
    }
  }
  return null
}