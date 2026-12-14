# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
import pytest

from pyavd._errors import AristaAvdInvalidInputsError
from pyavd._utils.profiles import resolve_profile
from pyavd.api.schemas import AVDDesign


@pytest.mark.parametrize(
    ("profile_id", "catalog", "expected_message"),
    [
        pytest.param(
            "missing",
            [{"profile": "existing"}],
            "Profile 'missing' is missing while trying to resolve profiles for 'dns_settings'",
            id="missing-profile",
        ),
        pytest.param(
            "child",
            [{"profile": "child", "parent_profile": "missing"}],
            "Unresolved profile 'missing' while trying to resolve profiles for 'dns_settings': child -> missing",
            id="missing-parent",
        ),
        pytest.param(
            "child",
            [{"profile": "child", "parent_profile": "parent"}, {"profile": "parent", "parent_profile": "missing"}],
            "Unresolved profile 'missing' while trying to resolve profiles for 'dns_settings': child -> parent -> missing",
            id="missing-grandparent",
        ),
        pytest.param(
            "child",
            [{"profile": "child", "parent_profile": "child"}],
            "Cycle detected while trying to resolve profiles for 'dns_settings': child -> child",
            id="self-cycle",
        ),
        pytest.param(
            "child",
            [
                {"profile": "child", "parent_profile": "p4"},
                {"profile": "p4", "parent_profile": "p3"},
                {"profile": "p3", "parent_profile": "p2"},
                {"profile": "p2", "parent_profile": "p1"},
                {"profile": "p1", "parent_profile": "p4"},
            ],
            "Cycle detected while trying to resolve profiles for 'dns_settings': p1 -> p2 -> p3 -> p4 -> p1",
            id="cycle-in-parent-chain",
        ),
    ],
)
def test_resolve_profile_errors(profile_id: str, catalog: list[dict[str, str]], expected_message: str) -> None:
    inputs = AVDDesign._load({"dns_settings_profiles": catalog})

    with pytest.raises(AristaAvdInvalidInputsError) as error:
        resolve_profile(inputs.dns_settings, inputs.dns_settings_profiles, profile_id, target_name="dns_settings")

    assert str(error.value) == expected_message


def test_resolve_profile_ignores_unselected_parent_chains() -> None:
    inputs = AVDDesign._load(
        {
            "dns_settings_profiles": [
                {"profile": "selected", "domain": "selected.example.com"},
                {"profile": "unused", "parent_profile": "missing"},
            ],
        }
    )

    resolved_settings = resolve_profile(inputs.dns_settings, inputs.dns_settings_profiles, "selected", target_name="dns_settings")

    assert resolved_settings.domain == "selected.example.com"
