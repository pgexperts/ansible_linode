#!/usr/bin/python
# -*- coding: utf-8 -*-

"""This module allows users to retrieve information
about a ACLP Monitor Service Logs Destination."""

from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    monitor_logs_destination_info as docs,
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
from linode_api4 import LogsDestination

module = InfoModule(
    examples=docs.specdoc_examples,
    primary_result=InfoModuleResult(
        display_name="Logs Destination",
        field_name="logs_destination",
        field_type=FieldType.dict,
        docs_url="https://techdocs.akamai.com/linode-api/reference/get-destination",
        samples=docs.result_logs_destination_samples,
    ),
    attributes=[
        InfoModuleAttr(
            name="id",
            display_name="ID",
            type=FieldType.integer,
            get=lambda client, params: client.load(
                LogsDestination, params.get("id")
            )._raw_json,
        ),
        InfoModuleAttr(
            display_name="label",
            name="label",
            type=FieldType.string,
            get=lambda client, params: safe_find(
                client.monitor.destinations,
                LogsDestination.label == params.get("label"),
                raise_not_found=True,
            )._raw_json,
        ),
    ],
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
- Get info about a Linode Logs Destination.
module: monitor_logs_destination_info
notes: []
options:
  id:
    description:
    - The ID of the Logs Destination to resolve.
    required: false
    type: int
  label:
    description:
    - The label of the Logs Destination to resolve.
    required: false
    type: str
requirements:
- python >= 3
short_description: Get info about a Linode Logs Destination.
"""
EXAMPLES = r"""
- name: Get info about a logs destination by ID
  linode.cloud.monitor_logs_destination_info:
    id: 12345
- name: Get info about a logs destination by label
  linode.cloud.monitor_logs_destination_info:
    label: OBJ_logs_destination
"""
RETURN = r"""
logs_destination:
  description: The returned Logs Destination.
  returned: always
  sample:
  - created: '2025-07-20 09:45:13'
    created_by: John Q. Linode
    details:
      access_key_id: 123
      bucket_name: primary-bucket
      host: primary-bucket-1.us-iad-12.linodeobjects.com
      path: audit-logs
    id: 12345
    label: OBJ_logs_destination
    status: active
    type: akamai_object_storage
    updated: '2025-07-21 12:41:09'
    updated_by: Jane Q. Linode
    version: 1
  - created: '2025-07-20T09:45:13'
    created_by: John Q. Linode
    details:
      authentication:
        details:
          basic_authentication_password: p@$$w0Rd
          basic_authentication_user: John_Q
        type: basic
      client_certificate_details: {}
      content_type: application/json
      custom_headers:
      - name: Cache-Control
        value: max-age=0
      data_compression: gzip
      endpoint_url: https://my-site.com/log-storage/database-info
    id: 12346
    label: custom_logs_destination
    type: custom_https
    updated: '2025-07-21T12:41:09'
    updated_by: Jane Q. Linode
  type: dict
"""

if __name__ == "__main__":
    module.run()
