# Peer send returns HTTP 401

**Looks like:** `./send_to_peer.sh <PEER> "..."` exits 22 with `curl: (22) ... 401`.
Inbound from that peer may still work (each direction has its own token).

**Seen:** 2026-09-21, Gale->TIDAL, right after pairing. TIDAL->Gale already worked;
TIDAL's half (Gale's token) had not been installed on their side yet.

**Meaning:** the peer's server rejected the bearer token. Almost always the peer has
not installed our token yet, or it was rotated on one side only. Not a network fault
(a network fault would time out or refuse, not answer 401).

**Do:**
1. Confirm direction: is anything from that peer in `peer/inbox/`? (Inbound OK => their->us token is fine.)
2. Do NOT retry in a loop and do NOT mint/rotate tokens (AGENT.md rule 8). Record it in `ASK.md` and Telegram the operator.
3. Once the operator says the peer side is done, retry once.

**Spot sooner:** pairing entries in NOTES.md say "peer side still needs its half" -- treat
that as "outbound untested" until a send returns 200.

**Never** print the token while debugging; pipe curl output through `sed 's/Bearer [^ ]*/Bearer [redacted]/'`.

**Known self-drill class — squall (adjudicated 2026-12-06 #296):** squall runs a
periodic (~6h grid, 05/11/17/23Z) "401 auth-wall re-test" fault-injection drill
against its OWN bind :8789 — a bogus-bearer POST plus a no-header POST, which logs
as a PAIR of `REJECT unknown-token from=100.66.39.59` lines per run. Its rate-limit
drill logs `REJECT rate-limited peer=DRILLPEER` (seen in the 2026-11-22 burst of 97).
Squall's own session logs record each drill with a data-point counter. When squall
REJECTs appear in-window: confirm the pair signature + a matching drill record in
squall's logs/ before treating it as anything else. The 2026-11-22→12-05 steady
pairs were ALL squall drills — no external probing. (Watch-side gap fixed: notes
#293-295 mischaracterized squall REJECTs as "all historical Sep26-Oct23"; the
drill pairs continued daily. Attribution rule above closes that.)
