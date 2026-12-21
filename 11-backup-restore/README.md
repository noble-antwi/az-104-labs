# Backup and restore

> **Intent:** Back a VM up to a Recovery Services vault, then restore a single file and the whole VM. A backup is only real once restored.

> **Status:** in progress (21 Dec 2026). Groundwork ready in Bicep.

> **Method:** the VM, network and staging storage are familiar groundwork, so they come from Bicep ([`bicep/main.bicep`](bicep/main.bicep)). The protection (vault, policy, backup, restores) is the new part, so it is built by hand first.
