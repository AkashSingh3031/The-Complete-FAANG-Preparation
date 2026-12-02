---
id: css
title: "CSS: Styling and Layout"
description: "CSS: Styling and Layout: a PrepVerse web dev lesson with explanations, examples and practice tips."
---

CSS selects elements and applies styles to them.

```css title=basics.css
/* selector { property: value; } */
h1 {
  color: #1f2937;
  font-size: 2rem;
}

.card {
  padding: 1rem;
  border: 1px solid #e5e7eb;
  border-radius: 0.5rem;
}

#hero > p:first-child {
  font-weight: 600;
}
```

## Selectors

| Selector | Matches |
|---|---|
| `p` | Element type |
| `.card` | Class |
| `#hero` | ID |
| `a[target="_blank"]` | Attribute |
| `ul li` | Descendant |
| `ul > li` | Direct child |
| `a:hover`, `li:nth-child(2)` | Pseudo-class |
| `p::first-line` | Pseudo-element |

## Cascade and specificity

When rules conflict: **importance** (`!important`), then **specificity** (inline > ID > class/attribute/pseudo-class > element), then **source order**. Prefer classes and keep specificity low.

## The box model

```text
margin -> border -> padding -> content
```

```css title=box.css
*, *::before, *::after {
  box-sizing: border-box;   /* width includes padding and border */
}
```

## Flexbox (one dimension)

```css title=flex.css
.nav {
  display: flex;
  justify-content: space-between; /* main axis */
  align-items: center;            /* cross axis */
  gap: 1rem;
}
```

## Grid (two dimensions)

```css title=grid.css
.gallery {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
}
```

## Responsive design

```css title=responsive.css
.sidebar { display: none; }

@media (min-width: 768px) {
  .sidebar { display: block; width: 240px; }
}
```

Design **mobile first**: base styles for small screens, then enhance with `min-width` media queries. Use relative units (`rem`, `%`, `vw`) and CSS variables:

```css title=variables.css
:root { --brand: #2563eb; }
.button { background: var(--brand); }
```
