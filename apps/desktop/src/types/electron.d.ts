export type MeetingsAPI = {
  desktop: boolean;
  saveToken: (token: string) => Promise<void>;
  getToken: () => Promise<string | null>;
  clearToken: () => Promise<void>;
};

declare global {
  interface Window {
    meetingsAPI?: MeetingsAPI;
  }
}
