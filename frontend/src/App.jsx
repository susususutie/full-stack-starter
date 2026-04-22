import { useEffect, useMemo, useState } from 'react';
import {
  App as AntdApp,
  Badge,
  Button,
  Card,
  Drawer,
  Empty,
  Flex,
  Form,
  Input,
  Modal,
  Space,
  Statistic,
  Table,
  Tag,
  Typography
} from 'antd';
import {
  ApiOutlined,
  CloudServerOutlined,
  DeleteOutlined,
  EditOutlined,
  PlusOutlined,
  ReloadOutlined,
  SearchOutlined
} from '@ant-design/icons';
import {
  createDataCenter,
  deleteDataCenter,
  getDataCenters,
  getDeleteInfo,
  updateDataCenter
} from './api/dataCenters';

const { Text, Title } = Typography;

function getBackendPort() {
  try {
    return (
      new URL(import.meta.env.VITE_PROXY_TARGET || 'http://127.0.0.1:5000')
        .port || '80'
    );
  } catch {
    return '5000';
  }
}

const backendPort = getBackendPort();

function formatBackendPort(value) {
  return `:${value}`;
}

function normalizeFormValues(values) {
  return {
    name: values.name?.trim(),
    address: values.address?.trim() || '',
    description: values.description?.trim() || ''
  };
}

export default function App() {
  const { message } = AntdApp.useApp();
  const [form] = Form.useForm();
  const [queryForm] = Form.useForm();
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [editingRecord, setEditingRecord] = useState(null);
  const [query, setQuery] = useState({ page: 1, per_page: 10, name: '' });
  const [pageInfo, setPageInfo] = useState({ total: 0, page: 1, per_page: 10 });

  const defaultCenter = useMemo(
    () => rows.find(item => item.is_default),
    [rows]
  );

  async function loadData(nextQuery = query) {
    setLoading(true);
    try {
      const result = await getDataCenters(nextQuery);
      setRows(result.items || []);
      setPageInfo({
        total: result.total || 0,
        page: result.page || nextQuery.page,
        per_page: result.per_page || nextQuery.per_page
      });
    } catch (error) {
      message.error(error.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadData(query);
  }, [query]);

  function openCreateDrawer() {
    setEditingRecord(null);
    form.resetFields();
    setDrawerOpen(true);
  }

  function openEditDrawer(record) {
    setEditingRecord(record);
    form.setFieldsValue(record);
    setDrawerOpen(true);
  }

  async function handleSubmit() {
    const values = await form.validateFields();
    const data = normalizeFormValues(values);
    setSaving(true);
    try {
      if (editingRecord) {
        await updateDataCenter(editingRecord.id, data);
        message.success('数据中心已更新');
      } else {
        await createDataCenter(data);
        message.success('数据中心已创建');
      }
      setDrawerOpen(false);
      await loadData(query);
    } catch (error) {
      message.error(error.message);
    } finally {
      setSaving(false);
    }
  }

  async function handleDelete(record) {
    try {
      const info = await getDeleteInfo(record.id);
      if (!info.can_delete) {
        message.warning(info.reason || '当前数据中心不可删除');
        return;
      }
      Modal.confirm({
        title: `删除「${record.name}」？`,
        content: '删除后该数据中心会从列表中移除。',
        okText: '删除',
        okButtonProps: { danger: true },
        cancelText: '取消',
        onOk: async () => {
          await deleteDataCenter(record.id);
          message.success('数据中心已删除');
          await loadData(query);
        }
      });
    } catch (error) {
      message.error(error.message);
    }
  }

  const columns = [
    {
      title: '名称',
      dataIndex: 'name',
      key: 'name',
      render: (name, record) => (
        <Space size={8}>
          <span className="center-name">{name}</span>
          {record.is_default ? <Tag color="green">默认</Tag> : null}
        </Space>
      )
    },
    {
      title: '地址',
      dataIndex: 'address',
      key: 'address',
      responsive: ['md'],
      render: value => value || <Text type="secondary">未填写</Text>
    },
    {
      title: '描述',
      dataIndex: 'description',
      key: 'description',
      responsive: ['lg'],
      render: value => value || <Text type="secondary">未填写</Text>
    },
    {
      title: '操作',
      key: 'action',
      width: 160,
      render: (_, record) => (
        <Space size={4}>
          <Button
            type="text"
            icon={<EditOutlined />}
            onClick={() => openEditDrawer(record)}
          >
            编辑
          </Button>
          <Button
            type="text"
            danger
            icon={<DeleteOutlined />}
            disabled={record.is_default}
            onClick={() => handleDelete(record)}
          >
            删除
          </Button>
        </Space>
      )
    }
  ];

  return (
    <main className="app-shell">
      <section className="hero-band">
        <div className="hero-copy">
          <Badge status="processing" text="AIDRX Full-Stack Mini" />
          <Title>数据中心管理</Title>
          <Text>
            轻量版前后端分离样例。保留 AIDRX 前端技术栈，聚焦数据中心的查询、新建、编辑和删除。
          </Text>
        </div>
        <div className="hero-panel" aria-label="服务状态">
          <div className="panel-grid">
            <CloudServerOutlined />
            <div>
              <Text type="secondary">默认数据中心</Text>
              <strong>{defaultCenter?.name || '未设置'}</strong>
            </div>
          </div>
          <div className="panel-grid">
            <ApiOutlined />
            <div>
              <Text type="secondary">后端接口</Text>
              <strong>/data_center</strong>
            </div>
          </div>
        </div>
      </section>

      <section className="metric-row">
        <Card>
          <Statistic title="数据中心总数" value={pageInfo.total} />
        </Card>
        <Card>
          <Statistic title="当前页数量" value={rows.length} />
        </Card>
        <Card>
          <Statistic
            title="后端端口"
            value={backendPort}
            formatter={formatBackendPort}
          />
        </Card>
      </section>

      <section className="content-section">
        <Flex className="toolbar" align="center" justify="space-between" gap={16}>
          <Form
            form={queryForm}
            layout="inline"
            initialValues={{ name: '' }}
            onFinish={values => {
              const nextQuery = { ...query, page: 1, name: values.name?.trim() || '' };
              setQuery(nextQuery);
            }}
          >
            <Form.Item name="name">
              <Input
                allowClear
                prefix={<SearchOutlined />}
                placeholder="搜索数据中心名称"
              />
            </Form.Item>
            <Form.Item>
              <Button htmlType="submit">查询</Button>
            </Form.Item>
          </Form>
          <Space>
            <Button
              icon={<ReloadOutlined />}
              onClick={() => loadData(query)}
              loading={loading}
            >
              刷新
            </Button>
            <Button type="primary" icon={<PlusOutlined />} onClick={openCreateDrawer}>
              新建数据中心
            </Button>
          </Space>
        </Flex>

        <Table
          rowKey="id"
          loading={loading}
          columns={columns}
          dataSource={rows}
          locale={{ emptyText: <Empty description="暂无数据中心" /> }}
          pagination={{
            current: pageInfo.page,
            pageSize: pageInfo.per_page,
            total: pageInfo.total,
            showSizeChanger: true,
            onChange: (page, per_page) => setQuery({ ...query, page, per_page })
          }}
        />
      </section>

      <Drawer
        title={editingRecord ? '编辑数据中心' : '新建数据中心'}
        width={420}
        open={drawerOpen}
        onClose={() => setDrawerOpen(false)}
        extra={
          <Space>
            <Button onClick={() => setDrawerOpen(false)}>取消</Button>
            <Button type="primary" loading={saving} onClick={handleSubmit}>
              保存
            </Button>
          </Space>
        }
      >
        <Form form={form} layout="vertical">
          <Form.Item
            name="name"
            label="名称"
            rules={[{ required: true, message: '请输入数据中心名称' }]}
          >
            <Input maxLength={64} placeholder="例如：华东生产中心" />
          </Form.Item>
          <Form.Item name="address" label="地址">
            <Input maxLength={255} placeholder="例如：上海市浦东新区" />
          </Form.Item>
          <Form.Item name="description" label="描述">
            <Input.TextArea
              rows={4}
              maxLength={255}
              showCount
              placeholder="补充用途、覆盖范围或运维说明"
            />
          </Form.Item>
        </Form>
      </Drawer>
    </main>
  );
}
