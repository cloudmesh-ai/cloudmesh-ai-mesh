# Cloudmesh VM Start Error – Troubleshooting Guide

This guide explains a common error that occurs when attempting to start a
virtual machine (VM) on the **Chameleon** OpenStack cloud via the
`cmx` command‑line interface (CLI) and provides step‑by‑step troubleshooting instructions.

## Using the `.venv` environment

The `cmx` executable is installed into a Python virtual environment located in
the repository root (`.venv`).  To ensure you are using the correct version of
the CLI and all its dependencies (e.g., the `chi` library), activate this
environment before running any `cmx` commands:

```bash
cd /path/to/cloudmesh-ai-vm   # repository containing the .venv folder
source .venv/bin/activate
```

After activation your shell prompt will typically show the virtual‑environment
name (e.g., `(venv)`).  You can then run:

```bash
cmx vm list --cloud chameleon
```

If you forget to activate the environment, the system‑wide `cmx` (if any) or a
missing command will be used, which often leads to confusing "command not
found" errors.

## Error Overview

When running a command such as:

```bash
cmx vm start --cloud chameleon --name gregor-chameleon-tacc-334
```

the output may contain the following error:

```
ERROR - CHI start failed for chameleon: Unable to verify whether VM gregor-chameleon-tacc-334 already exists: Instance None could not be found. (HTTP 404)
```

The traceback ends with a `novaclient.exceptions.NotFound` exception:

```
novaclient.exceptions.NotFound: Instance None could not be found. (HTTP 404)
```

### Why does this happen?

The `ChameleonManager._vm_exists` method checks if a VM with the given name
already exists before creating a new one. Internally it does:

```python
server = chi.server.get_server(name)
```

`chi.server.get_server(name)` ultimately calls:

```python
nova_server = nova().servers.get(get_server_id(name))
```

If the VM does **not** exist, `get_server_id(name)` returns `None`.  The
subsequent `nova().servers.get(None)` triggers the OpenStack API to return a
**404 NotFound** error, which the manager catches and re‑raises as a
`VMProviderError`. The manager then aborts, reporting the error you see.

## Troubleshooting Steps (No Code Changes Required)

1. **Verify Cloud Configuration**
   - Ensure your `clouds.yaml` contains a valid entry for the Chameleon cloud
     (typically under the key `chameleon`).
   - Confirm the environment variable `OS_CLOUD` points to this entry:

     ```bash
     export OS_CLOUD=chameleon
     ```

2. **Test Authentication**
   - Run a simple OpenStack command to confirm your credentials are working:

     ```bash
     openstack --os-cloud=chameleon server list
     ```

   - If this command fails, review the credentials (username, password,
     authentication URL, project name, domain) in `clouds.yaml`.

3. **Inspect Existing Resources**
   - Even though `server list` may show *0 servers*, leftover resources (ports,
     floating IPs, security groups) from a previous failed deployment can
     cause confusion. List them with the OpenStack CLI:

     ```bash
     openstack --os-cloud=chameleon port list
     openstack --os-cloud=chameleon floating ip list
     ```

   - Delete any stray resources that are no longer needed, e.g.:

     ```bash
     openstack --os-cloud=chameleon port delete <PORT_ID>
     openstack --os-cloud=chameleon floating ip delete <FLOATING_IP_ID>
     ```

4. **Retry the VM Launch**
   - After confirming the configuration and cleaning up resources, retry the
     start command:

     ```bash
      cmx vm start --cloud chameleon --name gregor-chameleon-tacc-334
     ```

5. **Understand the Underlying Logic (Optional)**
   - The manager currently treats a missing VM as a fatal error.  A more
     tolerant implementation would catch the `NotFound` exception inside
     `_vm_exists` and simply return `False` (i.e., the VM does not exist).
   - If you frequently encounter this problem, consider modifying the source
     code to handle the 404 case gracefully.  See the *Optional Code Fix* section
     below.

6. **Verify Creation**
   - Once the VM is created, confirm its existence:

     ```bash
     openstack --os-cloud=chameleon server list
     ```

   - Or via Cloudmesh:

     ```bash
      cmx vm list --cloud chameleon
     ```

## Optional Code Fix (If Desired)

If you prefer the manager to automatically treat a 404 as “VM does not exist”
instead of raising an error, you can adjust `_vm_exists`:

```python
def _vm_exists(self, name):
    try:
        server = chi.server.get_server(name)
        return True
    except novaclient.exceptions.NotFound:
        # VM truly does not exist – treat as a negative check
        return False
    except Exception as exc:
        raise VMProviderError(
            f"Unable to verify whether VM {name} already exists: {exc}"
        ) from exc
```

This change silences the 404 and lets the `start` method continue with VM
creation.

---

For further assistance, refer to the official Cloudmesh documentation or the
OpenStack API reference.
