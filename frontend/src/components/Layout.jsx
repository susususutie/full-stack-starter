import { useNavigate } from 'react-router-dom';
import { Badge, Dropdown, Flex, Menu } from 'antd';
import {
  CloudServerOutlined,
  CloudOutlined,
  AppstoreOutlined,
  GlobalOutlined,
  AlertOutlined,
  LogoutOutlined,
  SettingOutlined
} from '@ant-design/icons';
import { useAuth } from '../contexts/AuthContext';
import { MENU_GROUPS, MENU_ITEMS } from '../constants/menuConfig';

const ICON_MAP = {
  CloudServerOutlined,
  CloudOutlined,
  AppstoreOutlined,
  GlobalOutlined,
  AlertOutlined
};

const SIDEBAR_WIDTH = 220;

const sidebarStyle = {
  position: 'fixed',
  top: 0,
  left: 0,
  width: SIDEBAR_WIDTH,
  height: '100vh',
  background: '#fff',
  borderRight: '1px solid #e8e8e8',
  display: 'flex',
  flexDirection: 'column',
  zIndex: 100
};

const sidebarHeaderStyle = {
  padding: '20px 16px',
  borderBottom: '1px solid #e8e8e8',
  flexShrink: 0
};

const mainStyle = {
  marginLeft: SIDEBAR_WIDTH,
  minHeight: '100vh',
  display: 'flex',
  flexDirection: 'column'
};

const headerStyle = {
  height: 56,
  padding: '0 24px',
  background: 'rgba(255, 255, 255, 0.72)',
  backdropFilter: 'blur(20px)',
  WebkitBackdropFilter: 'blur(20px)',
  borderBottom: '1px solid rgba(0, 0, 0, 0.06)',
  display: 'flex',
  alignItems: 'center',
  justifyContent: 'space-between',
  flexShrink: 0,
  position: 'sticky',
  top: 0,
  zIndex: 99
};

const contentStyle = {
  flex: 1,
  padding: 24,
  overflowY: 'auto'
};

const avatarStyle = {
  width: 32,
  height: 32,
  borderRadius: '50%',
  background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
  color: '#fff',
  display: 'flex',
  alignItems: 'center',
  justifyContent: 'center',
  fontSize: 14,
  fontWeight: 500
};

function getAvatarText(name) {
  if (!name) return 'U';
  return name.charAt(0).toUpperCase();
}

// 将 MENU_GROUPS 转换为 antd Menu 的 items 格式
function buildMenuItems(groups) {
  return groups.map(group => ({
    key: group.key,
    type: 'group',
    label: group.label,
    children: group.children.map(item => {
      const Icon = ICON_MAP[item.icon] || AppstoreOutlined;
      return {
        key: item.key,
        icon: <Icon />,
        label: item.isReserved ? (
          <span>
            {item.label}
            <span
              style={{
                fontSize: 10,
                padding: '1px 4px',
                background: '#f5f5f5',
                color: '#bfbfbf',
                borderRadius: 2,
                marginLeft: 6
              }}
            >
              预留
            </span>
          </span>
        ) : item.label,
        disabled: item.isReserved,
        path: item.path
      };
    })
  }));
}

export default function Layout({ children, activeMenu, contentStyle: customContentStyle }) {
  const navigate = useNavigate();
  const { user } = useAuth();
  const menuItems = buildMenuItems(MENU_GROUPS);

  const userMenuItems = [
    { key: 'settings', label: '设置', icon: <SettingOutlined /> },
    { type: 'divider' },
    { key: 'logout', label: '退出登录', icon: <LogoutOutlined />, danger: true }
  ];

  const activeMenuItem = activeMenu
    ? MENU_ITEMS.find(item => item.key === activeMenu)
    : null;

  function handleMenuClick({ key }) {
    const item = MENU_ITEMS.find(i => i.key === key);
    if (item && !item.isReserved) {
      navigate(item.path);
    }
  }

  return (
    <>
      <aside style={sidebarStyle}>
        <div style={sidebarHeaderStyle}>
          <Badge
            status="processing"
            text="AIDRX"
            onClick={() => navigate('/dashboard')}
            style={{ cursor: 'pointer' }}
          />
        </div>
        <Menu
          mode="inline"
          selectedKeys={[activeMenu]}
          items={menuItems}
          onClick={handleMenuClick}
          style={{
            border: 'none',
            padding: '8px 0'
          }}
        />
      </aside>
      <div style={mainStyle}>
        <header style={headerStyle}>
          <span style={{ fontWeight: 500 }}>
            {activeMenuItem?.label || '首页'}
          </span>
          <Dropdown
            menu={{ items: userMenuItems }}
            placement="bottomRight"
            trigger={['click']}
          >
            <Flex align="center" gap={8} style={{ cursor: 'pointer' }}>
              <div style={avatarStyle}>{getAvatarText(user?.username)}</div>
              <span style={{ fontWeight: 500 }}>
                {user?.username || '管理员'}
              </span>
            </Flex>
          </Dropdown>
        </header>
        <main style={{ ...contentStyle, ...customContentStyle }}>{children}</main>
      </div>
    </>
  );
}
