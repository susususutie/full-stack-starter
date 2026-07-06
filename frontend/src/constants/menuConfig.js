import {
  CloudServerOutlined,
  CloudOutlined,
  AppstoreOutlined,
  GlobalOutlined,
  AlertOutlined
} from '@ant-design/icons';

export const ICON_MAP = {
  CloudServerOutlined,
  CloudOutlined,
  AppstoreOutlined,
  GlobalOutlined,
  AlertOutlined
};

// 分组：一级菜单 + 自定义分组
export const MENU_GROUPS = [
  {
    key: 'data-center',
    label: '数据中心',
    children: [
      {
        key: 'data-center-list',
        label: '数据中心列表',
        path: '/data-center-list',
        icon: 'CloudServerOutlined',
        isReserved: false
      },
      {
        key: 'data-center-topology',
        label: '数据中心拓扑',
        path: '/data-center-topology',
        icon: 'CloudOutlined',
        isReserved: false
      }
    ]
  },
  {
    key: 'reserved',
    label: '其他功能',
    children: [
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
    ]
  }
];

// 扁平化菜单列表（用于其他场景）
export const MENU_ITEMS = MENU_GROUPS.flatMap(group => group.children);
