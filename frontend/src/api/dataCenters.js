const SUCCESS_CODE = 100000;

async function request(path, options = {}) {
  const token = localStorage.getItem('auth_access_token');
  const headers = {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...(options.headers || {})
  };

  const response = await fetch(path, {
    headers,
    ...options
  });

  const payload = await response.json().catch(() => ({}));
  if (!response.ok || payload.code !== SUCCESS_CODE) {
    throw new Error(payload.message || `请求失败：${response.status}`);
  }
  return payload.result;
}

export function getDataCenters(params) {
  const search = new URLSearchParams();
  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== '') {
      search.set(key, value);
    }
  });
  return request(`/data_center?${search.toString()}`);
}

export function createDataCenter(data) {
  return request('/data_center', {
    method: 'POST',
    body: JSON.stringify(data)
  });
}

export function getRegionOptions() {
  return request('/data_center/regions');
}

export function updateDataCenter(id, data) {
  return request(`/data_center/${id}`, {
    method: 'PUT',
    body: JSON.stringify(data)
  });
}

export function getDeleteInfo(id) {
  return request(`/data_center/${id}/delete_info`);
}

export function deleteDataCenter(id) {
  return request(`/data_center/${id}`, {
    method: 'DELETE'
  });
}
