import { contextBridge } from "electron";

contextBridge.exposeInMainWorld("meetingsAPI", {
  desktop: false,
});
