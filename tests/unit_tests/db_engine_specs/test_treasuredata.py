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

import pytest
from sqlalchemy.engine.url import make_url

from superset.db_engine_specs.treasuredata import TreasureDataEngineSpec
from superset.db_engine_specs.trino import TrinoEngineSpec


def test_treasure_data_backend() -> None:
    """
    Treasure Data is queried through the Trino dialect.
    """
    assert issubclass(TreasureDataEngineSpec, TrinoEngineSpec)
    assert TreasureDataEngineSpec.engine == "trino"
    assert TreasureDataEngineSpec.default_driver == "rest"
    assert TreasureDataEngineSpec.supports_backend("trino", "rest")


def test_build_sqlalchemy_uri_for_region() -> None:
    """
    The URI targets the regional endpoint, the shared catalog and TLS port.
    """
    uri = TreasureDataEngineSpec.build_sqlalchemy_uri_for_region(
        region="jp01",
        api_key="1234/abcdef",
        database="sample_datasets",
    )
    url = make_url(uri)

    assert url.drivername == "trino+rest"
    assert url.host == "api-presto.treasuredata.co.jp"
    assert url.port == 443
    assert url.database == "td-presto/sample_datasets"
    assert url.username == "1234/abcdef"
    # the API key is percent-encoded in the rendered URI
    assert "1234%2Fabcdef" in uri


def test_build_sqlalchemy_uri_for_unknown_region() -> None:
    """
    An unknown region is rejected rather than producing a bogus hostname.
    """
    with pytest.raises(ValueError, match="Unknown Treasure Data region: xx99"):
        TreasureDataEngineSpec.build_sqlalchemy_uri_for_region(
            region="xx99",
            api_key="1234/abcdef",
            database="sample_datasets",
        )


def test_treasure_data_metadata() -> None:
    """
    The spec carries the metadata required by the database catalog.
    """
    metadata = TreasureDataEngineSpec.metadata
    assert metadata is not None
    for field in ("description", "categories", "pypi_packages", "connection_string"):
        assert metadata.get(field)
    assert metadata["pypi_packages"] == ["trino"]
