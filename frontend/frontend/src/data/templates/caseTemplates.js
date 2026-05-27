export const caseTypes = {
  murder: {
    name: '谋杀案',
    icon: 'Skull',
    difficulty: 3,
    timeLimit: 45,
    description: '有人被杀害，需要找出凶手',
    evidenceCount: 5
  },
  theft: {
    name: '盗窃案',
    icon: 'Lock',
    difficulty: 1,
    timeLimit: 120,
    description: '贵重物品被盗，需要找回',
    evidenceCount: 3
  },
  fraud: {
    name: '诈骗案',
    icon: 'FileWarning',
    difficulty: 2,
    timeLimit: 90,
    description: '有人被骗，需要追踪骗子',
    evidenceCount: 4
  },
  missing_person: {
    name: '失踪案',
    icon: 'Search',
    difficulty: 2,
    timeLimit: 60,
    description: '有人失踪，需要找到下落',
    evidenceCount: 4
  }
}

export const motives = {
  murder: [
    '仇杀：受害者与凶手有深仇大恨',
    '情杀：感情纠纷导致',
    '财杀：为了钱财杀人',
    '灭口：受害者知道了凶手的秘密',
    '误杀：争执中失手杀人'
  ],
  theft: [
    '急需用钱',
    '收藏癖好',
    '受人指使',
    '报复行为'
  ],
  fraud: [
    '贪图钱财',
    '债务缠身',
    '诈骗惯犯',
    '设局陷害'
  ],
  missing_person: [
    '离家出走',
    '被绑架',
    '意外失踪',
    '故意躲藏'
  ]
}

export const evidenceTemplates = {
  physical: [
    { name: '指纹', description: '在现场发现的指纹', details: '经鉴定属于{suspect}' },
    { name: '脚印', description: '现场留下的脚印', details: '鞋码{size}，品牌{brand}' },
    { name: '血迹', description: '现场发现的血迹', details: 'DNA匹配{person}' },
    { name: '毛发', description: '现场发现的毛发', details: '经鉴定属于{suspect}' },
    { name: '衣物纤维', description: '残留的衣物纤维', details: '{color}羊毛纤维' },
    { name: '工具', description: '作案工具', details: '上面有{suspect}的指纹' },
    { name: '遗留物品', description: '凶手遗留的物品', details: '{item}，上面有指纹' }
  ],
  digital: [
    { name: '监控录像', description: '监控拍到的画面', details: '显示{suspect}在{time}进入现场' },
    { name: '交易记录', description: '银行交易记录', details: '{amount}元转入{suspect}账户' },
    { name: '通话记录', description: '手机通话记录', details: '案发前与{suspect}通话{duration}' },
    { name: '短信记录', description: '短信内容', details: '与{suspect}的短信往来' },
    { name: '转账记录', description: '电子转账记录', details: '{amount}元转账给{suspect}' },
    { name: '门禁记录', description: '门禁刷卡记录', details: '{suspect}在{time}刷卡进入' }
  ],
  testimony: [
    { name: '目击者证词', description: '目击者的描述', details: '看到{suspect}在{time}出现在现场附近' },
    { name: '同事证词', description: '同事的说法', details: '{suspect}当天{action}' },
    { name: '家人证词', description: '家人的陈述', details: '{suspect}当天{where}' },
    { name: '邻居证词', description: '邻居的说法', details: '听到{sound}在{time}' },
    { name: '服务员证词', description: '服务员的回忆', details: '{suspect}在{time}来过，{action}' }
  ]
}

export const locationsByCaseType = {
  murder: ['park', 'residence', 'office'],
  theft: ['bank', 'mall', 'residence', 'office'],
  fraud: ['bank', 'office', 'restaurant'],
  missing_person: ['park', 'subway', 'mall', 'residence']
}