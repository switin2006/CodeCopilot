# Implement `build_order`

Implement `build_order(deps)` in `deps.py`. `deps` maps each package name to a list of packages it depends on:

```python
>>> build_order({"app": ["lib", "utils"], "lib": ["utils"]})
['utils', 'lib', 'app']
```

Rules:

- Every package appears exactly once, after all of its dependencies.
- Packages that appear only as dependencies, never as keys, are included too.
- The order is deterministic: whenever several packages are ready to build, take the alphabetically smallest first.
- If the dependencies contain a cycle, including a package that depends on itself, raise the existing `CycleError`.
- Duplicate entries in a dependency list are allowed and count once. The input must not be modified.

Keep the function name and signature.
