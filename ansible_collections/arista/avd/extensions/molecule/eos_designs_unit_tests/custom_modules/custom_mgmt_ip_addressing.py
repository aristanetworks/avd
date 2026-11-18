# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

from pyavd.api.ip_addressing import AvdIpAddressing


class CustomManagementIpAddressing(AvdIpAddressing):
    def mgmt_ip(self) -> str:
        return "10.64.2.11/24"

    def ipv6_mgmt_ip(self) -> str:
        return "2001:db8:600::11/64"
