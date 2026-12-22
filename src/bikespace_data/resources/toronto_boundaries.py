"""Helpers for fetching City of Toronto administrative boundary polygons (wards, neighbourhoods) from open.toronto.ca."""

from pathlib import Path

import geopandas as gpd
import pandera.geopandas as pa

from bikespace_data.resources.toronto_open_data import request_tod_gdf
from bikespace_data.utilities import save_geo_output


def get_wards_gdf(
    source_save_path: Path | None = None,
    archive_name: str | None = None,
) -> gpd.GeoDataFrame:
    """Retrieves, simplifies, and saves data from the City Wards dataset from open.toronto.ca"""

    response = request_tod_gdf(
        dataset_name="city-wards",
        resource_id="737b29e0-8329-4260-b6af-21555ab24f28",
    )
    gdf = response["gdf"]

    # confirm expected columns and data types
    schema = pa.GeoDataFrameSchema(
        {
            "AREA_SHORT_CODE": pa.Column(int, coerce=True),
            "AREA_NAME": pa.Column(str),
            "geometry": pa.Column("geometry"),
        },
        name="Toronto Wards Source Schema",
    )
    schema.validate(gdf, lazy=True)

    # save original (and optionally archive) if requested
    if source_save_path is not None:
        save_geo_output(
            gdf,
            path=source_save_path,
            file_name="wards.geojson",
            archive_name=archive_name,
        )

    wards_formatted = (
        gdf[["AREA_SHORT_CODE", "AREA_NAME", "geometry"]]
        .assign(
            ward_full=[f"{x.AREA_NAME} ({x.AREA_SHORT_CODE})" for x in gdf.itertuples()]
        )
        .rename(
            columns={
                "AREA_SHORT_CODE": "ward_code",
                "AREA_NAME": "ward_name",
            }
        )
    )
    return wards_formatted


def get_neighbourhoods_gdf(
    source_save_path: Path | None = None,
    archive_name: str | None = None,
) -> gpd.GeoDataFrame:
    "Retrieves and simplifies from https://open.toronto.ca/dataset/neighbourhoods/"
    response = request_tod_gdf(
        dataset_name="neighbourhoods",
        resource_id="0719053b-28b7-48ea-b863-068823a93aaa",
    )
    gdf = response["gdf"]

    # confirm expected columns and data types
    schema = pa.GeoDataFrameSchema(
        {
            "AREA_LONG_CODE": pa.Column(int, coerce=True),
            "AREA_NAME": pa.Column(str),
            "CLASSIFICATION": pa.Column(
                str,
                checks=pa.Check.isin(
                    [
                        "Not an NIA or Emerging Neighbourhood",
                        "Neighbourhood Improvement Area",
                        "Emerging Neighbourhood",
                    ],
                    raise_warning=False,
                ),
            ),
            "CLASSIFICATION_CODE": pa.Column(
                str,
                checks=pa.Check.isin(["NA", "NIA", "EN"], raise_warning=False),
            ),
            "geometry": pa.Column("geometry"),
        },
        name="Toronto Neighbourhoods Source Schema",
    )
    schema.validate(gdf, lazy=True)

    # save original (and optionally archive) if requested
    if source_save_path is not None:
        save_geo_output(
            gdf,
            path=source_save_path,
            file_name="neighbourhoods.geojson",
            archive_name=archive_name,
        )

    gdf_formatted = gdf[
        [
            "AREA_LONG_CODE",
            "AREA_NAME",
            "CLASSIFICATION",
            "CLASSIFICATION_CODE",
            "geometry",
        ]
    ].rename(
        columns={
            "AREA_LONG_CODE": "neighbourhood_number",
            "AREA_NAME": "neighbourhood_name",
            "CLASSIFICATION": "neighbourhood_classification",
            "CLASSIFICATION_CODE": "neighbourhood_classification_code",
        }
    )
    return gdf_formatted
