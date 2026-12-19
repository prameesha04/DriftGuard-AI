export async function proxyBackendRequest(req, res, { path, method = req.method, body }) {
  const backendUrl = (
    process.env.DRIFTGUARD_API_URL
    || process.env.NEXT_PUBLIC_API_URL
    || 'http://127.0.0.1:8000'
  ).replace(/\/+$/, '');
  const headers = {};
  const requestApiKey = req.headers['x-api-key'];
  const apiKey = Array.isArray(requestApiKey) ? requestApiKey[0] : requestApiKey;

  if (apiKey) {
    headers['X-API-Key'] = apiKey;
  }
  if (body !== undefined) {
    headers['Content-Type'] = 'application/json';
  }

  try {
    const response = await fetch(`${backendUrl}${path}`, {
      method,
      headers,
      ...(body !== undefined ? { body: JSON.stringify(body) } : {})
    });
    const text = await response.text();
    res.status(response.status);

    if (!text) {
      return res.end();
    }

    try {
      return res.json(JSON.parse(text));
    } catch (_) {
      return res.send(text);
    }
  } catch (error) {
    console.error(`DriftGuard backend proxy failed (${method} ${path}):`, error);
    return res.status(500).json({ detail: 'Cannot connect to DriftGuard API' });
  }
}
