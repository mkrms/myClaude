import { z } from 'zod';

export const reservationSchema = z.object({ slotId: z.string(), name: z.string().min(1) });
