// one-off: which OpenEvidence account the runner's client reaches (read-only)
import { connect, call, OE_INSTALL } from "../tools/oe-client.mjs";
const c = await connect();
const a = await call(c, "oe_auth_status", {});
const h = await call(c, "oe_health", {});
console.log(OE_INSTALL, "->", a.user?.email, "| relay port", h.port, "| extension connected", h.extension_connected);
await c.close(); process.exit(0);
