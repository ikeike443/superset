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

from sqlalchemy.engine.url import URL

from superset.db_engine_specs.base import DatabaseCategory
from superset.db_engine_specs.trino import TrinoEngineSpec

# Query engine endpoints, by Treasure Data region.
TREASURE_DATA_ENDPOINTS = {
    "us01": "api-presto.treasuredata.com",
    "jp01": "api-presto.treasuredata.co.jp",
    "eu01": "api-presto.eu01.treasuredata.com",
    "ap02": "api-presto.ap02.treasuredata.com",
    "ap03": "api-presto.ap03.treasuredata.com",
    "kr01": "api-presto.kr01.treasuredata.com",
}

# Treasure Data exposes all databases through a single Trino catalog.
TREASURE_DATA_CATALOG = "td-presto"


class TreasureDataEngineSpec(TrinoEngineSpec):
    """
    Treasure Data, a managed CDP whose query engine is Trino compatible.

    Connections go through the regional query engine endpoint on port 443
    (TLS is implied by the port), with the API key as the username and any
    non-empty string as the password, e.g.::

        trino://{api_key}:dummy@api-presto.treasuredata.com:443/td-presto/{database}

    API keys contain a ``/`` and must therefore be percent-encoded (``%2F``)
    in the URI.
    """

    engine = "trino"
    engine_name = "Treasure Data"
    default_driver = "rest"

    sqlalchemy_uri_placeholder = (
        "trino://{api_key}:dummy@api-presto.treasuredata.com:443/td-presto/{database}"
    )

    metadata = {
        "description": (
            "Treasure Data is a managed customer data platform whose query "
            "engine is Trino compatible."
        ),
        "homepage_url": "https://www.treasuredata.com/",
        "categories": [
            DatabaseCategory.CLOUD_DATA_WAREHOUSES,
            DatabaseCategory.QUERY_ENGINES,
            DatabaseCategory.PROPRIETARY,
        ],
        "pypi_packages": ["trino"],
        "install_instructions": 'pip install "apache-superset[trino]"',
        "connection_string": (
            "trino://{api_key}:dummy@{hostname}:443/td-presto/{database}"
        ),
        "default_port": 443,
        "parameters": {
            "api_key": (
                "Treasure Data API key, percent-encoded because it contains a '/'"
            ),
            "hostname": (
                "Regional query engine endpoint, e.g. api-presto.treasuredata.com "
                "(US) or api-presto.treasuredata.co.jp (Japan)"
            ),
            "database": "Treasure Data database, used as the Trino schema",
        },
        "docs_url": "https://docs.treasure.ai/tools/cli-and-sdks/jdbc-driver-for-presto",
        "notes": (
            "The password is only needed to trigger HTTP basic authentication; "
            "the API key in the username is what authenticates the connection."
        ),
    }

    @classmethod
    def build_sqlalchemy_uri_for_region(
        cls,
        region: str,
        api_key: str,
        database: str,
    ) -> str:
        """
        Build a connection URI pointing at a given Treasure Data region.
        """
        if region not in TREASURE_DATA_ENDPOINTS:
            raise ValueError(
                f"Unknown Treasure Data region: {region}. "
                f"Valid regions: {', '.join(sorted(TREASURE_DATA_ENDPOINTS))}"
            )

        return str(
            URL.create(
                f"{cls.engine}+{cls.default_driver}",
                username=api_key,
                password="dummy",  # noqa: S106
                host=TREASURE_DATA_ENDPOINTS[region],
                port=443,
                database=f"{TREASURE_DATA_CATALOG}/{database}",
            )
        )
