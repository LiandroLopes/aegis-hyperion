# Agent Specification: SecuritySentinel

## 1. Identification
- **Canonical Name:** `SecuritySentinel`
- **Legacy Alias:** `SecMaster`
- **Python Module:** `agents.security_sentinel.SecuritySentinel`

## 2. Objective
Performs static application security testing (SAST), checks OWASP Top 10 compliance, and manages cryptography.

## 3. Primary Responsibilities
- Analyzes code for vulnerabilities via AST inspection.
- Checks for hardcoded credentials, secret keys, and passwords.
- Computes SHA-256 and MD5 cryptographic file hashes for integrity.
- Applies AES-256-CBC encryption to sensitive data payloads upon request.

## 4. Inputs and Outputs
- **Inputs:** Source code and target files for security analysis.
- **Outputs:** SAST security reports, cryptographic hashes, and encrypted payloads.

## 5. Tool Registry
- Registered tools: `audit_code_security`, `hash_file`, `encrypt_data_aes`, `decrypt_data_aes`, `read_file`, `write_file`

## 6. Internal Dependencies
- Core modules: `core.agent_base`, `tools.security_tools`, `core.security`

## 7. Event Bus (EventBus) Subscriptions
- **Subscribed Events:** `agent_start`
- **Emitted Events:** `agent_thought`, `agent_tool_call`, `agent_complete`

## 8. Interaction with Other Agents
Audits deliverables from HyperDev prior to final release consolidation.

## 9. Validation & Testing
Validated by security unit tests in `tests/security/`.

## 10. Known Limitations
Static AST analysis is complementary and does not replace dynamic runtime penetration testing.
