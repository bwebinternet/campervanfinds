// Worker entry: one canonical address (https, no www), everything else is static.
export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.hostname !== 'localhost' && (url.hostname.startsWith('www.') || url.protocol === 'http:')) {
      return Response.redirect(`https://${url.hostname.replace(/^www\./, '')}${url.pathname}${url.search}`, 301);
    }
    return env.ASSETS.fetch(request);
  },
};
