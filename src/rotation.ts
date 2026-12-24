/** Advance by a fixed simulation step in seconds, keeping yaw within one turn. */
export function advance(yaw: number, radiansPerSecond: number, dt: number): number {
  const turn = 2 * Math.PI;
  const next = (yaw + radiansPerSecond * dt) % turn;
  return next < 0 ? next + turn : next;
}
