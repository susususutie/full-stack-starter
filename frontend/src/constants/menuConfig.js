export const MENU_ITEMS = [
  {
    key: 'data-center',
    label: '数据中心管理',
    path: '/data-center',
    icon: 'CloudServerOutlined',
    isReserved: false
  },
  {
    key: 'assets',
    label: '资产管理',
    path: '/assets',
    icon: 'AppstoreOutlined',
    isReserved: true,
    reservedPath: '/api/assets'
  },
  {
    key: 'network',
    label: '网络管理',
    path: '/network',
    icon: 'GlobalOutlined',
    isReserved: true,
    reservedPath: '/api/network'
  },
  {
    key: 'monitor',
    label: '监控告警',
    path: '/monitor',
    icon: 'AlertOutlined',
    isReserved: true,
    reservedPath: '/api/monitor'
  }
];
