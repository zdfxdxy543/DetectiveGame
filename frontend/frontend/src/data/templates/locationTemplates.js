export const locationTypes = {
  convenience_store: {
    name: '便利店',
    icon: 'Store',
    description: '24小时营业的便利店',
    hasSurveillance: true,
    recordTypes: ['transaction', 'entry', 'exit']
  },
  bank: {
    name: '银行',
    icon: 'Building',
    description: '城市主要银行分支机构',
    hasSurveillance: true,
    recordTypes: ['transaction', 'entry', 'exit']
  },
  subway: {
    name: '地铁站',
    icon: 'Train',
    description: '城市轨道交通站点',
    hasSurveillance: true,
    recordTypes: ['entry', 'exit']
  },
  residence: {
    name: '住宅区',
    icon: 'Home',
    description: '居民住宅楼',
    hasSurveillance: false,
    recordTypes: ['entry', 'exit']
  },
  mall: {
    name: '购物中心',
    icon: 'ShoppingBag',
    description: '大型购物中心',
    hasSurveillance: true,
    recordTypes: ['transaction', 'entry', 'exit']
  },
  park: {
    name: '公园',
    icon: 'TreePine',
    description: '城市公园',
    hasSurveillance: false,
    recordTypes: []
  },
  police_station: {
    name: '警察局',
    icon: 'Shield',
    description: '城市警察局',
    hasSurveillance: true,
    recordTypes: ['entry', 'exit']
  },
  restaurant: {
    name: '餐厅',
    icon: 'UtensilsCrossed',
    description: '本地餐厅',
    hasSurveillance: true,
    recordTypes: ['transaction', 'entry', 'exit']
  },
  office: {
    name: '写字楼',
    icon: 'Briefcase',
    description: '商业写字楼',
    hasSurveillance: true,
    recordTypes: ['entry', 'exit']
  },
  hospital: {
    name: '医院',
    icon: 'Heart',
    description: '城市医院',
    hasSurveillance: true,
    recordTypes: ['entry', 'exit']
  }
}

export const districtNames = {
  residential: ['幸福小区', '阳光花园', '绿城小区', '明月社区', '星光苑'],
  commercial: ['中心商务区', '繁华商业街', '金融中心', '购物广场', '步行街'],
  industrial: ['工业园区', '科技园区', '物流中心', '仓储区', '加工区'],
  recreational: ['文化广场', '体育中心', '湿地公园', '游乐园区', '艺术区']
}

export const locationNames = {
  convenience_store: ['全家便利店', '7-Eleven', '罗森', '美宜佳', '喜士多'],
  bank: ['工商银行', '建设银行', '农业银行', '中国银行', '招商银行'],
  subway: ['人民广场站', '中山路站', '体育馆站', '科技园站', '火车站'],
  residence: ['幸福楼', '安居苑', '和谐公寓', '温馨家园', '祥和小区'],
  mall: ['万达广场', '银泰城', '华润万象城', '龙湖天街', '恒隆广场'],
  park: ['人民公园', '中央公园', '滨江公园', '森林公园', '湿地公园'],
  police_station: ['第一派出所', '第二派出所', '刑侦大队', '治安支队', '特警队'],
  restaurant: ['老地方餐厅', '川味居', '粤港茶餐厅', '东北饺子馆', '西餐厅'],
  office: ['国贸大厦', '环球中心', '创新大厦', '财富广场', '科技大厦'],
  hospital: ['市立医院', '中心医院', '人民医院', '附属医院', '康复医院']
}