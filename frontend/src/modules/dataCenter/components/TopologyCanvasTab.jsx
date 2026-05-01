import { useCallback, useEffect, useState } from 'react';
import { App as AntdApp, Button, Select, Space } from 'antd';
import { LinkOutlined, PlusOutlined, ReloadOutlined } from '@ant-design/icons';
import FreeTopologyCanvas from './FreeTopologyCanvas';
import { dataCenterApi } from '../../../api/dataCenter';

const CANVAS_POSITION_KEY = 'data-center-topology-node-positions';
const CANVAS_VISIBLE_KEY = 'data-center-topology-visible-node-ids';

function readJsonStorage(key, fallback) {
  try {
    const raw = localStorage.getItem(key);
    return raw ? JSON.parse(raw) : fallback;
  } catch {
    return fallback;
  }
}

export default function TopologyCanvasTab({ centerOptions, onEditRelation, onRelationCreated }) {
  const { message } = AntdApp.useApp();
  const [graphData, setGraphData] = useState({ nodes: [], edges: [] });
  const [visibleNodeIds, setVisibleNodeIds] = useState(() =>
    readJsonStorage(CANVAS_VISIBLE_KEY, [])
  );
  const [nodePositions, setNodePositions] = useState(() =>
    readJsonStorage(CANVAS_POSITION_KEY, {})
  );
  const [pendingCenterId, setPendingCenterId] = useState(null);
  const [connectMode, setConnectMode] = useState(false);
  const [selectedSourceId, setSelectedSourceId] = useState(null);
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);

  const visibleNodeIdSet = new Set(visibleNodeIds);
  const canvasNodes = graphData.nodes.filter((node) => visibleNodeIdSet.has(node.id));
  const canvasEdges = graphData.edges.filter(
    (edge) => visibleNodeIdSet.has(edge.source) && visibleNodeIdSet.has(edge.target)
  );
  const availableCenterOptions = centerOptions.filter(
    (option) => !visibleNodeIdSet.has(option.value)
  );

  useEffect(() => {
    localStorage.setItem(CANVAS_VISIBLE_KEY, JSON.stringify(visibleNodeIds));
  }, [visibleNodeIds]);

  useEffect(() => {
    localStorage.setItem(CANVAS_POSITION_KEY, JSON.stringify(nodePositions));
  }, [nodePositions]);

  const loadTopologyGraph = useCallback(async () => {
    setLoading(true);
    try {
      const result = await dataCenterApi.getTopologyGraph();
      const nextGraphData = result || { nodes: [], edges: [] };
      setGraphData(nextGraphData);
      setVisibleNodeIds((currentIds) => {
        const nextIds = new Set(currentIds);
        nextGraphData.edges.forEach((edge) => {
          nextIds.add(edge.source);
          nextIds.add(edge.target);
        });
        return Array.from(nextIds);
      });
    } catch (error) {
      message.error(error.message);
    } finally {
      setLoading(false);
    }
  }, [message]);

  useEffect(() => {
    loadTopologyGraph();
  }, []);

  function addNodeToCanvas() {
    if (!pendingCenterId) {
      message.warning('请选择要新增到画布的数据中心');
      return;
    }
    const nextIndex = visibleNodeIds.length;
    setVisibleNodeIds((ids) =>
      ids.includes(pendingCenterId) ? ids : [...ids, pendingCenterId]
    );
    setNodePositions((positions) => ({
      ...positions,
      [pendingCenterId]: positions[pendingCenterId] || {
        x: 80 + (nextIndex % 4) * 210,
        y: 80 + Math.floor(nextIndex / 4) * 130
      }
    }));
    setPendingCenterId(null);
  }

  const handleNodeMove = useCallback((nodeId, position) => {
    setNodePositions((positions) => ({
      ...positions,
      [nodeId]: position
    }));
  }, []);

  async function createRelationFromCanvas(sourceId, targetId) {
    setSaving(true);
    try {
      await dataCenterApi.createTopologyRelation({
        sourceCenterId: sourceId,
        targetCenterId: targetId
      });
      message.success('关系已创建');
      setSelectedSourceId(null);
      onRelationCreated?.();
      await loadTopologyGraph();
    } catch (error) {
      message.error(error.message);
    } finally {
      setSaving(false);
    }
  }

  function handleNodeClick(node) {
    if (connectMode) {
      if (!selectedSourceId) {
        setSelectedSourceId(node.id);
        message.info(`已选择源端：${node.name}`);
        return;
      }
      if (selectedSourceId === node.id) {
        setSelectedSourceId(null);
        message.info('已取消源端选择');
        return;
      }
      createRelationFromCanvas(selectedSourceId, node.id);
      return;
    }
    message.info(`数据中心：${node.name}`);
  }

  function handleEdgeClick(edge) {
    onEditRelation?.(edge);
  }

  return (
    <div style={{ flex: 1, height: '100%', minHeight: 0, padding: 16, overflow: 'hidden', display: 'flex', flexDirection: 'column' }}>
      <div style={{ marginBottom: 12 }}>
        <Space>
          <Select
            style={{ width: 220 }}
            value={pendingCenterId}
            options={availableCenterOptions}
            placeholder="选择数据中心"
            onChange={setPendingCenterId}
            showSearch
            filterOption={(input, option) =>
              option.label.toLowerCase().includes(input.toLowerCase())
            }
          />
          <Button icon={<PlusOutlined />} onClick={addNodeToCanvas}>
            新增数据中心
          </Button>
          <Button
            type={connectMode ? 'primary' : 'default'}
            icon={<LinkOutlined />}
            loading={saving}
            onClick={() => {
              setConnectMode((enabled) => !enabled);
              setSelectedSourceId(null);
            }}
          >
            连线
          </Button>
          <Button icon={<ReloadOutlined />} onClick={loadTopologyGraph} loading={loading}>
            刷新
          </Button>
        </Space>
      </div>
      <div style={{ flex: 1, minHeight: 0 }}>
        <FreeTopologyCanvas
          nodes={canvasNodes}
          edges={canvasEdges}
          positions={nodePositions}
          selectedSourceId={selectedSourceId}
          connectMode={connectMode}
          loading={loading}
          onNodeMove={handleNodeMove}
          onNodeClick={handleNodeClick}
          onEdgeClick={handleEdgeClick}
        />
      </div>
    </div>
  );
}
