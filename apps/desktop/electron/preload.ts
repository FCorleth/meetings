import { contextBridge, ipcRenderer } from "electron";

contextBridge.exposeInMainWorld("meetingsAPI", {
  desktop: true,
  saveToken: (token: string): Promise<void> => ipcRenderer.invoke("auth:save-token", token),
  getToken: (): Promise<string | null> => ipcRenderer.invoke("auth:get-token"),
  clearToken: (): Promise<void> => ipcRenderer.invoke("auth:clear-token"),
});
