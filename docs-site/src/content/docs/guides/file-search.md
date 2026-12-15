---
title: Windows Search & USN
description: High-level indexing architecture for fast filesystem discovery tools.
---

The NTFS **USN change journal** can help a filesystem indexer identify subsequent changes without rescanning every directory. Its job is change tracking, not full-text content search.

## Suggested data flow

1. Perform a baseline enumeration of the volume.
2. Persist file-reference identity, parent identity and relevant metadata.
3. Store a journal identifier and last processed USN for each tracked volume.
4. Read subsequent journal changes and update affected records.
5. Re-enumerate when the journal has wrapped, changed or lacks the required history.

~~~text title="Indexer lifecycle"
Enumerate volume -> Metadata index
                         |
USN journal --------> Change consumer
                         |
                   Incremental updates
                         |
                    Search frontend
~~~

## Different search workloads

| Goal | Index type |
| --- | --- |
| Find a filename instantly | Filename and path metadata index |
| Filter by extension, size or modified date | Structured file metadata |
| Search inside PDFs or documents | Content extraction and inverted full-text index |
| Detect changes to indexed files | Filesystem notifications / USN journal |

:::note[Privilege and filesystem support]
Reading volume metadata and USN journals can require elevated privileges, and the implementation must handle unsupported filesystems and access restrictions. A privileged collector should be designed with clear boundaries.
:::
