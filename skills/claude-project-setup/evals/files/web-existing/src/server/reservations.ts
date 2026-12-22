import { PrismaClient } from '@prisma/client';

const db = new PrismaClient();

export const createReservation = (input: { slotId: string; name: string }) =>
  db.reservation.create({ data: input });
