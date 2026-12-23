# Copyright (c) 2023-2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from types import SimpleNamespace
from unittest.mock import MagicMock

from pyavd._eos_designs.structured_config.metadata.digital_twin import DigitalTwinMixin


def test_set_digital_twin_containerlab_and_unsupported_environment() -> None:
    """Test metadata Digital Twin match handling for cLab and unsupported environments."""
    digital_twin_metadata = MagicMock()
    structured_config = SimpleNamespace(metadata=SimpleNamespace(digital_twin=digital_twin_metadata))

    DigitalTwinMixin._set_digital_twin(
        SimpleNamespace(
            inputs=SimpleNamespace(digital_twin=SimpleNamespace(environment="containerlab")),
            structured_config=structured_config,
        )
    )

    digital_twin_metadata._update.assert_called_once_with(environment="containerlab")
    digital_twin_metadata.reset_mock()

    DigitalTwinMixin._set_digital_twin(
        SimpleNamespace(
            inputs=SimpleNamespace(digital_twin=SimpleNamespace(environment="unsupported")),
            structured_config=structured_config,
        )
    )

    digital_twin_metadata._update.assert_not_called()
