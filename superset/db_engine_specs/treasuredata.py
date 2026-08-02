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
    from sqlalchemy.engine.reflection import Inspector

    from superset.models.core import Database

# Treasure Data exposes a single Trino catalog, on HTTPS only.
TREASURE_DATA_CATALOG = "td-presto"
TREASURE_DATA_PORT = 443


class TreasureDataEngineSpec(TrinoEngineSpec):
    """
    Engine spec for Treasure Data, whose query engine is Trino ("Prestobase").

    Connections are made with the ``trino`` driver against the regional
    ``api-presto.*.treasuredata.com`` endpoint, using the Treasure Data API key
    as the username.
    """

    engine = "treasuredata"
    engine_name = "Treasure Data"

    registry.register("treasuredata", "trino.sqlalchemy.dialect", "TrinoDialect")

    sqlalchemy_uri_placeholder = (
        "treasuredata://{api_key}:@api-presto.treasuredata.com:443/td-presto/{database}"
    )

    metadata = {
        "description": (
            "Treasure Data is a customer data platform with a managed Trino "
            "query engine for its data warehouse."
        ),
        "homepage_url": "https://www.treasuredata.com/",
        "categories": [
            DatabaseCategory.CLOUD_DATA_WAREHOUSES,
            DatabaseCategory.QUERY_ENGINES,
        ],
        "pypi_packages": ["trino"],
        "install_instructions": 'pip install "apache-superset[trino]"',
        "connection_string": (
            "treasuredata://{api_key}:@{hostname}:443/td-presto/{database}"
        ),
        "default_port": TREASURE_DATA_PORT,
        "docs_url": (
            "https://docs.treasuredata.com/tools/cli-and-sdks/jdbc-driver-for-presto"
        ),
        "parameters": {
            "api_key": "Treasure Data API key, used as the username",
            "hostname": (
                "Regional Trino endpoint, e.g. api-presto.treasuredata.com (US), "
                "api-presto.eu01.treasuredata.com (EU), "
                "api-presto.ap02.treasuredata.com (Korea), "
                "api-presto.treasuredata.co.jp (Tokyo)"
            ),
            "database": "Treasure Data database, used as the Trino schema",
        },
        "authentication_methods": [
            {
                "name": "API key",
                "description": (
                    "The Treasure Data API key is passed as the username; no "
                    "password is required."
                ),
                "connection_string": (
                    "treasuredata://{api_key}:@{hostname}:443/td-presto/{database}"
                ),
            },
        ],
        "notes": (
            "The catalog is always `td-presto`; the Treasure Data database maps "
            "to a Trino schema."
        ),
    }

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
            catalog or TREASURE_DATA_CATALOG,
            schema,
        )

        if uri.port is None:
            uri = uri.set(port=TREASURE_DATA_PORT)
        connect_args.setdefault("http_scheme", "https")

        return uri, connect_args

    @classmethod
    def get_default_catalog(cls, database: Database) -> str | None:
        return TREASURE_DATA_CATALOG

    @classmethod
    def get_catalog_names(
        cls,
        database: Database,
        inspector: Inspector,
    ) -> set[str]:
        return {TREASURE_DATA_CATALOG}
