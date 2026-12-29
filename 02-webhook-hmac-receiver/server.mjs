import crypto from 'node:crypto';
import http from 'node:http';
import { pathToFileURL } from 'node:url';

export const TOLERANCE_SECONDS = 300;
const MAX_SEEN_EVENTS = 10_000;
const seenEventIds = new Set();

export function verifyWebhookSignature({
  secret,
  rawBody,
  timestampHeader,
  signatureHeader,
  nowSeconds = Math.floor(Date.now() / 1000),
}) {
  if (!secret || !timestampHeader || !signatureHeader) return false;
  const ts = Number(String(timestampHeader).trim());
  if (!Number.isInteger(ts) || Math.abs(nowSeconds - ts) > TOLERANCE_SECONDS) {
    return false;
  }

  const parts = {};
  for (const segment of String(signatureHeader).split(',')) {
    const idx = segment.indexOf('=');
    if (idx === -1) continue;
    const key = segment.slice(0, idx).trim();
    const value = segment.slice(idx + 1).trim();
    parts[key] = value;
  }
  if (parts.t !== String(ts) || !parts.v1) return false;

  const signedPayload = Buffer.concat([
    Buffer.from(`${ts}.`, 'utf8'),
    Buffer.isBuffer(rawBody) ? rawBody : Buffer.from(rawBody, 'utf8'),
  ]);
  const expected = crypto
    .createHmac('sha256', secret)
    .update(signedPayload)
    .digest('hex');

  const actualBuf = Buffer.from(parts.v1.toLowerCase(), 'utf8');
  const expectedBuf = Buffer.from(expected, 'utf8');
  return (
    actualBuf.byteLength === expectedBuf.byteLength &&
    crypto.timingSafeEqual(actualBuf, expectedBuf)
  );
}

export function formatAlertText(event) {
  const subreddit = event.subreddit;
  const title = event.title;
  const permalink = event.permalink.startsWith('http')
    ? event.permalink
    : `https://www.reddit.com${event.permalink}`;
  return `r/${subreddit}: ${title}\n${permalink}`;
}

async function forwardToChat(event) {
  const text = formatAlertText(event);
  const slackUrl = process.env.SLACK_WEBHOOK_URL;
  const discordUrl = process.env.DISCORD_WEBHOOK_URL;

  if (slackUrl) {
    const res = await fetch(slackUrl, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text }),
    });
    if (!res.ok) throw new Error(`Slack webhook failed: HTTP ${res.status}`);
  }

  if (discordUrl) {
    const res = await fetch(discordUrl, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ content: text }),
    });
    if (!res.ok) throw new Error(`Discord webhook failed: HTTP ${res.status}`);
  }
}

function recordEventId(eventId) {
  if (!eventId) return;
  if (seenEventIds.size >= MAX_SEEN_EVENTS) {
    const oldest = seenEventIds.values().next().value;
    seenEventIds.delete(oldest);
  }
  seenEventIds.add(eventId);
}

export function createReceiverServer(secret) {
  return http.createServer(async (req, res) => {
    if (req.method !== 'POST') {
      res.writeHead(405, { 'Content-Type': 'application/json' });
      res.end(JSON.stringify({ error: 'method_not_allowed' }));
      return;
    }

    const chunks = [];
    for await (const chunk of req) chunks.push(chunk);
    const rawBody = Buffer.concat(chunks);

    const timestampHeader = req.headers['x-upvotepulse-timestamp'];
    const signatureHeader = req.headers['x-upvotepulse-signature'];
    const eventId = req.headers['x-upvotepulse-event-id'];
    const deliveryId = req.headers['x-upvotepulse-delivery-id'];

    const valid = verifyWebhookSignature({
      secret,
      rawBody,
      timestampHeader,
      signatureHeader,
    });
    if (!valid) {
      res.writeHead(401, { 'Content-Type': 'application/json' });
      res.end(JSON.stringify({ error: 'invalid_signature' }));
      return;
    }

    if (eventId && seenEventIds.has(eventId)) {
      res.writeHead(200, { 'Content-Type': 'application/json' });
      res.end(JSON.stringify({ ok: true, duplicate: true, event_id: eventId }));
      return;
    }

    const event = JSON.parse(rawBody.toString('utf8'));
    await forwardToChat(event);
    recordEventId(eventId);

    console.log(
      JSON.stringify({
        event_id: eventId,
        delivery_id: deliveryId,
        subreddit: event.subreddit,
        title: event.title,
      }),
    );

    res.writeHead(200, { 'Content-Type': 'application/json' });
    res.end(JSON.stringify({ ok: true, event_id: eventId }));
  });
}

if (import.meta.url === pathToFileURL(process.argv[1]).href) {
  const secret = process.env.UPVOTEPULSE_WEBHOOK_SECRET;
  if (!secret) {
    console.error('UPVOTEPULSE_WEBHOOK_SECRET is required');
    process.exit(1);
  }
  const port = Number(process.env.PORT || '8787');
  createReceiverServer(secret).listen(port, () => {
    console.log(`Listening for UpvotePulse webhooks on http://127.0.0.1:${port}`);
  });
}
