async function request(path, { method = 'GET', body } = {}) {
  const headers = {};
  const apiKey = typeof window !== 'undefined'
    ? window.localStorage.getItem('dg_api_key')
    : null;

  if (apiKey) {
    headers['X-API-Key'] = apiKey;
  }
  if (body !== undefined) {
    headers['Content-Type'] = 'application/json';
  }

  const response = await fetch(path, {
    method,
    headers,
    ...(body !== undefined ? { body: JSON.stringify(body) } : {})
  });
  const text = await response.text();
  let data = null;

  if (text) {
    try {
      data = JSON.parse(text);
    } catch (_) {
      data = text;
    }
  }

  if (!response.ok) {
    const message = data && typeof data === 'object'
      ? data.detail || data.message
      : data;
    throw new Error(message || `DriftGuard API request failed (${response.status})`);
  }

  return data;
}

function modelQuery(path, modelId) {
  return `${path}?id=${encodeURIComponent(modelId)}`;
}

export function getModels() {
  return request('/api/models');
}

export function getModel(modelId) {
  return request(modelQuery('/api/model', modelId));
}

export function getDrift(modelId) {
  return request(modelQuery('/api/drift', modelId));
}

export function getRetrainingHistory(modelId) {
  return request(modelQuery('/api/history', modelId));
}

export function getAuditLog(modelId) {
  return request(modelQuery('/api/audit', modelId));
}

export function getModelVersions(modelId) {
  return request(modelQuery('/api/versions', modelId));
}

export function getMe() {
  return request('/api/me');
}

export function registerUser(email, name) {
  return request('/api/register', {
    method: 'POST',
    body: { email, name }
  });
}

export function rotateApiKey() {
  return request('/api/rotate-key', { method: 'POST' });
}

export function updateWebhookUrl(modelId, webhookUrl) {
  return request(modelQuery('/api/webhook', modelId), {
    method: 'PUT',
    body: { webhook_url: webhookUrl }
  });
}

export function rollbackModel(modelId, targetVersion) {
  return request(modelQuery('/api/rollback', modelId), {
    method: 'POST',
    body: { target_version: targetVersion }
  });
}
