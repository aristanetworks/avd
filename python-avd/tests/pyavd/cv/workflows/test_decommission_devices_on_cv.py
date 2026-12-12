# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from pyavd._cv.api.arista.studio_topology.v1 import Decommission, DecommissionStatus, DeviceKey
from pyavd._cv.client.exceptions import CVClientBulkAPIError, CVDecommissionFailed
from pyavd._cv.workflows.decommission_devices_on_cv import stage_devices_for_decommission_on_cv, wait_for_device_decommission_staging_on_cv
from pyavd._cv.workflows.models import AvdDevice, AvdWorkspace, CVDevice, CVWorkspace, DeployToCvResult

if TYPE_CHECKING:
    from unittest.mock import MagicMock

WORKSPACE = CVWorkspace(avd_workspace=AvdWorkspace(name="pytest_workspace", id="pytest_workspace"))

# === Helpers ===


def _device(hostname: str, serial: str | None, exists_on_cv: bool = True) -> CVDevice:
    """Build a CVDevice object."""
    return CVDevice(avd_device=AvdDevice(hostname=hostname), serial_number=serial, exists_on_cv=exists_on_cv)


def _result() -> DeployToCvResult:
    """Build a DeployToCvResult object."""
    return DeployToCvResult(workspace=WORKSPACE)


def _decommission(device_id: str, status: DecommissionStatus, *, error: str | None = None) -> Decommission:
    """Build a Decommission object."""
    return Decommission(key=DeviceKey(device_id=device_id, workspace_id=WORKSPACE.id), status=status, error=error)


# === stage_devices_for_decommission_on_cv ===


@pytest.mark.asyncio
class TestStageDevicesForDecommissionOnCv:
    """Test suite for stage_devices_for_decommission_on_cv."""

    async def test_no_devices_returns_empty(self, mock_cv_client: MagicMock) -> None:
        """Test that no devices to stage returns an empty list and makes no API calls."""
        staged = await stage_devices_for_decommission_on_cv(devices=[], workspace_id=WORKSPACE.id, cv_client=mock_cv_client)

        assert staged == []
        mock_cv_client.stage_devices_for_decommission.assert_not_called()

    async def test_devices_without_serial_are_skipped(self, mock_cv_client: MagicMock) -> None:
        """Test that devices with serial_number=None are excluded from the staging call."""
        devices = [_device("leaf1", serial=None), _device("leaf2", serial=None)]

        staged = await stage_devices_for_decommission_on_cv(devices=devices, workspace_id=WORKSPACE.id, cv_client=mock_cv_client)

        assert staged == []
        mock_cv_client.stage_devices_for_decommission.assert_not_called()

    async def test_all_devices_staged_successfully(self, mock_cv_client: MagicMock) -> None:
        """Test that all devices are returned when the API reports no errors."""
        devices = [_device("leaf1", "SN1"), _device("leaf2", "SN2")]
        mock_cv_client.stage_devices_for_decommission.return_value = []

        staged = await stage_devices_for_decommission_on_cv(devices=devices, workspace_id=WORKSPACE.id, cv_client=mock_cv_client)

        assert staged == devices
        mock_cv_client.stage_devices_for_decommission.assert_called_once()
        stage_call_args: dict = mock_cv_client.stage_devices_for_decommission.call_args[1]
        assert stage_call_args["workspace_id"] == WORKSPACE.id
        assert set(stage_call_args["device_ids"]) == {"SN1", "SN2"}

    async def test_staging_error_propagates(self, mock_cv_client: MagicMock) -> None:
        """Test that a staging request failure propagates so the workflow can abandon the Workspace."""
        leaf1 = _device("leaf1", "SN1")
        leaf2 = _device("leaf2", "SN2")
        error = CVClientBulkAPIError("stage_devices_for_decommission", 1)
        mock_cv_client.stage_devices_for_decommission.side_effect = error

        with pytest.raises(CVClientBulkAPIError) as exc_info:
            await stage_devices_for_decommission_on_cv(devices=[leaf1, leaf2], workspace_id=WORKSPACE.id, cv_client=mock_cv_client)

        assert exc_info.value is error

    async def test_api_called_with_correct_workspace(self, mock_cv_client: MagicMock) -> None:
        """Test that the workspace_id passed to the API matches the argument given."""
        devices = [_device("leaf1", "SN1")]
        mock_cv_client.stage_devices_for_decommission.return_value = []

        await stage_devices_for_decommission_on_cv(devices=devices, workspace_id="custom-ws-id", cv_client=mock_cv_client)

        mock_cv_client.stage_devices_for_decommission.assert_called_once()
        stage_call_args: dict = mock_cv_client.stage_devices_for_decommission.call_args[1]
        assert stage_call_args["workspace_id"] == "custom-ws-id"
        assert set(stage_call_args["device_ids"]) == {"SN1"}


# === wait_for_device_decommission_staging_on_cv ===


@pytest.mark.asyncio
class TestWaitForDeviceDecommissionStagingOnCv:
    """Test suite for wait_for_device_decommission_staging_on_cv."""

    async def test_no_devices_makes_no_api_call(self, mock_cv_client: MagicMock) -> None:
        """Test that an empty device list causes an early return with no API call."""
        result = _result()
        await wait_for_device_decommission_staging_on_cv(devices=[], workspace_id=WORKSPACE.id, result=result, cv_client=mock_cv_client)

        mock_cv_client.wait_for_device_decommission_staging.assert_not_called()
        assert not result.removed_devices
        assert not result.warnings

    async def test_devices_without_serial_are_skipped(self, mock_cv_client: MagicMock) -> None:
        """Test that devices with no serial_number are excluded from the wait call."""
        devices = [_device("leaf1", serial=None)]
        result = _result()
        await wait_for_device_decommission_staging_on_cv(devices=devices, workspace_id=WORKSPACE.id, result=result, cv_client=mock_cv_client)

        mock_cv_client.wait_for_device_decommission_staging.assert_not_called()

    async def test_all_succeed(self, mock_cv_client: MagicMock) -> None:
        """Test that devices with SUCCESS status are added to removed_devices."""
        leaf1 = _device("leaf1", "SN1")
        leaf2 = _device("leaf2", "SN2")
        mock_cv_client.wait_for_device_decommission_staging.return_value = [
            _decommission("SN1", DecommissionStatus.SUCCESS),
            _decommission("SN2", DecommissionStatus.SUCCESS),
        ]
        result = _result()

        await wait_for_device_decommission_staging_on_cv(devices=[leaf1, leaf2], workspace_id=WORKSPACE.id, result=result, cv_client=mock_cv_client)

        assert sorted(result.removed_devices, key=lambda d: d.serial_number or "") == sorted([leaf1, leaf2], key=lambda d: d.serial_number or "")
        assert not result.warnings

    async def test_all_fail(self, mock_cv_client: MagicMock) -> None:
        """Test that staging failures identify every failed device and include the error returned by CloudVision."""
        leaf1 = _device("leaf1", "SN1")
        leaf2 = _device("leaf2", "SN2")
        mock_cv_client.wait_for_device_decommission_staging.return_value = [
            _decommission("SN1", DecommissionStatus.FAILURE, error="Test error returned by CloudVision"),
            _decommission("SN2", DecommissionStatus.FAILURE, error="Another test error returned by CloudVision"),
        ]
        result = _result()

        with pytest.raises(CVDecommissionFailed) as exc_info:
            await wait_for_device_decommission_staging_on_cv(devices=[leaf1, leaf2], workspace_id=WORKSPACE.id, result=result, cv_client=mock_cv_client)

        assert not result.removed_devices
        assert not result.warnings
        assert "leaf1 (SN1)" in str(exc_info.value)
        assert "leaf2 (SN2)" in str(exc_info.value)
        assert "Test error returned by CloudVision" in str(exc_info.value)
        assert "Another test error returned by CloudVision" in str(exc_info.value)

    @pytest.mark.parametrize(
        ("hostname", "cv_error", "expected_device", "expected_error"),
        [
            pytest.param("leaf1", None, "leaf1 (SN1)", "No error details provided by CloudVision", id="MISSING_CV_ERROR"),
            pytest.param("leaf1", "", "leaf1 (SN1)", "No error details provided by CloudVision", id="EMPTY_CV_ERROR"),
            pytest.param("", "Test error returned by CloudVision", "SN1", "Test error returned by CloudVision", id="MISSING_HOSTNAME"),
        ],
    )
    async def test_failure_details_with_missing_context(
        self, mock_cv_client: MagicMock, hostname: str, cv_error: str | None, expected_device: str, expected_error: str
    ) -> None:
        """Test that missing hostnames or CloudVision error details still produce a useful failure message."""
        device = _device(hostname, "SN1")
        mock_cv_client.wait_for_device_decommission_staging.return_value = [_decommission("SN1", DecommissionStatus.FAILURE, error=cv_error)]

        with pytest.raises(CVDecommissionFailed) as exc_info:
            await wait_for_device_decommission_staging_on_cv(devices=[device], workspace_id=WORKSPACE.id, result=_result(), cv_client=mock_cv_client)

        assert f"{expected_device}: " in str(exc_info.value)
        assert expected_error in str(exc_info.value)

    @pytest.mark.parametrize("failure_first", [pytest.param(False, id="SUCCESS_FIRST"), pytest.param(True, id="FAILURE_FIRST")])
    async def test_mixed_results(self, mock_cv_client: MagicMock, failure_first: bool) -> None:
        """Test that one staging failure rejects the batch without recording partial success."""
        leaf1 = _device("leaf1", "SN1")
        leaf2 = _device("leaf2", "SN2")
        decommission_results = [
            _decommission("SN1", DecommissionStatus.SUCCESS),
            _decommission("SN2", DecommissionStatus.FAILURE),
        ]
        if failure_first:
            decommission_results.reverse()
        mock_cv_client.wait_for_device_decommission_staging.return_value = decommission_results
        result = _result()

        with pytest.raises(CVDecommissionFailed, match="SN2"):
            await wait_for_device_decommission_staging_on_cv(devices=[leaf1, leaf2], workspace_id=WORKSPACE.id, result=result, cv_client=mock_cv_client)

        assert not result.removed_devices
        assert not result.warnings

    async def test_api_called_with_correct_serial_numbers(self, mock_cv_client: MagicMock) -> None:
        """Test that the wait API is called with the correct workspace_id and device_ids."""
        leaf1 = _device("leaf1", "SN1")
        leaf2 = _device("leaf2", "SN2")
        mock_cv_client.wait_for_device_decommission_staging.return_value = [
            _decommission("SN1", DecommissionStatus.SUCCESS),
            _decommission("SN2", DecommissionStatus.SUCCESS),
        ]
        result = _result()

        await wait_for_device_decommission_staging_on_cv(devices=[leaf1, leaf2], workspace_id=WORKSPACE.id, result=result, cv_client=mock_cv_client)

        mock_cv_client.wait_for_device_decommission_staging.assert_called_once()
        wait_call_args: dict = mock_cv_client.wait_for_device_decommission_staging.call_args[1]
        assert wait_call_args["workspace_id"] == WORKSPACE.id
        assert set(wait_call_args["device_ids"]) == {"SN1", "SN2"}
