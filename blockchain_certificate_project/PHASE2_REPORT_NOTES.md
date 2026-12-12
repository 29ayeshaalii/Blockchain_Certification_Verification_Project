# Phase 2 Development Notes

## Project title
Blockchain-Based University Digital Degree and Certificate Verification System

## 1. Participants and permissions
- University administrator: authorized to issue and revoke certificate records.
- Student: receives and shares the certificate JSON credential.
- Employer/verifier: checks the certificate record but cannot issue or revoke it.
- Blockchain nodes: maintain and validate the ledger according to the selected network protocol.

## 2. Blockchain type
For this prototype, an Ethereum-compatible local test chain is used. For a real university deployment, a permissioned consortium blockchain is a reasonable option because participating universities and approved employers can be known organizations with defined roles.

## 3. On-chain and off-chain storage
On-chain: certificate ID, SHA-256 hash, issuer address, issue timestamp, and revoked status.
Off-chain: student name, student ID, degree/program, issue date, and the JSON credential. The random salt is included in the credential so the hash is less vulnerable to guessing attacks based on predictable personal data.

## 4. Workflow
1. Admin enters synthetic certificate details.
2. Application creates a credential JSON payload and random salt.
3. Application computes SHA-256 over canonical JSON.
4. Smart contract records certificate ID, hash, issuer, timestamp, and status.
5. Student downloads the JSON credential.
6. Employer uploads the credential.
7. Application recomputes the hash and compares it with the on-chain hash.
8. Contract status determines whether the certificate is active or revoked.

## 5. Test plan
| Test | Action | Expected result |
|---|---|---|
| Valid record | Upload untouched JSON | VERIFIED |
| Unknown ID | Upload JSON with an unregistered certificate ID | INVALID |
| Altered details | Change student name or degree in JSON | INVALID |
| Altered hash | Change the hash string in JSON | INVALID |
| Revoked record | Revoke then upload original JSON | REVOKED |
| Duplicate ID | Try issuing same ID twice | Transaction rejected |
| Unauthorized issuer | Call issue/revoke from a non-admin account | Transaction rejected by contract |

Record actual screenshots and results after running the prototype. Do not report a test as passed unless it has actually been performed.

## 6. Comparison with conventional database
| Aspect | Conventional database | Proposed blockchain prototype |
|---|---|---|
| Record control | Usually controlled by one organization | Shared tamper-evident ledger |
| Verification | Often requires database/API access | Hash can be checked against ledger |
| Audit trail | Depends on database logging/admin controls | Transactions are recorded on ledger |
| Correction/revocation | Database administrator updates record | Revocation is a separate transaction |
| Privacy | Access controls and database security | Sensitive details kept off-chain |
| Cost/complexity | Usually simpler and cheaper | More complex infrastructure and governance |

## 7. Limitations
- The demo chain is temporary and not a production network.
- A hash proves that the uploaded data matches a registered fingerprint; it does not prove that the original information entered by the university was truthful.
- Blockchain does not eliminate compromised admin accounts or poor key management.
- A production consortium needs participant onboarding, governance, privacy controls, availability, and legal policies.
- The prototype is not integrated with a real university student information system.

## 8. Evidence to capture
1. Streamlit home screen and network information.
2. Successful certificate issue screen and transaction hash.
3. Downloaded JSON credential (hide or use synthetic details only).
4. Successful verification result.
5. Tampered credential rejection.
6. Revoked certificate result.
7. Remix/contract deployment or source-code screenshot if requested by instructor.

## 9. Architecture and implementation status
Implemented in this prototype: local Ethereum-compatible chain, Solidity contract deployment, certificate issuance, SHA-256 fingerprinting, JSON credential download, employer-side verification, and revocation.
Not implemented: real university login, student portal accounts, production wallet authentication, multi-university consortium governance, permanent off-chain storage, and deployment to a public/production blockchain.
