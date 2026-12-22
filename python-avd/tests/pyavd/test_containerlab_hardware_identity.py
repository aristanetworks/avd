# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
"""Verify Containerlab identity settings affect metadata and EOS configuration consistently."""

import pytest

from pyavd import get_avd_facts, get_device_structured_config


@pytest.mark.parametrize("digital_twin", [True, False])
@pytest.mark.parametrize("identity_source", ["unset", "fabric", "node"])
def test_containerlab_hardware_identity(digital_twin: bool, identity_source: str) -> None:
    inputs = {
        "fabric_name": "FABRIC",
        "devices": [
            {
                "name": "leaf1",
                "type": "l2leaf",
                "id": 1,
                "platform": "cEOSLab",
                "mgmt_ip": "192.0.2.1/24",
                "serial_number": "PRODLEAF1",
                "system_mac_address": "02:1c:73:00:00:01",
            }
        ],
        "digital_twin": {"environment": "containerlab", "fabric": {}},
        "snmp_settings": {"compute_local_engineid": True, "compute_local_engineid_source": "system_mac"},
    }
    if identity_source != "unset":
        inputs["digital_twin"]["fabric"] = {
            "serial_number_template": "DT-{serial_number}",
            "system_mac_address_template": "021c.7301.{device_id:04x}",
        }
    if identity_source == "node":
        inputs["devices"][0]["digital_twin"] = {"serial_number": "NODE-{hostname!u}", "system_mac_address": "021c73020001"}

    facts = get_avd_facts({"leaf1": inputs}, digital_twin=digital_twin)
    config = get_device_structured_config("leaf1", inputs, facts, digital_twin=digital_twin)

    if not digital_twin:
        expected_serial, expected_mac = "PRODLEAF1", "02:1c:73:00:00:01"
    elif identity_source == "unset":
        expected_serial, expected_mac = None, None
    elif identity_source == "fabric":
        expected_serial, expected_mac = "DT-PRODLEAF1", "02:1c:73:01:00:01"
    else:
        expected_serial, expected_mac = "NODE-LEAF1", "02:1c:73:02:00:01"
    assert config.metadata.serial_number == expected_serial
    assert config.metadata.system_mac_address == expected_mac
    effective_mac = expected_mac or "02:1c:73:00:00:01"
    assert config.snmp_server.engine_ids.local == f"f5717f{effective_mac.replace(':', '')}00"
