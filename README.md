# network-data
Reviewed RDUMesh service area, public channels and intended network profiles

Regional maintainers review changes under data/ with schema.json and independent consumer fixtures. Install jsonschema then run `python3 -m unittest && python3 catalog.py`. Each main release carries a full commit ID and SHA-256 digests of canonical UTF-8 JSON components. Keep v1 additive and use a new major for incompatible changes. Never include personal or private radio data. A profile documents intended defaults only. Firmware claims require flasher evidence. Changes to radio constants require coordinated schema and qualification review.

Consumers check in a projection of the validated release and lock the revision. Roll back by reverting the consumer pin PR. Never replace a release asset. Portal-only channel directory updates should leave the flasher unchanged unless starter membership or repeater policy changes.

Run `python3 drift.py` after both sites adopt a revision. The Production parity workflow does the same daily. Investigate network or starter disagreements immediately. Hold promotion on failure. A rolling service area or resource change has a 24-hour window measured from adoption. Each site must serve every file listed with matching bytes and application/json.

The daily production workflow also checks agent discovery against each deployed commit's discovery.schema.json. Update this shared contract in coordination with both sites. Run python3 discovery.py with jsonschema and Playwright 1.61 Chromium installed. This check reads public pages and native tool metadata without invoking tools. A difference in peer links, revisions, served tool names, role-specific input schemas or the experimental alias fails the check. If source retrieval fails, check GitHub availability before diagnosing site drift.

The scheduled job runs two independent discovery lanes. Playwright 1.61.0 uses Chromium 149's legacy testing interface. CHROME159 selects pinned Chrome 159.0.8154.113 and live document.modelContext handles. Both require the page's count and state to agree with the native inventory. Chrome 159 also checks output schemas and read-only hints. Neither lane invokes tools or grants device access.

Runner Chrome also exercises the document contract as an advisory signal. A new browser failure there warrants investigation even if both pinned checks pass.

The repeater forwarding field pins the ordered Cascade replacement and expected compact replies from mikecarper/MeshCore 86ece2b4 (MyMesh.cpp seedDefaultFloodPacketFilters, FloodRuleCLI.h and Packet.h). Empty allowUnscopedText with dropOtherUnscoped false means no channel allowlist. Existing rules stay unless explicitly replaced. Wildcard admission leaves independent region, hop and advert protections intact. Two bytes is the outgoing recommendation only. The schema locks serial operations to the reviewed sequence.

These commands are a desired state. Compare get fr.N across all slots, update only changed numbered rows with immediate readback, then delete confirmed surplus rows individually. Enable wildcard last. Never clear the table. Confirm the full table again. A matching policy does not demonstrate radio delivery.
