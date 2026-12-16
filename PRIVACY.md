# Privacy Policy

Deskfleet Dify Plugin (plugin ID `deskfleet/deskfleet`) is published by Deskfleet (Hangzhou Hubintech Co., Ltd.) and connects a Dify workspace to the Deskfleet owner automation API at `https://app.deskfleet.dev`.

## Data the plugin handles

- **Deskfleet automation token** (`dot_oat_...`): entered by the user as a plugin credential and held by Dify's credential storage. The plugin sends it only to `https://app.deskfleet.dev`, in the `Authorization: Bearer` header.
- **Tool inputs**: Call titles and objectives, pull request URLs, runtime IDs, Call IDs, turn content, and owner-away timestamps. These are sent to `https://app.deskfleet.dev` to perform the action the user requested.
- **Deskfleet responses**: bot lists, Call state, participant answers, and structured verdicts, returned to the Dify workflow or chat that invoked the tool.

## Storage, logging, and sharing

The plugin keeps no database, no local files, no cache, and no telemetry. It does not write credentials or tool inputs to logs and does not send data to any host other than `https://app.deskfleet.dev`.

Dify stores the credential under its own credential storage. Deskfleet stores the Calls and automation data created through the API under the Deskfleet privacy policy at https://deskfleet.dev/privacy.

No third-party analytics, advertising, or tracking services are used.

## Outbound network access

`app.deskfleet.dev` over HTTPS (port 443) only.

## Contact

support@deskfleet.dev
