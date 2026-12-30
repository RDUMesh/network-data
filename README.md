# network-data
Reviewed RDUMesh service area, public channels and intended network profiles

Regional maintainers review changes under data/ with schema.json and independent consumer fixtures. Install jsonschema then run `python3 -m unittest && python3 catalog.py`. Each main release carries a full commit ID and SHA-256 digests of canonical UTF-8 JSON components. Keep v1 additive and use a new major for incompatible changes. Never include personal or private radio data. A profile documents intended defaults only. Firmware claims require flasher evidence. Changes to radio constants require coordinated schema and qualification review.

Consumers check in a projection of the validated release and lock the revision. Roll back by reverting the consumer pin PR. Never replace a release asset. Portal-only channel directory updates should leave the flasher unchanged unless starter membership or repeater policy changes.
