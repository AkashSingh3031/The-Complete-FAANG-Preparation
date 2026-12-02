---
id: conditionals
title: Conditional Statements
description: "Use if, elif and else to run code depending on a condition. Python uses indentation to define blocks."
---

Use `if`, `elif` and `else` to run code depending on a condition. Python uses **indentation** to define blocks.

```python title=conditionals.py
marks = 72

if marks >= 90:
    grade = "A"
elif marks >= 60:
    grade = "B"
else:
    grade = "C"

print(grade)  # B
```

## Conditional expression

```python title=ternary.py
status = "adult" if age >= 18 else "minor"
```

## Truthy and falsy values

`0`, `""`, `[]`, `{}`, `None` and `False` are falsy. Everything else is truthy.

```python title=truthy.py
items = []
if not items:
    print("empty")
```

## match statement (Python 3.10+)

```python title=match.py
command = "stop"
match command:
    case "go":
        print("Going")
    case "stop":
        print("Stopping")
    case _:
        print("Unknown")
```
