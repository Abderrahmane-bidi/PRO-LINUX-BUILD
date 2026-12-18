# PRO STORE — GTK3 catalog prototype

This is the first graphical shell for the experimental PRO STORE. It reads a
**local** staged repository and uses the same repository verifier as the PPM
command-line tools.

## Launch

On a PRO LINUX development image with GTK3 Python bindings:

```sh
python3 /opt/pro-store/pro-store.py
```

Choose a local repository folder containing `metadata/index.json`.

## Included

- Local repository folder selection
- Package search and amd64 / arm64 filtering
- Package version, architecture, size, and SHA-256 display
- Structural and payload integrity validation before listing
- Explicit signature trust state (a signature file is not trusted merely
  because it exists)

## Safety boundary

This is a read-only prototype. It has no download, install, remove, update,
or package-execution controls. It does not replace APT/dpkg. Cryptographic
signature verification with an independently provisioned public key remains
available through the PPM CLI; the GUI currently displays the catalog's
signature state without asking users to trust a key selected from the same
repository.
