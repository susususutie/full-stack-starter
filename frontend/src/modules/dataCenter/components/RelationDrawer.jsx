import { App as AntdApp, Button, Drawer, Form, Input, Select, Space } from 'antd';
import { useEffect, useState } from 'react';
import { dataCenterApi } from '../../../api/dataCenter';

export default function RelationDrawer({ open, editingRelation, onClose, onSuccess }) {
  const [form] = Form.useForm();
  const [centerOptions, setCenterOptions] = useState([]);
  const [saving, setSaving] = useState(false);
  const { message } = AntdApp.useApp();

  useEffect(() => {
    if (open) {
      loadCenterOptions();
      if (editingRelation) {
        form.setFieldsValue({
          sourceCenterId: editingRelation.sourceCenterId,
          targetCenterId: editingRelation.targetCenterId,
          description: editingRelation.description
        });
      } else {
        form.resetFields();
      }
    }
  }, [open, editingRelation]);

  async function loadCenterOptions() {
    try {
      const result = await dataCenterApi.list({ page: 1, perPage: 100 });
      setCenterOptions(
        (result.items || []).map((item) => ({
          value: item.id,
          label: item.name
        }))
      );
    } catch (error) {
      console.error('加载数据中心选项失败', error);
    }
  }

  async function handleSubmit() {
    const values = await form.validateFields();
    setSaving(true);
    try {
      if (editingRelation) {
        await dataCenterApi.updateTopologyRelation(editingRelation.id, {
          description: values.description
        });
        message.success('关系已更新');
      }
      onSuccess?.();
      onClose();
    } catch (error) {
      message.error(error.message);
    } finally {
      setSaving(false);
    }
  }

  return (
    <Drawer
      title="编辑拓扑关系"
      width={420}
      open={open}
      onClose={onClose}
      extra={
        <Space>
          <Button onClick={onClose}>取消</Button>
          <Button type="primary" loading={saving} onClick={handleSubmit}>
            保存
          </Button>
        </Space>
      }
    >
      <Form form={form} layout="vertical">
        <Form.Item
          name="sourceCenterId"
          label="源端数据中心"
          rules={[{ required: true, message: '请选择源端数据中心' }]}
        >
          <Select options={centerOptions} placeholder="请选择源端数据中心" disabled showSearch />
        </Form.Item>

        <Form.Item
          name="targetCenterId"
          label="目标端数据中心"
          rules={[{ required: true, message: '请选择目标端数据中心' }]}
        >
          <Select options={centerOptions} placeholder="请选择目标端数据中心" disabled showSearch />
        </Form.Item>

        <Form.Item name="description" label="关系描述">
          <Input.TextArea
            rows={3}
            maxLength={255}
            showCount
            placeholder="描述此备份关系的用途或说明"
          />
        </Form.Item>
      </Form>
    </Drawer>
  );
}
