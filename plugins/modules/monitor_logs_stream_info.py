#!/usr/bin/python
# -*- coding: utf-8 -*-

"""This module allows users to retrieve information about a Linode Monitor Logs Stream."""

from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    monitor_logs_stream as docs_parent,
)
from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    monitor_logs_stream_info as docs,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_info import (
    InfoModule,
    InfoModuleAttr,
    InfoModuleResult,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_helper import (
    safe_find,
)
from ansible_specdoc.objects import FieldType
from linode_api4 import LogsStream

module = InfoModule(
    primary_result=InfoModuleResult(
        field_name="stream",
        field_type=FieldType.dict,
        display_name="Monitor Logs Stream",
        docs_url="https://techdocs.akamai.com/linode-api/reference/get-stream",
        samples=docs_parent.result_stream_samples,
    ),
    attributes=[
        InfoModuleAttr(
            display_name="ID",
            name="id",
            type=FieldType.integer,
            get=lambda client, params: client.load(
                LogsStream,
                params.get("id"),
            )._raw_json,
        ),
        InfoModuleAttr(
            display_name="label",
            name="label",
            type=FieldType.string,
            get=lambda client, params: safe_find(
                client.monitor.streams,
                LogsStream.label == params.get("label"),
                raise_not_found=True,
            )._raw_json,
        ),
    ],
    examples=docs.specdoc_examples,
)

SPECDOC_META = module.spec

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
- Get info about a Linode Monitor Logs Stream.
module: monitor_logs_stream_info
notes: []
options:
  id:
    description:
    - The ID of the Monitor Logs Stream to resolve.
    required: false
    type: int
  label:
    description:
    - The label of the Monitor Logs Stream to resolve.
    required: false
    type: str
requirements:
- python >= 3
short_description: Get info about a Linode Monitor Logs Stream.
"""
EXAMPLES = r"""
- name: Get info about a logs stream by ID
  linode.cloud.monitor_logs_stream_info:
    id: 12345
- name: Get info about a logs stream by label
  linode.cloud.monitor_logs_stream_info:
    label: my-audit-logs
"""
RETURN = r"""
stream:
  description: The returned Monitor Logs Stream.
  returned: always
  sample:
  - created: '2025-03-20 01:41:09'
    created_by: John Q. Linode
    destinations:
    - details:
        access_key_id: '123'
        bucket_name: primary-bucket
        host: primary-bucket-1.us-iad-12.linodeobjects.com
        path: audit-logs
      id: 12345
      label: OBJ_logs_destination
      type: akamai_object_storage
    id: 12345
    label: AuditLog-config
    status: active
    type: audit_logs
    updated: '2025-03-20 01:41:09'
    updated_by: Jane Q. Linode
    version: 1
  type: dict
"""

if __name__ == "__main__":
    module.run()
