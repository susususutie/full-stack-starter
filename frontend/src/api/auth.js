import request from './request';

export function login(data) {
  return request.post('/auth/login', data);
}

export function register(data) {
  return request.post('/auth/register', data);
}

export function refreshToken(refreshToken) {
  return request.post('/auth/refresh', { refresh_token: refreshToken });
}

export function changePassword(data) {
  return request.post('/auth/change-password', data);
}
