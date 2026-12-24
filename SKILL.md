# Android Pickup SMS Component

Integrate and troubleshoot the Android pickup-code SMS component: poll a phone-side SmsForwarder server over Tailscale, parse pickup codes, dedupe, and hand new parcels to the caller's tracker.

## Poll an Android phone for pickup SMS

- Design for the direction that works: if the host only makes outgoing
  connections, poll a server on the phone instead of promising push.
- Ask whether the phone is rooted and whether a VPN proxy must keep running
  before recommending apps. The official Tailscale app takes Android's
  single VPN slot; on a rooted phone prefer the Magisk/KernelSU module
  build, which runs as a daemon without the VPN slot. Use
  `tailscale set --accept-dns=false` so it does not disturb proxy DNS.
- In SmsForwarder, enable the active-control server with signature checking,
  only remote SMS query on, everything else off, start on boot on.
- Grant the notification-SMS permission as its own step. On Xiaomi phones it
  is distinct from ordinary SMS permission; without it, service-number
  pickup SMS stay invisible and the readable set looks frozen.
- Never ask the user to paste the signing secret into chat. Store it only in
  a local file with mode 600, outside the repository.
- Module-hosted services usually need `tailscale serve --bg
  http://127.0.0.1:<port>` to get an https MagicDNS address; raw tailnet
  IP + port often fails. Verify with a real request.
- Read only pickup-related messages. The query interface can see every SMS;
  ignore and never repeat unrelated messages.
- Let the user pick the cadence and window (a good default: every 30
  minutes, daytime only such as 08:30–21:00, silent unless a new parcel
  arrives). Never change the chosen interval unilaterally, and never quote
  the interval as a worst-case latency: polling stops while the host sleeps.
- Read a silent/empty result by its reason. A failed query is unknown
  coverage, not proof that no parcel arrived. Also check freshness: a server
  answering with an old newest-message date is returning a stale set.
- Discriminate before destructive repair: send one ordinary test SMS with
  the forwarder in the foreground. If it appears while pickup SMS stay
  missing, it is the notification-SMS permission; grant it, do not clear
  data. Only if the ordinary SMS also fails is the set truly frozen; then
  clear app data (not cache) and reconfigure from scratch.
- When granting the permission makes a backlog readable, seed older pickup
  messages into the dedupe record before the next poll.
- Prove the chain end to end with a real pickup SMS found by the poll
  itself. A fake code in an ordinary message proves parsing, not that
  service-number messages are visible.
