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
from unittest.mock import MagicMock

from sqlalchemy.engine import create_engine
from sqlalchemy.engine.url import make_url
from trino.sqlalchemy.dialect import TrinoDialect

from superset.db_engine_specs.treasuredata import TreasureDataEngineSpec


def test_dialect_is_registered() -> None:
    """
    The ``treasuredata`` scheme resolves to the Trino dialect.
    """
    engine = create_engine(
        "treasuredata://api_key@api-presto.treasuredata.com:443/td-presto/my_db"
    )

    assert isinstance(engine.dialect, TrinoDialect)


def test_adjust_engine_params_defaults_catalog_and_tls() -> None:
    """
    The fixed ``td-presto`` catalog and HTTPS are applied when absent.
    """
    url, connect_args = TreasureDataEngineSpec.adjust_engine_params(
        make_url("treasuredata://api_key@api-presto.treasuredata.com:443/"),
        {},
        None,
        "my_db",
    )

    assert str(url) == (
        "treasuredata://api_key@api-presto.treasuredata.com:443/td-presto/my_db"
    )
    assert connect_args == {"http_scheme": "https"}


def test_adjust_engine_params_preserves_explicit_scheme() -> None:
    """
    An explicitly configured HTTP scheme is not overridden.
    """
    _, connect_args = TreasureDataEngineSpec.adjust_engine_params(
        make_url("treasuredata://api_key@api-presto.treasuredata.com:443/td-presto"),
        {"http_scheme": "http"},
        None,
        "my_db",
    )

    assert connect_args == {"http_scheme": "http"}


def test_get_default_catalog() -> None:
    """
    Treasure Data always reports its single catalog.
    """
    assert TreasureDataEngineSpec.get_default_catalog(MagicMock()) == "td-presto"


def test_catalog_support_is_static() -> None:
    """
    Catalogs can be neither switched nor queried across.
    """
    assert TreasureDataEngineSpec.supports_dynamic_catalog is False
    assert TreasureDataEngineSpec.supports_cross_catalog_queries is False
