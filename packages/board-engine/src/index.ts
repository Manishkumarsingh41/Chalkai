export type BoardCommand = {
  id: string;
  type: string;
  payload: Record<string, unknown>;
};
