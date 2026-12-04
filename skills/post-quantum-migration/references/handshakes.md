# Verify TLS and SSH key exchange

## TLS 1.3

Use a client build that supports the standardized `X25519MLKEM768` group. OpenSSL 3.5 or newer can serve as a probe where the build and provider enable the group. Substitute an in-scope DNS name, preserving the expected SNI when connecting to an origin by address. Use the appropriate CA trust bundle for private endpoints.

```sh
openssl s_client -connect service.example:443 -servername service.example \
  -verify_hostname service.example -verify_return_error -tls1_3 -brief </dev/null
openssl s_client -connect service.example:443 -servername service.example \
  -verify_hostname service.example -verify_return_error -tls1_3 -brief \
  -groups X25519MLKEM768 </dev/null
```

Read the negotiated group or temporary key in the output, alongside successful certificate verification. The forced-group probe establishes support for the tested endpoint and client. The first probe shows what that OpenSSL build selects, and real client telemetry shows what production traffic selects. Repeat across relevant hops and client types, including HTTP/3 where used. A probe at the CDN cannot establish what the CDN negotiates to the origin. If the forced test fails, check local group support, certificate validation, and the endpoint policy before diagnosing a lack of server support. Test legacy fallback with an actual representative client where supported, or confirm rejection where policy requires hybrid.

See [RFC 10024](https://www.rfc-editor.org/rfc/rfc10024.html) and [OpenSSL s_client](https://docs.openssl.org/3.5/man1/openssl-s_client/).

## SSH and macOS

Use the same executable, host alias, and options the workload uses. Git, CI, and interactive shells may select different clients or configuration. These commands show compiled support, effective client preference, and a fresh handshake, respectively. Use an authorized host and a probe appropriate for that service. The last example runs a no-op on a shell-capable host.

```sh
ssh -V
ssh -Q kex
ssh -G host.example | awk '$1 == "kexalgorithms"'
ssh -vv -o ControlMaster=no -o ControlPath=none -o BatchMode=yes host.example true
```

Read `kex: algorithm:` for the chosen exchange. `mlkem768x25519-sha256` is the ML-KEM hybrid. `sntrup761x25519-sha512` and its `@openssh.com` alias are OpenSSH hybrid alternatives where accepted by policy. `ecdh-sha2-nistp256` and `curve25519-sha256` are classical. Record host-key and user-authentication results independently. Preserve host-key verification.

On affected macOS builds, inspect the system SSH includes for a preference that prepends `ecdh-sha2-nistp256`. The client chooses its first mutually supported algorithm, so a modern server can offer a hybrid and still negotiate classical. Trace matching `Host` or `Match` blocks and `Include` files because the first applicable value wins. Test a command-line override using only hybrid names reported by that executable, then repeat the fresh handshake without the override after any persistent edit.

For a managed subset of hosts, prefer a matching block in the user configuration before any conflicting applicable directive or include. For a fleet-wide default, account for intentional per-host overrides before adding a global setting. For example, with both names supported by the local client:

```sshconfig
Host host.example
    KexAlgorithms ^mlkem768x25519-sha256,sntrup761x25519-sha512@openssh.com
```

The caret prioritizes these algorithms while retaining the compiled default list for compatibility. Compare `ssh -G` before and after to account for any existing restrictions. Use an explicit approved allowlist where policy requires hybrid-only SSH. If both peers already prefer a hybrid, leave the policy as is. If the effective list prefers hybrid yet the session is classical, inspect peer capabilities and applicable server policy. On an authorized server, `sshd -T` shows the effective daemon configuration and `sshd -T -C` can evaluate connection-specific settings. For a server policy change, validate with `sshd -t`, retain a recovery session, and verify a separate new login before closing it.

For SSH signing changes, check current OpenSSH release and platform notes for the `ssh-mldsa44-ed25519` hybrid, including CA and verifier support. A key exchange check says nothing about whether this signature scheme was used.

See [Sudolabs' macOS case](https://sudolabs.nz/blog/macos-ssh-post-quantum-key-exchange-fix), [ssh_config(5)](https://man.openbsd.org/ssh_config), [OpenSSH PQ guidance](https://www.openssh.org/pq.html), and [OpenSSH release notes](https://www.openssh.org/releasenotes.html).

For a single-host ML-KEM preference edit in a standalone SSH fixture, run the
bundled checker against the original and proposed files. Choose another alias
that matches the same shared rule. The checker asks OpenSSH for both hosts’
effective settings and exits nonzero for any unexpected difference.

```sh
python3 scripts/review-ssh.py before.conf after.conf deploy.example archive.example
```

Run this from the skill directory with paths to the fixture files. It accepts
literal Host, User, Port, ServerAliveInterval and KexAlgorithms directives.
For includes, Match rules or a deployed configuration, inspect the trusted
configuration in its real context using the commands above. Verify negotiation
separately with a fresh authorized connection.
