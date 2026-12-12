# Copyright (c) 2023-2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations


class CVClientException(Exception):  # noqa: N818
    """Base exception."""


class CVTimeoutError(CVClientException):
    """API call timed out."""


class CVResourceNotFound(CVClientException):
    """CloudVision Resource not found."""


class CVResourceInvalidState(CVClientException):
    """Invalid state for CloudVision Resource."""


class CVWorkspaceFailed(CVClientException):
    """CloudVision Workspace failed."""


class CVWorkspaceBuildTimeout(CVClientException):
    """Build of CloudVision Workspace timed out."""


class CVWorkspaceBuildFailed(CVClientException):
    """Build of CloudVision Workspace failed."""


class CVWorkspaceSubmitFailed(CVClientException):
    """Failed to submit CloudVision Workspace."""


class CVWorkspaceSubmitFailedInactiveDevices(CVClientException):
    """Failed to submit CloudVision Workspace due to the presence of inactive devices."""


class CVWorkspaceStateTimeout(CVClientException):
    """Timed out waiting for Workspace to get to the expected state."""


class CVChangeControlFailed(CVClientException):
    """CloudVision ChangeControl failed during execution."""


class CVDecommissionFailed(CVClientException):
    """CloudVision device decommission staging failed."""

    message: str
    """Base error message."""
    failure_details: tuple[str, ...]
    """Device identities, statuses, and CloudVision error details for failed staging operations."""

    def __init__(self, message: str = "Decommission staging failed.", *, failure_details: tuple[str, ...] = ()) -> None:
        self.message = message
        self.failure_details = failure_details
        super().__init__(message)

    def __str__(self) -> str:
        if not self.failure_details:
            return self.message
        context = f"Failed device(s): {', '.join(self.failure_details)}."
        return f"{self.message}\n{context}" if self.message else context


class CVMessageSizeExceeded(CVClientException):
    """GRPC message to CloudVision exceeded the allowed message size."""

    max_size: int
    """Maximum GRPC message size"""
    size: int
    """Actual GRPC message size"""


class CVDuplicatedDevices(CVClientException):
    """Device inputs contain duplicated serial_number or system_mac_address."""


class CVGRPCStatusUnavailable(CVClientException):
    """CloudVision gRPC status is unavailable."""


class CVManifestError(CVClientException):
    """Error while creating a CVManifest instance from a user AvdManifest."""


class CVClientBulkAPIError(CVClientException):
    """Bulk API call failed due to server-side error(s). See logging for details."""

    cv_client_method_name: str
    """Name of the CVClient method that failed."""
    number_of_errors: int
    """Number of returned errors."""

    def __init__(self, cv_client_method_name: str, number_of_errors: int) -> None:
        self.cv_client_method_name = cv_client_method_name
        self.number_of_errors = number_of_errors
        msg = (
            f"{number_of_errors} server-side error(s) was returned from the '{self.cv_client_method_name}' bulk API call. "
            "Please check logs for the failed items and error messages."
        )
        super().__init__(msg)


class CVGRPCError(CVClientException):
    """GRPC call failed."""


class CVClientInvalidServerName(CVClientException):
    """CloudVision server FQDN is invalid."""


class CVInvalidInputsError(CVClientException):
    """Invalid or incompatible inputs provided to a CloudVision workflow."""


class CVWorkspaceSynchronizationFailed(CVClientException):
    """Synchronization/rebase of CloudVision Workspace failed."""


class CVWorkspaceSynchronizationAttemptsExhausted(CVClientException):
    """Maximum number of Workspace synchronization attempts have been made but Workspace synchronization is still required."""

    max_sync_retries: int
    """Number of attempted Workspace synchronization attempts."""
    workspace_name: str
    workspace_id: str

    def __init__(self, max_sync_retries: int, workspace_name: str, workspace_id: str) -> None:
        self.max_sync_retries = max_sync_retries
        self.workspace_name = workspace_name
        self.workspace_id = workspace_id
        msg = (
            f"Maximum number of Workspace synchronization attempts ({self.max_sync_retries}) have been made for Workspace {self.workspace_name} "
            f"(id: {self.workspace_id}) but Workspace synchronization is still required."
        )
        super().__init__(msg)
