"""County centroid neighborhoods for the spatial pilot and diagnostics."""
import json

import numpy as np
from shapely.geometry import shape


def centroids(ids, path):
    features = json.loads(path.read_text())["features"]
    geometry = {f["properties"]["place"]: f["geometry"] for f in features}
    # Rank planar polygon centroids by chord distance on the unit sphere.
    lon, lat = np.radians([shape(geometry[key]).centroid.coords[0] for key in ids]).T
    return lon, lat


def unit_sphere(lon, lat):
    return np.column_stack((np.cos(lat)*np.cos(lon), np.cos(lat)*np.sin(lon), np.sin(lat)))


def neighborhoods(ids, path):
    lon, lat = centroids(ids, path)
    xyz = unit_sphere(lon, lat)
    similarity = xyz @ xyz.T
    np.fill_diagonal(similarity, -np.inf)
    nearest = similarity.argsort()[:, -8:][:, ::-1].copy()
    assert not np.any(nearest == np.arange(len(ids))[:, None])
    return nearest, lon, lat


def shuffled_neighbors(neighbors):
    """Relabel the graph with the original control permutation."""
    order = np.random.default_rng(137).permutation(len(neighbors))
    return order[neighbors[np.argsort(order)]]
