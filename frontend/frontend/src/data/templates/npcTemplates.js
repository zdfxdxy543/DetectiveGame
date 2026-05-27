export const firstNames = ['张伟', '李娜', '王强', '刘芳', '陈明', '杨洋', '赵静', '黄勇', '周婷', '吴涛']
export const lastNames = ['', '', '', '', '', '小', '大', '阿', '老', '']

export const occupations = [
  '程序员', '教师', '医生', '护士', '警察', '律师', '商人', '服务员',
  '司机', '厨师', '设计师', '工程师', '记者', '作家', '画家',
  '学生', '退休人员', '自由职业者', '销售员', '快递员'
]

export const personalityTypes = ['friendly', 'neutral', 'suspicious', 'hostile']

export const relationTypes = ['family', 'friend', 'colleague', 'enemy', 'lover', 'neighbor']

export const schedules = {
  '程序员': [
    { time: '09:00', location: 'office', activity: '上班' },
    { time: '12:00', location: 'restaurant', activity: '午餐' },
    { time: '18:00', location: 'subway', activity: '下班' },
    { time: '19:00', location: 'residence', activity: '回家' }
  ],
  '教师': [
    { time: '08:00', location: 'office', activity: '上班' },
    { time: '12:30', location: 'restaurant', activity: '午餐' },
    { time: '17:30', location: 'subway', activity: '下班' },
    { time: '18:30', location: 'residence', activity: '回家' }
  ],
  '医生': [
    { time: '07:30', location: 'hospital', activity: '上班' },
    { time: '12:00', location: 'restaurant', activity: '午餐' },
    { time: '19:00', location: 'subway', activity: '下班' },
    { time: '20:00', location: 'residence', activity: '回家' }
  ],
  '商人': [
    { time: '10:00', location: 'office', activity: '上班' },
    { time: '12:00', location: 'restaurant', activity: '商务午餐' },
    { time: '18:00', location: 'restaurant', activity: '应酬' },
    { time: '22:00', location: 'residence', activity: '回家' }
  ],
  '学生': [
    { time: '08:00', location: 'subway', activity: '上学' },
    { time: '12:00', location: 'restaurant', activity: '午餐' },
    { time: '17:00', location: 'subway', activity: '放学' },
    { time: '18:00', location: 'residence', activity: '回家' }
  ],
  '服务员': [
    { time: '11:00', location: 'restaurant', activity: '上班' },
    { time: '14:00', location: 'restaurant', activity: '休息' },
    { time: '17:00', location: 'restaurant', activity: '晚班' },
    { time: '22:00', location: 'subway', activity: '下班' }
  ],
  '自由职业者': [
    { time: '10:00', location: 'residence', activity: '工作' },
    { time: '12:00', location: 'restaurant', activity: '午餐' },
    { time: '15:00', location: 'park', activity: '休息' },
    { time: '18:00', location: 'residence', activity: '继续工作' }
  ],
  '退休人员': [
    { time: '07:00', location: 'park', activity: '晨练' },
    { time: '09:00', location: 'residence', activity: '回家' },
    { time: '14:00', location: 'park', activity: '散步' },
    { time: '18:00', location: 'residence', activity: '休息' }
  ]
}

export const defaultSchedule = [
  { time: '08:00', location: 'residence', activity: '起床' },
  { time: '09:00', location: 'convenience_store', activity: '买早餐' },
  { time: '12:00', location: 'restaurant', activity: '午餐' },
  { time: '18:00', location: 'restaurant', activity: '晚餐' },
  { time: '22:00', location: 'residence', activity: '回家' }
]