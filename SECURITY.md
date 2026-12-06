# Security boundary

This library does not sandbox processes, authenticate approvers, verify live agent availability, execute commands or sign receipts. Authority path checks are lexical, Windows-oriented checks; they do not resolve symlinks, junctions or traversal. Do not use them alone to authorize real file or shell operations. Approval records and risk inputs require a trusted external enforcement layer. Evidence hashing detects mismatches when explicitly enabled; it does not prove execution or provenance.

Live integrations, private configurations, logs and infrastructure are excluded. Report security issues privately; do not post credentials or operational evidence.
