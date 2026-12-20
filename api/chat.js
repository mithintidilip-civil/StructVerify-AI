/**
 * Vercel Serverless Secure API Proxy for StructVerify AI (/api/chat).
 * Keeps GROQ_API_KEY strictly in encrypted server environment variables.
 */

const ALLOWED_MODELS = new Set([
  'qwen-2.5-32b',
  'llama-3.3-70b-versatile',
  'llama-3.1-8b-instant',
  'mixtral-8x7b-32768',
  'qwen/qwen3.8-27b',
]);

export default async function handler(req, res) {
  res.setHeader('X-Content-Type-Options', 'nosniff');
  res.setHeader('Cache-Control', 'no-store');

  if (req.method !== 'POST') {
    return res.status(405).json({ error: 'Method not allowed' });
  }

  // Optional strict origin check when ALLOWED_ORIGIN is configured in Vercel
  const allowedOrigin = process.env.ALLOWED_ORIGIN;
  const reqOrigin = req.headers.origin;
  if (allowedOrigin && reqOrigin && reqOrigin !== allowedOrigin) {
    return res.status(403).json({ error: 'Origin not permitted' });
  }

  const apiKey = process.env.GROQ_API_KEY || process.env.OPENAI_API_KEY;
  if (!apiKey) {
    return res.status(503).json({ error: 'Server API key not configured' });
  }

  const body = req.body || {};
  const model = ALLOWED_MODELS.has(body.model) ? body.model : 'llama-3.3-70b-versatile';
  const rawMessages = Array.isArray(body.messages) ? body.messages.slice(-8) : [];

  const messages = rawMessages
    .filter((m) => m && ['system', 'user', 'assistant'].includes(m.role) && typeof m.content === 'string')
    .map((m) => ({ role: m.role, content: m.content.slice(0, 4000) }));

  if (messages.length === 0) {
    return res.status(400).json({ error: 'No valid messages provided' });
  }

  try {
    const upstream = await fetch('https://api.groq.com/openai/v1/chat/completions', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${apiKey}`,
      },
      body: JSON.stringify({
        model,
        messages,
        temperature: 0.2,
        max_tokens: 800,
      }),
    });

    if (!upstream.ok) {
      return res.status(502).json({ error: `Upstream AI service error (${upstream.status})` });
    }

    const data = await upstream.json();
    return res.status(200).json({
      choices: data.choices || [],
      model: data.model || model,
    });
  } catch {
    return res.status(502).json({ error: 'Upstream AI service unavailable' });
  }
}

