# Parcel Pickup Tracker

Build and maintain a parcel pickup tracker: pickup codes grouped by station,
physical shelf locations, SMS/screenshot intake, and optional Android SMS
auto-import polled over Tailscale.

## Model the pickup, not just the code

- Group pending parcels by pickup station, with pickup code, carrier, and
  days waiting visible per parcel. Flag parcels waiting 3 days or more.
- Treat the first segment of a code such as `5-1-4374` as a shelf number.
  A useful hint says where that shelf physically is: floor, left or right
  from the entrance, order in its row, nearby landmark. Never just decompose
  the code digits back to the user.
- Build the shelf guide per station before photos arrive, with a placeholder
  per shelf, so filling it in later needs no rebuild.
- Ask for an entrance photo first, then shelf photos with number signs
  readable. Read arrows and ranges on the signs yourself; ask only for the
  anchor a photo cannot settle (which side of the entrance, which shelf
  stands first in a row). Mark inferred shelf order as inferred until the
  user confirms it, and never add depth wording the sign does not show.
- Key guide entries by the first code segment, not by a compound sign label:
  a sign reading `18-5` must still match codes starting with `18`.
- Keep the location hint to one short line that fits at phone width, naming
  the shelf once, its side/order/layer, plus floor for multi-floor stations.
  Do not append the code again after the hint.
- Keep picked parcels in a restorable history. Preserve existing parcels and
  stations through every visual edit.

## Keep the list compact and gesture first

- Single column, one compact row per parcel. Large cards waste the screen.
- Swipe right = picked (with undo), swipe left = reveal edit/delete (delete
  needs a second confirm). Keep a tap target for picked as well.
- Collapse a swiped row optimistically as soon as the swipe passes its
  threshold and the finger lifts. Never leave the row parked in its swipe
  state waiting for the network; restore it with a retry prompt on failure
  or timeout, and reset the gesture on pointer cancel or a second finger.
- iOS touch pointers are implicitly captured by row children; when horizontal
  lock transfers capture to the row container, a bubbling
  `lostpointercapture` from the child must not be treated as an interrupted
  gesture, or the row snaps back and swiping stops working entirely. Only
  reset when the container itself truly loses capture.
- No instruction text in the interface once the user knows how it works:
  no gesture hints, no explanatory intake sentence in the empty state.
- Collapse the paste intake area to a small entry control when closed, in
  exactly the same position expanded or collapsed.
- Verify edits with screenshots at phone width. Say plainly what a probe
  could not exercise (e.g. the swipe gesture itself) and ask the user to
  test that part on their phone.

## Parse intake defensively

- Three equal intake routes: pasted pickup SMS, screenshot, manual entry
  with the user's usual stations one tap away. Show parsed code and station
  for correction when the parse is uncertain.
- Test the station regex against real message wording, including phrases
  that look like station names.
- Deduplicate on station + code + message date, never station + code alone.
  Pickup codes are shelf positions and get reused.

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
