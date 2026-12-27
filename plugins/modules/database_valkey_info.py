#!/usr/bin/python
# -*- coding: utf-8 -*-

"""
This module allows users to retrieve information about a Linode Valkey Managed Database.
NOTE: This module is compatible with Aiven-backed clusters.
"""

from typing import Any, Optional

from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    database_valkey_info as docs,
)
from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    database_valkey_v2 as docs_parent,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_common import (
    LinodeModuleBase,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_database_shared import (
    call_protected_provisioning,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_docs import (
    global_authors,
    global_requirements,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_helper import (
    filter_null_values,
    mapping_to_dict,
)
from ansible_specdoc.objects import (
    FieldType,
    SpecDocMeta,
    SpecField,
    SpecReturnValue,
)
from linode_api4 import ValkeyDatabase

spec = {
    "id": SpecField(
        type=FieldType.string,
        conflicts_with=["label"],
        description=["The ID of the Valkey Database."],
    ),
    "label": SpecField(
        type=FieldType.string,
        conflicts_with=["id"],
        description=["The label of the Valkey Database."],
    ),
}

SPECDOC_META = SpecDocMeta(
    description=["Get info about a Linode Valkey Managed Database."],
    requirements=global_requirements,
    author=global_authors,
    options=spec,
    examples=docs.specdoc_examples,
    return_values={
        "database": SpecReturnValue(
            description="The database in JSON serialized form.",
            docs_url="https://techdocs.akamai.com/linode-api/reference/"
            "get-databases-valkey-instance",
            type=FieldType.dict,
            sample=docs_parent.result_database_samples,
        ),
        "ssl_cert": SpecReturnValue(
            description="The SSL CA certificate for an accessible Managed Valkey Database.",
            docs_url="https://techdocs.akamai.com/linode-api/reference/"
            "get-databases-valkey-instance-ssl",
            type=FieldType.dict,
            sample=docs_parent.result_ssl_cert_samples,
        ),
        "credentials": SpecReturnValue(
            description="The root username and password for an accessible Managed "
            "Valkey Database.",
            docs_url="https://techdocs.akamai.com/linode-api/reference/"
            "get-databases-valkey-instance-credentials",
            type=FieldType.dict,
            sample=docs_parent.result_credentials_samples,
        ),
    },
)

DOCUMENTATION = r"""
author:
- Luke Murphy (@decentral1se)
- Charles Kenney (@charliekenney23)
- Phillip Campbell (@phillc)
- Lena Garber (@lbgarber)
- Jacob Riddle (@jriddle)
- Zhiwei Liang (@zliang)
- Ye Chen (@yechen)
- Youjung Kim (@ykim)
- Vinay Shanthegowda (@vshanthe)
- Erik Zilber (@ezilber)
description:
- Get info about a Linode Valkey Managed Database.
module: database_valkey_info
notes: []
options:
  id:
    description:
    - The ID of the Valkey Database.
    required: false
    type: str
  label:
    description:
    - The label of the Valkey Database.
    required: false
    type: str
requirements:
- python >= 3
short_description: Get info about a Linode Valkey Managed Database.
"""
EXAMPLES = r"""
- name: Get info about a Managed Valkey Database by label
  linode.cloud.database_valkey_info:
    label: my-db
- name: Get info about a Managed Valkey Database by ID
  linode.cloud.database_valkey_info:
    id: 12345
"""
RETURN = r"""
credentials:
  description: The root username and password for an accessible Managed Valkey Database.
  returned: always
  sample:
  - password: s3cur3P@ssw0rd
    username: akmadmin
  type: dict
database:
  description: The database in JSON serialized form.
  returned: always
  sample:
  - allow_list:
    - 10.0.0.3/32
    available_restore_times:
    - '2026-10-05T14:00:00'
    cluster_size: 3
    created: '2026-10-05T13:10:20'
    encrypted: true
    engine: valkey
    engine_config:
      backup_hour: 3
      backup_minute: 30
      frequent_snapshots: true
      valkey_persistence: rdb
    fork:
      restore_time: '2026-10-05T14:00:00'
      source: 12344
    hosts:
      primary: a225891-akamai-prod-1798333-default.g2a.akamaidb.net
    id: 12345
    label: my-db
    members:
      172.104.207.136: primary
    platform: rdbms-default
    port: 11876
    private_network:
      public_access: true
      subnet_id: 456
      vpc_id: 123
    region: us-mia
    ssl_connection: true
    status: active
    total_disk_size_gb: 30
    type: g6-dedicated-2
    updated: '2026-10-05T14:25:55'
    updates:
      day_of_week: 4
      duration: 4
      frequency: weekly
      hour_of_day: 16
      pending: []
    used_disk_size_gb: 0
    version: 8.1.0
  type: dict
ssl_cert:
  description: The SSL CA certificate for an accessible Managed Valkey Database.
  returned: always
  sample:
  - ca_certificate: LS0tLS1CRUdJ...==
  type: dict
"""


class Module(LinodeModuleBase):
    """Module for getting info about a Linode Valkey database"""

    def __init__(self) -> None:
        self.module_arg_spec = SPECDOC_META.ansible_spec
        self.results = {
            "database": None,
            "credentials": None,
            "ssl_cert": None,
        }

        super().__init__(
            module_arg_spec=self.module_arg_spec,
            required_one_of=[("id", "label")],
            mutually_exclusive=[("id", "label")],
        )

    def _get_database_by_label(self, label: str) -> Optional[ValkeyDatabase]:
        try:
            resp = [
                db
                for db in self.client.database.valkey_instances()
                if db.label == label
            ]

            return resp[0]
        except IndexError:
            return self.fail(
                msg="no database found with label {0}".format(label)
            )
        except Exception as exception:
            return self.fail(
                msg="failed to get database {0}: {1}".format(label, exception)
            )

    def _get_database_by_id(self, database_id: int) -> ValkeyDatabase:
        return self._get_resource_by_id(ValkeyDatabase, database_id)

    def _write_result(self, database: ValkeyDatabase) -> None:
        # Force lazy-loading
        database._api_get()

        self.results["database"] = database._raw_json
        self.results["credentials"] = call_protected_provisioning(
            lambda: mapping_to_dict(database.credentials)
        )
        self.results["ssl_cert"] = call_protected_provisioning(
            lambda: mapping_to_dict(database.ssl)
        )

    def exec_module(self, **kwargs: Any) -> Optional[dict]:
        """Entrypoint for database info module"""

        params = filter_null_values(self.module.params)

        if "id" in params:
            self._write_result(self._get_database_by_id(params.get("id")))

        if "label" in params:
            self._write_result(self._get_database_by_label(params.get("label")))

        return self.results


def main() -> None:
    """Constructs and calls the module"""
    Module()


if __name__ == "__main__":
    main()
