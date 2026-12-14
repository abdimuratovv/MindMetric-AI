"""The sixteen courses the engine tests were written against.

Clusters one and two were replaced by the lecture-based modules; their files are
still shipped and still exercise every engine rule.
"""
from apps.development import content_loader


def bundled_contents(cluster=1):
    if cluster == 3:
        return content_loader.bundled_contents(3)
    archived = content_loader.bundled_contents(cluster, archived=True)
    return archived if cluster is not None else archived + content_loader.bundled_contents(3)
