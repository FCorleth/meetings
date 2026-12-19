import { app, BrowserWindow } from "electron";
import serve from "electron-serve";
import path from "node:path";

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

app.whenReady().then(() => {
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
