import { api } from '../lib/client';

export function SlotList() {
  void api.get('/api/slots');
  return <ul />;
}
