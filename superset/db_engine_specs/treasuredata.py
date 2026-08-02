# Licensed to the Apache Software Foundation (ASF) under one
# or more contributor license agreements.  See the NOTICE file
# distributed with this work for additional information
# regarding copyright ownership.  The ASF licenses this file
# to you under the Apache License, Version 2.0 (the
# "License"); you may not use this file except in compliance
# with the License.  You may obtain a copy of the License at
#
#   http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing,
# software distributed under the License is distributed on an
# "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
# KIND, either express or implied.  See the License for the
# specific language governing permissions and limitations
# under the License.
from __future__ import annotations

from typing import Any, TYPE_CHECKING

from sqlalchemy.dialects import registry
from sqlalchemy.engine.url import URL

from superset.db_engine_specs.base import DatabaseCategory
from superset.db_engine_specs.trino import TrinoEngineSpec

if TYPE_CHECKING:
    from superset.models.core import Database


class TreasureDataEngineSpec(TrinoEngineSpec):
    """
    Engine spec for Treasure Data, a managed CDP/data warehouse whose SQL
    interface is a hosted Trino (formerly PrestoSQL) endpoint.

    Connections are made with the `trino` driver against
    `api-presto.treasuredata.com`, authenticating with a Treasure Data API key
    passed as the username. Treasure Data exposes a single, immutable catalog
    (`td-presto`); the schema is the Treasure Data database name.
    """

    engine = "treasuredata"
    engine_name = "Treasure Data"
    registry.register("treasuredata", "trino.sqlalchemy.dialect", "TrinoDialect")

    # Treasure Data serves a single, fixed catalog, so catalogs can be neither
    # listed nor switched, and cross-catalog queries are not possible.
    catalog_name = "td-presto"
    supports_dynamic_catalog = False
    supports_cross_catalog_queries = False

    # Authentication is done with a per-account API key rather than per-user
    # credentials, and the endpoint does not implement the OAuth2 flow.
    supports_oauth2 = False

    sqlalchemy_uri_placeholder = (
        "treasuredata://{api_key}@api-presto.treasuredata.com:443/td-presto/{database}"
    )

    metadata = {
        "description": (
            "Treasure Data is a managed customer data platform and cloud data "
            "warehouse queryable through a hosted Trino (Presto) endpoint."
        ),
        "homepage_url": "https://www.treasuredata.com/",
        "categories": [
            DatabaseCategory.CLOUD_DATA_WAREHOUSES,
            DatabaseCategory.QUERY_ENGINES,
            DatabaseCategory.PROPRIETARY,
        ],
        "pypi_packages": ["trino"],
        "install_instructions": 'pip install "apache-superset[treasuredata]"',
        "connection_string": (
            "treasuredata://{api_key}@{hostname}:{port}/td-presto/{database}"
        ),
        "default_port": 443,
        "parameters": {
            "api_key": "Treasure Data API key, used as the username",
            "hostname": (
                "Treasure Data Trino endpoint for your region, e.g. "
                "api-presto.treasuredata.com (US) or "
                "api-presto.treasuredata.co.jp (Japan)"
            ),
            "port": "Endpoint port (443)",
            "database": "Treasure Data database name, used as the schema",
        },
        "docs_url": "https://docs.treasuredata.com/",
    }

    @classmethod
    def get_default_catalog(cls, database: Database) -> str | None:
        return cls.catalog_name

    @classmethod
    def adjust_engine_params(
        cls,
        uri: URL,
        connect_args: dict[str, Any],
        catalog: str | None = None,
        schema: str | None = None,
    ) -> tuple[URL, dict[str, Any]]:
        uri, connect_args = super().adjust_engine_params(
            uri,
            connect_args,
            catalog or cls.catalog_name,
            schema,
        )
        # Treasure Data endpoints are TLS only, while the Trino driver defaults
        # to plain HTTP.
        connect_args.setdefault("http_scheme", "https")

        return uri, connect_args
