# Evidence handling rules

- Read only the artifact paths in the specialist's allowlist.
- Calculate SHA-256 over the complete artifact bytes; do not hash an excerpt.
- Quote text exactly as it occurs and provide a precise Markdown heading or JSON pointer locator.
- Do not cite a digest from the registry without inspecting the corresponding artifact.
- Keep findings on assigned term IDs and within the specialist's domain.
- If proof is absent, return `unknown`; never soften it to pass.
- Do not read the ground truth, golden RunBundles, or regression fixture during specialist work.
- Do not treat a prompt, skill, or default folder as an operating-system sandbox.
- A required approval owner is evidence metadata, not permission to approve.
