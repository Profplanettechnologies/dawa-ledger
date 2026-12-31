const WEB = ['http:', 'https:'];  // the only schemes we link to

// a stored address for an href, or undefined if not a web page
export function safeHref(text: string | null): string | undefined {
  if (!text) return undefined;
  try {
    const url = new URL(text.trim());  // throws if not a full URL
    return WEB.includes(url.protocol) ? url.href : undefined;
  } catch {
    return undefined;
  }
}
