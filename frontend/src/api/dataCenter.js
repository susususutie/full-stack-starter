import request from './request';

export const dataCenterApi = {
  list: (params) => request.get('/data_center', params),
  create: (data) => request.post('/data_center', data),
  update: (id, data) => request.put(`/data_center/${id}`, data),
  delete: (id) => request.delete(`/data_center/${id}`),
  getRegions: () => request.get('/data_center/regions'),
  getDeleteInfo: (id) => request.get(`/data_center/${id}/delete_info`),
  // 拓扑相关
  getTopologyGraph: () => request.get('/data_center/topology'),
  getTopologyRelations: () => request.get('/data_center/topology/relations'),
  createTopologyRelation: (data) => request.post('/data_center/topology/relations', data),
  updateTopologyRelation: (id, data) => request.put(`/data_center/topology/relations/${id}`, data),
  deleteTopologyRelation: (id) => request.delete(`/data_center/topology/relations/${id}`),
};
