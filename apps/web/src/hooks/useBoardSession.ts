import { useMemo } from "react";

import { createBoardSession } from "../runtime/session";

export function useBoardSession() {
  const session = useMemo(() => {
    return createBoardSession();
  }, []);

  return session;
}