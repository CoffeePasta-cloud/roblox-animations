// Live view of a short with a light panel (exposure, tone curve, environment, sun, fill, rim, shadow bias): node scripts/view.mjs shorts/<name> [port]
import { serve } from './page.mjs';
const [dir, port] = process.argv.slice(2); serve(Number(port || 8123)).on('listening', () => console.log(`http://localhost:${port || 8123}/src/live.html?short=${dir.replace(/\/$/, '')}   (add &full for anti-aliasing and contact shadows, &t=12.5 to start there)`));
