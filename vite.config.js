// vite.config.js
import { defineConfig } from "vite";
import { resolve } from "path";
import fs from "fs";

export default defineConfig({
  // ✅ Dev server setup for Django integration
  server: {
    fs: {
      // allows Vite to serve files from one level up (important for Django + Windows paths)
      allow: [".."],
      strict: false, // avoid path restriction errors
    },
    port: 5173,
    open: true,
    strictPort: true,
    https: false,
    host: "127.0.0.1",
    cors: true,

    // ✅ Django API & static file proxy
    proxy: {
      "/api": {
        target: "http://127.0.0.1:8000",
        changeOrigin: true,
        secure: false,
        rewrite: (path) => path.replace(/^\/api/, "/api"),
      },
      "/static": {
        target: "http://127.0.0.1:8000",
        changeOrigin: true,
      },
      "/media": {
        target: "http://127.0.0.1:8000",
        changeOrigin: true,
      },
    },
  },

  // ✅ Build setup for Django static integration
  build: {
    outDir: "../static/dist",
    emptyOutDir: true,
    manifest: true,
    sourcemap: false, // disable to prevent "missing source file" warnings

    rollupOptions: {
      input: {
        main: resolve(__dirname, "index.html"),
        about: resolve(__dirname, "about.html"),
        contact: resolve(__dirname, "contact.html"),
        products: resolve(__dirname, "products.html"),
        addToCart: resolve(__dirname, "addToCart.html"),
      },
      output: {
        chunkFileNames: "assets/js/[name]-[hash].js",
        entryFileNames: "assets/js/[name]-[hash].js",
        assetFileNames: "assets/[ext]/[name]-[hash].[ext]",
      },
    },
  },

  // ✅ Optional alias setup for cleaner imports
  resolve: {
    alias: {
      "@": resolve(__dirname, "./src"),
      "~": resolve(__dirname, "./"),
    },
  },

  // ✅ CSS setup — disables source maps in dev & ensures SCSS global vars load
  css: {
    devSourcemap: false,
    preprocessorOptions: {
      scss: {
        additionalData: `@import "@/styles/_variables.scss";`,
      },
    },
  },

  // ✅ Environment compatibility for Django
  define: {
    __APP_ENV__: JSON.stringify(process.env.NODE_ENV || "development"),
  },

  // ✅ Additional safeguard for URI decoding (Windows/OneDrive fix)
  plugins: [
    {
      name: "safe-uri-plugin",
      configureServer(server) {
        server.middlewares.use((req, res, next) => {
          try {
            decodeURI(req.url);
            next();
          } catch (e) {
            console.warn("⚠️ Skipped malformed URI:", req.url);
            res.statusCode = 400;
            res.end("Malformed URI");
          }
        });
      },
    },
  ],
});
