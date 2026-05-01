import { useNavigate } from 'react-router-dom';
import { Card, Row, Space, Typography } from 'antd';
import {
  CloudServerOutlined,
  CloudOutlined,
  AppstoreOutlined,
  GlobalOutlined,
  AlertOutlined
} from '@ant-design/icons';
import { MENU_ITEMS } from '../constants/menuConfig';
import Layout from '../components/Layout';

const { Title, Text } = Typography;

const ICON_MAP = {
  CloudServerOutlined,
  CloudOutlined,
  AppstoreOutlined,
  GlobalOutlined,
  AlertOutlined
};

export default function DashboardPage() {
  const navigate = useNavigate();

  return (
    <Layout activeMenu="">
      <div style={{ maxWidth: 900, margin: '0 auto', padding: '20px 0' }}>
        <div style={{ textAlign: 'center', marginBottom: 32 }}>
          <Title level={2} style={{ marginBottom: 8 }}>欢迎使用 AIDRX 管理平台</Title>
          <Text type="secondary">选择左侧菜单进入对应模块</Text>
        </div>
        <Row gutter={[16, 16]}>
          {MENU_ITEMS.map(item => {
            const Icon = ICON_MAP[item.icon] || AppstoreOutlined;
            return (
              <Card
                key={item.key}
                hoverable={!item.isReserved}
                style={{
                  textAlign: 'center',
                  minHeight: 160,
                  opacity: item.isReserved ? 0.6 : 1
                }}
                styles={{ body: { display: 'flex', alignItems: 'center', justifyContent: 'center', minHeight: 160 } }}
                onClick={() => !item.isReserved && navigate(item.path)}
              >
                <Space direction="vertical" align="center" size={16}>
                  <Icon style={{ fontSize: 36, color: item.isReserved ? '#bfbfbf' : '#157f72' }} />
                  <Title level={4} style={{ margin: 0 }}>{item.label}</Title>
                  <Text type="secondary">
                    {item.isReserved ? `预留接口: ${item.reservedPath}` : '点击进入'}
                  </Text>
                </Space>
              </Card>
            );
          })}
        </Row>
      </div>
    </Layout>
  );
}
