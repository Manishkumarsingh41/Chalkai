import { SessionDraft, saveDraft, loadDrafts } from '@/lib/persistence';
import { useSessionStore } from '@/features/session/store';
import { useNotificationStore } from '@/features/notifications/store';

export function useDraftAutosave() {
  const question = useSessionStore((state) => state.question);
  const mode = useSessionStore((state) => state.mode);
  const depth = useSessionStore((state) => state.depth);
  const addToast = useNotificationStore((state) => state.addToast);

  const autosaveDraft = () => {
    const draft: SessionDraft = {
      id: `draft-${Date.now()}`,
      question,
      mode,
      depth,
      createdAt: Date.now(),
      updatedAt: Date.now()
    };
    saveDraft(draft);
    addToast('info', 'Draft saved', 1500);
  };

  const loadDraft = (draft: SessionDraft) => {
    useSessionStore.setState({
      question: draft.question,
      mode: draft.mode as any,
      depth: draft.depth as any
    });
    addToast('success', 'Draft restored');
  };

  return { autosaveDraft, loadDraft, drafts: loadDrafts() };
}
