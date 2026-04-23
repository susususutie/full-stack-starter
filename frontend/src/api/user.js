const SUCCESS_CODE = 100000;

async function request(path, options = {}) {
  const response = await fetch(path, {
    headers: {
      'Content-Type': 'application/json',
      ...(options.headers || {}),
    },
    ...options,
  });

  const payload = await response.json().catch(() => ({}));
  if (!response.ok || payload.code !== SUCCESS_CODE) {
    throw new Error(payload.message || `请求失败: ${response.status}`);
  }
  return payload.result;
}

function getAuthHeaders() {
  const token = localStorage.getItem('auth_access_token');
  if (!token) return {};
  return {
    Authorization: `Bearer ${token}`,
  };
}

export function getUsers(params) {
  const search = new URLSearchParams();
  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== '') {
      search.set(key, value);
    }
  });
  return request(`/user?${search.toString()}`, {
    headers: getAuthHeaders(),
  });
}

export function createUser(data) {
  return request('/user', {
    method: 'POST',
    body: JSON.stringify(data),
    headers: getAuthHeaders(),
  });
}

export function updateUser(id, data) {
  return request(`/user/${id}`, {
    method: 'PUT',
    body: JSON.stringify(data),
    headers: getAuthHeaders(),
  });
}

export function deleteUser(id) {
  return request(`/user/${id}`, {
    method: 'DELETE',
    headers: getAuthHeaders(),
  });
}