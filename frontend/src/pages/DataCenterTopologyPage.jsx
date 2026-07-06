import { useCallback, useEffect, useState } from 'react';
import { Card, Tabs } from 'antd';
import Layout from '../components/Layout';
import TopologyCanvasTab from '../modules/dataCenter/components/TopologyCanvasTab';
import TopologyRelationTab from '../modules/dataCenter/components/TopologyRelationTab';
import RelationDrawer from '../modules/dataCenter/components/RelationDrawer';
import useCenterOptions from '../hooks/useCenterOptions';

export default function DataCenterTopologyPage() {
  const [activeTab, setActiveTab] = useState('topology');
  const [centerOptions, loadCenterOptions] = useCenterOptions();
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [editingRelation, setEditingRelation] = useState(null);
  const [canvasRefreshKey, setCanvasRefreshKey] = useState(0);
  const [relationRefreshKey, setRelationRefreshKey] = useState(0);

  useEffect(() => {
    loadCenterOptions();
  }, [loadCenterOptions]);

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
    setRelationRefreshKey((k) => k + 1);
  }, []);

  const handleRelationDeleted = useCallback(() => {
    setCanvasRefreshKey((k) => k + 1);
  }, []);

  const handleDrawerClose = useCallback(() => {
    setDrawerOpen(false);
    setEditingRelation(null);
  }, []);

  const handleDrawerSuccess = useCallback(() => {
    setCanvasRefreshKey((k) => k + 1);
    setRelationRefreshKey((k) => k + 1);
    setActiveTab('relations');
  }, []);

  const tabItems = [
    {
      key: 'topology',
      label: '拓扑编排',
      children: (
        <TopologyCanvasTab
          key={canvasRefreshKey}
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
          key={relationRefreshKey}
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
