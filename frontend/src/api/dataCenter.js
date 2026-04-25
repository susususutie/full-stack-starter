import request from './request';

export const dataCenterApi = {
  list: (params) => request.get('/data_center', params),
  create: (data) => request.post('/data_center', data),
  update: (id, data) => request.put(`/data_center/${id}`, data),
  delete: (id) => request.delete(`/data_center/${id}`),
  getRegions: () => request.get('/data_center/regions'),
  getDeleteInfo: (id) => request.get(`/data_center/${id}/delete_info`),
};
