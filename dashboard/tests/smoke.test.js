const http = require('http');

// Simple Next.js API endpoint smoke tests running directly against isolated file logic
const assert = (condition, message) => {
  if (!condition) {
    console.error(`❌ FAIL: ${message}`);
    process.exit(1);
  } else {
    console.log(`✅ PASS: ${message}`);
  }
};

// Mock Next.js request/response handlers to test the page handlers directly
const mockReq = (method, headers = {}, body = {}, query = {}) => ({
  method,
  headers,
  body,
  query,
});

const mockRes = () => {
  const res = {
    statusCode: 200,
    headers: {},
    body: null,
    status: function (code) {
      this.statusCode = code;
      return this;
    },
    json: function (obj) {
      this.body = obj;
      return this;
    },
    send: function (str) {
      this.body = str;
      return this;
    },
    setHeader: function (name, value) {
      this.headers[name] = value;
      return this;
    }
  };
  return res;
};

async function testHealthProxy() {
  const handler = require('../pages/api/health.js').default;
  const req = mockReq('GET');
  const res = mockRes();
  
  handler(req, res);
  assert(res.statusCode === 200, 'Health proxy endpoint returns status 200');
  assert(res.body.status === 'healthy', 'Health proxy endpoint reports healthy');
}

async function testModelsProxyMethodNotAllowed() {
  const handler = require('../pages/api/models.js').default;
  const req = mockReq('POST');
  const res = mockRes();
  
  await handler(req, res);
  assert(res.statusCode === 405, 'Models proxy rejects non-GET requests with 405 Method Not Allowed');
  assert(res.body.detail === 'Method Not Allowed', 'Models proxy method details');
}

async function testModelsProxyConnectionFailure() {
  // Test connection error state (when no backend is running)
  process.env.DRIFTGUARD_API_URL = 'http://localhost:9999'; // Invalid port
  const handler = require('../pages/api/models.js').default;
  const req = mockReq('GET', { 'x-api-key': 'test-key' });
  const res = mockRes();
  
  await handler(req, res);
  assert(res.statusCode === 500, 'Models proxy returns 500 when backend is unreachable');
  assert(res.body.detail === 'Cannot connect to DriftGuard API', 'Unreachable backend error details match');
}

async function testModelProxyRoutesValidateRequests() {
  const versionsHandler = require('../pages/api/versions.js').default;
  const versionsRes = mockRes();
  await versionsHandler(mockReq('GET'), versionsRes);
  assert(versionsRes.statusCode === 400, 'Versions proxy requires a model ID');

  const webhookHandler = require('../pages/api/webhook.js').default;
  const webhookRes = mockRes();
  await webhookHandler(mockReq('PUT'), webhookRes);
  assert(webhookRes.statusCode === 400, 'Webhook proxy requires a model ID');

  const rotateKeyHandler = require('../pages/api/rotate-key.js').default;
  const rotateKeyRes = mockRes();
  await rotateKeyHandler(mockReq('GET'), rotateKeyRes);
  assert(rotateKeyRes.statusCode === 405, 'Rotate-key proxy only accepts POST');

  const rollbackHandler = require('../pages/api/rollback.js').default;
  const rollbackRes = mockRes();
  await rollbackHandler(mockReq('GET'), rollbackRes);
  assert(rollbackRes.statusCode === 405, 'Rollback proxy only accepts POST');
}

async function testVersionsProxyForwardsAuthAndModelId() {
  const previousBackendUrl = process.env.DRIFTGUARD_API_URL;
  const originalFetch = global.fetch;
  let capturedUrl;
  let capturedHeaders;

  process.env.DRIFTGUARD_API_URL = 'http://127.0.0.1:8000';
  global.fetch = async (url, options) => {
    capturedUrl = url;
    capturedHeaders = options.headers;
    return {
      status: 200,
      text: async () => '[]'
    };
  };

  try {
    const handler = require('../pages/api/versions.js').default;
    const res = mockRes();
    await handler(mockReq('GET', { 'x-api-key': 'test-api-key' }, {}, { id: 'model one' }), res);

    assert(capturedUrl === 'http://127.0.0.1:8000/models/model%20one/versions', 'Versions proxy encodes model ID and targets FastAPI');
    assert(capturedHeaders['X-API-Key'] === 'test-api-key', 'Versions proxy forwards the authenticated API key');
    assert(Array.isArray(res.body) && res.body.length === 0, 'Versions proxy returns the backend response');
  } finally {
    global.fetch = originalFetch;
    if (previousBackendUrl === undefined) {
      delete process.env.DRIFTGUARD_API_URL;
    } else {
      process.env.DRIFTGUARD_API_URL = previousBackendUrl;
    }
  }
}

async function run() {
  console.log('Starting Dashboard API proxy routes smoke tests...');
  try {
    await testHealthProxy();
    await testModelsProxyMethodNotAllowed();
    await testModelsProxyConnectionFailure();
    await testModelProxyRoutesValidateRequests();
    await testVersionsProxyForwardsAuthAndModelId();
    console.log('All smoke tests completed successfully.');
  } catch (err) {
    console.error('Smoke tests crashed:', err);
    process.exit(1);
  }
}

run();
