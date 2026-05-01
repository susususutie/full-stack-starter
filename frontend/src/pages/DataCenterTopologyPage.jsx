import { useCallback, useEffect, useState } from 'react';
import { Card, Tabs } from 'antd';
import Layout from '../components/Layout';
import TopologyCanvasTab from '../modules/dataCenter/components/TopologyCanvasTab';
import TopologyRelationTab from '../modules/dataCenter/components/TopologyRelationTab';
import RelationDrawer from '../modules/dataCenter/components/RelationDrawer';
import { dataCenterApi } from '../api/dataCenter';

export default function DataCenterTopologyPage() {
  const [activeTab, setActiveTab] = useState('topology');
  const [centerOptions, setCenterOptions] = useState([]);
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [editingRelation, setEditingRelation] = useState(null);

  useEffect(() => {
    loadCenterOptions();
  }, []);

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

  const handleEditRelation = useCallback((edge) => {
    const relation = { id: edge.id };
    setEditingRelation(relation);
    setDrawerOpen(true);
  }, []);

  const handleEditFromTable = useCallback((relation) => {
    setEditingRelation(relation);
    setDrawerOpen(true);
  }, []);

  const handleRelationCreated = useCallback(() => {
    // 拓扑画布创建关系后刷新关系列表
  }, []);

  const handleRelationDeleted = useCallback(() => {
    // 关系删除后刷新画布
  }, []);

  const handleDrawerClose = useCallback(() => {
    setDrawerOpen(false);
    setEditingRelation(null);
  }, []);

  const handleDrawerSuccess = useCallback(() => {
    setActiveTab('relations');
  }, []);

  const tabItems = [
    {
      key: 'topology',
      label: '拓扑编排',
      children: (
        <TopologyCanvasTab
          centerOptions={centerOptions}
          onEditRelation={handleEditRelation}
          onRelationCreated={handleRelationCreated}
        />
      )
    },
    {
      key: 'relations',
      label: '拓扑关系列表',
      children: (
        <TopologyRelationTab
          centerOptions={centerOptions}
          onEdit={handleEditFromTable}
          onDeleted={handleRelationDeleted}
        />
      )
    }
  ];

  return (
    <Layout
      activeMenu="data-center-topology"
      contentStyle={{
        display: 'flex',
        flexDirection: 'column',
        overflow: 'hidden'
      }}
    >
      <Card
        style={{ flex: 1, minHeight: 0, display: 'flex', flexDirection: 'column' }}
        styles={{
          body: {
            flex: 1,
            padding: 0,
            display: 'flex',
            flexDirection: 'column',
            minHeight: 0,
            overflow: 'hidden'
          }
        }}
      >
        <Tabs
          className="topology-page-tabs"
          activeKey={activeTab}
          onChange={setActiveTab}
          tabBarStyle={{ marginBottom: 0, paddingLeft: 16 }}
          items={tabItems}
        />
      </Card>
      <RelationDrawer
        open={drawerOpen}
        editingRelation={editingRelation}
        onClose={handleDrawerClose}
        onSuccess={handleDrawerSuccess}
      />
    </Layout>
  );
}
