---
id: functions
title: Functions in Python
description: "Python functions: defining them with def, parameters and default values, return values, scope, and when to split code into functions."
---

A function is a reusable block of code defined with `def`.

```python title=functions.py
def greet(name, greeting="Hello"):
    """Return a greeting message."""
    return f"{greeting}, {name}!"

print(greet("PrepVerse"))            # Hello, PrepVerse!
print(greet("PrepVerse", "Welcome")) # Welcome, PrepVerse!
```

## Arguments

```python title=arguments.py
def total(*numbers, **options):
    s = sum(numbers)
    return s * options.get("factor", 1)

print(total(1, 2, 3, factor=2))  # 12
```

- `*args` collects extra positional arguments into a tuple.
- `**kwargs` collects extra keyword arguments into a dict.

## Lambda functions

```python title=lambda.py
square = lambda x: x * x
print(sorted([3, 1, 2], key=lambda v: -v))  # [3, 2, 1]
```

## Scope

Variables assigned inside a function are local. Use `global` or `nonlocal` only when you really need to rebind an outer name.

:::caution
Avoid mutable default arguments such as `def f(items=[])`. The same list is reused across calls. Use `None` and create the list inside the function.
:::
