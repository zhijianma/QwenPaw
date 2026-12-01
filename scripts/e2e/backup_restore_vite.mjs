import path from "node:path";
import { pathToFileURL } from "node:url";

const [root, backendPort, frontendPort] = process.argv.slice(2);
const vite = await import(
  pathToFileURL(path.join(root, "node_modules/vite/dist/node/index.js")).href
);
const mark = (event, request, status) => {
  const clientId = request.headers["x-restore-trace"];
  if (!clientId) return;
  console.log(
    JSON.stringify({
      event,
      time_ms: Date.now(),
      client_id: clientId,
      method: request.method,
      path: new URL(request.url, "http://localhost").pathname,
      status,
    }),
  );
};
const server = await vite.createServer({
  root,
  configFile: path.join(root, "vite.config.ts"),
  plugins: [
    {
      name: "backup-restore-request-trace",
      configureServer(devServer) {
        devServer.middlewares.use((request, response, next) => {
          mark("proxy:receive", request);
          response.once("finish", () => {
            mark("proxy:finish", request, response.statusCode);
          });
          next();
        });
      },
    },
  ],
  server: {
    host: "127.0.0.1",
    port: Number(frontendPort),
    strictPort: true,
    proxy: {
      "/api": {
        target: "http://127.0.0.1:" + backendPort,
        changeOrigin: false,
        configure(proxy) {
          proxy.on("proxyReq", (_outgoing, request) => {
            mark("proxy:forward", request);
          });
          proxy.on("proxyRes", (response, request) => {
            mark("proxy:response", request, response.statusCode);
          });
        },
      },
    },
  },
});
await server.listen();
server.printUrls();
