# Documentation Directory

This directory stores documentation downloaded by TheAlmanac.

## Structure

Each documentation source will be stored in its own subdirectory:

```
docs/
├── python/
│   ├── index.md
│   ├── tutorial.md
│   └── ...
├── react/
│   ├── index.md
│   ├── components.md
│   └── ...
└── sources.yaml  # Configuration file tracking available sources
```

## Sources File

The `sources.yaml` file tracks the available documentation sources and their URLs:

```yaml
python:
  url: https://docs.python.org/3/
react:
  url: https://reactjs.org/docs/
```

This file is managed automatically by TheAlmanac and should not be edited manually.