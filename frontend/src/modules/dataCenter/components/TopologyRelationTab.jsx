import { useEffect, useState } from 'react';
import { App as AntdApp, Button, Empty, Space, Table, Tag, Typography } from 'antd';
import { DeleteOutlined, EditOutlined, LinkOutlined } from '@ant-design/icons';
import { dataCenterApi } from '../../../api/dataCenter';

const { Text } = Typography;

export default function TopologyRelationTab({ centerOptions, onEdit, onDeleted }) {
  const { message } = AntdApp.useApp();
  const [relationList, setRelationList] = useState([]);
  const [loading, setLoading] = useState(false);

  async function loadRelationList() {
    setLoading(true);
    try {
      const result = await dataCenterApi.getTopologyRelations();
      setRelationList(result.items || []);
    } catch (error) {
      message.error(error.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadRelationList();
  }, []);

  async function handleDelete(relation) {
    try {
      await dataCenterApi.deleteTopologyRelation(relation.id);
      message.success('关系已删除');
      onDeleted?.();
      await loadRelationList();
    } catch (error) {
      message.error(error.message);
    }
  }

  const columns = [
    {
      title: '源端',
      dataIndex: 'sourceCenterName',
      key: 'sourceCenterName',
      render: (name) => <Text strong>{name}</Text>
    },
    {
      title: '关系',
      key: 'relation',
      width: 80,
      render: () => <LinkOutlined style={{ color: '#8c8c8c' }} />
    },
    {
      title: '目标端',
      dataIndex: 'targetCenterName',
      key: 'targetCenterName',
      render: (name) => <Text strong>{name}</Text>
    },
    {
      title: '类型',
      dataIndex: 'relationType',
      key: 'relationType',
      width: 100,
      render: (type) => <Tag color="blue">{type === 'backup' ? '备份' : type}</Tag>
    },
    {
      title: '描述',
      dataIndex: 'description',
      key: 'description',
      render: (desc) => desc || <Text type="secondary">无</Text>
    },
    {
      title: '状态',
      dataIndex: 'isActive',
      key: 'isActive',
      width: 80,
      render: (active) => (
        <Tag color={active ? 'green' : 'default'}>{active ? '启用' : '禁用'}</Tag>
      )
    },
    {
      title: '操作',
      key: 'action',
      width: 120,
      render: (_, record) => (
        <Space size={4}>
          <Button type="text" size="small" icon={<EditOutlined />} onClick={() => onEdit?.(record)}>
            编辑
          </Button>
          <Button
            type="text"
            size="small"
            danger
            icon={<DeleteOutlined />}
            onClick={() => handleDelete(record)}
          >
            删除
          </Button>
        </Space>
      )
    }
  ];

  return (
    <div style={{ padding: 16 }}>
      <Table
        rowKey="id"
        columns={columns}
        dataSource={relationList}
        loading={loading}
        pagination={false}
        locale={{ emptyText: <Empty description="暂无拓扑关系" /> }}
      />
    </div>
  );
}
