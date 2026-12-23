import { app, BrowserWindow, ipcMain } from "electron";
import serve from "electron-serve";
import path from "node:path";

import { clearToken, getToken, saveToken } from "./token-storage";

const isDev = !app.isPackaged;
const loadURL = serve({ directory: "out" });

async function createWindow() {
  const window = new BrowserWindow({
    width: 800,
    height: 600,
    webPreferences: {
      preload: path.join(__dirname, "preload.js"),
    },
  });

  if (isDev) {
    await window.loadURL("http://localhost:3000");
  } else {
    await loadURL(window);
  }
}

function registerAuthIpcHandlers() {
  ipcMain.handle("auth:save-token", (_event, token: string) => saveToken(token));
  ipcMain.handle("auth:get-token", () => getToken());
  ipcMain.handle("auth:clear-token", () => clearToken());
}

app.whenReady().then(() => {
  registerAuthIpcHandlers();
  createWindow();

  app.on("activate", () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createWindow();
    }
  });
});

app.on("window-all-closed", () => {
  if (process.platform !== "darwin") {
    app.quit();
  }
});
