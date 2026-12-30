# Example output: printer offline after a router change

Illustrative only. Every name and detail here is fictional.

**Request:** "My printer stopped connecting after I changed Wi-Fi routers. Help me check it one step at a time."

## Setup

Laptop and wireless printer on a home network. The router was replaced yesterday. The printer has not been changed or reset.

## Verified findings

| Check (read-only) | Result |
| --- | --- |
| Laptop's Wi-Fi network name | `Home-5G` |
| Printer's network status page | Still set to the old network, `OldHome` |
| Printer error | "Not connected" |

## Likely causes, ranked

1. The printer is still looking for the old network. Supported by its status page.
2. The printer supports 2.4 GHz only and the new network offered to it is 5 GHz. Not yet checked.
3. A printer fault. No evidence for this.

## Steps already tried

Restarted the printer once. No change.

## Next safe step (needs your approval)

Join the printer to the new router's 2.4 GHz network from the printer's wireless setup menu.

- **What changes:** the saved Wi-Fi name and password on the printer. Other settings stay.
- **Check:** the status page shows the new network and a test page prints.
- **Rollback:** re-enter the old network details. This only helps if the old router is available.

Enter the Wi-Fi password on the printer itself. Do not paste it into the chat.

## Status

Not fixed yet. Waiting for approval and the test page result.
