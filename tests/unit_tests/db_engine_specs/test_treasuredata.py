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

from typing import Any

import pytest
from pytest_mock import MockerFixture
from sqlalchemy.engine.url import make_url

from superset.db_engine_specs.treasuredata import (
    TreasureDataEngineSpec as spec,  # noqa: N813
)


@pytest.mark.parametrize(
    "uri,catalog,schema,expected_uri,expected_connect_args",
    [
        (
            "treasuredata://api_key@api-presto.treasuredata.com/td-presto/sample",
            None,
            None,
            "treasuredata://api_key@api-presto.treasuredata.com:443/td-presto/sample",
            {"http_scheme": "https"},
        ),
        # the catalog is implicit, so a URI without one still works
        (
            "treasuredata://api_key@api-presto.treasuredata.com:443/",
            None,
            "sample",
            "treasuredata://api_key@api-presto.treasuredata.com:443/td-presto/sample",
            {"http_scheme": "https"},
        ),
        # an explicitly configured scheme is preserved
        (
            "treasuredata://api_key@localhost:8080/td-presto/sample",
            None,
            None,
            "treasuredata://api_key@localhost:8080/td-presto/sample",
            {"http_scheme": "http"},
        ),
    ],
)
def test_adjust_engine_params(
    uri: str,
    catalog: str | None,
    schema: str | None,
    expected_uri: str,
    expected_connect_args: dict[str, Any],
) -> None:
    connect_args: dict[str, Any] = {"http_scheme": "http"} if "localhost" in uri else {}
    adjusted_uri, adjusted_connect_args = spec.adjust_engine_params(
        make_url(uri),
        connect_args,
        catalog,
        schema,
    )

    assert str(adjusted_uri) == expected_uri
    assert adjusted_connect_args == expected_connect_args


def test_default_catalog(mocker: MockerFixture) -> None:
    database = mocker.MagicMock()
    inspector = mocker.MagicMock()

    assert spec.get_default_catalog(database) == "td-presto"
    assert spec.get_catalog_names(database, inspector) == {"td-presto"}


def test_dialect_is_registered() -> None:
    dialect = make_url(
        "treasuredata://api_key@api-presto.treasuredata.com:443/td-presto/sample"
    ).get_dialect()

    assert dialect.name == "trino"
