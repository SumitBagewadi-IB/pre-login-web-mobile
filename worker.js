export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    // Preserve local preview paths while serving generated static assets.
    if (url.pathname === "" || url.pathname === "/") {
      url.pathname = "/index.html";
      return env.ASSETS.fetch(new Request(url.toString(), request));
    }

    return env.ASSETS.fetch(request);
  },
};
