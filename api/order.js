// Vercel serverless function: relays a checkout order to the shop's Telegram chat.
// The bot token never reaches the browser. Set in Vercel → Settings → Environment Variables:
//   TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
module.exports = async (req, res) => {
  if (req.method !== 'POST') {
    res.setHeader('Allow', 'POST');
    return res.status(405).json({ ok: false });
  }
  const { TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID } = process.env;
  if (!TELEGRAM_BOT_TOKEN || !TELEGRAM_CHAT_ID) {
    return res.status(500).json({ ok: false, error: 'not configured' });
  }

  let body = req.body;
  if (typeof body === 'string') { try { body = JSON.parse(body); } catch { body = {}; } }
  const text = body && typeof body.text === 'string' ? body.text.trim() : '';

  // Only accept messages shaped like a checkout order, so the endpoint
  // can't be used as a general-purpose relay into the chat.
  if (!text.startsWith('Нове замовлення NYTKA') || text.length > 3500) {
    return res.status(400).json({ ok: false });
  }

  try {
    const tg = await fetch(`https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ chat_id: TELEGRAM_CHAT_ID, text }),
    });
    return res.status(tg.ok ? 200 : 502).json({ ok: tg.ok });
  } catch {
    return res.status(502).json({ ok: false });
  }
};
