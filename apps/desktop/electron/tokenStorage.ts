import { app, safeStorage } from "electron";
import fs from "node:fs/promises";
import path from "node:path";

const TOKEN_FILE_NAME = "auth-token.enc";

function getTokenFilePath(): string {
  return path.join(app.getPath("userData"), TOKEN_FILE_NAME);
}

export async function saveToken(token: string): Promise<void> {
  if (!(await safeStorage.isAsyncEncryptionAvailable())) {
    throw new Error("Secure storage encryption is not available");
  }

  const encrypted = await safeStorage.encryptStringAsync(token);
  const filePath = getTokenFilePath();

  await fs.mkdir(path.dirname(filePath), { recursive: true });
  await fs.writeFile(filePath, encrypted, { mode: 0o600 });
}

export async function getToken(): Promise<string | null> {
  if (!(await safeStorage.isAsyncEncryptionAvailable())) {
    return null;
  }

  try {
    const encrypted = await fs.readFile(getTokenFilePath());
    const { result, shouldReEncrypt } = await safeStorage.decryptStringAsync(encrypted);

    // Boa prática caso a criptografia esteja em versão mais antiga
    if (shouldReEncrypt) {
      await saveToken(result);
    }

    return result;
  } catch {
    return null;
  }
}

export async function clearToken(): Promise<void> {
  await fs.rm(getTokenFilePath(), { force: true });
}
