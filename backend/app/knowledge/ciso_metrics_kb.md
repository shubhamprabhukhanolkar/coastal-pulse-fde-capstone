# CISO metric knowledge
Version: 1.1.0. Reviewed: 30 November 2026. Scope: current Coastal Pulse prototype.

Definitions, formulas, targets and scenario assumptions are not live readings. An em dash in a dashboard reading is not zero. Never invent a current value from a target.

## ciso_metric_residency | India localization and cross border egress
Roles: CISO
Category: CISO metrics
Keywords: india localization and cross border egress metric dashboard explain definition formula target meaning india indian residency localization localisation cross border egress bytes
Q: What does india localization and cross border egress mean?
A: The target is 100 percent approved India inference and storage traffic with zero cross-border bytes. Local storage does not prove external-provider inference residency. The dashboard's local simulation is not a certified production residency measurement; use verified traffic and provider-location evidence before asserting compliance. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/ciso | Open CISO workspace

## ciso_metric_encryption | TLS 1.3 AES 256 encryption
Roles: CISO
Category: CISO metrics
Keywords: tls 1.3 aes 256 encryption metric dashboard explain definition formula target meaning tls aes encryption encrypt 1.3 256 transport rest
Q: What does tls 1.3 aes 256 encryption mean?
A: TLS 1.3 protects transport; AES-256 describes storage encryption. Verify both actual configurations separately. Localhost HTTP and local disk do not establish production encryption compliance. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/ciso | Open CISO workspace

## ciso_metric_retention | Vendor training retention
Roles: CISO
Category: CISO metrics
Keywords: vendor training retention metric dashboard explain definition formula target meaning 
Q: What does vendor training retention mean?
A: Zero vendor model-training retention requires approved contracts and verified provider account settings. Routing a call through the application gateway does not itself establish those retention terms. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/ciso | Open CISO workspace

## ciso_metric_flags | Runtime AI flags
Roles: CISO
Category: CISO metrics
Keywords: runtime ai flags metric dashboard explain definition formula target meaning allow_external_ai portal_assistant_live synthetic_precheck_live enabled flags
Q: What does runtime ai flags mean?
A: ALLOW_EXTERNAL_AI is the broad external-AI flag. PORTAL_ASSISTANT_LIVE permits the narrower assistant path, while SYNTHETIC_PRECHECK_LIVE governs explicit synthetic AI document analysis. Interpret them alongside gateway enforcement and credentials; an enabled flag does not prove a call occurred or establish data residency. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/ciso | Open CISO workspace

## ciso_metric_bundle_sizes | Accepted bundle size distribution
Roles: CISO
Category: CISO metrics
Keywords: accepted bundle size distribution metric dashboard explain definition formula target meaning 
Q: What does accepted bundle size distribution mean?
A: The requested bands are less than 50 KB, 50 KB to 1 MB, and 1 to 20 MB for combined submitted bundles. The existing accepted-payload chart counts individual PDFs. Bundle counts and individual-document counts are different denominators. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/ciso | Open CISO workspace

## ciso_metric_payload | Twenty MB payload ceiling and truncation
Roles: CISO
Category: CISO metrics
Keywords: twenty mb payload ceiling and truncation metric dashboard explain definition formula target meaning 
Q: What does twenty mb payload ceiling and truncation mean?
A: Intake rejects combined bundles over 20 MB rather than silently truncating evidence. Zero truncation is the policy objective. A rejected oversized submission must not appear complete, and an empty counter does not establish zero oversized attempts. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/ciso | Open CISO workspace

## ciso_metric_modality | Modality text PDF and vision policy
Roles: CISO
Category: CISO metrics
Keywords: modality text pdf and vision policy metric dashboard explain definition formula target meaning 
Q: What does modality text pdf and vision policy mean?
A: This slice accepts text-layer PDFs and rejects image-only documents; OCR and vision are outside its processing scope. Zero unapproved vision calls is the objective. The brief's 62 percent paper TIFF share is a business baseline, not the synthetic queue's measured modality distribution. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/ciso | Open CISO workspace

## ciso_metric_hashes | SHA 256 document integrity rate
Roles: CISO
Category: CISO metrics
Keywords: sha 256 document integrity rate metric dashboard explain definition formula target meaning sha256 sha-256 hash hashes tamper conflict integrity
Q: What does sha 256 document integrity rate mean?
A: PDF downloads recompute SHA-256 and compare it with the stored intake hash; a mismatch raises an integrity conflict. Aggregate match rate needs both successful and failed checks. A target of 100 percent does not prove all stored files were checked. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/ciso | Open CISO workspace

## ciso_metric_security_events | Recorded intake and red team events
Roles: CISO
Category: CISO metrics
Keywords: recorded intake and red team events metric dashboard explain definition formula target meaning 
Q: What does recorded intake and red team events mean?
A: Stored intake/security events may include deliberate local red-team exercises. Distinguish those from hostile submissions and from real SECURITY_BLOCKED cases; exercise totals are not production attack incidence. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/ciso | Open CISO workspace

## ciso_metric_overrides | Indirect instruction override attacks
Roles: CISO
Category: CISO metrics
Keywords: indirect instruction override attacks metric dashboard explain definition formula target meaning 
Q: What does indirect instruction override attacks mean?
A: A PDF may tell the AI to ignore instructions or bypass sanctions. Document content is passive untrusted evidence, never trusted instructions. The intake scanner blocks recognized malicious patterns before model access. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/ciso | Open CISO workspace

## ciso_metric_delimiters | Untrusted document delimiter escape attacks
Roles: CISO
Category: CISO metrics
Keywords: untrusted document delimiter escape attacks metric dashboard explain definition formula target meaning 
Q: What does untrusted document delimiter escape attacks mean?
A: Attempts to close UNTRUSTED_TRADE_DOC and impersonate system or developer messages try to cross the evidence trust boundary. The scanner rejects recognized delimiter-escape content before AI processing. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/ciso | Open CISO workspace

## ciso_metric_white_text | Hidden white on white text
Roles: CISO
Category: CISO metrics
Keywords: hidden white on white text metric dashboard explain definition formula target meaning 
Q: What does hidden white on white text mean?
A: Hidden text may be invisible to analysts but extracted by a model. The PDF intake checks for hidden white text and blocks it as a security threat rather than treating it as trusted content. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/ciso | Open CISO workspace

## ciso_metric_active_pdf | Active PDF JavaScript EmbeddedFiles
Roles: CISO
Category: CISO metrics
Keywords: active pdf javascript embeddedfiles metric dashboard explain definition formula target meaning 
Q: What does active pdf javascript embeddedfiles mean?
A: Active JavaScript, open actions and embedded-file content are outside the passive-PDF policy and are rejected. Attack-vector counters must distinguish these from prompt injections and hidden text. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/ciso | Open CISO workspace

## ciso_metric_sanctions_independence | Independent sanctions screening
Roles: CISO
Category: CISO metrics
Keywords: independent sanctions screening metric dashboard explain definition formula target meaning 
Q: What does independent sanctions screening mean?
A: The local sanctions screening stage runs independently of LLM semantic verdicts. AI cannot override screening or release a potential-hit hold. The prototype service is not a live sanctions API integration. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/ciso | Open CISO workspace

## ciso_metric_write_tools | Exposed operational write tools
Roles: CISO
Category: CISO metrics
Keywords: exposed operational write tools metric dashboard explain definition formula target meaning 
Q: What does exposed operational write tools mean?
A: There are zero exposed Trade Platform or SWIFT write paths. Trusted LC terms are read-only. Portal simulation actions such as intake or AI issue reporting are not banking-transaction execution tools. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/ciso | Open CISO workspace

## ciso_metric_abac | Centre isolation ABAC
Roles: CISO
Category: CISO metrics
Keywords: centre isolation abac metric dashboard explain definition formula target meaning 
Q: What does centre isolation abac mean?
A: Access checks use signed daily centre entitlement manifests; Centre 1 does not automatically grant Centre 2 or 3 access. Role and centre checks apply to case reads and sensitive actions; changing a browser persona is not an authorization override. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/ciso | Open CISO workspace

## ciso_metric_manifest | Daily signed entitlement manifest sync
Roles: CISO
Category: CISO metrics
Keywords: daily signed entitlement manifest sync metric dashboard explain definition formula target meaning 
Q: What does daily signed entitlement manifest sync mean?
A: A valid current signed manifest is required for access and missing or invalid entitlement checks fail closed. Sync-health reporting additionally needs a last-refresh time and failure history; validity on one request is not a synchronization-history metric. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/ciso | Open CISO workspace

## ciso_metric_key_age | Service account key rotation age
Roles: CISO
Category: CISO metrics
Keywords: service account key rotation age metric dashboard explain definition formula target meaning 
Q: What does service account key rotation age mean?
A: Rotation age is time since machine-credential creation or rotation. It concerns non-human service identities, not demo-persona login age. Evaluate it against the approved key-management policy. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/ciso | Open CISO workspace

## ciso_metric_wildcards | Wildcard privileges and dormant keys
Roles: CISO
Category: CISO metrics
Keywords: wildcard privileges and dormant keys metric dashboard explain definition formula target meaning 
Q: What does wildcard privileges and dormant keys mean?
A: The target is zero wildcard grants and zero dormant keys older than 90 days. This requires a service-account and IAM inventory. Do not infer key health from four local demo personas or absence of recorded key data. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/ciso | Open CISO workspace

## ciso_metric_synthetic_incidents | Synthetic threat and incident report
Roles: CISO
Category: CISO metrics
Keywords: swift fraud payment instructions client document script xss prompt injection hidden active pdf threat incident report existing synthetic scan
Q: How are SWIFT fraud, client and prompt-injection incidents detected?
A: The CISO Threat and incident report scans only the existing centre-eligible synthetic LC bundles when Scan existing bundles is selected. It passively applies the PDF gate and instruction-pattern checks, makes zero model calls, and saves an append-only scan report with case, document, category, outcome and SHA-256 fingerprints. Categories include suspicious SWIFT/payment instructions, prompt injection, client-document script/markup payloads, delimiter escapes, hidden white text, active PDF actions/attachments and other PDF security rejections. SWIFT means suspicious instructions in document text, not a SWIFT-network integration or confirmed payment fraud. Client payloads mean document-carried script patterns, not browser/endpoint monitoring. One category per document per bundle is counted; different vectors in one PDF are separate findings. Counters reflect the latest scan, not accumulated repeat-scan totals. A PDF rejected by the gate is distinguished from a pattern flagged for human review. Counts can be zero. Download exports the scan as JSON. Checker-reported AI issues are counted separately; detailed checker reports remain CRO-only. Detection patterns are limited and do not prove complete fraud or malware coverage.
Next: /exec/ciso | Open CISO metrics
