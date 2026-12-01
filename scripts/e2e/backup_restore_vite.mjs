import path from "node:path";
import { pathToFileURL } from "node:url";

const [root, backendPort, frontendPort] = process.argv.slice(2);
const vite = await import(
  pathToFileURL(path.join(root, "node_modules/vite/dist/node/index.js")).href
);
const server = await vite.createServer({
  root,
  configFile: path.join(root, "vite.config.ts"),
  server: {
    host: "127.0.0.1",
    port: Number(frontendPort),
    strictPort: true,
    proxy: {
      "/api": {
        target: "http://127.0.0.1:" + backendPort,
        changeOrigin: false,
      },
    },
  },
});
await server.listen();
server.printUrls();
