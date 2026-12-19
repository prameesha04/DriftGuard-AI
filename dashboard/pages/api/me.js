import { proxyBackendRequest } from '../../lib/backend.js';

export default async function handler(req, res) {
  if (req.method !== 'GET') {
    return res.status(405).json({ detail: 'Method Not Allowed' });
  }

  return proxyBackendRequest(req, res, { path: '/users/me' });
}
