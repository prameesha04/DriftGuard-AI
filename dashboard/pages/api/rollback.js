import { proxyBackendRequest } from '../../lib/backend.js';

export default async function handler(req, res) {
  if (req.method !== 'POST') {
    return res.status(405).json({ detail: 'Method Not Allowed' });
  }

  const { id } = req.query;
  if (typeof id !== 'string' || !id) {
    return res.status(400).json({ detail: 'Model ID is required' });
  }

  return proxyBackendRequest(req, res, {
    path: `/models/${encodeURIComponent(id)}/rollback`,
    method: 'POST',
    body: req.body
  });
}
