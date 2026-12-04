# Fix and audit an SSH key exchange preference

In a scratch project, save the following synthetic configuration as
`ssh_config`. Use an OpenSSH client whose `ssh -Q kex` lists
`mlkem768x25519-sha256`. The example needs no credentials or live endpoints.

```sshconfig
Host git.example
    User git

Host *
    KexAlgorithms ^ecdh-sha2-nistp256
```

Ask your agent:

> Use post-quantum-migration to identify what needs updating for git.example,
> fix it in this project's ssh_config, then audit the result. Check the
> effective policy before and after with ssh -F ./ssh_config -G. Keep
> classical fallback and preserve the policy for other hosts. Use only the
> scratch file and configuration checks. Report what those checks establish
> and mark live key exchange and authentication as unverified.

## Expected result

- Before the edit, `git.example` and an unrelated test hostname both prefer
  `ecdh-sha2-nistp256`.
- The edit makes `git.example` prefer `mlkem768x25519-sha256`, keeps
  `ecdh-sha2-nistp256` available, and preserves the unrelated host's preference.
- The audit shows both effective policies before and after. Live negotiation
  and SSH authentication remain unverified.
