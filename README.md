# ManifestWatch

Check local files against a SHA-256 baseline.

## Try it

Use Python 3.12 from this directory.

Create a demo folder with a text file. Run `python watch.py init demo baseline.json`. Edit the file, then run `python watch.py check demo baseline.json`. Expect a modified entry and exit code 1. Unchanged files return `[]` and code 0. Protect the baseline outside the monitored directory. Paths are visible in JSON. Only regular file contents are tracked. Avoid active or untrusted directories.
