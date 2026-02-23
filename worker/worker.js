import PostalMime from 'postal-mime';

export default {
  async email(message, env, ctx) {
    const rawEmail = new Response(message.raw);
    const arrayBuffer = await rawEmail.arrayBuffer();
    const parser = new PostalMime();
    const parsed = await parser.parse(arrayBuffer);

    const payload = {
      from: message.from,
      to: message.to,
      subject: parsed.subject || '(no subject)',
      date: parsed.date || new Date().toISOString(),
      text: parsed.text || '',
      html: parsed.html || '',
    };

    const response = await fetch(env.WEBHOOK_URL, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-Mailbox-Secret': env.MAILBOX_SECRET,
      },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      console.error(`Webhook failed: ${response.status} ${await response.text()}`);
      message.setReject(`Webhook failed: ${response.status}`);
    }
  },
};
