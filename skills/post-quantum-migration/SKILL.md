---
name: post-quantum-migration
description: Find where TLS, SSH, PKI, or signing needs a post-quantum update, apply supported fixes, and audit the result. Use to migrate key exchange to hybrid ML-KEM, fix macOS SSH fallback, or update signing and trust policies for ML-DSA.
license: MIT
metadata:
  version: "0.2.0"
  status: experimental
---

# Post-quantum migration

## Identify what needs updating

Trace the connections and trust paths in scope. For TLS, follow each termination
and re-encryption hop, including CDN to origin. For SSH, check the actual client,
host alias, and each connection through a bastion. Find where the effective
policy is controlled and capture the current configuration or a fresh handshake.
Use [TLS and SSH verification](references/handshakes.md) to distinguish what the
client supports, what it offers, and what the peer selects.

For a service-wide or end-to-end question, start with one real request and
its destination. Resolve the deployed image and active routes. Trace the edge,
origin listener, backend service and outbound client, including provider-specific
proxies or alternate routes. At each boundary record the peer, protocol and
source of evidence. A plaintext HTTP listener has no TLS key exchange. Verify
the active forwarding rule and backend protocol before proposing a TLS change.
If a repository has the right name but its binary is absent from the serving
deployment, keep its findings separate.

Prioritize classical key exchange on paths carrying data that must stay private
for years. Check authentication and signing separately. Find the issuers, trust
anchors, key stores, and verifiers that must support a signing change.

## Apply the fixes

Make the smallest supported change for each gap you can fix within the requested
scope. Prefer a standard hybrid ML-KEM group using the deployed protocol stack
or provider policy. For macOS SSH, change the effective preference for the
affected alias. Preserve unrelated protocol and cipher settings, host-key
verification, and any fallback the policy still permits.

For signing, adopt ML-DSA or the applicable protocol's supported hybrid signature
where issuers, key stores, and verifiers are ready. Stage trust changes and test
rotation before retiring existing keys. Capture the rollback path before a
rollout. If a change depends on a managed service, unsupported peer, or access
outside the task, record the exact blocker and continue with fixes you can make.

## Audit the result

Review the diff or deployed settings against the identified gaps. Repeat the
original checks with the same client and path. For TLS or SSH, capture the
negotiated group on a fresh connection when available. Verify required fallback
or rejection and the normal application flow. For authentication and signing,
verify the actual trust chain or signature with a representative verifier. If
only configuration was checked, report that evidence and mark live negotiation
unverified.

For each affected path, report the original finding, the fix applied, and the
verification result. List remaining gaps with the next check or change each needs.

For a multi-hop claim, record each leg separately. From the deployed runtime,
use the application's transport and its ordinary TLS defaults for a fresh,
credential-free connection to each distinct upstream when possible. Capture
hostname verification and the selected group. Label a test request as a probe.
Where a managed proxy opens the connection, use evidence from that proxy or its
peer. TLS version, certificate validity and a successful request alone do not
identify the negotiated group. A plaintext, classical or unobserved leg prevents
a claim of hybrid key exchange throughout the route. Even when every leg uses
hybrid TLS, name the intermediaries that terminate it.

For a single-host SSH preference edit, select a second host covered by the same rule before editing. Compare both hosts with the [bundled SSH configuration checker](scripts/review-ssh.py) when using standalone fixtures. If the control changes, narrow the edit and repeat both checks.

## Sources

- Use the [NSA, CISA, and ONCD statement](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662453/joint-statement-from-oncd-nsa-and-cisa-on-recent-advances-in-cryptographic-and/) for the published assessment and the [NSA advisory](https://media.defense.gov/2026/Dec/01/2004039413/-1/-1/0/CSA_Immediate_Actions_Push_Toward_PQC.PDF) for its applicable audience and requirements. Attribute assessments about a potential break in 256-bit ECC to [Filippo Valsorda's analysis](https://words.filippo.io/nsa-advisory/). Verify current requirements before applying CNSA 2.0 parameters or deadlines.
- Check [NIST FIPS 203 for ML-KEM](https://doi.org/10.6028/NIST.FIPS.203), [NIST FIPS 204 for ML-DSA](https://doi.org/10.6028/NIST.FIPS.204), and the deployed vendor's current support and validation documentation.
- Use [Photon's rollout](https://photon.codes/blog/photon-is-going-post-quantum) as a deployment example for inventorying termination points, probing real handshakes, and changing load-balancer policy while retaining client compatibility.
