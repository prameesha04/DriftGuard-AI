import { proxyBackendRequest } from '../../lib/backend.js';

export default async function handler(req, res) {
  const { id } = req.query;

  if (req.method !== 'GET') {
    return res.status(405).json({ detail: 'Method Not Allowed' });
  }

  if (!id) {
    return res.status(400).json({ detail: 'Model ID query parameter is required' });
  }

  return proxyBackendRequest(req, res, {
    path: `/models/${encodeURIComponent(id)}`
  });
}
