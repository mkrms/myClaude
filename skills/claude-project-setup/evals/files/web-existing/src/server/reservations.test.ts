import { expect, test } from 'vitest';
import { reservationSchema } from './schemas/reservation';

test('名前が空なら拒否する', () => {
  expect(reservationSchema.safeParse({ slotId: 'a', name: '' }).success).toBe(false);
});
