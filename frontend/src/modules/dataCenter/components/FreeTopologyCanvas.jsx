import { useMemo, useRef } from 'react';
import { Empty } from 'antd';

const NODE_WIDTH = 172;
const NODE_HEIGHT = 70;

export const TOPOLOGY_NODE_WIDTH = NODE_WIDTH;
export const TOPOLOGY_NODE_HEIGHT = NODE_HEIGHT;

export default function FreeTopologyCanvas({
  nodes,
  edges,
  positions,
  selectedSourceId,
  connectMode,
  loading,
  onNodeMove,
  onNodeClick,
  onEdgeClick
}) {
  const canvasRef = useRef(null);
  const dragRef = useRef(null);

  const positionedNodes = useMemo(
    () =>
      nodes.map((node) => ({
        ...node,
        x: positions[node.id]?.x ?? 80,
        y: positions[node.id]?.y ?? 80,
        width: NODE_WIDTH,
        height: NODE_HEIGHT
      })),
    [nodes, positions]
  );

  const positionedEdges = useMemo(
    () =>
      edges
        .map((edge) => {
          const sourceNode = positionedNodes.find((node) => node.id === edge.source);
          const targetNode = positionedNodes.find((node) => node.id === edge.target);
          if (!sourceNode || !targetNode) return null;

          const sx = sourceNode.x + sourceNode.width / 2;
          const sy = sourceNode.y + sourceNode.height / 2;
          const tx = targetNode.x + targetNode.width / 2;
          const ty = targetNode.y + targetNode.height / 2;
          const dx = Math.max(Math.abs(tx - sx) * 0.35, 90);

          return {
            ...edge,
            sx,
            sy,
            tx,
            ty,
            c1x: sx + dx,
            c2x: tx - dx
          };
        })
        .filter(Boolean),
    [edges, positionedNodes]
  );

  function getCanvasPoint(event) {
    const rect = canvasRef.current.getBoundingClientRect();
    return {
      x: event.clientX - rect.left,
      y: event.clientY - rect.top
    };
  }

  function handlePointerDown(event, node) {
    event.preventDefault();
    event.currentTarget.setPointerCapture(event.pointerId);
    const point = getCanvasPoint(event);
    dragRef.current = {
      nodeId: node.id,
      moved: false,
      startX: point.x,
      startY: point.y,
      offsetX: point.x - node.x,
      offsetY: point.y - node.y
    };
  }

  function handlePointerMove(event) {
    const drag = dragRef.current;
    if (!drag) return;

    const point = getCanvasPoint(event);
    const rect = canvasRef.current.getBoundingClientRect();
    const maxX = Math.max(16, rect.width - NODE_WIDTH - 16);
    const maxY = Math.max(16, rect.height - NODE_HEIGHT - 16);
    const nextX = Math.min(maxX, Math.max(16, point.x - drag.offsetX));
    const nextY = Math.min(maxY, Math.max(16, point.y - drag.offsetY));
    if (Math.abs(point.x - drag.startX) > 2 || Math.abs(point.y - drag.startY) > 2) {
      drag.moved = true;
    }
    if (!drag.moved) return;

    onNodeMove(drag.nodeId, { x: nextX, y: nextY });
  }

  function handlePointerUp(event, node) {
    const drag = dragRef.current;
    dragRef.current = null;
    if (!drag?.moved) {
      onNodeClick(node);
    }
  }

  return (
    <div
      ref={canvasRef}
      style={{
        width: '100%',
        height: '100%',
        position: 'relative',
        overflow: 'hidden',
        background:
          'linear-gradient(#eef3f8 1px, transparent 1px), linear-gradient(90deg, #eef3f8 1px, transparent 1px), #f8fafc',
        backgroundSize: '24px 24px'
      }}
    >
      <svg width="100%" height="100%" style={{ display: 'block' }}>
        <defs>
          <marker
            id="topology-arrow"
            viewBox="0 0 10 10"
            refX="10"
            refY="5"
            markerWidth="6"
            markerHeight="6"
            orient="auto-start-reverse"
          >
            <path d="M 0 0 L 10 5 L 0 10 z" fill="#596579" />
          </marker>
        </defs>

        {positionedEdges.map((edge) => (
          <g
            key={edge.id}
            onClick={() => onEdgeClick?.(edge)}
            style={{ cursor: 'pointer' }}
          >
            <path
              d={`M ${edge.sx} ${edge.sy} C ${edge.c1x} ${edge.sy}, ${edge.c2x} ${edge.ty}, ${edge.tx} ${edge.ty}`}
              stroke="transparent"
              strokeWidth="20"
              fill="none"
            />
            <path
              d={`M ${edge.sx} ${edge.sy} C ${edge.c1x} ${edge.sy}, ${edge.c2x} ${edge.ty}, ${edge.tx} ${edge.ty}`}
              stroke="#596579"
              strokeWidth="2"
              strokeDasharray="6,4"
              fill="none"
              markerEnd="url(#topology-arrow)"
            />
            {edge.description && (
              <text
                x={(edge.sx + edge.tx) / 2}
                y={(edge.sy + edge.ty) / 2 - 12}
                textAnchor="middle"
                fill="#595959"
                fontSize="12"
              >
                {edge.description}
              </text>
            )}
          </g>
        ))}

        {positionedNodes.map((node) => {
          const isSelected = selectedSourceId === node.id;
          return (
          <g
            key={node.id}
            transform={`translate(${node.x}, ${node.y})`}
            onPointerDown={(event) => handlePointerDown(event, node)}
            onPointerMove={handlePointerMove}
            onPointerUp={(event) => handlePointerUp(event, node)}
            style={{ cursor: connectMode ? 'crosshair' : 'grab' }}
          >
            <rect
              width={node.width}
              height={node.height}
              rx="8"
              fill="#ffffff"
              stroke={isSelected ? '#fa8c16' : node.color || '#1677ff'}
              strokeWidth={isSelected ? 3 : 2}
              filter="drop-shadow(0 10px 18px rgba(31, 41, 55, 0.12))"
            />
            <rect
              width="8"
              height={node.height}
              rx="4"
              fill={node.color || '#1677ff'}
            />
            <text
              x="22"
              y="30"
              fill="#1f2937"
              fontSize="14"
              fontWeight="600"
            >
              {node.name.length > 10 ? node.name.slice(0, 10) + '...' : node.name}
            </text>
            {node.address && (
              <text
                x="22"
                y="52"
                fill="#6b7280"
                fontSize="11"
              >
                {node.address.length > 14 ? node.address.slice(0, 14) + '...' : node.address}
              </text>
            )}
          </g>
          );
        })}
      </svg>

      {!nodes.length && !loading && (
        <div
          style={{
            position: 'absolute',
            inset: 0,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            pointerEvents: 'none'
          }}
        >
          <Empty description="请选择数据中心并新增到画布" />
        </div>
      )}

      {loading && (
        <div style={{
          position: 'absolute',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          background: 'rgba(255,255,255,0.8)'
        }}>
          加载中...
        </div>
      )}
    </div>
  );
}