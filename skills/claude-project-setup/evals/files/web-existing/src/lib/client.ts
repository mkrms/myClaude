export const api = {
  get: (path: string) => fetch(path).then((r) => r.json()),
};
