const SUCCESS_CODE = 100000;

const BASE_URL = '/api';

async function request(path, options = {}) {
  const token = localStorage.getItem('auth_access_token');
  const headers = {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...(options.headers || {})
  };

  const response = await fetch(`${BASE_URL}${path}`, {
    headers,
    ...options
  });

  const payload = await response.json().catch(() => ({}));
  if (!response.ok || payload.code !== SUCCESS_CODE) {
    throw new Error(payload.message || `请求失败：${response.status}`);
  }
  return payload.result;
}

function buildQueryString(params) {
  if (!params) return '';
  const search = new URLSearchParams();
  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== '') {
      search.set(key, value);
    }
  });
  const str = search.toString();
  return str ? `?${str}` : '';
}

const http = {
  async get(path, params) {
    return request(`${path}${buildQueryString(params)}`);
  },

  async post(path, data) {
    return request(path, {
      method: 'POST',
      body: JSON.stringify(data)
    });
  },

  async put(path, data) {
    return request(path, {
      method: 'PUT',
      body: JSON.stringify(data)
    });
  },

  async delete(path) {
    return request(path, {
      method: 'DELETE'
    });
  },

  async patch(path, data) {
    return request(path, {
      method: 'PATCH',
      body: JSON.stringify(data)
    });
  }
};

export default http;
