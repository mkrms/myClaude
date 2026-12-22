import { reservationSchema } from '../../../../server/schemas/reservation';
import { createReservation } from '../../../../server/reservations';

export async function POST(request: Request) {
  const parsed = reservationSchema.safeParse(await request.json());
  if (!parsed.success) return Response.json({ error: 'invalid_input' }, { status: 400 });
  return Response.json(await createReservation(parsed.data), { status: 201 });
}
