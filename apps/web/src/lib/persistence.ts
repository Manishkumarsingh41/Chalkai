export interface SessionDraft {
  id: string;
  question: string;
  mode: string;
  depth: string;
  createdAt: number;
  updatedAt: number;
}

export interface SessionSnapshot {
  sessionId: string;
  status: string;
  lastSeq: number;
  runtimeState: unknown;
  timestamp: number;
}

const STORAGE_KEY_DRAFTS = 'chalkai:drafts';
const STORAGE_KEY_SESSIONS = 'chalkai:sessions';

export function saveDraft(draft: SessionDraft): void {
  try {
    const drafts = loadDrafts();
    const index = drafts.findIndex((d) => d.id === draft.id);
    if (index >= 0) {
      drafts[index] = draft;
    } else {
      drafts.push(draft);
    }
    localStorage.setItem(STORAGE_KEY_DRAFTS, JSON.stringify(drafts.slice(-50)));
  } catch (error) {
    console.error('Failed to save draft:', error);
  }
}

export function loadDrafts(): SessionDraft[] {
  try {
    const data = localStorage.getItem(STORAGE_KEY_DRAFTS);
    return data ? JSON.parse(data) : [];
  } catch (error) {
    console.error('Failed to load drafts:', error);
    return [];
  }
}

export function deleteDraft(id: string): void {
  try {
    const drafts = loadDrafts();
    const filtered = drafts.filter((d) => d.id !== id);
    localStorage.setItem(STORAGE_KEY_DRAFTS, JSON.stringify(filtered));
  } catch (error) {
    console.error('Failed to delete draft:', error);
  }
}

export function saveSessionSnapshot(snapshot: SessionSnapshot): void {
  try {
    const sessions = loadSessionSnapshots();
    const filtered = sessions.filter((s) => s.sessionId !== snapshot.sessionId);
    const updated = [...filtered, snapshot].slice(-10);
    localStorage.setItem(STORAGE_KEY_SESSIONS, JSON.stringify(updated));
  } catch (error) {
    console.error('Failed to save session snapshot:', error);
  }
}

export function loadSessionSnapshots(): SessionSnapshot[] {
  try {
    const data = localStorage.getItem(STORAGE_KEY_SESSIONS);
    return data ? JSON.parse(data) : [];
  } catch (error) {
    console.error('Failed to load session snapshots:', error);
    return [];
  }
}

export function getLatestSession(): SessionSnapshot | null {
  const sessions = loadSessionSnapshots();
  return sessions.length > 0 ? sessions[sessions.length - 1] : null;
}

export function clearAllData(): void {
  try {
    localStorage.removeItem(STORAGE_KEY_DRAFTS);
    localStorage.removeItem(STORAGE_KEY_SESSIONS);
  } catch (error) {
    console.error('Failed to clear storage:', error);
  }
}
